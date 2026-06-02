from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.label import FoodLabel, ComplianceResult

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    is_admin = current_user.role in ("admin", "superadmin")
    
    label_query = db.query(FoodLabel)
    compliance_query = db.query(ComplianceResult)
    
    if not is_admin:
        label_query = label_query.filter(FoodLabel.user_id == current_user.id)
        label_ids = [l.id for l in label_query.all()]
        compliance_query = compliance_query.filter(ComplianceResult.label_id.in_(label_ids))

    total = label_query.count()
    completed = compliance_query.all()

    passed = sum(1 for c in completed if c.overall_status == "PASS")
    failed = sum(1 for c in completed if c.overall_status == "FAIL")
    warnings = sum(1 for c in completed if c.overall_status == "WARNING")
    avg_score = (
        sum(c.compliance_score for c in completed) / len(completed)
        if completed else 0
    )

    recent = label_query.order_by(FoodLabel.created_at.desc()).limit(5).all()
    recent_data = []
    for label in recent:
        comp = label.compliance_result
        recent_data.append({
            "id": label.id,
            "filename": label.original_filename or label.filename,
            "status": comp.overall_status if comp else label.status,
            "score": comp.compliance_score if comp else None,
            "created_at": label.created_at.isoformat() if label.created_at else None,
        })

    # Score distribution
    score_dist = {"0-25": 0, "26-50": 0, "51-75": 0, "76-100": 0}
    for c in completed:
        s = c.compliance_score
        if s <= 25:
            score_dist["0-25"] += 1
        elif s <= 50:
            score_dist["26-50"] += 1
        elif s <= 75:
            score_dist["51-75"] += 1
        else:
            score_dist["76-100"] += 1

    return {
        "total_labels": total,
        "passed": passed,
        "failed": failed,
        "warnings": warnings,
        "avg_compliance_score": round(avg_score, 1),
        "recent_labels": recent_data,
        "score_distribution": score_dist,
        "processing": label_query.filter(FoodLabel.status == "processing").count(),
    }

import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.label import FoodLabel, ComplianceResult

router = APIRouter()


@router.get("/download/{label_id}")
async def download_report(
    label_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    label = db.query(FoodLabel).filter(FoodLabel.id == label_id).first()
    if not label:
        raise HTTPException(status_code=404, detail="Label not found")
    if label.user_id != current_user.id and current_user.role not in ("admin", "superadmin"):
        raise HTTPException(status_code=403, detail="Access denied")

    compliance = db.query(ComplianceResult).filter(ComplianceResult.label_id == label_id).first()
    if not compliance or not compliance.report_path:
        raise HTTPException(status_code=404, detail="Report not generated yet")

    if not os.path.exists(compliance.report_path):
        # Regenerate report
        from app.models.label import OCRResult
        from app.services.report.report_service import PDFReportGenerator
        ocr = db.query(OCRResult).filter(OCRResult.label_id == label_id).first()
        gen = PDFReportGenerator()
        report_path = f"reports/report_{label_id}.pdf"
        os.makedirs("reports", exist_ok=True)
        gen.generate(
            label_data={"original_filename": label.original_filename},
            ocr_data={"extracted_fields": ocr.extracted_fields if ocr else {}},
            compliance_data={
                "overall_status": compliance.overall_status,
                "compliance_score": compliance.compliance_score,
                "checklist_results": compliance.checklist_results or [],
                "suggestions": compliance.suggestions or [],
                "ai_analysis": compliance.ai_analysis,
            },
            output_path=report_path,
            user_name=current_user.full_name or current_user.username,
        )
        compliance.report_path = report_path
        db.commit()

    filename = f"compliance_report_{label.original_filename or label_id}.pdf"
    return FileResponse(
        compliance.report_path,
        media_type="application/pdf",
        filename=filename,
    )

"""Compliance results route"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.label import ComplianceResult, FoodLabel

router = APIRouter()


@router.get("/{label_id}")
async def get_compliance(
    label_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    label = db.query(FoodLabel).filter(FoodLabel.id == label_id).first()
    if not label:
        raise HTTPException(status_code=404, detail="Label not found")
    if label.user_id != current_user.id and current_user.role not in ("admin", "superadmin"):
        raise HTTPException(status_code=403, detail="Access denied")

    result = db.query(ComplianceResult).filter(ComplianceResult.label_id == label_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Compliance result not found")
    return result

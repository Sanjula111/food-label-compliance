from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin
from app.models.user import User
from app.models.label import ChecklistRule
from app.schemas import ChecklistRuleCreate, ChecklistRuleUpdate, ChecklistRuleResponse

router = APIRouter()


@router.get("/rules", response_model=List[ChecklistRuleResponse])
async def list_rules(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(ChecklistRule).order_by(ChecklistRule.sort_order, ChecklistRule.id).all()


@router.post("/rules", response_model=ChecklistRuleResponse)
async def create_rule(
    data: ChecklistRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    if db.query(ChecklistRule).filter(ChecklistRule.rule_key == data.rule_key).first():
        raise HTTPException(status_code=400, detail="Rule key already exists")
    rule = ChecklistRule(**data.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.put("/rules/{rule_id}", response_model=ChecklistRuleResponse)
async def update_rule(
    rule_id: int,
    data: ChecklistRuleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    rule = db.query(ChecklistRule).filter(ChecklistRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(rule, field, value)
    db.commit()
    db.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}")
async def delete_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    rule = db.query(ChecklistRule).filter(ChecklistRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    db.delete(rule)
    db.commit()
    return {"message": "Rule deleted"}


@router.get("/users")
async def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "username": u.username,
            "full_name": u.full_name,
            "role": u.role,
            "is_active": u.is_active,
            "company": u.company,
            "created_at": u.created_at,
        }
        for u in users
    ]

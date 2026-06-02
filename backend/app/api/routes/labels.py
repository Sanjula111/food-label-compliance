import os
import uuid
import shutil
from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_user
from app.models.user import User
from app.models.label import FoodLabel, OCRResult, ComplianceResult, ChecklistRule
from app.schemas import LabelResponse, FullLabelReport
from app.services.ocr.ocr_service import OCRService
from app.services.validation.validation_service import ValidationEngine
from app.services.ai.ai_service import AIAnalysisService
from app.services.report.report_service import PDFReportGenerator

router = APIRouter()
ocr_service = OCRService()
validation_engine = ValidationEngine()
report_gen = PDFReportGenerator()

ALLOWED_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "jpg",
    "application/pdf": "pdf",
}


@router.post("/upload", response_model=FullLabelReport)
async def upload_label(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate file type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"File type not supported. Allowed: JPG, PNG, PDF")

    # Check file size
    contents = await file.read()
    if len(contents) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large (max 10MB)")

    # Save file
    ext = ALLOWED_TYPES[file.content_type]
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_name)
    with open(file_path, "wb") as f:
        f.write(contents)

    # Create label record
    label = FoodLabel(
        user_id=current_user.id,
        filename=unique_name,
        original_filename=file.filename,
        file_path=file_path,
        file_type=ext,
        file_size=len(contents),
        status="processing",
    )
    db.add(label)
    db.commit()
    db.refresh(label)

    try:
        # OCR Processing
        ocr_data = ocr_service.process_image(file_path)

        ocr_result = OCRResult(
            label_id=label.id,
            raw_text=ocr_data.get("raw_text", ""),
            extracted_fields=ocr_data.get("extracted_fields", {}),
            confidence_score=ocr_data.get("confidence_score", 0.0),
            languages_detected=ocr_data.get("languages_detected", []),
            ocr_engine=ocr_data.get("ocr_engine", "easyocr"),
            processing_time=ocr_data.get("processing_time", 0.0),
        )
        db.add(ocr_result)
        db.commit()

        # Get active checklist rules
        active_rules = db.query(ChecklistRule).filter(ChecklistRule.is_active == True).all()
        rules_data = [
            {
                "rule_key": r.rule_key,
                "rule_name": r.rule_name,
                "category": r.category,
                "severity": r.severity,
                "regulation_ref": r.regulation_ref,
            }
            for r in active_rules
        ] if active_rules else None

        # Validation
        validation = validation_engine.validate(
            ocr_data.get("extracted_fields", {}),
            ocr_data.get("languages_detected", []),
            rules_data,
        )

        # AI Analysis
        ai_service = AIAnalysisService(settings.ANTHROPIC_API_KEY)
        ai_analysis = ai_service.analyze_label(
            ocr_data.get("extracted_fields", {}),
            validation,
            ocr_data.get("raw_text", ""),
        )
        validation["ai_analysis"] = ai_analysis

        # Generate PDF report
        report_path = os.path.join("reports", f"report_{label.id}.pdf")
        os.makedirs("reports", exist_ok=True)
        try:
            report_gen.generate(
                label_data={"original_filename": file.filename},
                ocr_data=ocr_data,
                compliance_data={**validation, "ai_analysis": ai_analysis},
                output_path=report_path,
                user_name=current_user.full_name or current_user.username,
            )
        except Exception as e:
            report_path = None

        compliance = ComplianceResult(
            label_id=label.id,
            overall_status=validation["overall_status"],
            compliance_score=validation["compliance_score"],
            checklist_results=validation["checklist_results"],
            missing_fields=validation["missing_fields"],
            warnings=validation["warnings"],
            suggestions=validation["suggestions"],
            ai_analysis=ai_analysis,
            report_path=report_path,
        )
        db.add(compliance)

        label.status = "completed"
        db.commit()
        db.refresh(label)
        db.refresh(ocr_result)
        db.refresh(compliance)

    except Exception as e:
        label.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

    return {"label": label, "ocr": ocr_result, "compliance": compliance}


@router.get("/", response_model=List[LabelResponse])
async def list_labels(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(FoodLabel).filter(FoodLabel.user_id == current_user.id)
    if current_user.role in ("admin", "superadmin"):
        query = db.query(FoodLabel)
    return query.order_by(FoodLabel.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{label_id}", response_model=FullLabelReport)
async def get_label(
    label_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    label = db.query(FoodLabel).filter(FoodLabel.id == label_id).first()
    if not label:
        raise HTTPException(status_code=404, detail="Label not found")
    if label.user_id != current_user.id and current_user.role not in ("admin", "superadmin"):
        raise HTTPException(status_code=403, detail="Access denied")

    return {
        "label": label,
        "ocr": label.ocr_result,
        "compliance": label.compliance_result,
    }


@router.delete("/{label_id}")
async def delete_label(
    label_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    label = db.query(FoodLabel).filter(FoodLabel.id == label_id).first()
    if not label:
        raise HTTPException(status_code=404, detail="Label not found")
    if label.user_id != current_user.id and current_user.role not in ("admin", "superadmin"):
        raise HTTPException(status_code=403, detail="Access denied")

    # Delete files
    if label.file_path and os.path.exists(label.file_path):
        os.remove(label.file_path)

    db.delete(label)
    db.commit()
    return {"message": "Label deleted"}

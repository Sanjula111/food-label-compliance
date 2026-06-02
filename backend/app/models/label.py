from beanie import Document, Link
from pydantic import Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.user import User


class OCRResult(Document):
    """OCR Result document"""
    label_id: str  # Reference to FoodLabel._id
    raw_text: Optional[str] = None
    extracted_fields: Optional[Dict[str, Any]] = None
    confidence_score: Optional[float] = None
    languages_detected: Optional[List[str]] = None
    ocr_engine: str = "easyocr"
    processing_time: Optional[float] = None  # seconds
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "ocr_results"


class ComplianceResult(Document):
    """Compliance Result document"""
    label_id: str  # Reference to FoodLabel._id
    overall_status: str  # PASS, FAIL, WARNING
    compliance_score: float  # 0-100
    checklist_results: Optional[List[Dict[str, Any]]] = None
    missing_fields: Optional[List[str]] = None
    warnings: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None
    ai_analysis: Optional[str] = None
    report_path: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "compliance_results"


class FoodLabel(Document):
    """Food Label document"""
    user_id: str  # Reference to User._id
    filename: str
    original_filename: Optional[str] = None
    file_path: Optional[str] = None
    file_type: Optional[str] = None  # jpg, png, pdf
    file_size: Optional[int] = None
    status: str = "pending"  # pending, processing, completed, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "food_labels"


class ChecklistRule(Document):
    """Checklist Rule document"""
    rule_key: str = Field(unique=True)
    rule_name: str
    description: Optional[str] = None
    category: Optional[str] = None  # mandatory, optional, recommended
    severity: str = "error"  # error, warning, info
    is_active: bool = True
    regulation_ref: Optional[str] = None  # Sri Lankan regulation reference
    sort_order: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "checklist_rules"

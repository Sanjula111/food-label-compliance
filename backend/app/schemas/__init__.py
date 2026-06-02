from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


# ─── Auth Schemas ──────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    password: str
    company: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: Optional[str] = Field(alias="_id")
    email: str
    username: str
    full_name: Optional[str]
    role: str
    company: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# ─── Label Schemas ─────────────────────────────────────────────────────────────

class LabelResponse(BaseModel):
    id: Optional[str] = Field(alias="_id")
    filename: str
    original_filename: Optional[str]
    file_type: Optional[str]
    file_size: Optional[int]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
        populate_by_name = True


class ExtractedFields(BaseModel):
    product_name: Optional[str] = None
    ingredients: Optional[str] = None
    expiry_date: Optional[str] = None
    manufacturing_date: Optional[str] = None
    net_weight: Optional[str] = None
    barcode: Optional[str] = None
    manufacturer_name: Optional[str] = None
    manufacturer_address: Optional[str] = None
    nutrition_facts: Optional[Dict[str, Any]] = None
    batch_number: Optional[str] = None
    warnings: Optional[str] = None
    storage_instructions: Optional[str] = None
    sinhala_text: Optional[str] = None
    tamil_text: Optional[str] = None


class OCRResultResponse(BaseModel):
    id: Optional[str] = Field(alias="_id")
    label_id: str
    raw_text: Optional[str]
    extracted_fields: Optional[Dict[str, Any]]
    confidence_score: Optional[float]
    languages_detected: Optional[List[str]]
    processing_time: Optional[float]

    class Config:
        from_attributes = True
        populate_by_name = True


# ─── Compliance Schemas ────────────────────────────────────────────────────────

class ChecklistRuleItem(BaseModel):
    rule_key: str
    rule_name: str
    status: str  # pass, fail, warning, na
    found_value: Optional[str] = None
    message: Optional[str] = None
    severity: str = "error"


class ComplianceResultResponse(BaseModel):
    id: Optional[str] = Field(alias="_id")
    label_id: str
    overall_status: str
    compliance_score: float
    checklist_results: Optional[List[ChecklistRuleItem]] = None
    missing_fields: Optional[List[str]] = None
    warnings: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None
    ai_analysis: Optional[str] = None

    class Config:
        from_attributes = True
        populate_by_name = True
    checklist_results: Optional[List[Dict[str, Any]]]
    missing_fields: Optional[List[str]]
    warnings: Optional[List[str]]
    suggestions: Optional[List[str]]
    ai_analysis: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class FullLabelReport(BaseModel):
    label: LabelResponse
    ocr: Optional[OCRResultResponse]
    compliance: Optional[ComplianceResultResponse]


# ─── Admin Schemas ─────────────────────────────────────────────────────────────

class ChecklistRuleCreate(BaseModel):
    rule_key: str
    rule_name: str
    description: Optional[str] = None
    category: str = "mandatory"
    severity: str = "error"
    regulation_ref: Optional[str] = None
    sort_order: int = 0


class ChecklistRuleUpdate(BaseModel):
    rule_name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    severity: Optional[str] = None
    is_active: Optional[bool] = None
    regulation_ref: Optional[str] = None
    sort_order: Optional[int] = None


class ChecklistRuleResponse(BaseModel):
    id: int
    rule_key: str
    rule_name: str
    description: Optional[str]
    category: str
    severity: str
    is_active: bool
    regulation_ref: Optional[str]
    sort_order: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Dashboard Schemas ─────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_labels: int
    passed: int
    failed: int
    warnings: int
    avg_compliance_score: float
    recent_labels: List[Dict[str, Any]]
    compliance_trend: List[Dict[str, Any]]

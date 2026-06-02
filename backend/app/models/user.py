from beanie import Document
from pydantic import Field, EmailStr
from typing import Optional
from datetime import datetime
import enum


class UserRole(str, enum.Enum):
    user = "user"
    admin = "admin"
    superadmin = "superadmin"


class User(Document):
    """User document"""
    email: EmailStr = Field(unique=True)
    username: str = Field(unique=True)
    full_name: Optional[str] = None
    hashed_password: str
    role: str = "user"
    is_active: bool = True
    company: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "users"

"""User (employee) schema definitions."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    tenant_id: str = Field(..., description="Tenant ID")
    department_id: Optional[str] = None
    role_id: Optional[str] = None
    name: str = Field(..., description="Employee name")
    email: Optional[str] = ""


class UserUpdate(BaseModel):
    department_id: Optional[str] = None
    role_id: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    status: Optional[str] = None


class UserResponse(BaseModel):
    user_id: str
    tenant_id: str
    department_id: Optional[str] = None
    role_id: Optional[str] = None
    name: str
    email: str = ""
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

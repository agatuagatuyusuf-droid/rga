"""Tenant schema definitions."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TenantCreate(BaseModel):
    tenant_id: str = Field(..., description="Unique tenant identifier")
    name: str = Field(..., description="Enterprise name")
    description: Optional[str] = ""
    contact_email: Optional[str] = ""


class TenantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    contact_email: Optional[str] = None
    status: Optional[str] = None


class TenantResponse(BaseModel):
    tenant_id: str
    name: str
    description: str = ""
    contact_email: str = ""
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

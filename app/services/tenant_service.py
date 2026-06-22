"""Tenant management service."""

from typing import Optional
from sqlalchemy.orm import Session
from app.models.tenant import Tenant, TenantStatus
from app.utils.id_generator import generate_id


def create_tenant(db: Session, tenant_id: str, name: str, description: str = "", contact_email: str = "") -> Tenant:
    """Create a new tenant (enterprise)."""
    tenant = Tenant(
        tenant_id=tenant_id,
        name=name,
        description=description,
        contact_email=contact_email,
        status=TenantStatus.ACTIVE,
    )
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


def get_tenant(db: Session, tenant_id: str) -> Optional[Tenant]:
    """Get a tenant by ID."""
    return db.query(Tenant).filter(Tenant.tenant_id == tenant_id).first()


def get_all_tenants(db: Session, skip: int = 0, limit: int = 100):
    """Get all tenants."""
    return db.query(Tenant).offset(skip).limit(limit).all()


def update_tenant(db: Session, tenant_id: str, updates: dict) -> Optional[Tenant]:
    """Update a tenant."""
    tenant = get_tenant(db, tenant_id)
    if not tenant:
        return None
    for key, value in updates.items():
        if value is not None and hasattr(tenant, key):
            setattr(tenant, key, value)
    db.commit()
    db.refresh(tenant)
    return tenant

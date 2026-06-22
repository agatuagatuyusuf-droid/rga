"""Authentication and authorization service.

This is a simplified auth service for local deployment.
In production, this should integrate with the enterprise SSO / Hermes auth system.
"""

from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User, UserStatus
from app.models.tenant import Tenant, TenantStatus


def verify_tenant_access(tenant_id: str, db: Session) -> bool:
    """Check if a tenant exists and is active."""
    tenant = db.query(Tenant).filter(
        Tenant.tenant_id == tenant_id,
        Tenant.status == TenantStatus.ACTIVE,
    ).first()
    return tenant is not None


def verify_user_access(tenant_id: str, user_id: str, db: Session) -> Optional[User]:
    """Check if a user exists, is active, and belongs to the given tenant."""
    user = db.query(User).filter(
        User.user_id == user_id,
        User.tenant_id == tenant_id,
        User.status == UserStatus.ACTIVE,
    ).first()
    return user

"""Role management service."""

from typing import Optional
from sqlalchemy.orm import Session
from app.models.role import Role


def create_role(db: Session, role_id: str, tenant_id: str, name: str, description: str = "") -> Role:
    role = Role(
        role_id=role_id,
        tenant_id=tenant_id,
        name=name,
        description=description,
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def get_role(db: Session, role_id: str) -> Optional[Role]:
    return db.query(Role).filter(Role.role_id == role_id).first()


def get_roles_by_tenant(db: Session, tenant_id: str, skip: int = 0, limit: int = 100):
    return db.query(Role).filter(Role.tenant_id == tenant_id).offset(skip).limit(limit).all()

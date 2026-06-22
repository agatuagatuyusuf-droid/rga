"""Department management service."""

from typing import Optional
from sqlalchemy.orm import Session
from app.models.department import Department


def create_department(db: Session, department_id: str, tenant_id: str, name: str,
                      description: str = "", parent_department_id: str = None) -> Department:
    department = Department(
        department_id=department_id,
        tenant_id=tenant_id,
        name=name,
        description=description,
        parent_department_id=parent_department_id,
    )
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


def get_department(db: Session, department_id: str) -> Optional[Department]:
    return db.query(Department).filter(Department.department_id == department_id).first()


def get_departments_by_tenant(db: Session, tenant_id: str, skip: int = 0, limit: int = 100):
    return db.query(Department).filter(Department.tenant_id == tenant_id).offset(skip).limit(limit).all()

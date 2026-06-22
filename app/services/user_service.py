"""User (employee) management service."""

from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User, UserStatus
from app.models.department import Department
from app.models.role import Role


def create_user(
    db: Session, user_id: str, tenant_id: str, name: str,
    department_id: str = None, role_id: str = None, email: str = ""
) -> User:
    """Create a new employee user."""
    user = User(
        user_id=user_id,
        tenant_id=tenant_id,
        name=name,
        department_id=department_id,
        role_id=role_id,
        email=email,
        status=UserStatus.ACTIVE,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: str, tenant_id: str) -> Optional[User]:
    """Get a user by ID within a tenant."""
    return db.query(User).filter(
        User.user_id == user_id,
        User.tenant_id == tenant_id,
    ).first()


def get_users_by_tenant(db: Session, tenant_id: str, skip: int = 0, limit: int = 100):
    """Get all users in a tenant."""
    return db.query(User).filter(
        User.tenant_id == tenant_id,
    ).offset(skip).limit(limit).all()


def get_user_with_relations(db: Session, user_id: str, tenant_id: str):
    """Get user with department and role info."""
    user = get_user(db, user_id, tenant_id)
    if not user:
        return None
    department = None
    role = None
    if user.department_id:
        department = db.query(Department).filter(
            Department.department_id == user.department_id
        ).first()
    if user.role_id:
        role = db.query(Role).filter(
            Role.role_id == user.role_id
        ).first()
    return {
        "user": user,
        "department": department,
        "role": role,
    }


def update_user(db: Session, user_id: str, tenant_id: str, updates: dict) -> Optional[User]:
    """Update a user."""
    user = get_user(db, user_id, tenant_id)
    if not user:
        return None
    for key, value in updates.items():
        if value is not None and hasattr(user, key):
            setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user

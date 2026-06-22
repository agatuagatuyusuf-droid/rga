"""Admin API for user (employee) management."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.services.user_service import create_user, get_user, get_users_by_tenant, update_user
from app.services.permission_service import create_permission
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1/admin", tags=["Admin - Users"])


@router.post("/users", response_model=UserResponse)
def create_user_endpoint(data: UserCreate, db: Session = Depends(get_db)):
    """Create a new employee user."""
    existing = get_user(db, data.user_id, data.tenant_id)
    if existing:
        raise HTTPException(status_code=409, detail=f"用户 {data.user_id} 已存在")
    user = create_user(db, data.user_id, data.tenant_id, data.name,
                       data.department_id, data.role_id, data.email)
    logger.info("User created", extra={
        "user_id": user.user_id,
        "tenant_id": user.tenant_id,
    })
    return user


@router.get("/users", response_model=List[UserResponse])
def list_users(tenant_id: str, skip: int = 0, limit: int = 100,
               db: Session = Depends(get_db)):
    """List users in a tenant."""
    return get_users_by_tenant(db, tenant_id, skip, limit)


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user_endpoint(user_id: str, tenant_id: str, db: Session = Depends(get_db)):
    """Get a user by ID."""
    user = get_user(db, user_id, tenant_id)
    if not user:
        raise HTTPException(status_code=404, detail=f"用户 {user_id} 不存在")
    return user


@router.put("/users/{user_id}", response_model=UserResponse)
def update_user_endpoint(user_id: str, tenant_id: str, data: UserUpdate,
                         db: Session = Depends(get_db)):
    """Update a user."""
    updates = data.model_dump(exclude_unset=True)
    user = update_user(db, user_id, tenant_id, updates)
    if not user:
        raise HTTPException(status_code=404, detail=f"用户 {user_id} 不存在")
    return user


@router.post("/permissions")
def create_permission_endpoint(
    permission_id: str, tenant_id: str, role_id: str,
    knowledge_base_id: str = None, action: str = "read",
    scope: str = "all", scope_department_id: str = None,
    db: Session = Depends(get_db),
):
    """Create a permission for a role."""
    perm = create_permission(db, permission_id, tenant_id, role_id,
                             knowledge_base_id, action, scope, scope_department_id)
    return {
        "permission_id": perm.permission_id,
        "role_id": perm.role_id,
        "knowledge_base_id": perm.knowledge_base_id,
        "action": perm.action.value,
        "scope": perm.scope.value,
    }

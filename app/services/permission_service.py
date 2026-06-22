"""Permission management and enforcement service."""

from sqlalchemy.orm import Session
from typing import List
from app.models.permission import Permission, PermissionAction, PermissionScope
from app.models.knowledge_base import KnowledgeBase


def create_permission(db: Session, permission_id: str, tenant_id: str, role_id: str,
                      knowledge_base_id: str = None, action: str = "read",
                      scope: str = "all", scope_department_id: str = None) -> Permission:
    perm = Permission(
        permission_id=permission_id,
        tenant_id=tenant_id,
        role_id=role_id,
        knowledge_base_id=knowledge_base_id,
        action=PermissionAction(action),
        scope=PermissionScope(scope),
        scope_department_id=scope_department_id,
    )
    db.add(perm)
    db.commit()
    db.refresh(perm)
    return perm


def get_permissions_for_role(db: Session, role_id: str, tenant_id: str) -> List[Permission]:
    """Get all permissions for a given role."""
    return db.query(Permission).filter(
        Permission.role_id == role_id,
        Permission.tenant_id == tenant_id,
    ).all()


def get_accessible_kb_ids(db: Session, tenant_id: str, role_id: str, department_id: str = None) -> List[str]:
    """Get the list of knowledge base IDs accessible by a user based on role and department."""
    permissions = get_permissions_for_role(db, role_id, tenant_id)

    allowed_kb_ids = set()

    for perm in permissions:
        if perm.scope == PermissionScope.ALL:
            # Can access all knowledge bases in tenant
            kbs = db.query(KnowledgeBase.kb_id).filter(
                KnowledgeBase.tenant_id == tenant_id,
                KnowledgeBase.is_active == 1,
            ).all()
            for (kb_id,) in kbs:
                allowed_kb_ids.add(kb_id)
        elif perm.scope == PermissionScope.DEPARTMENT and department_id:
            # Can access knowledge bases scoped to the user's department
            kbs = db.query(KnowledgeBase.kb_id).filter(
                KnowledgeBase.tenant_id == tenant_id,
                KnowledgeBase.is_active == 1,
                KnowledgeBase.department_id == department_id,
            ).all()
            for (kb_id,) in kbs:
                allowed_kb_ids.add(kb_id)
        elif perm.scope == PermissionScope.SPECIFIC and perm.knowledge_base_id:
            allowed_kb_ids.add(perm.knowledge_base_id)

    return list(allowed_kb_ids)


def check_kb_access(db: Session, tenant_id: str, kb_id: str, role_id: str, department_id: str = None) -> bool:
    """Check if a user role has access to a specific knowledge base."""
    accessible_kb_ids = get_accessible_kb_ids(db, tenant_id, role_id, department_id)
    return kb_id in accessible_kb_ids

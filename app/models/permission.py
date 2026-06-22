"""Permission model."""

import enum
from sqlalchemy import Column, String, Text, Enum, DateTime, func
from app.database import Base


class PermissionAction(str, enum.Enum):
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"


class PermissionScope(str, enum.Enum):
    ALL = "all"
    DEPARTMENT = "department"
    ROLE = "role"
    SPECIFIC = "specific"


class Permission(Base):
    __tablename__ = "permissions"

    permission_id = Column(String(64), primary_key=True, index=True)
    tenant_id = Column(String(64), nullable=False, index=True)
    role_id = Column(String(64), nullable=False, index=True)
    knowledge_base_id = Column(String(64), nullable=True, index=True)
    action = Column(Enum(PermissionAction), default=PermissionAction.READ, nullable=False)
    scope = Column(Enum(PermissionScope), default=PermissionScope.ALL, nullable=False)
    scope_department_id = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Permission {self.permission_id}: role={self.role_id} kb={self.knowledge_base_id} action={self.action}>"

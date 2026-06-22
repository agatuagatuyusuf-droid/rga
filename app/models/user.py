"""User (employee) model."""

import enum
from sqlalchemy import Column, String, Text, Enum, DateTime, ForeignKey, func
from app.database import Base


class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    DISABLED = "disabled"


class User(Base):
    __tablename__ = "users"

    user_id = Column(String(64), primary_key=True, index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    department_id = Column(String(64), ForeignKey("departments.department_id"), nullable=True, index=True)
    role_id = Column(String(64), ForeignKey("roles.role_id"), nullable=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), default="")
    status = Column(Enum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<User {self.user_id}: {self.name} (tenant={self.tenant_id})>"

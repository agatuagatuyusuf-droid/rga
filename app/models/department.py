"""Department model, scoped to a tenant."""

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func
from app.database import Base


class Department(Base):
    __tablename__ = "departments"

    department_id = Column(String(64), primary_key=True, index=True)
    tenant_id = Column(String(64), ForeignKey("tenants.tenant_id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, default="")
    parent_department_id = Column(String(64), ForeignKey("departments.department_id"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<Department {self.department_id}: {self.name} (tenant={self.tenant_id})>"

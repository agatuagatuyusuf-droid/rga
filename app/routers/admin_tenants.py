"""Admin API for tenant (enterprise) management."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.tenant import TenantCreate, TenantUpdate, TenantResponse
from app.services.tenant_service import create_tenant, get_tenant, get_all_tenants, update_tenant
from app.services.department_service import create_department, get_departments_by_tenant
from app.services.role_service import create_role, get_roles_by_tenant
from app.utils.logger import logger

router = APIRouter(prefix="/api/v1/admin", tags=["Admin - Tenants"])


@router.post("/tenants", response_model=TenantResponse)
def create_tenant_endpoint(data: TenantCreate, db: Session = Depends(get_db)):
    """Create a new enterprise tenant."""
    existing = get_tenant(db, data.tenant_id)
    if existing:
        raise HTTPException(status_code=409, detail=f"企业 {data.tenant_id} 已存在")
    tenant = create_tenant(db, data.tenant_id, data.name, data.description, data.contact_email)
    logger.info("Tenant created", extra={"tenant_id": tenant.tenant_id})
    return tenant


@router.get("/tenants", response_model=List[TenantResponse])
def list_tenants(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all tenants."""
    return get_all_tenants(db, skip, limit)


@router.get("/tenants/{tenant_id}", response_model=TenantResponse)
def get_tenant_endpoint(tenant_id: str, db: Session = Depends(get_db)):
    """Get a tenant by ID."""
    tenant = get_tenant(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail=f"企业 {tenant_id} 不存在")
    return tenant


@router.put("/tenants/{tenant_id}", response_model=TenantResponse)
def update_tenant_endpoint(tenant_id: str, data: TenantUpdate, db: Session = Depends(get_db)):
    """Update a tenant."""
    updates = data.model_dump(exclude_unset=True)
    tenant = update_tenant(db, tenant_id, updates)
    if not tenant:
        raise HTTPException(status_code=404, detail=f"企业 {tenant_id} 不存在")
    return tenant


# Department sub-resource
@router.post("/tenants/{tenant_id}/departments")
def create_department_endpoint(tenant_id: str, department_id: str, name: str,
                               description: str = "", parent_department_id: str = None,
                               db: Session = Depends(get_db)):
    """Create a department within a tenant."""
    dept = create_department(db, department_id, tenant_id, name, description, parent_department_id)
    return {"department_id": dept.department_id, "name": dept.name}


@router.get("/tenants/{tenant_id}/departments")
def list_departments(tenant_id: str, skip: int = 0, limit: int = 100,
                     db: Session = Depends(get_db)):
    """List departments in a tenant."""
    departments = get_departments_by_tenant(db, tenant_id, skip, limit)
    return [
        {"department_id": d.department_id, "name": d.name, "description": d.description}
        for d in departments
    ]


# Role sub-resource
@router.post("/tenants/{tenant_id}/roles")
def create_role_endpoint(tenant_id: str, role_id: str, name: str,
                         description: str = "", db: Session = Depends(get_db)):
    """Create a role within a tenant."""
    role = create_role(db, role_id, tenant_id, name, description)
    return {"role_id": role.role_id, "name": role.name}


@router.get("/tenants/{tenant_id}/roles")
def list_roles(tenant_id: str, skip: int = 0, limit: int = 100,
               db: Session = Depends(get_db)):
    """List roles in a tenant."""
    roles = get_roles_by_tenant(db, tenant_id, skip, limit)
    return [
        {"role_id": r.role_id, "name": r.name, "description": r.description}
        for r in roles
    ]

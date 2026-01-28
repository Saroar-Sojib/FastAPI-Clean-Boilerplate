from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.modules.tenants.schemas.tenant import TenantCreate, TenantOut, TenantUpdate
from app.modules.tenants.services.tenant_service import TenantService
from app.modules.users.dependencies.dependencies import get_current_user

router = APIRouter(prefix="/tenants", tags=["Tenants"])
service = TenantService()

@router.post("/", response_model=TenantOut)
async def create_tenant(
    data: TenantCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return await service.create_tenant(db, current_user.id, data)

@router.get("/", response_model=list[TenantOut])
async def list_tenants(
    db: AsyncSession = Depends(get_db)
):
    return await service.list_tenants(db)

@router.patch("/{tenant_id}", response_model=TenantOut)
async def update_tenant(
    tenant_id: int,
    data: TenantUpdate,
    db: AsyncSession = Depends(get_db)
):
    return await service.update_tenant(db, tenant_id, data)

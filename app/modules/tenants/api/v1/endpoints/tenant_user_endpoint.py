from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.modules.tenants.schemas.tenant_user import (
    TenantUserCreate,
    TenantUserUpdate,
    TenantUserOut
)
from app.modules.tenants.services.tenant_user_service import TenantUserService
from app.modules.tenants.dependencies.dependencies import (
    get_current_tenant_id,
    require_tenant_role
)
from app.modules.tenants.enum.tenants_enum import TenantRoleEnum

router = APIRouter(prefix="/tenant-users", tags=["Tenant Users"])
service = TenantUserService()

@router.post(
    "/",
    response_model=TenantUserOut,
    dependencies=[Depends(require_tenant_role(TenantRoleEnum.OWNER))]
)
async def add_tenant_user(
    data: TenantUserCreate,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id)
):
    return await service.add_user_to_tenant(db, tenant_id, data)

@router.get(
    "/",
    response_model=list[TenantUserOut],
    dependencies=[Depends(require_tenant_role(TenantRoleEnum.ADMIN))]
)
async def list_tenant_users(
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id)
):
    return await service.list_tenant_users(db, tenant_id)

@router.patch(
    "/{user_id}",
    response_model=TenantUserOut,
    dependencies=[Depends(require_tenant_role(TenantRoleEnum.OWNER))]
)
async def update_tenant_user_role(
    user_id: int,
    data: TenantUserUpdate,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id)
):
    return await service.update_user_role(
        db,
        tenant_id,
        user_id,
        data.role
    )

@router.delete(
    "/{user_id}",
    dependencies=[Depends(require_tenant_role(TenantRoleEnum.OWNER))]
)
async def remove_tenant_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant_id)
):
    await service.remove_user_from_tenant(db, tenant_id, user_id)
    return {"detail": "User removed from tenant"}

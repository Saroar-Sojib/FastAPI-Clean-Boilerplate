from app.modules.users.models.user import User
from app.modules.users.dependencies.dependencies import get_current_user
from fastapi import Depends, HTTPException, Header
from app.modules.tenants.models.tenant import Tenant
from app.modules.tenants.models.tenant_user import TenantUser
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.infrastructure.database import get_db
from app.modules.tenants.enum.tenants_enum import TenantRoleEnum

async def get_current_tenant_id(
    tenant_id: int = Header(..., alias="X-Tenant-ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # DB-level tenant existence check
    result = await db.execute(
        select(Tenant).where(Tenant.id == tenant_id, Tenant.is_active == True)
    )
    tenant = result.scalars().first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")

    # check if user belongs to this tenant
    result = await db.execute(
        select(TenantUser).where(
            TenantUser.user_id == current_user.id,
            TenantUser.tenant_id == tenant_id
        )
    )
    tenant_user = result.scalars().first()
    if not tenant_user:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid tenant")

    return tenant_id

# Tenant + role validation
def require_tenant_role(required_role: TenantRoleEnum):
    async def checker(
        current_user: User = Depends(get_current_user),
        tenant_id: int = Depends(get_current_tenant_id),
        db: AsyncSession = Depends(get_db)
    ):
        result = await db.execute(
            select(TenantUser).where(
                TenantUser.user_id == current_user.id,
                TenantUser.tenant_id == tenant_id,
                TenantUser.role == required_role
            )
        )
        tenant_user = result.scalars().first()

        if not tenant_user:
            raise HTTPException(status_code=403, detail="Forbidden")

        return tenant_user

    return checker

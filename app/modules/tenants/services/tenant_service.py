from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.modules.tenants.models.tenant import Tenant
from app.modules.tenants.repositories.tenant_repository import TenantRepository
from app.modules.tenants.models.tenant_user import TenantUser
from app.modules.tenants.enum.tenants_enum import TenantRoleEnum

class TenantService:
    def __init__(self):
        self.repo = TenantRepository()

    async def create_tenant(self, db: AsyncSession, user_id: int, data) -> Tenant:
        tenant = Tenant(**data.dict())
        tenant = await self.repo.create_tenant(db, tenant)

        # Make creator as OWNER
        owner = TenantUser(
            tenant_id=tenant.id,
            user_id=user_id,
            role=TenantRoleEnum.OWNER
        )
        db.add(owner)
        await db.commit()
        await db.refresh(owner)

        return tenant

    async def list_tenants(self, db: AsyncSession) -> list[Tenant]:
        return await self.repo.get_all_tenants(db)

    async def update_tenant(self, db: AsyncSession, tenant_id: int, data) -> Tenant:
        tenant = await self.repo.get_tenant_by_id(db, tenant_id)
        if not tenant:
            raise HTTPException(404, "Tenant not found")

        for field, value in data.dict(exclude_unset=True).items():
            if value is not None:
                setattr(tenant, field, value)

        return await self.repo.update_tenant(db, tenant)

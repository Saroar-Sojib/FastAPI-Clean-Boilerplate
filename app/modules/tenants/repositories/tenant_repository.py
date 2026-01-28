from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.tenants.models.tenant import Tenant

class TenantRepository:
    async def create_tenant(self, db: AsyncSession, tenant: Tenant) -> Tenant:
        db.add(tenant)
        await db.commit()
        await db.refresh(tenant)
        return tenant

    async def get_tenant_by_id(self, db: AsyncSession, tenant_id: int) -> Tenant | None:
        result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
        return result.scalars().first()

    async def get_all_tenants(self, db: AsyncSession):
        result = await db.execute(select(Tenant))
        return result.scalars().all()

    async def update_tenant(self, db: AsyncSession, tenant: Tenant) -> Tenant:
        await db.commit()
        await db.refresh(tenant)
        return tenant

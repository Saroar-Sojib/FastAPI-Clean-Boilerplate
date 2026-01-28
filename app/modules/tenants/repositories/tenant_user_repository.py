from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.tenants.models.tenant_user import TenantUser

class TenantUserRepository:

    async def create_tenant_user(
        self,
        db: AsyncSession,
        tenant_user: TenantUser
    ) -> TenantUser:
        db.add(tenant_user)
        await db.commit()
        await db.refresh(tenant_user)
        return tenant_user

    async def get_by_tenant_and_user(
        self,
        db: AsyncSession,
        tenant_id: int,
        user_id: int
    ) -> TenantUser | None:
        result = await db.execute(
            select(TenantUser).where(
                TenantUser.tenant_id == tenant_id,
                TenantUser.user_id == user_id
            )
        )
        return result.scalars().first()

    async def get_all_by_tenant(
        self,
        db: AsyncSession,
        tenant_id: int
    ):
        result = await db.execute(
            select(TenantUser).where(TenantUser.tenant_id == tenant_id)
        )
        return result.scalars().all()

    async def update_tenant_user(
        self,
        db: AsyncSession,
        tenant_user: TenantUser
    ) -> TenantUser:
        await db.commit()
        await db.refresh(tenant_user)
        return tenant_user

    async def remove_tenant_user(
        self,
        db: AsyncSession,
        tenant_user: TenantUser
    ) -> None:
        await db.delete(tenant_user)
        await db.commit()

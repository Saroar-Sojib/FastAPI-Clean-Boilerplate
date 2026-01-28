from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.tenants.models.tenant_user import TenantUser
from app.modules.tenants.repositories.tenant_user_repository import TenantUserRepository
from app.modules.tenants.enum.tenants_enum import TenantRoleEnum

class TenantUserService:
    def __init__(self):
        self.repo = TenantUserRepository()

    async def add_user_to_tenant(
        self,
        db: AsyncSession,
        tenant_id: int,
        data
    ) -> TenantUser:
        tenant_user = TenantUser(
            tenant_id=tenant_id,
            user_id=data.user_id,
            role=data.role
        )
        return await self.repo.create_tenant_user(db, tenant_user)

    async def list_tenant_users(
        self,
        db: AsyncSession,
        tenant_id: int
    ) -> list[TenantUser]:
        return await self.repo.get_all_by_tenant(db, tenant_id)

    async def update_user_role(
        self,
        db: AsyncSession,
        tenant_id: int,
        user_id: int,
        role: TenantRoleEnum
    ) -> TenantUser:
        tenant_user = await self.repo.get_by_tenant_and_user(
            db,
            tenant_id,
            user_id
        )

        if not tenant_user:
            raise HTTPException(
                status_code=404,
                detail="Tenant user not found"
            )

        tenant_user.role = role
        return await self.repo.update_tenant_user(db, tenant_user)

    async def remove_user_from_tenant(
        self,
        db: AsyncSession,
        tenant_id: int,
        user_id: int
    ) -> None:
        tenant_user = await self.repo.get_by_tenant_and_user(
            db,
            tenant_id,
            user_id
        )

        if not tenant_user:
            raise HTTPException(
                status_code=404,
                detail="Tenant user not found"
            )

        await self.repo.remove_tenant_user(db, tenant_user)

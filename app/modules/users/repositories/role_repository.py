from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.users.models.role import Role
from app.modules.users.models.permission import Permission


class RoleRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        name: str,
        description: str | None = None,
        permission_ids: list[int] | None = None,
    ) -> Role:
        role = Role(name=name, description=description)

        if permission_ids:
            result = await self.db.execute(
                select(Permission).where(Permission.id.in_(permission_ids))
            )
            permissions = result.scalars().all()
            role.permissions = permissions

        self.db.add(role)
        await self.db.commit()
        await self.db.refresh(role)
        return await self.get_by_id(role.id)

    async def get_by_id(self, role_id: int) -> Role | None:
        result = await self.db.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.id == role_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 10):
        result = await self.db.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def update(self, role: Role, data: dict) -> Role:
        permission_ids = data.pop("permission_ids", None)

        for key, value in data.items():
            setattr(role, key, value)

        if permission_ids is not None:
            result = await self.db.execute(
                select(Permission).where(Permission.id.in_(permission_ids))
            )
            permissions = result.scalars().all()
            role.permissions = permissions

        await self.db.commit()
        await self.db.refresh(role)
        return role

    async def delete(self, role: Role) -> None:
        await self.db.delete(role)
        await self.db.commit()

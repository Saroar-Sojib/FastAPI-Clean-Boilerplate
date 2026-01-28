from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models.permission import Permission


class PermissionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_permission(self, name: str, description: str):
        permission_record = Permission(
            name=name,
            description=description
        )
        self.db.add(permission_record)
        await self.db.commit()
        await self.db.refresh(permission_record)
        return permission_record

    async def get_permission_by_id(self, permission_id: int) -> Permission | None:
        result = await self.db.execute(
            select(Permission).where(Permission.id == permission_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 10):
        result = await self.db.execute(
            select(Permission).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def update(self, permission_record: Permission, data: dict) -> Permission:
        for key, value in data.items():
            setattr(permission_record, key, value)

        await self.db.commit()
        await self.db.refresh(permission_record)
        return permission_record

    async def delete(self, permission_record: Permission) -> None:
        await self.db.delete(permission_record)
        await self.db.commit()

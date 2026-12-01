from __future__ import annotations

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rbac.models.permission import Permission, role_permission


class PermissionRepository:
    """Data access for ``permissions``. Methods flush; services commit."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, permission_id: int) -> Permission | None:
        result = await self.db.execute(
            select(Permission).where(
                Permission.id == permission_id, Permission.deleted_at.is_(None)
            )
        )
        return result.scalar_one_or_none()

    async def get_by_resource_action(
        self, resource: str, action: str, include_deleted: bool = False
    ) -> Permission | None:
        query = select(Permission).where(
            Permission.resource == resource, Permission.action == action
        )
        if not include_deleted:
            query = query.where(Permission.deleted_at.is_(None))
        return (await self.db.execute(query)).scalar_one_or_none()

    async def get_many(self, ids: list[int]) -> list[Permission]:
        if not ids:
            return []
        result = await self.db.execute(
            select(Permission).where(
                Permission.id.in_(ids), Permission.deleted_at.is_(None)
            )
        )
        return list(result.scalars().all())

    async def list(self, skip: int = 0, limit: int = 100) -> list[Permission]:
        result = await self.db.execute(
            select(Permission)
            .where(Permission.deleted_at.is_(None))
            .order_by(Permission.resource, Permission.action)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def create(
        self, resource: str, action: str, name: str, description: str | None = None
    ) -> Permission:
        permission = Permission(
            resource=resource, action=action, name=name, description=description
        )
        self.db.add(permission)
        await self.db.flush()
        return permission

    async def revive(self, permission: Permission, name: str, description: str | None) -> Permission:
        permission.deleted_at = None
        permission.is_active = True
        permission.name = name
        permission.description = description
        await self.db.flush()
        return permission

    async def update(self, permission: Permission, data: dict) -> Permission:
        for key, value in data.items():
            setattr(permission, key, value)
        await self.db.flush()
        return permission

    async def soft_delete(self, permission: Permission) -> None:
        permission.deleted_at = datetime.utcnow()
        permission.is_active = False
        # Detach from every role so role listings stay clean.
        await self.db.execute(
            delete(role_permission).where(role_permission.c.permission_id == permission.id)
        )
        await self.db.flush()

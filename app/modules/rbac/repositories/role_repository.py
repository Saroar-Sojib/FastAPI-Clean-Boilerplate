from __future__ import annotations

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.rbac.models.permission import Permission
from app.modules.rbac.models.role import Role
from app.modules.rbac.models.user_role import UserRole


class RoleRepository:
    """Data access for ``roles``. Methods flush; services commit."""

    def __init__(self, db: AsyncSession):
        self.db = db

    def _with_permissions(self):
        return select(Role).options(selectinload(Role.permissions))

    async def get_by_id(self, role_id: int) -> Role | None:
        result = await self.db.execute(
            self._with_permissions()
            .where(Role.id == role_id, Role.deleted_at.is_(None))
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str, include_deleted: bool = False) -> Role | None:
        query = self._with_permissions().where(Role.slug == slug)
        if not include_deleted:
            query = query.where(Role.deleted_at.is_(None))
        return (await self.db.execute(query)).scalar_one_or_none()

    async def get_many(self, ids: list[int]) -> list[Role]:
        if not ids:
            return []
        result = await self.db.execute(
            select(Role).where(Role.id.in_(ids), Role.deleted_at.is_(None))
        )
        return list(result.scalars().all())

    async def list(self, skip: int = 0, limit: int = 100) -> list[Role]:
        result = await self.db.execute(
            self._with_permissions()
            .where(Role.deleted_at.is_(None))
            .order_by(Role.id)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def create(
        self,
        slug: str,
        name: str,
        description: str | None = None,
        permissions: list[Permission] | None = None,
        is_system: bool = False,
    ) -> Role:
        role = Role(
            slug=slug,
            name=name,
            description=description,
            is_system=is_system,
            permissions=permissions or [],
        )
        self.db.add(role)
        await self.db.flush()
        return role

    async def update(
        self, role: Role, data: dict, permissions: list[Permission] | None = None
    ) -> Role:
        for key, value in data.items():
            setattr(role, key, value)
        if permissions is not None:
            role.permissions = permissions
        await self.db.flush()
        return role

    async def soft_delete(self, role: Role) -> None:
        role.deleted_at = datetime.utcnow()
        role.is_active = False
        role.permissions = []
        await self.db.execute(delete(UserRole).where(UserRole.role_id == role.id))
        await self.db.flush()

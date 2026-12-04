from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rbac.constants import SUPER_ADMIN
from app.modules.rbac.models.permission import Permission
from app.modules.rbac.models.role import Role
from app.modules.rbac.repositories.permission_repository import PermissionRepository
from app.modules.rbac.repositories.role_repository import RoleRepository
from app.modules.rbac.schemas.role_schema import RoleCreate, RoleUpdate
from app.modules.rbac.services.resolver import invalidate_user_permissions


class RoleService:
    def __init__(self, db: AsyncSession, redis=None):
        self.db = db
        self.redis = redis
        self.repo = RoleRepository(db)
        self.permissions = PermissionRepository(db)

    async def _load_permissions(self, ids: list[int]) -> list[Permission]:
        unique_ids = set(ids)
        found = await self.permissions.get_many(list(unique_ids))
        missing = unique_ids - {p.id for p in found}
        if missing:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, f"Unknown permission ids: {sorted(missing)}"
            )
        return found

    async def create(self, payload: RoleCreate) -> Role:
        if await self.repo.get_by_slug(payload.slug, include_deleted=True):
            raise HTTPException(
                status.HTTP_409_CONFLICT, f"Role slug '{payload.slug}' already exists"
            )
        permissions = await self._load_permissions(payload.permission_ids)
        role = await self.repo.create(
            slug=payload.slug,
            name=payload.name,
            description=payload.description,
            permissions=permissions,
        )
        await self.db.commit()
        return await self.repo.get_by_id(role.id)

    async def get(self, role_id: int) -> Role | None:
        return await self.repo.get_by_id(role_id)

    async def list(self, skip: int = 0, limit: int = 100) -> list[Role]:
        return await self.repo.list(skip, limit)

    async def update(self, role_id: int, payload: RoleUpdate) -> Role | None:
        role = await self.repo.get_by_id(role_id)
        if not role:
            return None
        data = payload.model_dump(exclude_unset=True, exclude={"permission_ids"})
        if role.slug == SUPER_ADMIN and data.get("is_active") is False:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "super_admin cannot be disabled")

        new_slug = data.get("slug")
        if "slug" in data and new_slug is None:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "slug cannot be null")
        if new_slug == role.slug:
            data.pop("slug")
        elif new_slug is not None:
            if role.is_system:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    f"System role '{role.slug}' cannot change its slug",
                )
            # Soft-deleted roles still hold their slug (unique constraint).
            if await self.repo.get_by_slug(new_slug, include_deleted=True):
                raise HTTPException(
                    status.HTTP_409_CONFLICT, f"Role slug '{new_slug}' already exists"
                )

        permissions = None
        if payload.permission_ids is not None:
            permissions = await self._load_permissions(payload.permission_ids)

        await self.repo.update(role, data, permissions)
        await self.db.commit()
        if permissions is not None or "is_active" in data:
            await invalidate_user_permissions(self.redis)
        return await self.repo.get_by_id(role_id)

    async def delete(self, role_id: int) -> bool:
        role = await self.repo.get_by_id(role_id)
        if not role:
            return False
        if role.is_system:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, f"System role '{role.slug}' cannot be deleted"
            )
        await self.repo.soft_delete(role)
        await self.db.commit()
        await invalidate_user_permissions(self.redis)
        return True

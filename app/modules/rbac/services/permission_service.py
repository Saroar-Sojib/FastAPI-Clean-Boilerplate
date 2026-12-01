from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rbac.models.permission import Permission
from app.modules.rbac.repositories.permission_repository import PermissionRepository
from app.modules.rbac.schemas.permission_schema import PermissionCreate, PermissionUpdate
from app.modules.rbac.services.resolver import invalidate_user_permissions


class PermissionService:
    def __init__(self, db: AsyncSession, redis=None):
        self.db = db
        self.redis = redis
        self.repo = PermissionRepository(db)

    async def create(self, payload: PermissionCreate) -> Permission:
        existing = await self.repo.get_by_resource_action(
            payload.resource, payload.action, include_deleted=True
        )
        if existing and existing.deleted_at is None:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                f"Permission {payload.resource}:{payload.action} already exists",
            )
        if existing:
            permission = await self.repo.revive(existing, payload.name, payload.description)
        else:
            permission = await self.repo.create(
                payload.resource, payload.action, payload.name, payload.description
            )
        await self.db.commit()
        await self.db.refresh(permission)
        return permission

    async def get(self, permission_id: int) -> Permission | None:
        return await self.repo.get_by_id(permission_id)

    async def list(self, skip: int = 0, limit: int = 100) -> list[Permission]:
        return await self.repo.list(skip, limit)

    async def update(self, permission_id: int, payload: PermissionUpdate) -> Permission | None:
        permission = await self.repo.get_by_id(permission_id)
        if not permission:
            return None
        data = payload.model_dump(exclude_unset=True)
        await self.repo.update(permission, data)
        await self.db.commit()
        await self.db.refresh(permission)
        if "is_active" in data:
            await invalidate_user_permissions(self.redis)
        return permission

    async def delete(self, permission_id: int) -> bool:
        permission = await self.repo.get_by_id(permission_id)
        if not permission:
            return False
        await self.repo.soft_delete(permission)
        await self.db.commit()
        await invalidate_user_permissions(self.redis)
        return True

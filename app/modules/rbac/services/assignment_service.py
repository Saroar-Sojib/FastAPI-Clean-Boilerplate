"""Grant / revoke roles to users.

Guards:
  * every role id must exist (400 otherwise);
  * the last active super_admin can never lose that role, so the system
    can't be locked out of role management.
"""
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rbac.constants import SUPER_ADMIN
from app.modules.rbac.models.user_role import UserRole
from app.modules.rbac.repositories.role_repository import RoleRepository
from app.modules.rbac.repositories.user_role_repository import UserRoleRepository
from app.modules.rbac.services.resolver import invalidate_user_permissions
from app.modules.users.repositories.user_repository import UserRepository


class AssignmentService:
    def __init__(self, db: AsyncSession, redis=None):
        self.db = db
        self.redis = redis
        self.repo = UserRoleRepository(db)
        self.roles = RoleRepository(db)
        self.users = UserRepository(db)

    async def _require_user(self, user_id: int) -> None:
        if not await self.users.get_by_id(user_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

    async def _require_roles(self, role_ids: list[int]) -> set[int]:
        wanted = set(role_ids)
        found = {r.id for r in await self.roles.get_many(list(wanted))}
        missing = wanted - found
        if missing:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, f"Unknown role ids: {sorted(missing)}"
            )
        return wanted

    async def _guard_last_super_admin(self, user_id: int, removing: set[int]) -> None:
        super_admin = await self.roles.get_by_slug(SUPER_ADMIN)
        if super_admin is None or super_admin.id not in removing:
            return
        if super_admin.id not in await self.repo.role_ids_for_user(user_id):
            return
        if await self.repo.count_active_holders(super_admin.id) <= 1:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, "Cannot remove the last super_admin"
            )

    async def _finish(self, user_id: int) -> None:
        await self.db.commit()
        await invalidate_user_permissions(self.redis, user_id)

    async def list_roles(self, user_id: int) -> list[UserRole]:
        await self._require_user(user_id)
        return await self.repo.list_for_user(user_id)

    async def add_roles(
        self, user_id: int, role_ids: list[int], granted_by: int | None, commit: bool = True
    ) -> None:
        """Grant roles (keeps existing ones). Idempotent."""
        await self._require_user(user_id)
        wanted = await self._require_roles(role_ids)
        current = await self.repo.role_ids_for_user(user_id)
        for role_id in wanted - current:
            await self.repo.add(user_id, role_id, granted_by)
        if commit:
            await self._finish(user_id)

    async def set_roles(self, user_id: int, role_ids: list[int], granted_by: int | None) -> None:
        """Replace the user's roles with exactly ``role_ids``."""
        await self._require_user(user_id)
        wanted = await self._require_roles(role_ids)
        current = await self.repo.role_ids_for_user(user_id)
        removing = current - wanted
        await self._guard_last_super_admin(user_id, removing)
        await self.repo.remove(user_id, removing)
        for role_id in wanted - current:
            await self.repo.add(user_id, role_id, granted_by)
        await self._finish(user_id)

    async def remove_role(self, user_id: int, role_id: int) -> bool:
        await self._require_user(user_id)
        await self._guard_last_super_admin(user_id, {role_id})
        removed = await self.repo.remove(user_id, {role_id})
        await self._finish(user_id)
        return removed > 0

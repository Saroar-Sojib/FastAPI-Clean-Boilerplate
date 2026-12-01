from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rbac.models.role import Role
from app.modules.rbac.models.user_role import UserRole
from app.modules.users.models.user import User


class UserRoleRepository:
    """Data access for ``user_role``. Methods flush; services commit."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_user(self, user_id: int) -> list[UserRole]:
        result = await self.db.execute(
            select(UserRole)
            .join(Role, Role.id == UserRole.role_id)
            .where(UserRole.user_id == user_id, Role.deleted_at.is_(None))
            .order_by(Role.id)
        )
        return list(result.scalars().unique().all())

    async def role_ids_for_user(self, user_id: int) -> set[int]:
        result = await self.db.execute(
            select(UserRole.role_id).where(UserRole.user_id == user_id)
        )
        return {row[0] for row in result.all()}

    async def add(self, user_id: int, role_id: int, granted_by: int | None) -> None:
        self.db.add(UserRole(user_id=user_id, role_id=role_id, granted_by=granted_by))
        await self.db.flush()

    async def remove(self, user_id: int, role_ids: set[int]) -> int:
        if not role_ids:
            return 0
        result = await self.db.execute(
            delete(UserRole).where(
                UserRole.user_id == user_id, UserRole.role_id.in_(role_ids)
            )
        )
        await self.db.flush()
        return result.rowcount or 0

    async def count_active_holders(self, role_id: int) -> int:
        """Active, non-deleted users holding ``role_id``."""
        result = await self.db.execute(
            select(func.count())
            .select_from(UserRole)
            .join(User, User.id == UserRole.user_id)
            .where(
                UserRole.role_id == role_id,
                User.is_active.is_(True),
                User.deleted_at.is_(None),
            )
        )
        return result.scalar_one()

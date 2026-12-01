from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models.user import User


class UserRepository:
    """Data access for ``res_users``. Soft-deleted rows are always excluded."""

    def __init__(self, db: AsyncSession):
        self.db = db

    def _alive(self):
        return select(User).where(User.deleted_at.is_(None))

    async def get_by_id(self, user_id: int) -> User | None:
        result = await self.db.execute(self._alive().where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(self._alive().where(User.email == email))
        return result.scalar_one_or_none()

    async def list(
        self, is_active: bool | None, skip: int = 0, limit: int = 10
    ) -> list[User]:
        query = self._alive()
        if is_active is not None:
            query = query.where(User.is_active.is_(is_active))
        result = await self.db.execute(query.order_by(User.id).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def count(self, is_active: bool | None) -> int:
        query = select(func.count(User.id)).where(User.deleted_at.is_(None))
        if is_active is not None:
            query = query.where(User.is_active.is_(is_active))
        return (await self.db.execute(query)).scalar_one()

    async def exists_by_email(self, email: str, exclude_user_id: int = 0) -> bool:
        # Checks soft-deleted rows too: the DB unique index still covers them.
        result = await self.db.execute(
            select(User.id).where(User.email == email, User.id != exclude_user_id)
        )
        return result.first() is not None

    async def exists_by_username(self, username: str, exclude_user_id: int = 0) -> bool:
        result = await self.db.execute(
            select(User.id).where(User.username == username, User.id != exclude_user_id)
        )
        return result.first() is not None

    async def create(
        self,
        email: str,
        hashed_password: str,
        username: str | None = None,
        full_name: str | None = None,
        commit: bool = True,
    ) -> User:
        user = User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=hashed_password,
        )
        self.db.add(user)
        await self.db.flush()
        if commit:
            await self.db.commit()
            await self.db.refresh(user)
        return user

    async def update(self, user: User, data: dict) -> User:
        for key, value in data.items():
            setattr(user, key, value)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def soft_delete(self, user: User) -> None:
        user.is_active = False
        user.deleted_at = datetime.utcnow()
        await self.db.commit()

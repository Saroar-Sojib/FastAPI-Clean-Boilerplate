from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.modules.users.models.user import User
from app.modules.users.models.role import Role


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        email: str,
        username: str,
        full_name: str,
        hashed_password: str,
    ) -> User:
        user = User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=hashed_password,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(user)
        return await self.get_by_id(user.id)

    async def update(self, user: User, data: dict) -> User:
        for key, value in data.items():
            setattr(user, key, value)
        user_id = user.id
        await self.db.commit()
        return await self.get_by_id(user_id)

    async def delete(self, user: User) -> None:
        await self.db.delete(user)
        await self.db.commit()

    async def get_by_id(self, user_id: int) -> User | None:
        result = await self.db.execute(
            select(User)
            .options(selectinload(User.roles).selectinload(Role.permissions))
            .where(User.id == user_id)
            # Force reload of already-loaded/expired objects in the identity map
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()

    async def get_user_list(self,is_active: bool, skip: int = 0, limit: int = 10):
        result = await self.db.execute(
            select(User)
            .options(
                selectinload(User.roles).selectinload(Role.permissions)  # preload roles
            )
            .where(User.is_active == is_active)
            .order_by(User.id)
            .offset(skip)
            .limit(limit)
        )
        users = result.scalars().all()
        return users

    async def get_total_user_count(self) -> int:
        result = await self.db.execute(
            select(func.count(User.id))
        )
        return result.scalar_one()

    async def exists_by_email(
        self,
        email: str,
        exclude_user_id: int,
    ) -> bool:
        result = await self.db.execute(
            select(User.id).where(
                User.email == email,
                User.id != exclude_user_id,
            )
        )
        return result.first() is not None

    async def exists_by_username(
        self,
        username: str,
        exclude_user_id: int,
    ) -> bool:
        result = await self.db.execute(
            select(User.id).where(
                User.username == username,
                User.id != exclude_user_id,
            )
        )
        return result.first() is not None

    async def assign_roles(
        self,
        user: User,
        role_ids: list[int],
    ) -> User:
        result = await self.db.execute(
            select(Role).where(Role.id.in_(role_ids))
        )
        roles = result.scalars().all()

        user.roles = roles
        user_id = user.id
        await self.db.commit()
        # Re-fetch with roles + permissions eagerly loaded (no lazy IO in async)
        return await self.get_by_id(user_id)

    async def unassign_roles(self, user: User) -> User:
        user.roles = []
        user_id = user.id
        await self.db.commit()
        return await self.get_by_id(user_id)

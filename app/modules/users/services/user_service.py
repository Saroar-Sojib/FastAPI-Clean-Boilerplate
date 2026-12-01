from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models.user import User
from app.modules.users.repositories.user_repository import UserRepository


class UserService:
    """Read side of users: lookups and listing."""

    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.repo.get_by_id(user_id)

    async def list_users(
        self, is_active: bool | None = None, page: int = 1, page_size: int = 10
    ) -> dict:
        skip = (page - 1) * page_size
        users = await self.repo.list(is_active, skip=skip, limit=page_size)
        total = await self.repo.count(is_active)
        return {"data": users, "page": page, "page_size": page_size, "total": total}

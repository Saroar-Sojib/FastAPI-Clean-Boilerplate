from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rbac.services.resolver import PermissionResolver
from app.modules.users.models.user import User
from app.modules.users.repositories.user_repository import UserRepository
from app.modules.users.schemas.user_response import UserDetailResponse


class UserService:
    """Read side of users: lookups and listing."""

    def __init__(self, db: AsyncSession, redis=None):
        self.db = db
        self.redis = redis
        self.repo = UserRepository(db)

    async def get_by_id(self, user_id: int) -> User | None:
        return await self.repo.get_by_id(user_id)

    async def get_detail(self, user_id: int) -> UserDetailResponse | None:
        """User plus their active role slugs and effective permissions."""
        user = await self.repo.get_by_id(user_id)
        if not user:
            return None
        resolver = PermissionResolver(self.db, self.redis)
        permissions = await resolver.resolve_set(user.id)
        return UserDetailResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            is_active=user.is_active,
            email_verified_at=user.email_verified_at,
            roles=await resolver.role_slugs(user.id),
            permissions=sorted(f"{r}:{a}" for r, a in permissions),
        )

    async def list_users(
        self, is_active: bool | None = None, page: int = 1, page_size: int = 10
    ) -> dict:
        skip = (page - 1) * page_size
        users = await self.repo.list(is_active, skip=skip, limit=page_size)
        total = await self.repo.count(is_active)
        return {"data": users, "page": page, "page_size": page_size, "total": total}

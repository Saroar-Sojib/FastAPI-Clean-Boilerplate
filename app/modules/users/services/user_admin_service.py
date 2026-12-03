"""Write side of users: admin create / update / deactivate / reset password.

Role assignment is NOT here — see ``app.modules.rbac.services.assignment_service``.
"""
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.token_denylist import revoke_all_for_user
from app.modules.users.models.user import User
from app.modules.users.repositories.user_repository import UserRepository
from app.modules.users.schemas.user_request import UserCreate, UserUpdate
from app.modules.users.services.password_service import hash_password


class UserAdminService:
    def __init__(self, db: AsyncSession, redis=None):
        self.repo = UserRepository(db)
        self.redis = redis

    async def _assert_unique(
        self, email: str | None, username: str | None, exclude_user_id: int = 0
    ) -> None:
        if email and await self.repo.exists_by_email(email, exclude_user_id):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email already exists")
        if username and await self.repo.exists_by_username(username, exclude_user_id):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Username already exists")

    async def create_user(self, payload: UserCreate, commit: bool = True) -> User:
        await self._assert_unique(str(payload.email), payload.username)
        return await self.repo.create(
            email=str(payload.email),
            hashed_password=await hash_password(payload.password),
            username=payload.username,
            full_name=payload.full_name,
            commit=commit,
        )

    async def update_user(self, user_id: int, payload: UserUpdate) -> User | None:
        user = await self.repo.get_by_id(user_id)
        if not user:
            return None
        data = payload.model_dump(exclude_unset=True)
        if "email" in data:
            data["email"] = str(data["email"])
        await self._assert_unique(data.get("email"), data.get("username"), user_id)
        if "email" in data and data["email"] != user.email:
            data["email_verified_at"] = None

        deactivating = data.get("is_active") is False and user.is_active
        user = await self.repo.update(user, data)
        if deactivating:
            await revoke_all_for_user(self.redis, user.id)
        return user

    async def delete_user(self, user_id: int) -> bool:
        user = await self.repo.get_by_id(user_id)
        if not user:
            return False
        await self.repo.soft_delete(user)
        await revoke_all_for_user(self.redis, user_id)
        return True

    async def reset_password(self, user_id: int, new_password: str) -> bool:
        user = await self.repo.get_by_id(user_id)
        if not user:
            return False
        await self.repo.update(user, {"hashed_password": await hash_password(new_password)})
        await revoke_all_for_user(self.redis, user_id)
        return True

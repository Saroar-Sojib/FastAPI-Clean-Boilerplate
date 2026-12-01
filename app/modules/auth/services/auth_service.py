import logging

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.token_denylist import assert_not_revoked, revoke_all_for_user, revoke_token
from app.core.tokens import REFRESH_TYPE, claims_user_id, create_token_pair, decode_token
from app.modules.auth.schemas.auth_schemas import CurrentUserResponse, SignupRequest
from app.modules.rbac.constants import DEFAULT_USER_ROLE
from app.modules.rbac.repositories.role_repository import RoleRepository
from app.modules.rbac.repositories.user_role_repository import UserRoleRepository
from app.modules.rbac.services.resolver import PermissionResolver
from app.modules.users.models.user import User
from app.modules.users.repositories.user_repository import UserRepository
from app.modules.users.schemas.user_request import UserCreate
from app.modules.users.services.password_service import hash_password, verify_password
from app.modules.users.services.user_admin_service import UserAdminService

logger = logging.getLogger(__name__)

_INVALID_CREDENTIALS = HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials")


class AuthService:
    def __init__(self, db: AsyncSession, redis=None):
        self.db = db
        self.redis = redis
        self.users = UserRepository(db)

    async def signup(self, payload: SignupRequest) -> User:
        """Create the user and grant the default role in one transaction."""
        user = await UserAdminService(self.db, self.redis).create_user(
            UserCreate(**payload.model_dump()), commit=False
        )
        role = await RoleRepository(self.db).get_by_slug(DEFAULT_USER_ROLE)
        if role is None:
            logger.warning(
                "Default role '%s' not found; run `python -m scripts.seed_rbac`",
                DEFAULT_USER_ROLE,
            )
        else:
            await UserRoleRepository(self.db).add(user.id, role.id, granted_by=None)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def signin(self, email: str, password: str) -> dict:
        user = await self.users.get_by_email(email)
        if not user or not await verify_password(password, user.hashed_password):
            raise _INVALID_CREDENTIALS
        if not user.is_active:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "User is inactive")
        return create_token_pair(user.id)

    async def refresh(self, refresh_token: str) -> dict:
        """Rotate: the old refresh token is revoked, a new pair is issued."""
        claims = decode_token(refresh_token)
        if claims.get("type") != REFRESH_TYPE:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Refresh token required")
        await assert_not_revoked(self.redis, claims)

        user = await self.users.get_by_id(claims_user_id(claims))
        if not user or not user.is_active:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found or inactive")

        await revoke_token(self.redis, claims)
        return create_token_pair(user.id)

    async def logout(self, access_claims: dict, refresh_token: str | None = None) -> None:
        await revoke_token(self.redis, access_claims)
        if refresh_token:
            claims = decode_token(refresh_token)
            # Only let a user revoke their own refresh token.
            if claims.get("sub") == access_claims.get("sub"):
                await revoke_token(self.redis, claims)

    async def logout_all(self, user_id: int) -> None:
        await revoke_all_for_user(self.redis, user_id)

    async def change_password(self, user: User, current: str, new: str) -> dict:
        """Change password, end every other session, return a fresh token pair."""
        if not await verify_password(current, user.hashed_password):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
        await self.users.update(user, {"hashed_password": await hash_password(new)})
        await revoke_all_for_user(self.redis, user.id)
        return create_token_pair(user.id)

    async def me(self, user: User) -> CurrentUserResponse:
        resolver = PermissionResolver(self.db, self.redis)
        permissions = await resolver.resolve_set(user.id)
        return CurrentUserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            is_active=user.is_active,
            roles=await resolver.role_slugs(user.id),
            permissions=sorted(f"{r}:{a}" for r, a in permissions),
        )

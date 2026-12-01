from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user_id, security
from app.core.token_denylist import assert_not_revoked
from app.core.tokens import ACCESS_TYPE, claims_user_id, decode_token
from app.core.user_context import current_user_id
from app.infrastructure.database import get_db
from app.infrastructure.redis import get_redis
from app.modules.users.models.user import User


async def set_user_context(
    user_id: int | None = Depends(get_current_user_id),
):
    """App-wide dependency: stamp the caller id for audit/timestamp hooks."""
    current_user_id.set(user_id)


async def get_current_claims(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """Verified, non-revoked ACCESS token claims. Raises 401 otherwise."""
    if not credentials:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    claims = decode_token(credentials.credentials)
    if claims.get("type") != ACCESS_TYPE:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Access token required")
    await assert_not_revoked(get_redis(request), claims)
    return claims


async def get_current_user(
    claims: dict = Depends(get_current_claims),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Authenticated, active, non-deleted user. 401 / 403 otherwise."""
    user_id = claims_user_id(claims)
    result = await db.execute(
        select(User).where(User.id == user_id, User.deleted_at.is_(None))
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "User is inactive")

    current_user_id.set(user.id)
    return user

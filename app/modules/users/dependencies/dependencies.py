from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.infrastructure.database import get_db
from app.core.security import decode_token
from app.modules.users.models.user import User
from app.modules.users.repositories.token_blacklist_repository import TokenBlacklistRepository

auth_scheme = HTTPBearer(auto_error=True)

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(auth_scheme),
    db: AsyncSession = Depends(get_db)
) -> int:
    token = credentials.credentials

    try:
        payload = decode_token(token)
        user_id = int(payload.get("sub"))
        jti = payload.get("jti")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    token_repo = TokenBlacklistRepository(db)
    if jti and await token_repo.is_blacklisted(jti):
        raise HTTPException(status_code=401, detail="Token revoked")

    result = await db.execute(
        select(User).where(User.id == user_id, User.is_active == True)
    )
    user = result.scalars().first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found or inactive")

    return user.id

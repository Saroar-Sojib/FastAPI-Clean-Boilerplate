from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models.token_blacklist import TokenBlacklist


class TokenBlacklistRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add(
        self,
        jti: str,
        token_type: str,
        expires_at: datetime,
        user_id: int | None = None,
    ) -> None:
        token = TokenBlacklist(
            jti=jti,
            token_type=token_type,
            expires_at=expires_at,
            user_id=user_id,
        )
        self.db.add(token)
        await self.db.commit()

    async def is_blacklisted(self, jti: str) -> bool:
        result = await self.db.execute(
            select(TokenBlacklist).where(TokenBlacklist.jti == jti)
        )
        return result.scalar_one_or_none() is not None

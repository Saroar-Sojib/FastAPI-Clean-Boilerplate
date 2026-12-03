"""Issue and consume one-time tokens. Callers commit."""
from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models.one_time_token import OneTimeToken

PASSWORD_RESET = "password_reset"
EMAIL_VERIFY = "email_verify"


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


class OneTimeTokenRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def issue(self, user_id: int, purpose: str, lifetime: timedelta) -> str:
        """Create a token and return the RAW value (to email). Any earlier
        unused token for the same user and purpose stops working."""
        now = datetime.utcnow()
        await self.db.execute(
            update(OneTimeToken)
            .where(
                OneTimeToken.user_id == user_id,
                OneTimeToken.purpose == purpose,
                OneTimeToken.used_at.is_(None),
            )
            .values(used_at=now)
        )
        raw = secrets.token_urlsafe(32)
        self.db.add(
            OneTimeToken(
                user_id=user_id,
                purpose=purpose,
                token_hash=hash_token(raw),
                expires_at=now + lifetime,
            )
        )
        await self.db.flush()
        return raw

    async def consume(self, raw: str, purpose: str) -> int | None:
        """Mark the token used and return its user id, or None if it is
        unknown, expired, already used or for another purpose. The conditional
        UPDATE makes two concurrent requests unable to both succeed."""
        now = datetime.utcnow()
        result = await self.db.execute(
            update(OneTimeToken)
            .where(
                OneTimeToken.token_hash == hash_token(raw),
                OneTimeToken.purpose == purpose,
                OneTimeToken.used_at.is_(None),
                OneTimeToken.expires_at > now,
            )
            .values(used_at=now)
            .returning(OneTimeToken.user_id)
        )
        return result.scalar_one_or_none()

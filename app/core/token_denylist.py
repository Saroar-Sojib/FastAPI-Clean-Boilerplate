"""Redis-backed token revocation (replaces the old ``token_blacklist`` table).

Two mechanisms, both keyed off claims every token carries (see ``tokens.py``):

1. Single-token denylist — ``revoke_token`` writes ``auth:revoked:{jti}`` with a
   TTL equal to the token's remaining lifetime, so the key disappears once the
   token would have expired anyway. Used on logout and refresh rotation.

2. Per-user cutoff — ``revoke_all_for_user`` writes ``auth:min_iat:{uid}`` =
   now. Any token issued before that is rejected. Used for logout-everywhere,
   password change / reset, and user deactivation.

Fail-open: if Redis is unavailable, checks report "not revoked". Tokens still
expire normally, but logout is not enforced until Redis is back.
"""
from __future__ import annotations

import logging
import time
from typing import Any

from fastapi import HTTPException, status

from app.core.config import settings

logger = logging.getLogger(__name__)

REVOKED_PREFIX = "auth:revoked:"
USER_MIN_IAT_PREFIX = "auth:min_iat:"


def _max_token_ttl() -> int:
    """Longest possible token lifetime (refresh tokens)."""
    return settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400


async def revoke_token(redis, claims: dict[str, Any]) -> None:
    """Denylist one token by ``jti`` until it would have expired."""
    if redis is None:
        logger.warning("Redis not configured: token revocation skipped")
        return
    jti = claims.get("jti")
    exp = claims.get("exp")
    if not jti or exp is None:
        return
    ttl = int(exp) - int(time.time())
    if ttl <= 0:
        return
    try:
        await redis.set(f"{REVOKED_PREFIX}{jti}", "1", ex=ttl)
    except Exception:
        logger.warning("Redis unavailable: could not revoke token", exc_info=True)


async def revoke_all_for_user(redis, user_id: int) -> None:
    """Invalidate every token issued to ``user_id`` before now."""
    if redis is None:
        logger.warning("Redis not configured: revoke-all skipped")
        return
    try:
        await redis.set(
            f"{USER_MIN_IAT_PREFIX}{user_id}",
            str(int(time.time())),
            ex=_max_token_ttl(),
        )
    except Exception:
        logger.warning("Redis unavailable: could not revoke user tokens", exc_info=True)


async def is_revoked(redis, claims: dict[str, Any]) -> bool:
    if redis is None:
        return False
    jti = claims.get("jti")
    uid = claims.get("uid")
    iat = claims.get("iat")
    try:
        if jti and await redis.get(f"{REVOKED_PREFIX}{jti}"):
            return True
        if uid is not None and iat is not None:
            raw = await redis.get(f"{USER_MIN_IAT_PREFIX}{uid}")
            if raw is not None and int(iat) < int(raw):
                return True
    except Exception:
        logger.warning("Redis unavailable: revocation check skipped", exc_info=True)
        return False
    return False


async def assert_not_revoked(redis, claims: dict[str, Any]) -> dict[str, Any]:
    """Raise 401 if the token is revoked; otherwise return the claims."""
    if await is_revoked(redis, claims):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
        )
    return claims

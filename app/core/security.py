"""Bearer-token scheme and a lenient user-id extractor.

Token creation / decoding lives in ``app.core.tokens``; revocation in
``app.core.token_denylist``; full authentication in
``app.core.dependencies.get_current_user``.
"""
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.config import settings

security = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> int | None:
    """Best-effort user id from the bearer token, WITHOUT authenticating.

    Only used to stamp ``create_uid`` / ``write_uid`` and audit rows. Never use
    it for authorization — use ``get_current_user`` / ``require_permission``.
    """
    if not credentials:
        return None
    try:
        payload = jwt.decode(
            credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return int(payload["sub"])
    except (JWTError, KeyError, TypeError, ValueError):
        return None

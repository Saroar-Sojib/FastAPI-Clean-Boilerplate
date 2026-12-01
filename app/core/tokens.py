"""JWT creation and decoding.

Every token carries:
  sub  — user id as string (JWT convention)
  uid  — user id as int (used by the per-user revoke-all cutoff)
  type — "access" or "refresh"
  jti  — unique id (used by the single-token denylist)
  iat / exp — issued-at / expiry (unix seconds)
"""
import time
import uuid

from fastapi import HTTPException, status
from jose import JWTError, jwt

from app.core.config import settings

ACCESS_TYPE = "access"
REFRESH_TYPE = "refresh"


def _encode(user_id: int, token_type: str, lifetime_seconds: int) -> str:
    now = int(time.time())
    payload = {
        "sub": str(user_id),
        "uid": user_id,
        "type": token_type,
        "jti": uuid.uuid4().hex,
        "iat": now,
        "exp": now + lifetime_seconds,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(user_id: int) -> str:
    return _encode(user_id, ACCESS_TYPE, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)


def create_refresh_token(user_id: int) -> str:
    return _encode(user_id, REFRESH_TYPE, settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400)


def create_token_pair(user_id: int) -> dict:
    return {
        "access_token": create_access_token(user_id),
        "refresh_token": create_refresh_token(user_id),
        "token_type": "bearer",
    }


def decode_token(token: str) -> dict:
    """Verify signature + expiry. Raises 401 on any problem."""
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is invalid or expired",
        )


def claims_user_id(claims: dict) -> int:
    """Extract the user id from verified claims. Raises 401 if malformed."""
    try:
        return int(claims["sub"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

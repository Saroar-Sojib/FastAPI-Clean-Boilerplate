"""Shared async Redis client.

One client is created at startup (see ``app.main`` lifespan) and stored on
``app.state.redis``. Everything that uses Redis — permission cache, token
denylist — treats it as best-effort: if Redis is down, callers fall back to
the database (permissions) or skip the check (revocation).
"""
from typing import Any, Optional

import redis.asyncio as redis
from fastapi import Request

from app.core.config import settings


def create_redis_client() -> redis.Redis:
    # from_url does not connect yet; the first command does.
    return redis.from_url(settings.REDIS_URL, decode_responses=True)


def get_redis(request: Request) -> Optional[Any]:
    """FastAPI dependency / helper: the app-wide client, or None if not set up."""
    return getattr(request.app.state, "redis", None)

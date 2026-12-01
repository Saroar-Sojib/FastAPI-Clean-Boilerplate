"""Permission resolver — single-tenant version of HRISPRO's resolver.

Authorization layers, in order:

1. ``super_admin`` role -> wildcard ``("*", "*")``: passes every check.
2. Otherwise the union of ``(resource, action)`` pairs granted by the
   user's active, non-deleted roles via ``role_permission``.

Each user's resolved set is cached in Redis (``perms:u{id}``) for
``PERMISSION_CACHE_TTL_SECONDS``. Anything that changes roles, permissions
or assignments must call ``invalidate_user_permissions``. Redis failures fall
back to the database (fail-open on the cache, never on the decision).
"""
from __future__ import annotations

import json
import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.rbac.constants import SUPER_ADMIN, WILDCARD
from app.modules.rbac.models.permission import Permission, role_permission
from app.modules.rbac.models.role import Role
from app.modules.rbac.models.user_role import UserRole

logger = logging.getLogger(__name__)

CACHE_PREFIX = "perms:u"

PermissionSet = set[tuple[str, str]]


def _cache_key(user_id: int) -> str:
    return f"{CACHE_PREFIX}{user_id}"


class PermissionResolver:
    """Compute a user's effective permission set. Create one per request."""

    def __init__(self, db: AsyncSession, redis=None):
        self.db = db
        self.redis = redis

    async def resolve_set(self, user_id: int) -> PermissionSet:
        cached = await self._cache_get(user_id)
        if cached is not None:
            return cached

        if await self._is_super_admin(user_id):
            permissions: PermissionSet = {WILDCARD}
        else:
            permissions = await self._permissions_for_user(user_id)

        await self._cache_set(user_id, permissions)
        return permissions

    async def has(self, user_id: int, resource: str, action: str) -> bool:
        permissions = await self.resolve_set(user_id)
        return WILDCARD in permissions or (resource, action) in permissions

    async def role_slugs(self, user_id: int) -> list[str]:
        """Active role slugs (not cached; used by /auth/me)."""
        result = await self.db.execute(
            select(Role.slug)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(
                UserRole.user_id == user_id,
                Role.is_active.is_(True),
                Role.deleted_at.is_(None),
            )
            .order_by(Role.slug)
        )
        return [row[0] for row in result.all()]

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    async def _is_super_admin(self, user_id: int) -> bool:
        result = await self.db.execute(
            select(Role.id)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(
                UserRole.user_id == user_id,
                Role.slug == SUPER_ADMIN,
                Role.is_active.is_(True),
                Role.deleted_at.is_(None),
            )
        )
        return result.first() is not None

    async def _permissions_for_user(self, user_id: int) -> PermissionSet:
        result = await self.db.execute(
            select(Permission.resource, Permission.action)
            .join(role_permission, role_permission.c.permission_id == Permission.id)
            .join(Role, Role.id == role_permission.c.role_id)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(
                UserRole.user_id == user_id,
                Role.is_active.is_(True),
                Role.deleted_at.is_(None),
                Permission.is_active.is_(True),
                Permission.deleted_at.is_(None),
            )
        )
        return {(row[0], row[1]) for row in result.all()}

    # Cache helpers: a Redis hiccup means a DB lookup, never a wrong answer.

    async def _cache_get(self, user_id: int) -> Optional[PermissionSet]:
        if self.redis is None:
            return None
        try:
            raw = await self.redis.get(_cache_key(user_id))
        except Exception:
            return None
        if raw is None:
            return None
        try:
            return {tuple(item) for item in json.loads(raw)}
        except (ValueError, TypeError):
            return None

    async def _cache_set(self, user_id: int, permissions: PermissionSet) -> None:
        if self.redis is None:
            return
        try:
            await self.redis.set(
                _cache_key(user_id),
                json.dumps(sorted(permissions)),
                ex=settings.PERMISSION_CACHE_TTL_SECONDS,
            )
        except Exception:
            logger.debug("permission cache set failed", exc_info=True)


async def invalidate_user_permissions(redis, user_id: Optional[int] = None) -> None:
    """Drop cached permission sets: one user's, or everyone's when ``user_id`` is None."""
    if redis is None:
        return
    try:
        if user_id is not None:
            await redis.delete(_cache_key(user_id))
            return
        # SCAN instead of KEYS so a large keyspace doesn't block Redis.
        async for key in redis.scan_iter(match=f"{CACHE_PREFIX}*"):
            await redis.delete(key)
    except Exception:
        logger.warning("failed to invalidate permission cache (user=%s)", user_id)

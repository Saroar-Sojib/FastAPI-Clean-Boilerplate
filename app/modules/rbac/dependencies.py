"""Authorization entry points.

Guard an endpoint::

    @router.get("/")
    async def handler(actor: User = Depends(require_permission("user", "read"))):
        ...

Branch inside service code::

    if await user_can(db, redis, user.id, "client", "delete"):
        ...
"""
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.infrastructure.database import get_db
from app.infrastructure.redis import get_redis
from app.modules.rbac.services.assignment_service import AssignmentService
from app.modules.rbac.services.permission_service import PermissionService
from app.modules.rbac.services.resolver import PermissionResolver
from app.modules.rbac.services.role_service import RoleService
from app.modules.users.models.user import User


def require_permission(resource: str, action: str):
    """Dependency: 401 if unauthenticated, 403 if ``resource:action`` is missing.

    Returns the authenticated ``User`` so handlers don't need a second query.
    """

    async def _dep(
        request: Request,
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        resolver = PermissionResolver(db, get_redis(request))
        if not await resolver.has(user.id, resource, action):
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, f"Permission denied: {resource}:{action}"
            )
        return user

    return _dep


async def user_can(db: AsyncSession, redis, user_id: int, resource: str, action: str) -> bool:
    """Inline check for service code: same rules as ``require_permission``."""
    return await PermissionResolver(db, redis).has(user_id, resource, action)


# --- service factories -------------------------------------------------------

def get_role_service(request: Request, db: AsyncSession = Depends(get_db)) -> RoleService:
    return RoleService(db, get_redis(request))


def get_permission_service(
    request: Request, db: AsyncSession = Depends(get_db)
) -> PermissionService:
    return PermissionService(db, get_redis(request))


def get_assignment_service(
    request: Request, db: AsyncSession = Depends(get_db)
) -> AssignmentService:
    return AssignmentService(db, get_redis(request))

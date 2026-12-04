"""Service factories for the users module.

Authentication lives in ``app.core.dependencies.get_current_user``;
authorization in ``app.modules.rbac.dependencies.require_permission``.
"""
from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.infrastructure.redis import get_redis
from app.modules.users.services.user_admin_service import UserAdminService
from app.modules.users.services.user_service import UserService


def get_user_service(request: Request, db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db, get_redis(request))


def get_user_admin_service(
    request: Request, db: AsyncSession = Depends(get_db)
) -> UserAdminService:
    return UserAdminService(db, get_redis(request))

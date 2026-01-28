from fastapi import APIRouter
from app.modules.users.api.v1.endpoints.user_endpoints import router as user_router
from app.modules.users.api.v1.endpoints.role_endpoints import router as role_router
from app.modules.users.api.v1.endpoints.permission_endpoints import router as permission_router
from app.core.config import settings
router = APIRouter()
router.include_router(user_router,prefix=f"{settings.API_V1_PREFIX}/users",tags=["Users"])
router.include_router(role_router,prefix=f"{settings.API_V1_PREFIX}/roles",tags=["Roles"])
router.include_router(permission_router,prefix=f"{settings.API_V1_PREFIX}/permissions",tags=["Permissions"])
from fastapi import APIRouter

from app.core.config import settings
from app.modules.rbac.api.v1.endpoints.assignment_endpoints import router as assignment_router
from app.modules.rbac.api.v1.endpoints.permission_endpoints import router as permission_router
from app.modules.rbac.api.v1.endpoints.role_endpoints import router as role_router

PREFIX = f"{settings.API_V1_PREFIX}/rbac"

router = APIRouter()
router.include_router(role_router, prefix=f"{PREFIX}/roles", tags=["RBAC: Roles"])
router.include_router(
    permission_router, prefix=f"{PREFIX}/permissions", tags=["RBAC: Permissions"]
)
router.include_router(
    assignment_router, prefix=f"{PREFIX}/users", tags=["RBAC: Assignments"]
)

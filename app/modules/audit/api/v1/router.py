from fastapi import APIRouter
from app.modules.audit.api.v1.endpoints.audit_endpoint import router as audit_router
from app.core.config import settings
router = APIRouter()

router.include_router(audit_router,prefix=f"{settings.API_V1_PREFIX}")

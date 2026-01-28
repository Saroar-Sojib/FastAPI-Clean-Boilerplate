from fastapi import APIRouter,Depends
from app.core.security import verify_token
from app.modules.audit.api.v1.endpoints.audit_endpoint import router as audit_router
from app.core.config import settings
router = APIRouter()

router.include_router(audit_router,prefix=f"{settings.API_V1_PREFIX}",dependencies=[Depends(verify_token)])

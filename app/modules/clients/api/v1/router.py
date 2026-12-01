from fastapi import APIRouter
from app.modules.clients.api.v1.endpoints.client_endpoint import router as client_router
from app.core.config import settings
router = APIRouter()

router.include_router(client_router,prefix=f"{settings.API_V1_PREFIX}")

from fastapi import APIRouter

from app.core.config import settings
from app.modules.file_storage_management.api.v1.endpoints.file_endpoints import (
    router as file_router,
)

router = APIRouter()
router.include_router(file_router, prefix=f"{settings.API_V1_PREFIX}/files", tags=["Files"])

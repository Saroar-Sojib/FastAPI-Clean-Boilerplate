from fastapi import APIRouter
from app.modules.file_storage_management.api.v1.endpoints.minio_endpoint import router as minio_router
from app.core.config import settings
router = APIRouter()

router.include_router(minio_router,prefix=f"{settings.API_V1_PREFIX}")

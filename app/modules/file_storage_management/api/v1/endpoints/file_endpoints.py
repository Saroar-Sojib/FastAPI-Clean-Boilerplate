from fastapi import APIRouter, Depends, File, Query, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.infrastructure.redis import get_redis
from app.modules.file_storage_management.schemas.file_schema import (
    FileListResponse,
    FileResponse,
    FileUrlResponse,
)
from app.modules.file_storage_management.services.file_service import FileService
from app.modules.rbac.dependencies import require_permission
from app.modules.users.models.user import User

router = APIRouter()


def get_file_service(request: Request, db: AsyncSession = Depends(get_db)) -> FileService:
    return FileService(db, get_redis(request))


@router.post("/", response_model=FileResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    service: FileService = Depends(get_file_service),
    actor: User = Depends(require_permission("file", "create")),
):
    return await service.upload(file, actor)


@router.get("/", response_model=FileListResponse)
async def list_files(
    all_owners: bool = Query(False, description="Every user's files (needs file:manage)"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    service: FileService = Depends(get_file_service),
    actor: User = Depends(require_permission("file", "read")),
):
    return await service.list(actor, all_owners, page, page_size)


@router.get("/{file_id}", response_model=FileResponse)
async def get_file(
    file_id: int,
    service: FileService = Depends(get_file_service),
    actor: User = Depends(require_permission("file", "read")),
):
    return await service.get(file_id, actor)


@router.get("/{file_id}/url", response_model=FileUrlResponse)
async def get_file_url(
    file_id: int,
    service: FileService = Depends(get_file_service),
    actor: User = Depends(require_permission("file", "read")),
):
    return FileUrlResponse(
        id=file_id, file_path=await service.download_path(file_id, actor)
    )


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(
    file_id: int,
    service: FileService = Depends(get_file_service),
    actor: User = Depends(require_permission("file", "delete")),
):
    await service.delete(file_id, actor)

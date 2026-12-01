from fastapi import APIRouter, UploadFile, File, HTTPException,Depends
from app.modules.file_storage_management.services.minio_services import (
    MinioService)
from app.modules.rbac.dependencies import require_permission

router = APIRouter(prefix="/minio", tags=["MinIO"])

def get_minio_service() -> MinioService:
    return MinioService()

@router.post("/upload")
async def upload_image(file: UploadFile = File(...),
                       service: MinioService = Depends(get_minio_service),
                       _actor=Depends(require_permission("file", "create"))):
    content = await file.read()
    generated_filename = service.generate_unique_filename(file.filename)
    try:
        filename = await service.upload_image(content, generated_filename, file.content_type)
        url = await service.get_image_url(filename)
        return {"filename": filename, "url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/images/{filename}")
async def get_image_url(filename: str,
                        service: MinioService = Depends(get_minio_service),
                        _actor=Depends(require_permission("file", "read"))):
    try:
        url = await service.get_image_url(filename)
        return {"filename": filename, "url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/delete/{filename}")
async def delete_image(filename: str,
                       service: MinioService = Depends(get_minio_service),
                       _actor=Depends(require_permission("file", "delete"))):
    try:
        deleted = await service.delete_image(filename)
        return {"deleted": deleted}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

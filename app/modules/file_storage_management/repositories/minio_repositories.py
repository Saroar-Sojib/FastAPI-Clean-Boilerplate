from app.modules.file_storage_management.core.minio_client import (
    minio_client, MINIO_BUCKET)
from io import BytesIO

class MinioRepository:
    async def upload_file(self, file_bytes: bytes, filename: str, content_type: str):
        minio_client.put_object(
            MINIO_BUCKET,
            filename,
            data=BytesIO(file_bytes),
            length=len(file_bytes),
            content_type=content_type
        )
        return filename

    async def delete_file(self, filename: str):
        minio_client.remove_object(MINIO_BUCKET, filename)
        return filename

    async def get_file_url(self, filename: str):
        url = minio_client.presigned_get_object(MINIO_BUCKET, filename)
        return url

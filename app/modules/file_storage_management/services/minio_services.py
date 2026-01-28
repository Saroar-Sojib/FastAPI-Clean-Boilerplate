from app.modules.file_storage_management.repositories.minio_repositories import (
    MinioRepository)
import os
import uuid
import datetime

class MinioService:
    def __init__(self):
        self.repo = MinioRepository()

    async def upload_image(self, file_bytes: bytes, filename: str, content_type: str):
        return await self.repo.upload_file(file_bytes, filename, content_type)

    async def delete_image(self, filename: str):
        return await self.repo.delete_file(filename)

    async def get_image_url(self, filename: str):
        return await self.repo.get_file_url(filename)

    def generate_unique_filename(self, original_name: str) -> str:
        ext = os.path.splitext(original_name)[1]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = uuid.uuid4().hex[:8]
        return f"{timestamp}_{unique_id}{ext}"

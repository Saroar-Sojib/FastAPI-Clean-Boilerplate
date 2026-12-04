"""Object storage access. The MinIO SDK is blocking, so every call runs in a
worker thread instead of stalling the event loop."""
from datetime import timedelta
from io import BytesIO
from urllib.parse import urlsplit

from starlette.concurrency import run_in_threadpool

from app.modules.file_storage_management.core.minio_client import MINIO_BUCKET, minio_client


class MinioRepository:
    bucket = MINIO_BUCKET

    async def upload_file(self, file_bytes: bytes, object_key: str, content_type: str | None):
        await run_in_threadpool(
            minio_client.put_object,
            self.bucket,
            object_key,
            data=BytesIO(file_bytes),
            length=len(file_bytes),
            content_type=content_type or "application/octet-stream",
        )
        return object_key

    async def delete_file(self, object_key: str):
        await run_in_threadpool(minio_client.remove_object, self.bucket, object_key)
        return object_key

    def _signed_path(self, object_key: str, expires: timedelta) -> str:
        """Presigned GET without scheme/host: "/<bucket>/<key>?X-Amz-...".
        The client prefixes the storage base URL."""
        url = urlsplit(minio_client.presigned_get_object(self.bucket, object_key, expires=expires))
        return f"{url.path}?{url.query}"

    async def get_file_path(self, object_key: str, expires: timedelta = timedelta(hours=1)) -> str:
        return await run_in_threadpool(self._signed_path, object_key, expires)

    async def get_file_paths(
        self, object_keys: list[str], expires: timedelta = timedelta(hours=1)
    ) -> list[str]:
        """Sign several keys in one worker-thread hop (for list responses)."""
        return await run_in_threadpool(
            lambda: [self._signed_path(key, expires) for key in object_keys]
        )

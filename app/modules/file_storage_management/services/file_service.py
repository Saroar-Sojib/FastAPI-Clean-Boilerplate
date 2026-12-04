"""Uploads, lookups and deletes, scoped by ownership.

A user acts on their own files. Holders of ``file:manage`` act on anyone's.
"""
import hashlib
import logging
import os
import uuid
from datetime import timedelta

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.file_storage_management.models.file_object import FileObject
from app.modules.file_storage_management.repositories.file_object_repository import (
    FileObjectRepository,
)
from app.modules.file_storage_management.repositories.minio_repositories import MinioRepository
from app.modules.file_storage_management.schemas.file_schema import (
    FILE_URL_EXPIRES_SECONDS,
    FileResponse,
)
from app.modules.rbac.dependencies import user_can
from app.modules.users.models.user import User

logger = logging.getLogger(__name__)

_CHUNK = 1024 * 1024
_URL_TTL = timedelta(seconds=FILE_URL_EXPIRES_SECONDS)


class FileService:
    def __init__(self, db: AsyncSession, redis=None):
        self.db = db
        self.redis = redis
        self.repo = FileObjectRepository(db)
        self.storage = MinioRepository()

    async def _can_manage(self, actor: User) -> bool:
        return await user_can(self.db, self.redis, actor.id, "file", "manage")

    async def _to_responses(self, objs: list[FileObject]) -> list[FileResponse]:
        paths = await self.storage.get_file_paths([o.object_key for o in objs], _URL_TTL)
        return [
            FileResponse(
                id=o.id,
                owner_id=o.owner_id,
                original_name=o.original_name,
                content_type=o.content_type,
                size=o.size,
                checksum_sha256=o.checksum_sha256,
                create_date=o.create_date,
                file_path=path,
            )
            for o, path in zip(objs, paths)
        ]

    async def _to_response(self, obj: FileObject) -> FileResponse:
        return (await self._to_responses([obj]))[0]

    async def _get_for(self, file_id: int, actor: User) -> FileObject:
        """404 (not 403) for someone else's file, so ids can't be probed."""
        obj = await self.repo.get_by_id(file_id)
        if obj is None or (obj.owner_id != actor.id and not await self._can_manage(actor)):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "File not found")
        return obj

    @staticmethod
    async def _read_limited(upload: UploadFile) -> bytes:
        limit = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        data = bytearray()
        while chunk := await upload.read(_CHUNK):
            data.extend(chunk)
            if len(data) > limit:
                raise HTTPException(
                    status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB",
                )
        if not data:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "File is empty")
        return bytes(data)

    async def upload(self, upload: UploadFile, actor: User) -> FileResponse:
        content = await self._read_limited(upload)
        original_name = os.path.basename(upload.filename or "file")[:255]
        ext = os.path.splitext(original_name)[1][:16].lower()
        object_key = f"u{actor.id}/{uuid.uuid4().hex}{ext}"

        await self.storage.upload_file(content, object_key, upload.content_type)
        try:
            obj = await self.repo.create(
                owner_id=actor.id,
                bucket=self.storage.bucket,
                object_key=object_key,
                original_name=original_name,
                content_type=upload.content_type,
                size=len(content),
                checksum_sha256=hashlib.sha256(content).hexdigest(),
            )
        except Exception:
            # Don't leave an object in the bucket that no row points at.
            await self.db.rollback()
            await self.storage.delete_file(object_key)
            raise
        return await self._to_response(obj)

    async def list(self, actor: User, all_owners: bool, page: int, page_size: int) -> dict:
        if all_owners and not await self._can_manage(actor):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission denied: file:manage")
        owner_id = None if all_owners else actor.id
        skip = (page - 1) * page_size
        return {
            "data": await self._to_responses(await self.repo.list(owner_id, skip, page_size)),
            "page": page,
            "page_size": page_size,
            "total": await self.repo.count(owner_id),
        }

    async def get(self, file_id: int, actor: User) -> FileResponse:
        return await self._to_response(await self._get_for(file_id, actor))

    async def download_path(self, file_id: int, actor: User) -> str:
        obj = await self._get_for(file_id, actor)
        return await self.storage.get_file_path(obj.object_key, _URL_TTL)

    async def delete(self, file_id: int, actor: User) -> None:
        obj = await self._get_for(file_id, actor)
        await self.repo.soft_delete(obj)
        try:
            await self.storage.delete_file(obj.object_key)
        except Exception:
            # The row is already gone from the API; the object can be swept later.
            logger.exception("Could not remove object %s from storage", obj.object_key)

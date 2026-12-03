from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.file_storage_management.models.file_object import FileObject


class FileObjectRepository:
    """Data access for ``file_objects``. Soft-deleted rows are always excluded."""

    def __init__(self, db: AsyncSession):
        self.db = db

    def _alive(self):
        return select(FileObject).where(FileObject.deleted_at.is_(None))

    async def get_by_id(self, file_id: int) -> FileObject | None:
        result = await self.db.execute(self._alive().where(FileObject.id == file_id))
        return result.scalar_one_or_none()

    async def list(
        self, owner_id: int | None, skip: int = 0, limit: int = 20
    ) -> list[FileObject]:
        """``owner_id=None`` lists every owner's files."""
        query = self._alive()
        if owner_id is not None:
            query = query.where(FileObject.owner_id == owner_id)
        result = await self.db.execute(
            query.order_by(FileObject.id.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def count(self, owner_id: int | None) -> int:
        query = select(func.count(FileObject.id)).where(FileObject.deleted_at.is_(None))
        if owner_id is not None:
            query = query.where(FileObject.owner_id == owner_id)
        return (await self.db.execute(query)).scalar_one()

    async def create(self, **values) -> FileObject:
        obj = FileObject(**values)
        self.db.add(obj)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def soft_delete(self, obj: FileObject) -> None:
        obj.is_active = False
        obj.deleted_at = datetime.utcnow()
        await self.db.commit()

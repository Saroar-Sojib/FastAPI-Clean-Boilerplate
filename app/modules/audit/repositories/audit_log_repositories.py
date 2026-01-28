from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.audit.models.audit_log import AuditLog
from sqlalchemy import select
from sqlalchemy.orm import selectinload

class AuditLogRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_record(self, table_name: str, record_id: int, skip=0, limit=10):
        record = (
            select(AuditLog)
            .options(selectinload(AuditLog.user))
            .where(AuditLog.table_name == table_name)
            .where(AuditLog.record_id == record_id)
            .order_by(AuditLog.id.desc())
            .offset(skip).limit(limit)
        )
        result = await self.db.execute(record)
        return result.scalars().all()

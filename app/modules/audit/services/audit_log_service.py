from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.audit.repositories.audit_log_repositories import AuditLogRepository

class AuditLogService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = AuditLogRepository(db)

    async def get_record_audit(self, table_name: str, record_id: int, skip=0, limit=10) -> List[dict]:
        logs = await self.repo.get_by_record(table_name, record_id,skip, limit)
        return [
            {
                "user_id": log.user_id,
                "user_name": log.user.username if log.user else None,
                "action": log.action,
                "old_data": log.old_data,
                "new_data": log.new_data,
                "created_at": log.created_at.isoformat(),
            }
            for log in logs
        ]

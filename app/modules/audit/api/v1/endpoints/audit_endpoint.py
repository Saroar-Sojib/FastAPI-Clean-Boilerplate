# app/api/audit.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database import get_db
from app.modules.audit.services.audit_log_service import AuditLogService

router = APIRouter(prefix="/audit", tags=["Audit Logs"])

def get_audit_log_service(db: AsyncSession = Depends(get_db)) -> AuditLogService:
    return AuditLogService(db)

@router.get("/record/{table_name}/{record_id}")
async def get_record_audit(
    table_name: str,
    record_id: int,
    skip: int = 0,
    limit: int = 10,
    service: AuditLogService = Depends(get_audit_log_service)
):
    return await service.get_record_audit(table_name, record_id,skip, limit)

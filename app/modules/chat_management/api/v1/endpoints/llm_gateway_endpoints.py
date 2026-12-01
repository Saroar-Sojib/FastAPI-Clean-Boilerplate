from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database import get_db
from app.modules.chat_management.schemas.llm_request_schema import LLMRequestSchema
from app.modules.chat_management.services.llm_request_service import LLMRequestService
from app.modules.rbac.dependencies import require_permission

router = APIRouter(prefix="/api/v1", tags=["LLM Gateway"])

def get_llm_request_service(db: AsyncSession = Depends(get_db)) -> LLMRequestService:
    return LLMRequestService(db)

@router.post("/generate")
async def llm_generate(
    payload: LLMRequestSchema,
    x_api_key: str = Header(...),
    service: LLMRequestService = Depends(get_llm_request_service),
    _actor=Depends(require_permission("chat", "create")),
):
    return await service.process_llm_request(payload,x_api_key)

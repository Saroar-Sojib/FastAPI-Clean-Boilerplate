from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database import get_db
from app.modules.chat_management.services.chat_service import ChatRequestService
from app.modules.chat_management.schemas.chat_message_schema import ChatMessageResponse
from app.modules.rbac.dependencies import require_permission
from typing import List

router = APIRouter(prefix="/api/v1", tags=["Chat Messages"])

def get_chat_service(db: AsyncSession = Depends(get_db)) -> ChatRequestService:
    return ChatRequestService(db)

@router.get("/get-message",response_model=List[ChatMessageResponse])
async def get_chat_message(
    session_id: int,
    x_api_key: str = Header(...),
    service: ChatRequestService = Depends(get_chat_service),
    _actor=Depends(require_permission("chat", "read")),
):
    return await service.get_message_by_session_id(x_api_key,session_id)

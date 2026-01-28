from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.clients.repositories.client_repositories import ClientRepository
from app.modules.clients.repositories.external_user_repositories import ExternalUserRepository
from app.modules.chat_management.repositories.chat_session_repository import ChatSessionRepository
from app.modules.chat_management.repositories.chat_message_repository import ChatMessageRepository
from app.modules.chat_management.services.chat_service import ChatService
from app.modules.chat_management.services.llm_gateway import LLMGateway
from app.modules.chat_management.services.rate_limiter import RateLimiter
from app.modules.chat_management.schemas.llm_request_schema import LLMRequestSchema
from app.core.config import settings

redis_url = f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"

class LLMRequestService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.client_repo = ClientRepository(db)
        self.external_user_repo = ExternalUserRepository(db)
        self.chat_service = ChatService(
            ChatSessionRepository(db),
            ChatMessageRepository(db),
        )
        self.rate_limiter = RateLimiter(redis_url)

    async def process_llm_request(self, payload: LLMRequestSchema, x_api_key: str):
        # Authenticate client
        client = await self.client_repo.get_by_api_key_hash(x_api_key)
        if not client or not client.is_active:
            raise HTTPException(status_code=403, detail="Invalid API key")

        # Identify external user
        external_user = None
        if payload.external_user_id:
            external_user = await self.external_user_repo.get_by_id(payload.external_user_id)
            if not external_user:
                raise HTTPException(status_code=404, detail="External user not found")
        elif payload.external_user_email:
            external_user = await self.external_user_repo.get_by_email(
                client.id, payload.external_user_email
            )
            if not external_user:
                external_user = await self.external_user_repo.create(
                    client_id=client.id,
                    email=payload.external_user_email,
                    username=payload.external_user_username,
                )
        # else: anonymous user, external_user = None

        external_user_id = external_user.id if external_user else None

        # Chat session
        if payload.session_id:
            session = await self.chat_service.get_session_by_id(payload.session_id)
            if not session or not session.is_active:
                raise HTTPException(status_code=404, detail="Session not found")
        else:
            session = await self.chat_service.create_session(client.id, external_user_id)

        # Rate limiting
        key = f"{client.id}:{external_user_id or 'anonymous'}:session:{session.id}"
        allowed = await self.rate_limiter.check_limit(key, client.rpm_limit, 60)
        if not allowed:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        # Call LLM
        llm = LLMGateway(client.api_key_hash, self.chat_service)
        response = await llm.call_model(
            session.id,
            payload.message,
            payload.model,
        )

        return {
            "session_id": session.id,
            "external_user_id": external_user_id,
            "response": response,
        }


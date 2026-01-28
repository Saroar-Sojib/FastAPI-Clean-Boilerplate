from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.chat_management.repositories.chat_session_repository import ChatSessionRepository
from app.modules.chat_management.repositories.chat_message_repository import ChatMessageRepository
from app.modules.clients.repositories.client_repositories import ClientRepository
from fastapi import HTTPException

class ChatService:
    def __init__(self, session_repo: ChatSessionRepository, message_repo: ChatMessageRepository):
        self.session_repo = session_repo
        self.message_repo = message_repo

    async def get_session_by_id(self, session_id: int):
        return await self.session_repo.get_by_id(session_id)

    async def create_session(self, client_id: int, external_user_id: int = None):
        return await self.session_repo.create_session(client_id, external_user_id)

    async def add_user_message(self, session_id: int, content: str, message_type: str = "text"):
        return await self.message_repo.add_message(session_id=session_id, role="user", content=content)

    async def add_assistant_message(self, session_id: int, content: str, message_type: str = "text"):
        return await self.message_repo.add_message(session_id=session_id, role="assistant", content=content)

class ChatRequestService:
    def __init__(self, db: AsyncSession):
        self.message_repo = ChatMessageRepository(db)
        self.client_repo = ClientRepository(db)

    async def get_message_by_session_id(self,x_api_key, session_id: int):
        client = await self.client_repo.get_by_api_key_hash(x_api_key)
        if not client:
            raise HTTPException(status_code=403, detail="Invalid API key")
        return await self.message_repo.get_message_by_session_id(session_id)
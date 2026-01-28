from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.modules.chat_management.models.chat_session import ChatSession

class ChatSessionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, session_id: int):
        stmt = select(ChatSession).where(ChatSession.id == session_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_active_sessions(self, client_id: int, external_user_id: int = None):
        stmt = select(ChatSession).where(
            ChatSession.client_id==client_id,
            ChatSession.is_active==True
        )
        if external_user_id:
            stmt = stmt.where(ChatSession.external_user_id==external_user_id)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_session(self, client_id: int, external_user_id: int = None):
        session = ChatSession(client_id=client_id, external_user_id=external_user_id)
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        return session
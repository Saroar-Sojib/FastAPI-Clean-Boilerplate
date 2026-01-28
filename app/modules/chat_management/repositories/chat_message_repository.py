from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.chat_management.models.chat_message import ChatMessage
from sqlalchemy import  select

class ChatMessageRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_message(self, session_id: int, role: str, content: str, tokens: int = 0):
        msg = ChatMessage(session_id=session_id, role=role, content=content, tokens=tokens)
        self.db.add(msg)
        await self.db.commit()
        await self.db.refresh(msg)
        return msg

    async def get_message_by_session_id(self, session_id: int):
        res = await self.db.execute(
            select(ChatMessage).where(ChatMessage.session_id == session_id)
        )
        return res.scalars().all()

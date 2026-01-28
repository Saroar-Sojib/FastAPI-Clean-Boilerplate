from sqlalchemy import Column, Integer, ForeignKey, Boolean, DateTime
from app.modules.clients.models.external_user import ExternalUser # noqa
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from app.infrastructure.mixins import TimestampMixin


class ChatSession(Base, TimestampMixin):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False, index=True)
    external_user_id = Column(Integer, ForeignKey("external_users.id"), nullable=True, index=True)
    started_at = Column(DateTime(timezone=True))
    ended_at = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)

    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")
    external_user = relationship("ExternalUser", back_populates="sessions")
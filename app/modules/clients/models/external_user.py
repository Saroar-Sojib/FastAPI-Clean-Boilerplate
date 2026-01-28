from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from app.infrastructure.mixins import TimestampMixin


class ExternalUser(Base, TimestampMixin):
    __tablename__ = "external_users"

    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    username = Column(String(50), nullable=True)
    email = Column(String(100), nullable=True)
    external_user_metadata = Column(JSON, default=dict)

    client = relationship("Client", back_populates="external_users")
    sessions = relationship("ChatSession", back_populates="external_user")
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String

from app.infrastructure.database import Base


class OneTimeToken(Base):
    """Single-use token sent by email (password reset, email verification).

    Only the SHA-256 of the token is stored; the raw value exists only in the
    email. A token is valid while ``used_at`` is NULL and ``expires_at`` is
    in the future.
    """

    __tablename__ = "one_time_tokens"

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer, ForeignKey("res_users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    purpose = Column(String(30), nullable=False)
    token_hash = Column(String(64), nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

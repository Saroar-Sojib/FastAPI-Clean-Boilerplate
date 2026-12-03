from sqlalchemy import Column, DateTime, Integer, String

from app.infrastructure.database import Base
from app.infrastructure.mixins import SoftDeleteMixin, TimestampMixin


class User(Base, TimestampMixin, SoftDeleteMixin):
    """Identity + profile only. Roles live in ``app.modules.rbac`` (user_role)."""

    __tablename__ = "res_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=True)
    full_name = Column(String(100), nullable=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    # Set when the user follows the link from POST /auth/verify-email/request.
    email_verified_at = Column(DateTime, nullable=True)

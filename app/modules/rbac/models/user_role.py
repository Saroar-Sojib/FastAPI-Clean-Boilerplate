"""User -> role assignment (single tenant: no tenant/company scoping)."""
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer
from sqlalchemy.orm import relationship

from app.infrastructure.database import Base


class UserRole(Base):
    __tablename__ = "user_role"

    user_id = Column(
        Integer, ForeignKey("res_users.id", ondelete="CASCADE"), primary_key=True
    )
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
    granted_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    granted_by = Column(
        Integer, ForeignKey("res_users.id", ondelete="SET NULL"), nullable=True
    )

    role = relationship("Role", lazy="joined")

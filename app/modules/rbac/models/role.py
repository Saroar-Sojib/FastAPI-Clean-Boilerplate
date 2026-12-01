from sqlalchemy import Boolean, Column, Integer, String, text
from sqlalchemy.orm import relationship

from app.infrastructure.database import Base
from app.infrastructure.mixins import SoftDeleteMixin, TimestampMixin
from app.modules.rbac.models.permission import role_permission


class Role(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    # Stable machine identifier (e.g. "super_admin"); code and the resolver
    # reference roles by slug, never by display name.
    slug = Column(String(64), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    description = Column(String(255), nullable=True)
    # Seeded roles: cannot be deleted and their slug cannot change.
    is_system = Column(Boolean, default=False, server_default=text("false"), nullable=False)

    permissions = relationship(
        "Permission", secondary=role_permission, back_populates="roles"
    )

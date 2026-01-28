from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from app.infrastructure.mixins import TimestampMixin


class Tenant(Base, TimestampMixin):
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    slug = Column(String(150), unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True)

    users = relationship(
        "TenantUser",
        back_populates="tenant",
        cascade="all, delete-orphan"
    )

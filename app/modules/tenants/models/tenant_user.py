from sqlalchemy import Column, Integer, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from app.infrastructure.mixins import TimestampMixin
from sqlalchemy import Enum
from app.modules.tenants.enum.tenants_enum import TenantRoleEnum

class TenantUser(Base, TimestampMixin):
    __tablename__ = "tenant_users"
    __table_args__ = (
        UniqueConstraint("tenant_id", "user_id", name="uq_tenant_user"),
    )

    id = Column(Integer, primary_key=True, index=True)

    tenant_id = Column(
        Integer,
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey("res_users.id", ondelete="CASCADE"),
        nullable=False
    )

    role = Column(Enum(TenantRoleEnum), nullable=False)

    tenant = relationship("Tenant", back_populates="users")
    user = relationship("User", back_populates="tenants")

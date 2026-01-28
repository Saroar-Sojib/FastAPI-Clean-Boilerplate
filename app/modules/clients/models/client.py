from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime,
    JSON, ForeignKey, Float
)
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from app.infrastructure.mixins import TimestampMixin


class Client(Base, TimestampMixin):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True)

    # Ownership
    user_id = Column(
        Integer,
        ForeignKey("res_users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )

    # Company
    company_name = Column(String(120), nullable=False)
    company_email = Column(String(120), nullable=False)
    company_website = Column(String(255))

    # API Auth
    api_key_hash = Column(String(128), nullable=False, unique=True, index=True)
    api_key_last_rotated_at = Column(DateTime(timezone=True))
    allowed_ips = Column(JSON)
    allowed_domains = Column(JSON)

    # Rate Limits
    rpm_limit = Column(Integer, default=60)
    rph_limit = Column(Integer, default=1000)
    rpd_limit = Column(Integer, default=20000)
    max_concurrent_requests = Column(Integer, default=5)

    # LLM Controls
    max_tokens_per_request = Column(Integer, default=4096)
    streaming_enabled = Column(Boolean, default=True)
    memory_enabled = Column(Boolean, default=True)

    # Billing
    plan_type = Column(String(50), default="starter")
    billing_cycle = Column(String(20), default="monthly")
    monthly_price = Column(Float, default=0)
    trial_ends_at = Column(DateTime(timezone=True))
    subscription_status = Column(String(50), default="inactive")
    stripe_customer_id = Column(String(100))
    stripe_subscription_id = Column(String(100))

    # Status
    is_active = Column(Boolean, default=True, index=True)
    is_verified = Column(Boolean, default=False)
    is_suspended = Column(Boolean, default=False)
    suspension_reason = Column(String(255))

    # Analytics
    last_request_at = Column(DateTime(timezone=True))
    total_requests = Column(Integer, default=0)
    total_tokens_used = Column(Integer, default=0)

    # Meta
    client_metadata = Column(JSON, default=dict)
    external_users = relationship("ExternalUser", back_populates="client")


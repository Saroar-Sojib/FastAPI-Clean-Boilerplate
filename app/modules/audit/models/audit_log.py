from datetime import datetime
from sqlalchemy import Column, BigInteger, String, JSON, DateTime, Integer, ForeignKey
from app.infrastructure.database import Base
from sqlalchemy.orm import relationship

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(BigInteger, primary_key=True)
    user_id = Column(Integer, ForeignKey("res_users.id"), nullable=True, index=True)
    action = Column(String(20))           # CREATE / UPDATE / DELETE
    table_name = Column(String(50), index=True)
    record_id = Column(Integer, index=True)
    old_data = Column(JSON, nullable=True)
    new_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", lazy="joined")

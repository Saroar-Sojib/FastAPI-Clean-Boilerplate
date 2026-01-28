# app/infrastructure/mixins.py
from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, ForeignKey

class TimestampMixin:
    create_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    write_date = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )
    create_uid = Column(Integer, ForeignKey("res_users.id"), nullable=True)
    write_uid = Column(Integer, ForeignKey("res_users.id"), nullable=True)

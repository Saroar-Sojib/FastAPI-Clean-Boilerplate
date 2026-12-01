# app/infrastructure/mixins.py
from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Integer, ForeignKey, text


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


class SoftDeleteMixin:
    """Activation flag + soft delete.

    ``is_active = False`` means disabled but kept (can be re-enabled).
    ``deleted_at`` set means soft-deleted; repositories filter these out.
    """

    is_active = Column(
        Boolean, default=True, server_default=text("true"), nullable=False
    )
    deleted_at = Column(DateTime, nullable=True, index=True)

from sqlalchemy import event, inspect
from app.modules.audit.models.audit_log import AuditLog
from app.core.user_context import current_user_id
from app.infrastructure.database import Base
from datetime import datetime, date

# Tables to exclude from audit logging
EXCLUDE_TABLES = {"res_users","audit_logs","chat_messages"}


def _serialize(obj):
    """Serialize a SQLAlchemy model instance to a dict, handling datetime objects."""
    def serialize_value(value):
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        return value

    return {c.key: serialize_value(getattr(obj, c.key)) for c in inspect(obj).mapper.column_attrs}

def _serialize_dict(d: dict):
    """Convert dict values to JSON-serializable format."""
    def serialize_value(value):
        if isinstance(value, (datetime, date)):
            return value.isoformat()
        return value
    return {k: serialize_value(v) for k, v in d.items()}

def _insert_audit_log(connection, **values):
    """Insert an audit log record using the given connection."""
    connection.execute(AuditLog.__table__.insert().values(**values))


# ----------------- INSERT -----------------
@event.listens_for(Base, "after_insert", propagate=True)
def after_insert(mapper, connection, target):
    """Audit log after a record is inserted."""
    if hasattr(target, "__tablename__") and target.__tablename__ not in EXCLUDE_TABLES:
        _insert_audit_log(
            connection,
            user_id=current_user_id.get(),
            action="CREATE",
            table_name=target.__tablename__,
            record_id=getattr(target, "id"),
            old_data=None,
            new_data=_serialize(target),
        )

# ----------------- UPDATE -----------------
@event.listens_for(Base, "after_update", propagate=True)
def after_update(mapper, connection, target):
    """Audit log after a record is updated."""
    if hasattr(target, "__tablename__") and target.__tablename__ not in EXCLUDE_TABLES:
        state = inspect(target)
        old, new = {}, {}
        for attr in state.attrs:
            if attr.history.has_changes():
                old[attr.key] = attr.history.deleted[0] if attr.history.deleted else None
                new[attr.key] = attr.history.added[0] if attr.history.added else None
        if old:  # Only log if there were actual changes
            _insert_audit_log(
                connection,
                user_id=current_user_id.get(),
                action="UPDATE",
                table_name=target.__tablename__,
                record_id=getattr(target, "id"),
                old_data=_serialize_dict(old),
                new_data=_serialize_dict(new),
            )


# ----------------- DELETE -----------------
@event.listens_for(Base, "after_delete", propagate=True)
def after_delete(mapper, connection, target):
    """Audit log after a record is deleted."""
    if hasattr(target, "__tablename__") and target.__tablename__ not in EXCLUDE_TABLES:
        _insert_audit_log(
            connection,
            user_id=current_user_id.get(),
            action="DELETE",
            table_name=target.__tablename__,
            record_id=getattr(target, "id"),
            old_data=_serialize(target),
            new_data=None,
        )

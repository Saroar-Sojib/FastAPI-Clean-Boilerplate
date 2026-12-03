from sqlalchemy import event, inspect
from app.modules.audit.models.audit_log import AuditLog
from app.core.user_context import current_user_id
from app.infrastructure.database import Base
from sqlalchemy.orm import RelationshipProperty
from datetime import datetime, date, time
from decimal import Decimal
from enum import Enum
from uuid import UUID

# Tables to exclude from audit logging
# one_time_tokens: token hashes have no business in the audit trail.
EXCLUDE_TABLES = {"res_users", "audit_logs", "one_time_tokens"}


def _serialize_value(value):
    """Convert any value into something JSON-serializable."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Base):
        # Related ORM object -> store its primary key
        return getattr(value, "id", str(value))
    if isinstance(value, dict):
        return {str(k): _serialize_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_serialize_value(v) for v in value]
    return str(value)


def _serialize(obj):
    """Serialize a SQLAlchemy model instance's columns to a dict."""
    return {c.key: _serialize_value(getattr(obj, c.key)) for c in inspect(obj).mapper.column_attrs}


def _serialize_dict(d: dict):
    """Convert dict values to JSON-serializable format."""
    return {k: _serialize_value(v) for k, v in d.items()}

def _record_id(target):
    """Single-column integer PK, else None (composite keys such as user_role
    have no ``id``; their key columns are still in old_data/new_data)."""
    pk = inspect(target).mapper.primary_key
    if len(pk) != 1:
        return None
    value = getattr(target, pk[0].key, None)
    return value if isinstance(value, int) else None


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
            record_id=_record_id(target),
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
            hist = attr.history
            if not hist.has_changes():
                continue
            prop = mapper.attrs.get(attr.key)
            if isinstance(prop, RelationshipProperty) and prop.uselist:
                # Collection (e.g. many-to-many): log full before/after lists
                unchanged = list(hist.unchanged or [])
                old[attr.key] = unchanged + list(hist.deleted or [])
                new[attr.key] = unchanged + list(hist.added or [])
            else:
                old[attr.key] = hist.deleted[0] if hist.deleted else None
                new[attr.key] = hist.added[0] if hist.added else None
        if old:  # Only log if there were actual changes
            _insert_audit_log(
                connection,
                user_id=current_user_id.get(),
                action="UPDATE",
                table_name=target.__tablename__,
                record_id=_record_id(target),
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
            record_id=_record_id(target),
            old_data=_serialize(target),
            new_data=None,
        )

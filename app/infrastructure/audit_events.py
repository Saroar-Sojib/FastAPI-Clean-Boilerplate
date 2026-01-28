from sqlalchemy import event
from sqlalchemy.orm import Mapper
from app.core.user_context import current_user_id
from app.infrastructure.database import Base

@event.listens_for(Base, "before_insert", propagate=True)
def before_insert(mapper: Mapper, connection, target):
    if hasattr(target, "create_uid"):
        uid = current_user_id.get()
        if uid:
            target.create_uid = uid
            target.write_uid = uid

@event.listens_for(Base, "before_update", propagate=True)
def before_update(mapper: Mapper, connection, target):
    if hasattr(target, "write_uid"):
        uid = current_user_id.get()
        if uid:
            target.write_uid = uid

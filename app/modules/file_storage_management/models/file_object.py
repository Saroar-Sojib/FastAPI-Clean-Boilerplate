from sqlalchemy import BigInteger, Column, ForeignKey, Integer, String

from app.infrastructure.database import Base
from app.infrastructure.mixins import SoftDeleteMixin, TimestampMixin


class FileObject(Base, TimestampMixin, SoftDeleteMixin):
    """Metadata for an object stored in MinIO. The bytes live in the bucket;
    this row records who owns them and is what the API looks up by id."""

    __tablename__ = "file_objects"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(
        Integer, ForeignKey("res_users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    bucket = Column(String(63), nullable=False)
    object_key = Column(String(255), nullable=False, unique=True)
    original_name = Column(String(255), nullable=False)
    content_type = Column(String(127), nullable=True)
    size = Column(BigInteger, nullable=False)
    checksum_sha256 = Column(String(64), nullable=False)

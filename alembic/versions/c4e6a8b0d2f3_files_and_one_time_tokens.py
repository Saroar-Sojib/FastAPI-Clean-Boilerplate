"""file objects, one-time tokens, email verification

* ``file_objects``: owner + metadata for every object uploaded to MinIO.
  Objects uploaded through the old ``/minio`` endpoints have no row and are
  not reachable through the new ``/files`` API.
* ``one_time_tokens``: hashed single-use tokens for password reset and email
  verification.
* ``res_users.email_verified_at``.

After upgrading, run ``python -m scripts.seed_rbac`` to add ``file:manage``
and the ``user`` role's ``file:delete`` grant.

Revision ID: c4e6a8b0d2f3
Revises: b7d2f4a6c8e1
Create Date: 2026-12-03 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4e6a8b0d2f3"
down_revision: Union[str, Sequence[str], None] = "b7d2f4a6c8e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("res_users", sa.Column("email_verified_at", sa.DateTime(), nullable=True))

    op.create_table(
        "file_objects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "owner_id",
            sa.Integer(),
            sa.ForeignKey("res_users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("bucket", sa.String(63), nullable=False),
        sa.Column("object_key", sa.String(255), nullable=False),
        sa.Column("original_name", sa.String(255), nullable=False),
        sa.Column("content_type", sa.String(127), nullable=True),
        sa.Column("size", sa.BigInteger(), nullable=False),
        sa.Column("checksum_sha256", sa.String(64), nullable=False),
        sa.Column("create_date", sa.DateTime(), nullable=False),
        sa.Column("write_date", sa.DateTime(), nullable=False),
        sa.Column("create_uid", sa.Integer(), sa.ForeignKey("res_users.id"), nullable=True),
        sa.Column("write_uid", sa.Integer(), sa.ForeignKey("res_users.id"), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("object_key"),
    )
    op.create_index("ix_file_objects_id", "file_objects", ["id"])
    op.create_index("ix_file_objects_owner_id", "file_objects", ["owner_id"])
    op.create_index("ix_file_objects_deleted_at", "file_objects", ["deleted_at"])

    op.create_table(
        "one_time_tokens",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("res_users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("purpose", sa.String(30), nullable=False),
        sa.Column("token_hash", sa.String(64), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_one_time_tokens_user_id", "one_time_tokens", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_one_time_tokens_user_id", table_name="one_time_tokens")
    op.drop_table("one_time_tokens")
    op.drop_index("ix_file_objects_deleted_at", table_name="file_objects")
    op.drop_index("ix_file_objects_owner_id", table_name="file_objects")
    op.drop_index("ix_file_objects_id", table_name="file_objects")
    op.drop_table("file_objects")
    op.drop_column("res_users", "email_verified_at")
    op.execute("DELETE FROM permissions WHERE resource = 'file' AND action = 'manage'")

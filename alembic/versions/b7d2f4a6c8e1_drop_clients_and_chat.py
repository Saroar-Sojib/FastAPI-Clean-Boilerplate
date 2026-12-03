"""drop clients and chat management

The clients (API keys, billing) and chat_management (LLM gateway) modules
were product-specific, not boilerplate. They now live on the
``example/llm-saas`` branch.

Drops their tables and the ``client:*`` / ``chat:*`` permissions (grants go
with them via ON DELETE CASCADE). Downgrade recreates empty tables; re-run
``python -m scripts.seed_rbac`` on that branch to restore the permissions.

Revision ID: b7d2f4a6c8e1
Revises: a1c3e5f7b9d2
Create Date: 2026-12-03 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b7d2f4a6c8e1"
down_revision: Union[str, Sequence[str], None] = "a1c3e5f7b9d2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index("ix_chat_messages_session_id", table_name="chat_messages")
    op.drop_table("chat_messages")
    op.drop_index("ix_chat_sessions_external_user_id", table_name="chat_sessions")
    op.drop_index("ix_chat_sessions_client_id", table_name="chat_sessions")
    op.drop_table("chat_sessions")
    op.drop_table("external_users")
    op.drop_index("ix_clients_user_id", table_name="clients")
    op.drop_index("ix_clients_is_active", table_name="clients")
    op.drop_index("ix_clients_api_key_hash", table_name="clients")
    op.drop_table("clients")

    op.execute("DELETE FROM permissions WHERE resource IN ('client', 'chat')")


def _audit_columns() -> list:
    return [
        sa.Column("create_date", sa.DateTime(), nullable=False),
        sa.Column("write_date", sa.DateTime(), nullable=False),
        sa.Column("create_uid", sa.Integer(), sa.ForeignKey("res_users.id"), nullable=True),
        sa.Column("write_uid", sa.Integer(), sa.ForeignKey("res_users.id"), nullable=True),
    ]


def downgrade() -> None:
    op.create_table(
        "clients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("res_users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("company_name", sa.String(length=120), nullable=False),
        sa.Column("company_email", sa.String(length=120), nullable=False),
        sa.Column("company_website", sa.String(length=255), nullable=True),
        sa.Column("api_key_hash", sa.String(length=128), nullable=False),
        sa.Column("api_key_last_rotated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("allowed_ips", sa.JSON(), nullable=True),
        sa.Column("allowed_domains", sa.JSON(), nullable=True),
        sa.Column("rpm_limit", sa.Integer(), nullable=True),
        sa.Column("rph_limit", sa.Integer(), nullable=True),
        sa.Column("rpd_limit", sa.Integer(), nullable=True),
        sa.Column("max_concurrent_requests", sa.Integer(), nullable=True),
        sa.Column("max_tokens_per_request", sa.Integer(), nullable=True),
        sa.Column("streaming_enabled", sa.Boolean(), nullable=True),
        sa.Column("memory_enabled", sa.Boolean(), nullable=True),
        sa.Column("plan_type", sa.String(length=50), nullable=True),
        sa.Column("billing_cycle", sa.String(length=20), nullable=True),
        sa.Column("monthly_price", sa.Float(), nullable=True),
        sa.Column("trial_ends_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("subscription_status", sa.String(length=50), nullable=True),
        sa.Column("stripe_customer_id", sa.String(length=100), nullable=True),
        sa.Column("stripe_subscription_id", sa.String(length=100), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column("is_verified", sa.Boolean(), nullable=True),
        sa.Column("is_suspended", sa.Boolean(), nullable=True),
        sa.Column("suspension_reason", sa.String(length=255), nullable=True),
        sa.Column("last_request_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("total_requests", sa.Integer(), nullable=True),
        sa.Column("total_tokens_used", sa.Integer(), nullable=True),
        sa.Column("client_metadata", sa.JSON(), nullable=True),
        *_audit_columns(),
    )
    op.create_index("ix_clients_api_key_hash", "clients", ["api_key_hash"], unique=True)
    op.create_index("ix_clients_is_active", "clients", ["is_active"], unique=False)
    op.create_index("ix_clients_user_id", "clients", ["user_id"], unique=True)

    op.create_table(
        "external_users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("client_id", sa.Integer(), sa.ForeignKey("clients.id"), nullable=False),
        sa.Column("username", sa.String(length=50), nullable=True),
        sa.Column("email", sa.String(length=100), nullable=True),
        sa.Column("external_user_metadata", sa.JSON(), nullable=True),
        *_audit_columns(),
    )

    op.create_table(
        "chat_sessions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("client_id", sa.Integer(), sa.ForeignKey("clients.id"), nullable=False),
        sa.Column(
            "external_user_id", sa.Integer(), sa.ForeignKey("external_users.id"), nullable=True
        ),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        *_audit_columns(),
    )
    op.create_index("ix_chat_sessions_client_id", "chat_sessions", ["client_id"], unique=False)
    op.create_index(
        "ix_chat_sessions_external_user_id", "chat_sessions", ["external_user_id"], unique=False
    )

    op.create_table(
        "chat_messages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "session_id", sa.Integer(), sa.ForeignKey("chat_sessions.id"), nullable=False
        ),
        sa.Column("role", sa.String(length=20), nullable=True),
        sa.Column("content", sa.Text(), nullable=True),
        sa.Column("tokens", sa.Integer(), nullable=True),
        *_audit_columns(),
    )
    op.create_index(
        "ix_chat_messages_session_id", "chat_messages", ["session_id"], unique=False
    )

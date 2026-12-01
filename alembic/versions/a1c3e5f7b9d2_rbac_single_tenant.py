"""rbac single tenant

(resource, action) permissions, role slugs, soft delete, user_role audit
columns; drops token_blacklist (revocation moved to Redis).

Role / permission / assignment DATA IS RESET by this migration. Re-seed after
upgrading:

    python -m scripts.seed_rbac
    python -m scripts.bootstrap_super_admin you@example.com

Revision ID: a1c3e5f7b9d2
Revises: 948778f5e71e
Create Date: 2026-12-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1c3e5f7b9d2"
down_revision: Union[str, Sequence[str], None] = "948778f5e71e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _audit_columns() -> list:
    return [
        sa.Column("create_date", sa.DateTime(), nullable=False),
        sa.Column("write_date", sa.DateTime(), nullable=False),
        sa.Column("create_uid", sa.Integer(), sa.ForeignKey("res_users.id"), nullable=True),
        sa.Column("write_uid", sa.Integer(), sa.ForeignKey("res_users.id"), nullable=True),
    ]


def _soft_delete_columns() -> list:
    return [
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    ]


def upgrade() -> None:
    # --- old RBAC + token blacklist ---------------------------------------
    op.drop_table("user_role")
    op.drop_table("role_permission")
    op.drop_index("ix_roles_id", table_name="roles")
    op.drop_table("roles")
    op.drop_index("ix_permissions_id", table_name="permissions")
    op.drop_table("permissions")
    op.drop_index("ix_token_blacklist_jti", table_name="token_blacklist")
    op.drop_index("ix_token_blacklist_id", table_name="token_blacklist")
    op.drop_table("token_blacklist")

    # --- res_users: soft delete -------------------------------------------
    op.execute("UPDATE res_users SET is_active = true WHERE is_active IS NULL")
    op.alter_column(
        "res_users",
        "is_active",
        existing_type=sa.Boolean(),
        nullable=False,
        server_default=sa.text("true"),
    )
    op.add_column("res_users", sa.Column("deleted_at", sa.DateTime(), nullable=True))
    op.create_index("ix_res_users_deleted_at", "res_users", ["deleted_at"])

    # --- new RBAC ----------------------------------------------------------
    op.create_table(
        "permissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resource", sa.String(100), nullable=False),
        sa.Column("action", sa.String(50), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.String(255), nullable=True),
        *_audit_columns(),
        *_soft_delete_columns(),
        sa.UniqueConstraint("resource", "action", name="uq_permissions_resource_action"),
    )
    op.create_index("ix_permissions_id", "permissions", ["id"])
    op.create_index("ix_permissions_deleted_at", "permissions", ["deleted_at"])

    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(64), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("is_system", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        *_audit_columns(),
        *_soft_delete_columns(),
    )
    op.create_index("ix_roles_id", "roles", ["id"])
    op.create_index("ix_roles_slug", "roles", ["slug"], unique=True)
    op.create_index("ix_roles_deleted_at", "roles", ["deleted_at"])

    op.create_table(
        "role_permission",
        sa.Column(
            "role_id",
            sa.Integer(),
            sa.ForeignKey("roles.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "permission_id",
            sa.Integer(),
            sa.ForeignKey("permissions.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )

    op.create_table(
        "user_role",
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("res_users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "role_id",
            sa.Integer(),
            sa.ForeignKey("roles.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("granted_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column(
            "granted_by",
            sa.Integer(),
            sa.ForeignKey("res_users.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )


def downgrade() -> None:
    # Restores the old schema shape; role/permission data is not restored.
    op.drop_table("user_role")
    op.drop_table("role_permission")
    op.drop_index("ix_roles_deleted_at", table_name="roles")
    op.drop_index("ix_roles_slug", table_name="roles")
    op.drop_index("ix_roles_id", table_name="roles")
    op.drop_table("roles")
    op.drop_index("ix_permissions_deleted_at", table_name="permissions")
    op.drop_index("ix_permissions_id", table_name="permissions")
    op.drop_table("permissions")

    op.drop_index("ix_res_users_deleted_at", table_name="res_users")
    op.drop_column("res_users", "deleted_at")
    op.alter_column(
        "res_users", "is_active", existing_type=sa.Boolean(), nullable=True, server_default=None
    )

    op.create_table(
        "permissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(50), nullable=False, unique=True),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        *_audit_columns(),
    )
    op.create_index("ix_permissions_id", "permissions", ["id"])
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(50), nullable=False, unique=True),
        sa.Column("description", sa.String(255), nullable=True),
        *_audit_columns(),
    )
    op.create_index("ix_roles_id", "roles", ["id"])
    op.create_table(
        "role_permission",
        sa.Column("role_id", sa.Integer(), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("permission_id", sa.Integer(), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_table(
        "user_role",
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("res_users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("role_id", sa.Integer(), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_table(
        "token_blacklist",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("jti", sa.String(255), nullable=False),
        sa.Column("token_type", sa.String(10), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("res_users.id"), nullable=True),
    )
    op.create_index("ix_token_blacklist_id", "token_blacklist", ["id"])
    op.create_index("ix_token_blacklist_jti", "token_blacklist", ["jti"], unique=True)

"""Add user accounts, login sessions, and group owners."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    tables = set(inspect(bind).get_table_names())

    if "users" not in tables:
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("username", sa.String(length=32), nullable=False, unique=True),
            sa.Column("password_hash", sa.String(length=255), nullable=False),
        )
    if "auth_sessions" not in tables:
        op.create_table(
            "auth_sessions",
            sa.Column("token_hash", sa.String(length=64), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
            sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"])
        op.create_index("ix_auth_sessions_expires_at", "auth_sessions", ["expires_at"])

    group_columns = {column["name"] for column in inspect(bind).get_columns("groups")}
    if "owner_id" not in group_columns:
        with op.batch_alter_table("groups") as batch_op:
            batch_op.add_column(
                sa.Column(
                    "owner_id",
                    sa.Integer(),
                    sa.ForeignKey("users.id", name="fk_groups_owner_id_users"),
                    nullable=True,
                )
            )
    group_indexes = {index["name"] for index in inspect(bind).get_indexes("groups")}
    if "ix_groups_owner_id" not in group_indexes:
        op.create_index("ix_groups_owner_id", "groups", ["owner_id"])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    tables = set(inspector.get_table_names())

    if "groups" in tables:
        columns = {column["name"] for column in inspector.get_columns("groups")}
        if "owner_id" in columns:
            indexes = {index["name"] for index in inspector.get_indexes("groups")}
            if "ix_groups_owner_id" in indexes:
                op.drop_index("ix_groups_owner_id", table_name="groups")
            op.drop_column("groups", "owner_id")
    if "auth_sessions" in tables:
        op.drop_table("auth_sessions")
    if "users" in tables:
        op.drop_table("users")

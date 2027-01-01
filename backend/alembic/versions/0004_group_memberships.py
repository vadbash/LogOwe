"""Add group collaborators."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    if "group_memberships" in set(inspect(op.get_bind()).get_table_names()):
        return
    op.create_table(
        "group_memberships",
        sa.Column(
            "group_id",
            sa.Integer(),
            sa.ForeignKey("groups.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "user_id",
            sa.Integer(),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
    )


def downgrade() -> None:
    if "group_memberships" in set(inspect(op.get_bind()).get_table_names()):
        op.drop_table("group_memberships")

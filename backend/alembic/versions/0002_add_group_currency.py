"""Add a currency to groups."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = {column["name"] for column in inspect(op.get_bind()).get_columns("groups")}
    if "currency" not in columns:
        op.add_column(
            "groups",
            sa.Column(
                "currency",
                sa.String(length=3),
                nullable=False,
                server_default="USD",
            ),
        )


def downgrade() -> None:
    columns = {column["name"] for column in inspect(op.get_bind()).get_columns("groups")}
    if "currency" in columns:
        op.drop_column("groups", "currency")

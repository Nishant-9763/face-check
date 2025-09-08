"""add identification log table

Revision ID: f281bdce59c4
Revises: b423cd5d1a89
Create Date: 2025-09-08 17:32:17.427853
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "f281bdce59c4"
down_revision: Union[str, Sequence[str], None] = "b423cd5d1a89"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema: create identification_logs table"""
    op.create_table(
        "identification_logs",
        sa.Column("id", sa.Integer, primary_key=True, index=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("name", sa.String, nullable=True),
        sa.Column("distance", sa.Float, nullable=True),
        sa.Column("identified_at", sa.DateTime, server_default=sa.text("NOW()"), nullable=True),
    )

    # add index for fast lookup by id (optional but matches model's index=True)
    op.create_index("ix_identification_logs_id", "identification_logs", ["id"])


def downgrade() -> None:
    """Downgrade schema: drop identification_logs table"""
    op.drop_index("ix_identification_logs_id", table_name="identification_logs")
    op.drop_table("identification_logs")

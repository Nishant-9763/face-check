"""add user_faces table

Revision ID: 340a5f4039e3
Revises: cd2d823d38b3
Create Date: 2025-08-24 12:00:53.716242

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '340a5f4039e3'
down_revision: Union[str, Sequence[str], None] = 'cd2d823d38b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_faces",
        sa.Column("id", sa.BigInteger(), primary_key=True, index=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="CASCADE"), index=True),
        sa.Column("embedding", sa.dialects.postgresql.VECTOR(dim=512), nullable=False),
        sa.Column("source", sa.String()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("user_faces_embedding_cosine_idx", "user_faces", ["embedding"], postgresql_using="ivfflat")
    op.create_index("user_faces_embedding_btree", "user_faces", ["user_id"])


def downgrade() -> None:
    op.drop_index("user_faces_embedding_cosine_idx", table_name="user_faces")
    op.drop_index("user_faces_embedding_btree", table_name="user_faces")
    op.drop_table("user_faces")

"""add transcript fields to recording

Revision ID: bf53966eed98
Revises: e164bae632c0
Create Date: 2026-12-01 09:59:54.901130

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "bf53966eed98"
down_revision: str | None = "e164bae632c0"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("recordings", sa.Column("language", sa.String(), nullable=True))
    op.add_column("recordings", sa.Column("transcript_text", sa.Text(), nullable=True))
    op.add_column("recordings", sa.Column("srt_path", sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("recordings", "srt_path")
    op.drop_column("recordings", "transcript_text")
    op.drop_column("recordings", "language")

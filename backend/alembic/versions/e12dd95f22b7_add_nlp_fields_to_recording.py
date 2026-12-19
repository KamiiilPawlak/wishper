"""add nlp fields to recording

Revision ID: e12dd95f22b7
Revises: bf53966eed98
Create Date: 2026-12-14 13:13:13.474169

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e12dd95f22b7"
down_revision: str | None = "bf53966eed98"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("recordings", sa.Column("summary_text", sa.Text(), nullable=True))
    op.add_column("recordings", sa.Column("keywords", sa.JSON(), nullable=True))
    op.add_column("recordings", sa.Column("title", sa.String(), nullable=True))
    op.add_column("recordings", sa.Column("description", sa.Text(), nullable=True))
    op.add_column("recordings", sa.Column("chapters", sa.JSON(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("recordings", "chapters")
    op.drop_column("recordings", "description")
    op.drop_column("recordings", "title")
    op.drop_column("recordings", "keywords")
    op.drop_column("recordings", "summary_text")

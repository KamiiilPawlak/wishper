"""add duration_seconds to recording

Revision ID: e68d2819355b
Revises: e12dd95f22b7
Create Date: 2026-12-21 21:18:43.032313

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e68d2819355b"
down_revision: str | None = "e12dd95f22b7"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("recordings", sa.Column("duration_seconds", sa.Float(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("recordings", "duration_seconds")

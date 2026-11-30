"""add converting status to recording_status enum

Revision ID: e164bae632c0
Revises: 291d46413e86
Create Date: 2026-11-19 07:43:51.580286

"""

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e164bae632c0"
down_revision: str | None = "291d46413e86"
branch_labels: str | None = None
depends_on: str | None = None

OLD_VALUES = (
    "UPLOADED",
    "TRANSCRIBING",
    "TRANSCRIBED",
    "CHUNKING",
    "SUMMARIZING",
    "COMPLETED",
    "FAILED",
)
NEW_VALUE = "CONVERTING"


def upgrade() -> None:
    """Upgrade schema."""
    # ALTER TYPE ... ADD VALUE cannot run inside a transaction block on
    # Postgres, so it needs Alembic's autocommit block.
    with op.get_context().autocommit_block():
        op.execute(f"ALTER TYPE recording_status ADD VALUE '{NEW_VALUE}' AFTER 'UPLOADED'")


def downgrade() -> None:
    """Downgrade schema."""
    # Postgres has no DROP VALUE for enums: rebuild the type without
    # CONVERTING and repoint the column at it.
    op.execute("ALTER TYPE recording_status RENAME TO recording_status_old")
    old_values_sql = ", ".join(f"'{value}'" for value in OLD_VALUES)
    op.execute(f"CREATE TYPE recording_status AS ENUM ({old_values_sql})")
    op.execute(
        "ALTER TABLE recordings ALTER COLUMN status TYPE recording_status "
        "USING status::text::recording_status"
    )
    op.execute("DROP TYPE recording_status_old")

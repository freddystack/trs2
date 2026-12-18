"""allow null deleted_at in trip_files

Revision ID: d4c7a92e1f6b
Revises: a2bbcb20de91
Create Date: 2026-12-17

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "d4c7a92e1f6b"
down_revision: Union[str, Sequence[str], None] = "a2bbcb20de91"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "trip_files",
        "deleted_at",
        existing_type=sa.String(length=150),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "trip_files",
        "deleted_at",
        existing_type=sa.String(length=150),
        nullable=False,
    )

"""international_student becomes a table of reviewed overrides (pages are built on request)

Revision ID: h9d6f4a0c3e7
Revises: g8c5e3f9b2d6
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "h9d6f4a0c3e7"
down_revision: Union[str, Sequence[str], None] = "g8c5e3f9b2d6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # The generated rows (one per combination) are replaced by on-request pages; only real overrides are kept.
    op.execute("TRUNCATE TABLE international_student")
    op.drop_constraint("uq_international_student_triple", "international_student", type_="unique")
    op.alter_column("international_student", "subject_id", existing_type=sa.Uuid(), nullable=True)
    op.alter_column("international_student", "title", existing_type=sa.String(300), nullable=True)
    op.create_index(
        "uq_international_student_override", "international_student",
        ["destination_country_id", "home_country_id", sa.text("coalesce(subject_id, '00000000-0000-0000-0000-000000000000'::uuid)")],
        unique=True,
    )


def downgrade() -> None:
    op.execute("DELETE FROM international_student WHERE subject_id IS NULL OR title IS NULL")
    op.drop_index("uq_international_student_override", table_name="international_student")
    op.alter_column("international_student", "title", existing_type=sa.String(300), nullable=False)
    op.alter_column("international_student", "subject_id", existing_type=sa.Uuid(), nullable=False)
    op.create_unique_constraint(
        "uq_international_student_triple", "international_student",
        ["destination_country_id", "subject_id", "home_country_id"],
    )

"""subject_sections: optional country (country-specific subject / specialization / level content)

Revision ID: f7b4d2e8a1c5
Revises: e6a3c9d1f4b7
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f7b4d2e8a1c5"
down_revision: Union[str, Sequence[str], None] = "e6a3c9d1f4b7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("subject_sections", sa.Column("country_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(
        "fk_subject_sections_country_id", "subject_sections", "countries",
        ["country_id"], ["id"], ondelete="CASCADE",
    )
    op.create_index("ix_subject_sections_country_id", "subject_sections", ["country_id"])


def downgrade() -> None:
    op.drop_index("ix_subject_sections_country_id", table_name="subject_sections")
    op.drop_constraint("fk_subject_sections_country_id", "subject_sections", type_="foreignkey")
    op.drop_column("subject_sections", "country_id")

"""international_student: per (home country, destination country, subject) page content

Revision ID: g8c5e3f9b2d6
Revises: b2c3d4e5f6a7
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "g8c5e3f9b2d6"
down_revision: Union[str, Sequence[str], None] = "b2c3d4e5f6a7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TEXT_COLS = [
    "intro", "overview", "eligibility_body", "specializations_intro", "courses_intro", "universities_intro",
    "exams_intro", "scholarships_intro", "application_body", "visa_body", "cost_body", "intakes_intro",
]
TITLE_COLS = ["meta_title", "eligibility_title", "application_title", "visa_title", "cost_title"]
JSON_COLS = ["courses", "universities", "exams", "scholarships", "intakes", "faq"]


def upgrade() -> None:
    op.create_table(
        "international_student",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("home_country_id", sa.Uuid(), nullable=False),
        sa.Column("destination_country_id", sa.Uuid(), nullable=False),
        sa.Column("subject_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(300), nullable=False),
        *[sa.Column(c, sa.String(300), nullable=True) for c in TITLE_COLS],
        *[sa.Column(c, sa.Text(), nullable=True) for c in TEXT_COLS],
        *[sa.Column(c, postgresql.JSONB(), nullable=True) for c in JSON_COLS],
        sa.Column("is_reviewed", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("status", sa.String(30), server_default="published", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["home_country_id"], ["countries.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["destination_country_id"], ["countries.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["subject_id"], ["subjects.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("destination_country_id", "subject_id", "home_country_id", name="uq_international_student_triple"),
        sa.CheckConstraint("home_country_id <> destination_country_id", name="ck_international_student_home_not_destination"),
        sa.CheckConstraint("status IN ('draft', 'pending_review', 'published', 'archived')", name="ck_international_student_status"),
    )
    op.create_index("ix_international_student_home", "international_student", ["home_country_id"])


def downgrade() -> None:
    op.drop_index("ix_international_student_home", table_name="international_student")
    op.drop_table("international_student")

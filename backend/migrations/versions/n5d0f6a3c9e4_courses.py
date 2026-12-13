"""courses table (+ course_subjects, course_specializations)

Revision ID: n5d0f6a3c9e4
Revises: m4c9e5f2b8d3
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "n5d0f6a3c9e4"
down_revision: Union[str, Sequence[str], None] = "m4c9e5f2b8d3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    uid = lambda: sa.Uuid(as_uuid=True)
    op.create_table(
        "courses",
        sa.Column("id", uid(), primary_key=True),
        sa.Column("university_id", uid(), sa.ForeignKey("universities.id", ondelete="CASCADE"), nullable=False),
        sa.Column("country_code", sa.String(3), nullable=False),
        sa.Column("name", sa.String(500), nullable=False),
        sa.Column("name_en", sa.String(500)),
        sa.Column("level", sa.String(40)),
        sa.Column("course_url", sa.Text()),
        sa.Column("source_page_url", sa.Text()),
        sa.Column("duration", sa.String(100)),
        sa.Column("study_mode", sa.String(60)),
        sa.Column("language_of_instruction", sa.String(100)),
        sa.Column("start_dates", sa.String(300)),
        sa.Column("credits", sa.String(60)),
        sa.Column("entry_requirements", sa.Text()),
        sa.Column("application_deadline", sa.String(200)),
        sa.Column("matched_subjects_text", sa.Text()),
        sa.Column("matched_specializations_text", sa.Text()),
        sa.Column("match_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("match_basis", sa.String(300)),
        sa.Column("match_note", sa.String(300)),
        sa.Column("fee_status", sa.String(120)),
        sa.Column("course_fee_text", sa.Text()),
        sa.Column("course_fee_audience", sa.String(120)),
        sa.Column("course_fee_source_url", sa.Text()),
        sa.Column("university_fee_text", sa.Text()),
        sa.Column("university_fee_audience", sa.String(120)),
        sa.Column("university_fee_basis", sa.String(300)),
        sa.Column("university_fee_source_url", sa.Text()),
        sa.Column("extraction_method", sa.String(60)),
        sa.Column("source_evidence", sa.Text()),
        sa.Column("website_crawled", sa.String(500)),
        sa.Column("website_source", sa.Text()),
        sa.Column("crawl_batch", sa.Integer()),
        sa.Column("crawled_at", sa.DateTime(timezone=True)),
        sa.Column("data_confidence", sa.String(20)),
        sa.Column("needs_verification", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("dedupe_key", sa.String(64), nullable=False),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("dedupe_key", name="uq_courses_dedupe_key"),
    )
    op.create_index("ix_courses_university_id", "courses", ["university_id"])
    op.create_index("ix_courses_country_code", "courses", ["country_code"])
    op.create_index("ix_courses_name", "courses", ["name"])
    op.create_index("ix_courses_level", "courses", ["level"])
    op.create_index("ix_courses_fee_status", "courses", ["fee_status"])
    op.create_index("ix_courses_university_level", "courses", ["university_id", "level"])

    for table, other, other_table in (("course_subjects", "subject_id", "subjects"),
                                      ("course_specializations", "specialization_id", "specializations")):
        op.create_table(
            table,
            sa.Column("id", uid(), primary_key=True, server_default=sa.func.gen_random_uuid()),
            sa.Column("course_id", uid(), sa.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False),
            sa.Column(other, uid(), sa.ForeignKey(f"{other_table}.id", ondelete="CASCADE"), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.UniqueConstraint("course_id", other, name=f"uq_{table}_pair"),
        )
        op.create_index(f"ix_{table}_course_id", table, ["course_id"])
        op.create_index(f"ix_{table}_{other}", table, [other])


def downgrade() -> None:
    op.drop_table("course_specializations")
    op.drop_table("course_subjects")
    op.drop_table("courses")

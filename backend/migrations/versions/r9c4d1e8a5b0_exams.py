"""exam_categories, exam_places, exams, exam_place_map, exam_sections (study-abroad exams pages)

Revision ID: r9c4d1e8a5b0
Revises: q8a3c9d6f2b7
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "r9c4d1e8a5b0"
down_revision: Union[str, Sequence[str], None] = "q8a3c9d6f2b7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _lists(*names: str) -> list:
    """JSONB arrays in page order; empty list when there is nothing."""
    return [sa.Column(n, JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")) for n in names]


def upgrade() -> None:
    op.create_table(
        "exam_categories",
        sa.Column("id", sa.String(30), primary_key=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("tab_label", sa.String(255), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("intro", sa.Text(), nullable=False),
    )

    op.create_table(
        "exam_places",
        sa.Column("name", sa.String(120), primary_key=True),
        sa.Column("languages", sa.Text(), nullable=False),
        sa.Column("entrance", sa.Text()),
    )

    op.create_table(
        "exams",
        sa.Column("slug", sa.String(60), primary_key=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255)),
        sa.Column("category_id", sa.String(30), sa.ForeignKey("exam_categories.id"), nullable=False),
        sa.Column("language", sa.String(40)),
        sa.Column("used_for", sa.Text(), nullable=False),
        sa.Column("used_in_more_places", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("run_by", sa.String(255)),
        sa.Column("about", sa.Text()),
        sa.Column("duration", sa.String(255)),
        sa.Column("fee_usd", sa.String(255), nullable=False),
        sa.Column("validity", sa.String(255)),
        sa.Column("official_url", sa.Text()),
        sa.Column("schedule_note", sa.Text(), nullable=False),
        sa.Column("ways_note", sa.Text()),
        sa.Column("fees_intro", sa.Text(), nullable=False),
        sa.Column("fees_note", sa.Text(), nullable=False),
        sa.Column("extra_fees_note", sa.Text()),
        sa.Column("details_checked_on", sa.String(255), nullable=False),
        *_lists("intro", "need", "versions", "schedule", "ways", "test_day", "fees", "extra_fees", "score_steps",
                "score_tables", "levels", "targets", "after_result", "booking_steps", "faq", "sources"),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("status IN ('draft', 'pending_review', 'published', 'archived')", name="ck_exams_status"),
    )
    op.create_index("ix_exams_category_id", "exams", ["category_id"])

    # exam_place_map and exam_sections get a plain uuid primary key: Directus cannot edit tables with a composite one
    op.create_table(
        "exam_place_map",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.func.gen_random_uuid()),
        sa.Column("exam_slug", sa.String(60), sa.ForeignKey("exams.slug", ondelete="CASCADE"), nullable=False),
        sa.Column("place_name", sa.String(120), sa.ForeignKey("exam_places.name", ondelete="CASCADE", onupdate="CASCADE"),
                  nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.UniqueConstraint("exam_slug", "place_name", name="uq_exam_place_map_pair"),
    )
    op.create_index("ix_exam_place_map_place_name", "exam_place_map", ["place_name"])

    op.create_table(
        "exam_sections",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.func.gen_random_uuid()),
        sa.Column("exam_slug", sa.String(60), sa.ForeignKey("exams.slug", ondelete="CASCADE"), nullable=False),
        sa.Column("section_id", sa.String(80), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("time_text", sa.String(255), nullable=False),
        sa.Column("questions_text", sa.String(255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("marking", sa.Text()),
        sa.Column("example_title", sa.String(255)),
        sa.Column("example_answer", sa.Text()),
        *_lists("parts", "types", "criteria", "study", "practise", "rules", "example_text"),
        sa.UniqueConstraint("exam_slug", "section_id", name="uq_exam_sections_exam_section"),
    )
    op.create_index("ix_exam_sections_exam_slug", "exam_sections", ["exam_slug"])


def downgrade() -> None:
    # dropping a table also drops its indexes and constraints
    for table in ("exam_sections", "exam_place_map", "exams", "exam_places", "exam_categories"):
        op.drop_table(table)

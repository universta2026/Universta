"""course_contents table (one row of page content per course)

Revision ID: o6e1a7b4d0f5
Revises: n5d0f6a3c9e4
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "o6e1a7b4d0f5"
down_revision: Union[str, Sequence[str], None] = "n5d0f6a3c9e4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "course_contents",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, server_default=sa.func.gen_random_uuid()),
        sa.Column("course_id", sa.Uuid(as_uuid=True), sa.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("study_level_label", sa.String(200)),
        sa.Column("about", sa.Text()),
        sa.Column("eligibility", sa.Text()),
        sa.Column("intakes", sa.Text()),
        sa.Column("scholarships", sa.Text()),
        sa.Column("documents", sa.Text()),
        sa.Column("admission", sa.Text()),
        sa.Column("verification", sa.String(200)),
        sa.Column("field_sources", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("course_id", name="uq_course_contents_course_id"),
    )
    op.create_index("ix_course_contents_course_id", "course_contents", ["course_id"])


def downgrade() -> None:
    op.drop_table("course_contents")

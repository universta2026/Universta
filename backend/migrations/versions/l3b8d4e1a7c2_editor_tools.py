"""editor tools: scheduled publishing / expiry, redirect manager, enquiry reminders

* publish_at / expire_at on the content tables (reviewers schedule, a Directus flow flips the status, see directus_setup/06_flows.py)
* redirects: old path -> new path, filled automatically when a slug changes and by hand; applied by the site's middleware
* enquiries.sla_alerted_at: set when the team was reminded that an enquiry has been "new" for too long

Revision ID: l3b8d4e1a7c2
Revises: k2a9c7d3f6b1
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "l3b8d4e1a7c2"
down_revision: Union[str, Sequence[str], None] = "k2a9c7d3f6b1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SCHEDULED = ["countries", "country_sections", "subjects", "specializations", "subject_sections", "universities", "international_student"]


def upgrade() -> None:
    for t in SCHEDULED:
        op.add_column(t, sa.Column("publish_at", sa.DateTime(timezone=True), nullable=True))
        op.add_column(t, sa.Column("expire_at", sa.DateTime(timezone=True), nullable=True))
        # the flow looks for due rows every minute: index only the few rows that have a date
        op.create_index(f"ix_{t}_publish_at", t, ["publish_at"], postgresql_where=sa.text("publish_at IS NOT NULL"))
        op.create_index(f"ix_{t}_expire_at", t, ["expire_at"], postgresql_where=sa.text("expire_at IS NOT NULL"))

    op.create_table(
        "redirects",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("from_path", sa.String(500), nullable=False),
        sa.Column("to_path", sa.String(500), nullable=False),
        sa.Column("permanent", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("match_children", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("source", sa.String(20), nullable=False, server_default="manual"),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("from_path", name="uq_redirects_from_path"),
        sa.CheckConstraint("source IN ('manual', 'auto')", name="ck_redirects_source"),
    )

    op.add_column("enquiries", sa.Column("sla_alerted_at", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("enquiries", "sla_alerted_at")
    op.drop_table("redirects")
    for t in reversed(SCHEDULED):
        op.drop_index(f"ix_{t}_expire_at", table_name=t)
        op.drop_index(f"ix_{t}_publish_at", table_name=t)
        op.drop_column(t, "expire_at")
        op.drop_column(t, "publish_at")

"""visa_guides and visa_pairs tables (student visa pages)

Revision ID: p7f2b8c5e1a6
Revises: o6e1a7b4d0f5
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "p7f2b8c5e1a6"
down_revision: Union[str, Sequence[str], None] = "o6e1a7b4d0f5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

STATUS = "status IN ('draft', 'pending_review', 'published', 'archived')"


def _common() -> list:
    return [
        sa.Column("is_reviewed", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
    ]


def upgrade() -> None:
    op.create_table(
        "visa_guides",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, server_default=sa.func.gen_random_uuid()),
        sa.Column("country_id", sa.Uuid(as_uuid=True), sa.ForeignKey("countries.id", ondelete="CASCADE"), nullable=False),
        sa.Column("visa_name", sa.String(200)),
        sa.Column("code", sa.String(100)),
        sa.Column("authority", sa.String(200)),
        sa.Column("authority_url", sa.String(500)),
        sa.Column("portal", sa.String(200)),
        sa.Column("last_verified", sa.Date()),
        sa.Column("validity", sa.String(300)),
        sa.Column("fee_amount", sa.String(200)),
        sa.Column("fee_note", sa.String(300)),
        sa.Column("processing_range", sa.String(200)),
        sa.Column("processing_note", sa.String(300)),
        sa.Column("funds_amount", sa.String(200)),
        sa.Column("funds_note", sa.String(300)),
        sa.Column("work_hours", sa.String(200)),
        sa.Column("work_note", sa.String(300)),
        sa.Column("interview", sa.String(300)),
        sa.Column("biometrics", sa.String(300)),
        sa.Column("health_cover", sa.String(500)),
        sa.Column("english", sa.String(500)),
        sa.Column("post_study", sa.String(300)),
        sa.Column("can_do_study", sa.Text()),
        sa.Column("can_do_stay", sa.Text()),
        sa.Column("can_do_work", sa.Text()),
        sa.Column("can_do_family", sa.Text()),
        sa.Column("updates", JSONB()),
        sa.Column("types", JSONB()),
        sa.Column("eligibility", JSONB()),
        sa.Column("documents", JSONB()),
        sa.Column("steps", JSONB()),
        sa.Column("fees", JSONB()),
        sa.Column("processing_by_level", JSONB()),
        sa.Column("work_rules", JSONB()),
        sa.Column("post_study_options", JSONB()),
        sa.Column("faq", JSONB()),
        sa.Column("links", JSONB()),
        *_common(),
        sa.UniqueConstraint("country_id", name="uq_visa_guides_country_id"),
        sa.CheckConstraint(STATUS, name="ck_visa_guides_status"),
    )
    op.create_index("ix_visa_guides_country_id", "visa_guides", ["country_id"])

    op.create_table(
        "visa_pairs",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True, server_default=sa.func.gen_random_uuid()),
        sa.Column("destination_country_id", sa.Uuid(as_uuid=True), sa.ForeignKey("countries.id", ondelete="CASCADE"), nullable=False),
        sa.Column("home_country_id", sa.Uuid(as_uuid=True), sa.ForeignKey("countries.id", ondelete="CASCADE"), nullable=False),
        sa.Column("last_verified", sa.Date()),
        sa.Column("currency", sa.String(10)),
        sa.Column("fee_home", sa.String(200)),
        sa.Column("funds_home", sa.String(200)),
        sa.Column("apply_route", sa.Text()),
        sa.Column("processing_home", sa.Text()),
        sa.Column("apply_at", JSONB()),
        sa.Column("extra_documents", JSONB()),
        sa.Column("money", JSONB()),
        sa.Column("checks", JSONB()),
        sa.Column("refusal_reasons", JSONB()),
        sa.Column("faq", JSONB()),
        *_common(),
        sa.UniqueConstraint("destination_country_id", "home_country_id", name="uq_visa_pairs_destination_home"),
        sa.CheckConstraint("home_country_id <> destination_country_id", name="ck_visa_pairs_home_not_destination"),
        sa.CheckConstraint(STATUS, name="ck_visa_pairs_status"),
    )
    op.create_index("ix_visa_pairs_home", "visa_pairs", ["home_country_id"])


def downgrade() -> None:
    op.drop_table("visa_pairs")
    op.drop_table("visa_guides")

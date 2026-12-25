"""consultants and consultant_details tables (study-abroad consultants pages)

Revision ID: q8a3c9d6f2b7
Revises: p7f2b8c5e1a6
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "q8a3c9d6f2b7"
down_revision: Union[str, Sequence[str], None] = "p7f2b8c5e1a6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

STATUS = "status IN ('draft', 'pending_review', 'published', 'archived')"


def _common() -> list:
    return [
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
    ]


def upgrade() -> None:
    op.create_table(
        "consultants",
        # the template's Listing ID; the loader sets it, new rows made in Directus take the next number
        sa.Column("id", sa.Integer(), sa.Identity(always=False), primary_key=True),
        sa.Column("name", sa.String(300), nullable=False),
        sa.Column("state", sa.String(100), nullable=False),
        sa.Column("city", sa.String(150), nullable=False),
        sa.Column("area", sa.String(200)),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("district", sa.String(150)),
        sa.Column("pincode", sa.String(20)),
        sa.Column("latitude", sa.Float()),
        sa.Column("longitude", sa.Float()),
        sa.Column("website", sa.String(500)),
        sa.Column("map_url", sa.String(500)),
        sa.Column("email", sa.String(300)),
        sa.Column("phones", JSONB()),
        sa.Column("has_branches", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("study_abroad_confirmed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("found_in", sa.String(20), nullable=False, server_default="directory"),
        sa.Column("directory_source_url", sa.String(1000)),
        sa.Column("researched_on", sa.Date()),
        *_common(),
        sa.CheckConstraint(STATUS, name="ck_consultants_status"),
        sa.CheckConstraint("found_in IN ('both', 'maps', 'website', 'partial', 'directory')", name="ck_consultants_found_in"),
    )
    op.create_index("ix_consultants_state_city", "consultants", ["state", "city"])

    op.create_table(
        "consultant_details",
        sa.Column("consultant_id", sa.Integer(), sa.ForeignKey("consultants.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("destinations", JSONB()),
        sa.Column("about", sa.Text()),
        sa.Column("services", JSONB()),
        sa.Column("partner_universities", JSONB()),
        sa.Column("coaching", JSONB()),
        sa.Column("gallery", JSONB()),
        sa.Column("source_url", sa.String(1000)),
        sa.Column("checked_on", sa.Date()),
        *_common(),
        sa.CheckConstraint(STATUS, name="ck_consultant_details_status"),
    )


def downgrade() -> None:
    op.drop_table("consultant_details")
    op.drop_index("ix_consultants_state_city", table_name="consultants")
    op.drop_table("consultants")

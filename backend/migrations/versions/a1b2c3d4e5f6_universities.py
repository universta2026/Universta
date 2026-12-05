"""universities table + link tables to subjects / specializations / study levels

Revision ID: a1b2c3d4e5f6
Revises: f7b4d2e8a1c5
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "f7b4d2e8a1c5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "universities",
        sa.Column("id", sa.Uuid(), primary_key=True),
        # country link (null for territories that are not in `countries`, e.g. Hong Kong)
        sa.Column("country_id", sa.Uuid(), sa.ForeignKey("countries.id", ondelete="SET NULL"), nullable=True),
        sa.Column("country_code", sa.String(3), nullable=False),
        sa.Column("country_name", sa.String(150), nullable=False),
        sa.Column("continent", sa.String(30), nullable=False),
        # identity
        sa.Column("name", sa.String(400), nullable=False),
        sa.Column("slug", sa.String(450), nullable=False, unique=True),
        sa.Column("name_local", sa.String(400)),
        sa.Column("acronym", sa.String(100)),
        # location
        sa.Column("city", sa.String(200)),
        sa.Column("region", sa.String(200)),
        sa.Column("other_campus_cities", sa.Text()),
        # classification
        sa.Column("institution_type", sa.String(120)),
        sa.Column("official_category", sa.String(200)),
        sa.Column("ownership", sa.String(30)),  # Public | Private | Not specified
        sa.Column("founded_year", sa.Integer()),
        sa.Column("website", sa.String(500)),
        # numbers
        sa.Column("total_students", sa.Integer()),
        sa.Column("international_students", sa.Integer()),
        sa.Column("international_students_status", sa.String(200)),
        # data quality + external ids
        sa.Column("data_confidence", sa.String(20)),  # High | Medium | Low
        sa.Column("needs_verification", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("sources", sa.String(300)),
        sa.Column("ror_id", sa.String(40)),
        sa.Column("wikidata_id", sa.String(40)),
        sa.Column("official_register_id", sa.String(100)),
        # site fields (same idea as countries / subjects)
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_popular", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_universities_country_id", "universities", ["country_id"])
    op.create_index("ix_universities_country_code", "universities", ["country_code"])
    op.create_index("ix_universities_city", "universities", ["city"])
    op.create_index("ix_universities_name", "universities", ["name"])
    op.create_index("ix_universities_institution_type", "universities", ["institution_type"])

    # Links for the future subject / course pages. Empty for now.
    for table, other, other_table in (
        ("university_subjects", "subject_id", "subjects"),
        ("university_specializations", "specialization_id", "specializations"),
        ("university_study_levels", "study_level_id", "study_levels"),
    ):
        op.create_table(
            table,
            sa.Column("university_id", sa.Uuid(), sa.ForeignKey("universities.id", ondelete="CASCADE"), primary_key=True),
            sa.Column(other, sa.Uuid(), sa.ForeignKey(f"{other_table}.id", ondelete="CASCADE"), primary_key=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        )
        op.create_index(f"ix_{table}_{other}", table, [other])


def downgrade() -> None:
    op.drop_table("university_study_levels")
    op.drop_table("university_specializations")
    op.drop_table("university_subjects")
    op.drop_table("universities")

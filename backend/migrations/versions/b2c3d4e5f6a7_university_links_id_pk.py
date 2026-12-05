"""university link tables: single id primary key (Directus many-to-many needs one) + unique pair

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, Sequence[str], None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LINKS = (
    ("university_subjects", "subject_id"),
    ("university_specializations", "specialization_id"),
    ("university_study_levels", "study_level_id"),
)


def upgrade() -> None:
    for table, other in LINKS:
        op.drop_constraint(f"{table}_pkey", table, type_="primary")
        op.add_column(table, sa.Column("id", sa.Uuid(), nullable=False, server_default=sa.text("gen_random_uuid()")))
        op.create_primary_key(f"{table}_pkey", table, ["id"])
        op.create_unique_constraint(f"uq_{table}_pair", table, ["university_id", other])
        op.create_index(f"ix_{table}_university_id", table, ["university_id"])


def downgrade() -> None:
    for table, other in LINKS:
        op.drop_index(f"ix_{table}_university_id", table_name=table)
        op.drop_constraint(f"uq_{table}_pair", table, type_="unique")
        op.drop_constraint(f"{table}_pkey", table, type_="primary")
        op.drop_column(table, "id")
        op.create_primary_key(f"{table}_pkey", table, ["university_id", other])

"""universities.qs_rank / qs_year / qs_source (QS World University Rankings)

Revision ID: i0e7a5b1d4f8
Revises: h9d6f4a0c3e7
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "i0e7a5b1d4f8"
down_revision: Union[str, Sequence[str], None] = "h9d6f4a0c3e7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("universities", sa.Column("qs_rank", sa.String(20), nullable=True))
    op.add_column("universities", sa.Column("qs_year", sa.Integer(), nullable=True))
    op.add_column("universities", sa.Column("qs_source", sa.String(200), nullable=True))


def downgrade() -> None:
    op.drop_column("universities", "qs_source")
    op.drop_column("universities", "qs_year")
    op.drop_column("universities", "qs_rank")

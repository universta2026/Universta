"""enquiries.notified_at

Enquiries are inserted by FastAPI directly into the database, so Directus never sees them being created and cannot fire an
"item created" flow. A scheduled Directus flow (directus_setup/06_flows.py) looks for rows with notified_at IS NULL, tells the
team, and stamps the rows.

Revision ID: k2a9c7d3f6b1
Revises: j1f8b6c2e5a9
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "k2a9c7d3f6b1"
down_revision: Union[str, Sequence[str], None] = "j1f8b6c2e5a9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("enquiries", sa.Column("notified_at", sa.DateTime(timezone=True), nullable=True))
    # Enquiries that exist before this migration were already seen by someone: do not announce them again.
    op.execute("UPDATE enquiries SET notified_at = now()")


def downgrade() -> None:
    op.drop_column("enquiries", "notified_at")

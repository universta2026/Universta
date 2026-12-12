"""page_content.content_value: JSONB -> TEXT

All values are plain strings. In a JSONB column Directus cannot save a plain text (it must be typed as a quoted JSON
string), which forced editors to use a code editor. As TEXT they edit it like any other text field.
The API still returns the same strings, so the website is unchanged.

Revision ID: j1f8b6c2e5a9
Revises: i0e7a5b1d4f8
"""
from typing import Sequence, Union

from alembic import op

revision: str = "j1f8b6c2e5a9"
down_revision: Union[str, Sequence[str], None] = "i0e7a5b1d4f8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # `#>> '{}'` extracts a JSON string without its quotes (non-string values become their JSON text)
    op.execute("ALTER TABLE page_content ALTER COLUMN content_value TYPE text USING (content_value #>> '{}')")


def downgrade() -> None:
    op.execute("ALTER TABLE page_content ALTER COLUMN content_value TYPE jsonb USING to_jsonb(content_value)")

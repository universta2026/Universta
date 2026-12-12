"""Which content statuses an API request may see.

Visitors: only `published`. The Next.js server sends the secret `X-Preview-Token` header while an editor previews the site
(Next.js draft mode inside the Directus Visual Editor): then `draft` and `pending_review` are visible too, so editors see
their work before a reviewer publishes it. `archived` is never shown.
"""
import secrets

from fastapi import Request
from sqlalchemy.orm import Session

from app.cors.config import settings

PUBLISHED = "published"
PREVIEW_STATUSES = ("published", "pending_review", "draft")


def is_preview(request: Request) -> bool:
    token = request.headers.get("x-preview-token")
    return bool(settings.preview_token and token and secrets.compare_digest(token, settings.preview_token))


def visible(db: Session, status_column):
    """SQL condition: this row may be shown on the site (use instead of `status == "published"`)."""
    if db.info.get("preview"):
        return status_column.in_(PREVIEW_STATUSES)
    return status_column == PUBLISHED


def is_visible(db: Session, status: str | None) -> bool:
    """The same rule for a status value already loaded in Python."""
    return status in (PREVIEW_STATUSES if db.info.get("preview") else (PUBLISHED,))

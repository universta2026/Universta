from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import PageContent
from app.schemas import schemas
from app.db.visibility import visible

router = APIRouter(tags=["page content"])


@router.get("/pages/{page_key}", response_model=schemas.PageContentOut)
def get_page_content(page_key: str, db: Session = Depends(get_db)):
    """Editable page text from the page_content table, grouped by section:
    {"sections": {"hero": {"title": "...", "intro": "..."}}}"""
    rows = db.scalars(
        select(PageContent).where(
            PageContent.page_key == page_key,
            visible(db, PageContent.status),
        )
    ).all()
    if not rows:
        raise HTTPException(status_code=404, detail="Page not found")

    sections: dict[str, dict] = {}
    ids: dict[str, dict[str, str]] = {}
    for row in rows:
        sections.setdefault(row.section_key, {})[row.content_key] = row.content_value
        ids.setdefault(row.section_key, {})[row.content_key] = str(row.id)
    return schemas.PageContentOut(page_key=page_key, sections=sections, ids=ids)

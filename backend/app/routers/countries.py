import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.db.database import get_db
from app.models.models import Country, CountrySection, University
from app.schemas import schemas
from app.db.visibility import is_visible, visible

router = APIRouter(tags=["countries"])


def university_counts(db: Session) -> dict:
    """country id -> number of published universities (the same set the /universities page lists)."""
    rows = db.execute(
        select(University.country_id, func.count())
        .where(visible(db, University.status), University.country_id.is_not(None))
        .group_by(University.country_id)
    ).all()
    return dict(rows)


@router.get("/countries", response_model=list[schemas.CountryOut])
def list_countries(db: Session = Depends(get_db)):
    countries = db.scalars(
        select(Country)
        .where(visible(db, Country.status))
        .order_by(Country.display_order, Country.name)
    ).all()
    counts = university_counts(db)
    for c in countries:
        c.universities_count = counts.get(c.id, 0)
    return countries


@router.get("/countries/{slug}", response_model=schemas.CountryOut)
def get_country(slug: str, db: Session = Depends(get_db)):
    country = db.scalar(
        select(Country).where(Country.slug == slug, visible(db, Country.status))
    )
    if country is None:
        raise HTTPException(status_code=404, detail="Country not found")
    country.universities_count = db.scalar(
        select(func.count()).select_from(University).where(visible(db, University.status), University.country_id == country.id)
    )
    return country


# country_sections.section value -> field name in the response
SECTION_FIELDS = {
    "why": "why",
    "subject": "subjects",
    "course": "courses",
    "university": "universities",
    "exam": "exams",
    "scholarship": "scholarships",
    "visa": "visa",
    "application": "applications",
    "intake": "intakes",
    "cost": "costs",
    "eligibility": "eligibility",
}


# Blocks edited as fields on the country itself (title + body)
COLUMN_BLOCKS = ("why", "visa", "application", "cost", "eligibility")


@router.get("/countries/{slug}/sections", response_model=schemas.CountrySections)
def get_country_sections(slug: str, db: Session = Depends(get_db)):
    """Published content blocks of /study-abroad/<slug>, e.g. {"universities": [...], "visa": [...]}."""
    country = db.scalar(
        select(Country).where(Country.slug == slug, visible(db, Country.status))
    )
    if country is None:
        raise HTTPException(status_code=404, detail="Country not found")

    rows = db.scalars(
        select(CountrySection)
        .options(selectinload(CountrySection.subject), selectinload(CountrySection.specialization))
        .where(
            CountrySection.country_id == country.id,
            visible(db, CountrySection.status),
        )
        .order_by(CountrySection.display_order, CountrySection.title)
    ).all()

    grouped: dict[str, list[schemas.SectionItem]] = {}

    # Text blocks stored as columns on the country (first in their list).
    for section in COLUMN_BLOCKS:
        title = (getattr(country, f"{section}_title") or "").strip()
        if title:
            grouped[SECTION_FIELDS[section]] = [
                schemas.SectionItem(
                    id=uuid.uuid5(country.id, section),
                    title=title,
                    body=getattr(country, f"{section}_body"),
                    # preview only: these blocks are columns of the country row, there is no country_sections row to edit
                    edit=schemas.EditTarget(collection="countries", id=country.id, fields=[f"{section}_title", f"{section}_body"])
                    if db.info.get("preview") else None,
                )
            ]
    for row in rows:
        item = schemas.SectionItem.model_validate(row)
        if not row.url:
            # Link to the real page when the row points at a published subject / specialization.
            if row.subject is not None and is_visible(db, row.subject.status):
                item.url = f"/subjects/{row.subject.slug}"
            elif row.specialization is not None and is_visible(db, row.specialization.status):
                item.url = f"/specializations/{row.specialization.slug}"
        grouped.setdefault(SECTION_FIELDS[row.section], []).append(item)
    return schemas.CountrySections(**grouped)

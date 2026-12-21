"""Student-visa pages: /student-visa (hub), /student-visa/<country>, /student-visa/<country>/<home>.

Reads visa_guides (one row per destination) and visa_pairs (destination + home country). The JSON has the same shape
as frontend/lib/visa.ts (VisaGuide / VisaPair): fields without data are left out, so the page shows its placeholder.
Only rows that `visible()` allows are served (published; drafts too in preview).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.visibility import visible
from app.models.models import Country, VisaGuide, VisaPair
from app.schemas import schemas

router = APIRouter(tags=["visa"])

# columns that are plain values with the same name in the API
GUIDE_TEXT = (
    "visa_name", "code", "authority", "authority_url", "portal", "validity", "interview", "biometrics",
    "health_cover", "english", "post_study",
)
GUIDE_LISTS = (
    "updates", "types", "eligibility", "documents", "steps", "fees", "processing_by_level", "work_rules",
    "post_study_options", "faq", "links",
)
# API field -> (amount column, note column), served as {amount|range|hours, note}
GUIDE_PAIRS = {
    "fee": ("fee_amount", "fee_note", "amount"),
    "processing": ("processing_range", "processing_note", "range"),
    "funds": ("funds_amount", "funds_note", "amount"),
    "work": ("work_hours", "work_note", "hours"),
}
PAIR_TEXT = ("currency", "fee_home", "funds_home", "apply_route", "processing_home")
PAIR_LISTS = ("apply_at", "extra_documents", "money", "checks", "refusal_reasons", "faq")


def _filled(value) -> bool:
    return value not in (None, "", [], {})


def _iso(value) -> str | None:
    return value.isoformat() if value else None


def guide_json(row: VisaGuide) -> dict:
    out: dict = {}
    for f in GUIDE_TEXT:
        if _filled(getattr(row, f)):
            out[f] = getattr(row, f)
    if row.last_verified:
        out["last_verified"] = _iso(row.last_verified)
    for name, (amount_col, note_col, key) in GUIDE_PAIRS.items():
        if _filled(getattr(row, amount_col)):
            item = {key: getattr(row, amount_col)}
            if _filled(getattr(row, note_col)):
                item["note"] = getattr(row, note_col)
            out[name] = item
    can_do = {k: getattr(row, f"can_do_{k}") for k in ("study", "stay", "work", "family")}
    if all(_filled(v) for v in can_do.values()):
        out["can_do"] = can_do
    for f in GUIDE_LISTS:
        if _filled(getattr(row, f)):
            out[f] = getattr(row, f)
    return out


def pair_json(row: VisaPair) -> dict:
    out: dict = {}
    for f in PAIR_TEXT:
        if _filled(getattr(row, f)):
            out[f] = getattr(row, f)
    if row.last_verified:
        out["last_verified"] = _iso(row.last_verified)
    for f in PAIR_LISTS:
        if _filled(getattr(row, f)):
            out[f] = getattr(row, f)
    return out


def published_country(db: Session, slug: str) -> Country:
    country = db.scalar(select(Country).where(Country.slug == slug, visible(db, Country.status)))
    if country is None:
        raise HTTPException(status_code=404, detail="Country not found")
    return country


@router.get("/visa", response_model=schemas.VisaHubOut)
def visa_hub(db: Session = Depends(get_db)):
    """Hub numbers: destinations with a guide, and the latest check date."""
    rows = db.execute(
        select(Country.slug, Country.name, VisaGuide.last_verified)
        .join(VisaGuide, VisaGuide.country_id == Country.id)
        .where(visible(db, VisaGuide.status), visible(db, Country.status))
        .order_by(Country.name)
    ).all()
    dates = [r.last_verified for r in rows if r.last_verified]
    return {
        "guides_ready": len(rows),
        "last_checked": _iso(max(dates)) if dates else None,
        "countries": [{"slug": r.slug, "name": r.name, "last_verified": _iso(r.last_verified)} for r in rows],
    }


@router.get("/visa/{country}", response_model=schemas.VisaGuideOut)
def get_visa_guide(country: str, db: Session = Depends(get_db)):
    """The visa guide of a destination country (slug). 404 when there is no published guide yet."""
    dest = published_country(db, country)
    row = db.scalar(select(VisaGuide).where(VisaGuide.country_id == dest.id, visible(db, VisaGuide.status)))
    if row is None:
        raise HTTPException(status_code=404, detail="No visa guide for this country yet")
    return guide_json(row)


@router.get("/visa/{country}/{home}", response_model=schemas.VisaPairOut)
def get_visa_pair(country: str, home: str, db: Session = Depends(get_db)):
    """Visa facts for students from <home> going to <country> (slugs). 404 when none is published."""
    dest = published_country(db, country)
    frm = published_country(db, home)
    row = db.scalar(
        select(VisaPair).where(
            VisaPair.destination_country_id == dest.id,
            VisaPair.home_country_id == frm.id,
            visible(db, VisaPair.status),
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="No visa data for this pair yet")
    return pair_json(row)

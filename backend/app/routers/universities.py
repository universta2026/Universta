from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import Country, Course, Subject, University, course_subjects, university_subjects
from app.schemas import schemas
from app.db.visibility import visible

router = APIRouter(tags=["universities"])

MAX_PAGE_SIZE = 60

# Columns that make a card, plus the slug of the linked country (null for territories).
CARD_COLUMNS = (
    University.id,
    University.name,
    University.slug,
    University.acronym,
    University.city,
    University.region,
    University.country_code,
    University.country_name,
    Country.slug.label("country_slug"),
    University.continent,
    University.institution_type,
    University.ownership,
    University.founded_year,
    University.total_students,
    University.international_students,
    University.qs_rank,
    University.qs_year,
    University.website,
)


def like_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")


def published_filters(
    db: Session,
    q: str | None = None,
    continent: str | None = None,
    country: str | None = None,
    city: str | None = None,
    type: str | None = None,
    ownership: str | None = None,
    exclude_country: str | None = None,
    international: bool = False,
    subject: str | None = None,
):
    """WHERE conditions shared by the list and the filter counts."""
    conds = [visible(db, University.status)]
    if q and q.strip():
        term = f"%{like_escape(q.strip())}%"
        conds.append(
            or_(
                University.name.ilike(term, escape="\\"),
                University.acronym.ilike(term, escape="\\"),
                University.city.ilike(term, escape="\\"),
            )
        )
    if continent:
        conds.append(University.continent == continent)
    if country:  # a country slug (study-abroad slug) or a country code
        conds.append(or_(Country.slug == country, University.country_code == country.upper()))
    if city:
        conds.append(func.lower(University.city) == city.strip().lower())
    if type:
        conds.append(University.institution_type == type)
    if ownership:
        # "Public" / "Private" are groups: the data also has "Public (state)", "Private not-for-profit" and so on.
        if ownership.lower() in ("public", "private"):
            conds.append(University.ownership.ilike(f"{ownership}%"))
        else:
            conds.append(University.ownership == ownership)
    if exclude_country:  # a student's home country: universities abroad only
        conds.append(or_(Country.slug.is_(None), Country.slug != exclude_country))
        conds.append(University.country_code != exclude_country.upper())
    if international:  # the dataset lists international students for it
        conds.append(University.international_students > 0)
    if subject:  # a subject slug: universities linked to it in university_subjects
        off = offered_subjects()
        conds.append(
            University.id.in_(
                select(off.c.university_id).join(Subject, Subject.id == off.c.subject_id).where(Subject.slug == subject)
            )
        )
    return conds


def offered_subjects():
    """(university_id, subject_id) pairs a university offers: the ones linked in university_subjects PLUS every subject
    one of its courses is matched to (course_subjects). A university whose courses were loaded but never linked by hand
    therefore still shows its subjects, and the subject pages of it open."""
    linked = select(university_subjects.c.university_id.label("university_id"), university_subjects.c.subject_id.label("subject_id"))
    from_courses = (
        select(Course.university_id.label("university_id"), course_subjects.c.subject_id.label("subject_id"))
        .select_from(course_subjects)
        .join(Course, Course.id == course_subjects.c.course_id)
        .where(Course.status == "published")
    )
    return linked.union(from_courses).subquery("offered_subjects")


def university_query(*columns):
    return select(*columns).select_from(University).outerjoin(Country, University.country_id == Country.id)


@router.get("/universities", response_model=schemas.UniversityPage)
def list_universities(
    q: str | None = Query(None, max_length=100),
    continent: str | None = Query(None, max_length=30),
    country: str | None = Query(None, max_length=150),
    city: str | None = Query(None, max_length=200),
    type: str | None = Query(None, max_length=120),
    ownership: str | None = Query(None, max_length=30),
    exclude_country: str | None = Query(None, max_length=150),
    international: bool = False,
    subject: str | None = Query(None, max_length=180),
    sort: str = Query("popular", pattern="^(popular|name|students|international|founded)$"),
    page: int = Query(1, ge=1, le=100000),
    page_size: int = Query(24, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
):
    conds = published_filters(db, q, continent, country, city, type, ownership, exclude_country, international, subject)
    total = db.scalar(university_query(func.count(University.id)).where(*conds)) or 0

    if sort == "name":
        order = [University.name]
    elif sort == "students":
        order = [University.total_students.desc().nulls_last(), University.name]
    elif sort == "international":
        order = [University.international_students.desc().nulls_last(), University.name]
    elif sort == "founded":
        order = [University.founded_year.asc().nulls_last(), University.name]
    else:  # popular: featured first, then the biggest institutions
        order = [University.is_popular.desc(), University.display_order, University.total_students.desc().nulls_last(), University.name]

    rows = db.execute(
        university_query(*CARD_COLUMNS)
        .where(*conds)
        .order_by(*order, University.id)
        .limit(page_size)
        .offset((page - 1) * page_size)
    ).mappings().all()
    # card stats for this page of results only: published courses, and whether its pages describe scholarships
    ids = [r["id"] for r in rows]
    stats = {}
    if ids:
        stats = {uid: (n, bool(s)) for uid, n, s in db.execute(text("""
            select c.university_id, count(*),
                   bool_or(cc.scholarships ~* '(scholarship|bursar|grant|stipend|financial aid|becas?\\M)')
            from courses c left join course_contents cc on cc.course_id = c.id
            where c.status = 'published' and c.university_id = any(:ids)
            group by c.university_id"""), {"ids": ids}).all()}
    return schemas.UniversityPage(
        items=[schemas.UniversityCard.model_validate({**dict(r), "courses_total": stats.get(r["id"], (0, False))[0],
                                                      "has_scholarships": stats.get(r["id"], (0, False))[1]}) for r in rows],
        total=total,
        page=page,
        page_size=page_size,
        pages=max(1, -(-total // page_size)),
    )


@router.get("/universities/filters", response_model=schemas.UniversityFacets)
def university_filters(
    continent: str | None = Query(None, max_length=30),
    db: Session = Depends(get_db),
):
    """Options for the filter bar. `continent` narrows the country list to that continent."""
    base = [visible(db, University.status)]

    def facet(col, *where):
        rows = db.execute(
            select(col, func.count(University.id)).where(*base, *where, col.is_not(None)).group_by(col).order_by(func.count(University.id).desc())
        ).all()
        return [schemas.FacetCount(value=v, label=v, count=n) for v, n in rows if v]

    countries = db.execute(
        select(University.country_code, University.country_name, Country.slug, func.count(University.id))
        .select_from(University)
        .outerjoin(Country, University.country_id == Country.id)
        .where(*base, *([University.continent == continent] if continent else []))
        .group_by(University.country_code, University.country_name, Country.slug)
        .order_by(University.country_name)
    ).all()
    return schemas.UniversityFacets(
        total=db.scalar(select(func.count(University.id)).where(*base)) or 0,
        continents=sorted(facet(University.continent), key=lambda f: f.label),
        countries=[
            schemas.FacetCount(value=slug or code, label=name, count=n, code=code)
            for code, name, slug, n in countries
        ],
        types=facet(University.institution_type)[:30],
        ownerships=facet(University.ownership),
    )


@router.get("/universities/cities", response_model=list[schemas.FacetCount])
def university_cities(
    country: str | None = Query(None, max_length=150),
    continent: str | None = Query(None, max_length=30),
    q: str | None = Query(None, max_length=100),
    limit: int = Query(100, ge=1, le=300),
    db: Session = Depends(get_db),
):
    """Cities with published universities, biggest first (for the city filter). Narrowed by country / continent / typed text."""
    conds = published_filters(db, continent=continent, country=country)
    conds.append(University.city.is_not(None))
    if q and q.strip():
        conds.append(University.city.ilike(f"%{like_escape(q.strip())}%", escape="\\"))
    rows = db.execute(
        university_query(University.city, func.count(University.id))
        .where(*conds)
        .group_by(University.city)
        .order_by(func.count(University.id).desc(), University.city)
        .limit(limit)
    ).all()
    return [schemas.FacetCount(value=c, label=c, count=n) for c, n in rows]


@router.get("/universities/{slug}/profile")
def get_university_profile(slug: str, db: Session = Depends(get_db)):
    """Page facts gathered from the university's courses, their stored page text and its country (see services/university_profile.py)."""
    from app.services.university_profile import build_profile
    uni = db.scalar(select(University).where(University.slug == slug, visible(db, University.status)))
    if uni is None:
        raise HTTPException(status_code=404, detail="University not found")
    return build_profile(db, uni)


@router.get("/universities/{slug}", response_model=schemas.UniversityOut)
def get_university(slug: str, db: Session = Depends(get_db)):
    row = db.execute(
        university_query(University, Country.slug.label("country_slug"))
        .where(University.slug == slug, visible(db, University.status))
    ).first()
    if row is None:
        raise HTTPException(status_code=404, detail="University not found")
    uni, country_slug = row
    data = {c.name: getattr(uni, c.name) for c in University.__table__.columns}
    data["country_slug"] = country_slug
    return schemas.UniversityOut.model_validate(data)

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import (
    Country,
    CountrySection,
    Specialization,
    StudyLevel,
    Subject,
    SubjectSection,
    SubjectStudyLevel,
    University,
    university_subjects,
)
from app.routers.universities import offered_subjects
from app.schemas import schemas
from app.db.visibility import visible

router = APIRouter(tags=["subjects"])



def get_published_subject(db: Session, slug: str) -> Subject:
    subject = db.scalar(
        select(Subject).where(Subject.slug == slug, visible(db, Subject.status))
    )
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


def country_filter(db: Session, country: str | None):
    """WHERE clause for subject_sections: generic rows (no country) plus the rows of ?country=<slug>.

    Returns (clause, country_id). An unknown or unpublished slug behaves like no country.
    """
    if country:
        country_id = db.scalar(
            select(Country.id).where(Country.slug == country, visible(db, Country.status))
        )
        if country_id is not None:
            return (SubjectSection.country_id == country_id) | SubjectSection.country_id.is_(None), country_id
    return SubjectSection.country_id.is_(None), None


def prefer_country(rows, country_id):
    """Per block type: if the country has rows for it, show only those; otherwise the generic rows.

    So a country can replace "about" or the university list, and every block type it does
    not cover keeps its generic content.
    """
    if country_id is None:
        return list(rows)
    specific = {r.section for r in rows if r.country_id == country_id}
    return [r for r in rows if (r.country_id == country_id) == (r.section in specific)]


def owner_blocks(owner, preview: bool = False) -> dict[str, schemas.SectionItem | None]:
    """about / why / advertisement / cta stored as columns on a Subject or SubjectStudyLevel row.

    A block with an empty title is not shown. The id is derived from the owner row,
    so it is stable between requests (the frontend uses it as a React key).
    """
    def block(name: str, prefix: str):
        title = (getattr(owner, f"{prefix}_title") or "").strip()
        if not title:
            return None
        edit = None
        if preview:  # the Visual Editor must open the owner row and its columns, not a row that does not exist
            fields = [f"{prefix}_{x}" for x in ("title", "subtitle", "body", "url") if hasattr(owner, f"{prefix}_{x}")]
            edit = schemas.EditTarget(collection=owner.__tablename__, id=owner.id, fields=fields)
        return schemas.SectionItem(
            id=uuid.uuid5(owner.id, name),
            title=title,
            subtitle=getattr(owner, f"{prefix}_subtitle", None),
            body=getattr(owner, f"{prefix}_body", None),
            url=getattr(owner, f"{prefix}_url", None),
            edit=edit,
        )

    return {
        "about": block("about", "about"),
        "why": block("why", "why"),
        "advertisement": block("advertisement", "ad"),
        "cta": block("cta", "cta"),
    }


def build_page_sections(rows, owner=None, country_id=None, preview: bool = False) -> schemas.LevelPageSections:
    """Group published subject_sections rows into the blocks of a page.

    `owner` (Subject / SubjectStudyLevel row) supplies about / why / advertisement / cta
    from its own columns. Without it (specialization pages) they come from the rows.
    """
    country_blocks = {r.section for r in rows if country_id is not None and r.country_id == country_id}
    rows = prefer_country(rows, country_id)
    by_section: dict[str, list[schemas.SectionItem]] = {}
    for row in rows:
        by_section.setdefault(row.section, []).append(
            schemas.SectionItem.model_validate(row)
        )

    def first(name: str):  # about / why / advertisement / cta: only the first one is shown
        items = by_section.get(name, [])
        return items[0] if items else None

    blocks = owner_blocks(owner, preview) if owner is not None else {
        name: first(name)
        for name in ("about", "why", "advertisement", "cta")
    }
    for name in country_blocks & {"about", "why", "advertisement", "cta"}:  # country row replaces the owner's block
        blocks[name] = first(name)
    return schemas.LevelPageSections(
        about=blocks["about"],
        why=blocks["why"],
        industries=by_section.get("industry", []),
        companies=by_section.get("company", []),
        advertisement=blocks["advertisement"],
        cta=blocks["cta"],
        courses=by_section.get("course", []),
        destinations=by_section.get("destination", []),
        universities=by_section.get("university", []),
    )


@router.get("/subjects", response_model=list[schemas.SubjectListItem])
def list_subjects(country: str | None = None, university: str | None = None, db: Session = Depends(get_db)):
    """All published subjects, each with its published specializations.

    ?country=<slug> keeps only the subjects that country offers (published country_sections
    rows of type 'subject' linked to a subject). A country with none linked shows all subjects.
    ?university=<slug> keeps only the subjects that university offers (university_subjects). Unlike a country,
    a university with none linked returns an empty list: showing every subject would be wrong for it.
    """
    query = select(Subject).where(visible(db, Subject.status))
    if university:
        off = offered_subjects()
        query = query.where(
            Subject.id.in_(
                select(off.c.subject_id)
                .join(University, University.id == off.c.university_id)
                .where(University.slug == university, visible(db, University.status))
            )
        )
    if country:
        allowed = select(CountrySection.subject_id).where(
            CountrySection.section == "subject",
            visible(db, CountrySection.status),
            CountrySection.subject_id.is_not(None),
            CountrySection.country_id == select(Country.id).where(Country.slug == country).scalar_subquery(),
        )
        if db.scalar(select(allowed.subquery().c.subject_id).limit(1)) is not None:
            query = query.where(Subject.id.in_(allowed))
    subjects = db.scalars(query.order_by(Subject.display_order, Subject.name)).all()

    specs = db.scalars(
        select(Specialization)
        .where(
            visible(db, Specialization.status),
            Specialization.subject_id.in_([s.id for s in subjects]),
        )
        .order_by(Specialization.display_order, Specialization.name)
    ).all()

    grouped: dict = {}
    for sp in specs:
        grouped.setdefault(sp.subject_id, []).append(
            schemas.SpecializationOut.model_validate(sp)
        )

    return [
        schemas.SubjectListItem(
            **schemas.SubjectOut.model_validate(s).model_dump(),
            specializations=grouped.get(s.id, []),
        )
        for s in subjects
    ]


@router.get("/subjects/{slug}", response_model=schemas.SubjectDetail)
def get_subject(slug: str, country: str | None = None, db: Session = Depends(get_db)):
    subject = get_published_subject(db, slug)

    specializations = db.scalars(
        select(Specialization)
        .where(
            Specialization.subject_id == subject.id,
            visible(db, Specialization.status),
        )
        .order_by(Specialization.display_order, Specialization.name)
    ).all()

    study_levels = db.scalars(
        select(StudyLevel)
        .join(SubjectStudyLevel, SubjectStudyLevel.study_level_id == StudyLevel.id)
        .where(
            SubjectStudyLevel.subject_id == subject.id,
            visible(db, StudyLevel.status),
        )
        .order_by(StudyLevel.display_order, StudyLevel.name)
    ).all()

    where_country, country_id = country_filter(db, country)
    # Extra content blocks (why / industry / company / course / destination / university)
    section_rows = db.scalars(
        select(SubjectSection)
        .where(
            SubjectSection.subject_id == subject.id,
            # level / specialization rows belong to their own pages, not this one
            SubjectSection.study_level_id.is_(None),
            SubjectSection.specialization_id.is_(None),
            visible(db, SubjectSection.status),
            where_country,
        )
        .order_by(SubjectSection.display_order, SubjectSection.title)
    ).all()
    country_blocks = {r.section for r in section_rows if country_id is not None and r.country_id == country_id}
    section_rows = prefer_country(section_rows, country_id)

    by_section: dict[str, list[schemas.SectionItem]] = {}
    for row in section_rows:
        by_section.setdefault(row.section, []).append(
            schemas.SectionItem.model_validate(row)
        )
    blocks = owner_blocks(subject, bool(db.info.get("preview")))
    for name in country_blocks & {"about", "why", "advertisement", "cta"}:  # country row replaces the subject's block
        blocks[name] = by_section[name][0]

    return schemas.SubjectDetail(
        **schemas.SubjectOut.model_validate(subject).model_dump(),
        specializations=[
            schemas.SpecializationOut.model_validate(s) for s in specializations
        ],
        study_levels=[schemas.StudyLevelOut.model_validate(s) for s in study_levels],
        about=blocks["about"],
        why=blocks["why"],
        advertisement=blocks["advertisement"],
        cta=blocks["cta"],
        industries=by_section.get("industry", []),
        companies=by_section.get("company", []),
        courses=by_section.get("course", []),
        destinations=by_section.get("destination", []),
        universities=by_section.get("university", []),
    )


@router.get(
    "/subjects/{slug}/levels/{level_slug}",
    response_model=schemas.LevelPageSections,
)
def get_subject_level_sections(
    slug: str, level_slug: str, country: str | None = None, db: Session = Depends(get_db)
):
    """Extra content blocks of one Subject + Study Level page.

    A level with no row in study_levels (the frontend adds MBA / PGDM itself)
    simply has no blocks: it returns an empty page, not a 404.
    """
    subject = get_published_subject(db, slug)
    where_country, country_id = country_filter(db, country)
    level = db.scalar(select(StudyLevel).where(StudyLevel.slug == level_slug))
    if level is None:
        return schemas.LevelPageSections()
    link = db.scalar(
        select(SubjectStudyLevel).where(
            SubjectStudyLevel.subject_id == subject.id,
            SubjectStudyLevel.study_level_id == level.id,
        )
    )

    rows = db.scalars(
        select(SubjectSection)
        .where(
            SubjectSection.subject_id == subject.id,
            SubjectSection.study_level_id == level.id,
            SubjectSection.specialization_id.is_(None),
            visible(db, SubjectSection.status),
            where_country,
        )
        .order_by(SubjectSection.display_order, SubjectSection.title)
    ).all()
    return build_page_sections(rows, owner=link, country_id=country_id, preview=bool(db.info.get("preview")))


@router.get(
    "/subjects/{slug}/specializations/{spec_slug}/levels/{level_slug}/sections",
    response_model=schemas.LevelPageSections,
)
def get_specialization_level_sections(
    slug: str, spec_slug: str, level_slug: str, country: str | None = None, db: Session = Depends(get_db)
):
    """Extra content blocks of one Specialization + Study Level page
    (/subjects/engineering/civil-engineering/bachelors)."""
    subject = get_published_subject(db, slug)
    spec = db.scalar(
        select(Specialization).where(
            Specialization.subject_id == subject.id,
            Specialization.slug == spec_slug,
            visible(db, Specialization.status),
        )
    )
    if spec is None:
        raise HTTPException(status_code=404, detail="Specialization not found")
    where_country, country_id = country_filter(db, country)
    level = db.scalar(select(StudyLevel).where(StudyLevel.slug == level_slug))
    if level is None:  # MBA / PGDM are added by the frontend: no blocks for them
        return schemas.LevelPageSections()

    rows = db.scalars(
        select(SubjectSection)
        .where(
            SubjectSection.subject_id == subject.id,
            SubjectSection.specialization_id == spec.id,
            SubjectSection.study_level_id == level.id,
            visible(db, SubjectSection.status),
            where_country,
        )
        .order_by(SubjectSection.display_order, SubjectSection.title)
    ).all()
    return build_page_sections(rows, country_id=country_id)


@router.get(
    "/subjects/{slug}/specializations/{spec_slug}/sections",
    response_model=schemas.LevelPageSections,
)
def get_specialization_sections(
    slug: str, spec_slug: str, country: str | None = None, db: Session = Depends(get_db)
):
    """Extra content blocks of one Specialization page (same shape as a level page)."""
    subject = get_published_subject(db, slug)
    spec = db.scalar(
        select(Specialization).where(
            Specialization.subject_id == subject.id,
            Specialization.slug == spec_slug,
            visible(db, Specialization.status),
        )
    )
    if spec is None:
        raise HTTPException(status_code=404, detail="Specialization not found")
    where_country, country_id = country_filter(db, country)

    rows = db.scalars(
        select(SubjectSection)
        .where(
            SubjectSection.subject_id == subject.id,
            SubjectSection.specialization_id == spec.id,
            SubjectSection.study_level_id.is_(None),
            visible(db, SubjectSection.status),
            where_country,
        )
        .order_by(SubjectSection.display_order, SubjectSection.title)
    ).all()
    return build_page_sections(rows, country_id=country_id)


@router.get(
    "/subjects/{slug}/specializations",
    response_model=list[schemas.SpecializationOut],
)
def list_subject_specializations(slug: str, db: Session = Depends(get_db)):
    subject = get_published_subject(db, slug)
    return db.scalars(
        select(Specialization)
        .where(
            Specialization.subject_id == subject.id,
            visible(db, Specialization.status),
        )
        .order_by(Specialization.display_order, Specialization.name)
    ).all()

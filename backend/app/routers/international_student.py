from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import (
    Country,
    CountrySection,
    InternationalStudent,
    Specialization,
    StudyLevel,
    Subject,
)
from app.schemas import schemas
from app.services.international_pages import compose
from app.db.visibility import visible

router = APIRouter(tags=["international-student"])

# Blocks an editor can override in international_student (every filled column replaces the built block).
OVERRIDE_FIELDS = (
    "title", "meta_title", "intro", "overview",
    "eligibility_title", "eligibility_body", "specializations_intro",
    "courses_intro", "courses", "universities_intro", "universities",
    "exams_intro", "exams", "scholarships_intro", "scholarships",
    "application_title", "application_body", "visa_title", "visa_body",
    "cost_title", "cost_body", "intakes_intro", "intakes", "faq",
)
LIST_SECTIONS = ("course", "university", "exam", "scholarship", "intake")


def published_country(db: Session, slug: str) -> Country:
    country = db.scalar(select(Country).where(Country.slug == slug, visible(db, Country.status)))
    if country is None:
        raise HTTPException(status_code=404, detail="Country not found")
    return country


@router.get(
    "/international-student/{destination}/{subject}/{home}",
    response_model=schemas.InternationalStudentOut,
)
def get_international_student(
    destination: str,
    subject: str,
    home: str,
    spec: str | None = None,
    level: str | None = None,
    db: Session = Depends(get_db),
):
    """"Study <subject> in <destination> for students from <home>" (slugs). `spec` / `level` narrow it to a
    specialization and / or a study level of the subject. Built on request; reviewed overrides win.
    """
    dest = published_country(db, destination)
    frm = published_country(db, home)
    if dest.id == frm.id:
        raise HTTPException(status_code=404, detail="Home and destination are the same country")
    subj = db.scalar(select(Subject).where(Subject.slug == subject, visible(db, Subject.status)))
    if subj is None:
        raise HTTPException(status_code=404, detail="Subject not found")

    # What the page is about: "Engineering", "Civil Engineering", "Bachelors Civil Engineering".
    spec_row = None
    if spec:
        spec_row = db.scalar(
            select(Specialization).where(
                Specialization.subject_id == subj.id, Specialization.slug == spec, visible(db, Specialization.status)
            )
        )
        if spec_row is None:
            raise HTTPException(status_code=404, detail="Specialization not found")
    label = spec_row.name if spec_row else subj.name
    if level:
        lvl = db.scalar(select(StudyLevel).where(StudyLevel.slug == level))
        level_name = lvl.name if lvl else level.replace("-", " ").title()  # levels the website adds itself (MBA, PGDM)
        label = f"{level_name} {label}"

    rows = db.scalars(
        select(CountrySection)
        .where(
            CountrySection.country_id == dest.id,
            visible(db, CountrySection.status),
            CountrySection.section.in_(LIST_SECTIONS),
        )
        .order_by(CountrySection.display_order, CountrySection.title)
    ).all()
    sections: dict[str, list[dict]] = {}
    for r in rows:
        sections.setdefault(r.section, []).append(
            {"title": r.title, "subtitle": r.subtitle, "body": r.body, "url": r.url}
        )

    spec_names = [] if spec_row else list(
        db.scalars(
            select(Specialization.name)
            .where(Specialization.subject_id == subj.id, visible(db, Specialization.status))
            .order_by(Specialization.display_order, Specialization.name)
        )
    )

    page = compose(
        subject={"name": subj.name, "slug": subj.slug},
        label=label,
        dest={
            "name": dest.name, "slug": dest.slug, "country_code": dest.country_code,
            "eligibility_body": dest.eligibility_body, "application_body": dest.application_body,
            "visa_body": dest.visa_body, "cost_body": dest.cost_body,
        },
        home={"name": frm.name, "slug": frm.slug, "country_code": frm.country_code},
        sections=sections,
        specializations=spec_names,
    )

    # Reviewed overrides: written for this subject, else for every subject. Subject-specific wins block by block.
    overrides = db.scalars(
        select(InternationalStudent).where(
            InternationalStudent.destination_country_id == dest.id,
            InternationalStudent.home_country_id == frm.id,
            visible(db, InternationalStudent.status),
            or_(InternationalStudent.subject_id.is_(None), InternationalStudent.subject_id == subj.id),
        )
    ).all()
    reviewed = False
    override_ids: dict[str, str] = {}
    for row in sorted(overrides, key=lambda r: r.subject_id is not None):  # general first, subject-specific last
        for f in OVERRIDE_FIELDS:
            v = getattr(row, f)
            if v not in (None, "", []):
                page[f] = v
                override_ids[f] = str(row.id)
                reviewed = reviewed or row.is_reviewed
    page["is_reviewed"] = reviewed
    page["override_ids"] = override_ids
    return page

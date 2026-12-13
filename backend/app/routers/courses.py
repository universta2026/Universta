import re

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.visibility import visible
from app.models.models import Country, Course, Specialization, StudyLevel, Subject, University, course_specializations, course_subjects
from app.routers.universities import like_escape
from app.schemas import schemas

router = APIRouter(tags=["courses"])

MAX_PAGE_SIZE = 60
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def intake_months(start_dates: str | None) -> list[str]:
    """Month names mentioned in the free text of start_dates ("Feb, Jul" -> ["February", "July"])."""
    if not start_dates:
        return []
    words = {w.lower() for w in re.findall(r"[A-Za-z]+", start_dates)}
    return [m for m in MONTHS if m.lower() in words or m[:3].lower() in words]


def _fee(c: Course) -> str | None:
    text = (c.course_fee_text or c.university_fee_text or "").strip()
    return (text[:117] + "...") if len(text) > 120 else (text or None)


def _row(c: Course) -> schemas.UniversityCourse:
    return schemas.UniversityCourse(
        id=c.id, name=c.name, level=c.level, duration=c.duration, intake=intake_months(c.start_dates),
        fee=_fee(c), course_url=c.course_url,
    )


@router.get("/universities/{slug}/courses", response_model=schemas.UniversityCourses)
def university_courses(
    slug: str,
    limit: int = Query(10, ge=1, le=60),  # rows of the courses table
    per_subject: int = Query(5, ge=1, le=30),  # courses listed under each matched subject
    db: Session = Depends(get_db),
):
    """Courses of one university (courses table) and, per matched subject, the courses linked to it (course_subjects)."""
    uni_id = db.scalar(select(University.id).where(University.slug == slug, visible(db, University.status)))
    if uni_id is None:
        return schemas.UniversityCourses(total=0, courses=[], subjects=[])

    where = [Course.university_id == uni_id, visible(db, Course.status)]
    order = [Course.level, Course.name, Course.id]
    total = db.scalar(select(func.count()).select_from(Course).where(*where)) or 0
    top = db.scalars(select(Course).where(*where).order_by(*order).limit(limit)).all()

    # subject -> its courses at this university (published subjects only)
    pairs = db.execute(
        select(Subject, Course)
        .join(course_subjects, course_subjects.c.subject_id == Subject.id)
        .join(Course, Course.id == course_subjects.c.course_id)
        .where(*where, visible(db, Subject.status))
        .order_by(Subject.display_order, Subject.name, *order)
    ).all()
    grouped: dict = {}
    for subject, course in pairs:
        grouped.setdefault(subject.id, (subject, []))[1].append(course)

    return schemas.UniversityCourses(
        total=total,
        courses=[_row(c) for c in top],
        subjects=[
            schemas.UniversitySubjectCourses(
                subject=schemas.SubjectOut.model_validate(s), total=len(cs), courses=[_row(c) for c in cs[:per_subject]]
            )
            for s, cs in grouped.values()
        ],
    )


@router.get("/courses", response_model=schemas.CoursePage)
def list_courses(
    country: str | None = Query(None, max_length=150),
    university: str | None = Query(None, max_length=200),
    city: str | None = Query(None, max_length=200),
    level: str | None = Query(None, max_length=180),  # study level slug
    specialization: str | None = Query(None, max_length=200),  # specialization slug
    intake: str | None = Query(None, max_length=20),  # month name
    sort: str = Query("name", pattern="^(name|university)$"),
    page: int = Query(1, ge=1, le=100000),
    page_size: int = Query(24, ge=1, le=MAX_PAGE_SIZE),
    db: Session = Depends(get_db),
):
    conds = [visible(db, Course.status), visible(db, University.status)]
    if country:
        conds.append(or_(Country.slug == country, Course.country_code == country.upper()))
    if university and university.strip():
        conds.append(University.name.ilike(f"%{like_escape(university.strip())}%", escape="\\"))
    if city:
        conds.append(func.lower(University.city) == city.strip().lower())
    if level:
        # courses.level is the wording of the course ("Bachelor", "Master" ...); match on the first word of the study level name.
        name = db.scalar(select(StudyLevel.name).where(StudyLevel.slug == level))
        if not name:
            return schemas.CoursePage(items=[], total=0, page=page, page_size=page_size, pages=1)
        conds.append(Course.level.ilike(f"{like_escape(name.split()[0].rstrip(chr(39) + 's'))}%", escape="\\"))
    if specialization:
        conds.append(
            Course.id.in_(
                select(course_specializations.c.course_id)
                .join(Specialization, Specialization.id == course_specializations.c.specialization_id)
                .where(Specialization.slug == specialization)
            )
        )
    if intake and intake.capitalize() in MONTHS:
        conds.append(Course.start_dates.ilike(f"%{intake[:3]}%"))

    base = select(Course.id).select_from(Course).join(University, Course.university_id == University.id).outerjoin(Country, University.country_id == Country.id)
    total = db.scalar(select(func.count()).select_from(base.where(*conds).subquery())) or 0
    order = [University.name, Course.name] if sort == "university" else [Course.name, University.name]
    rows = db.execute(
        select(
            Course.id, Course.name, Course.duration, Course.start_dates, Course.course_url, Course.level,
            University.name.label("university_name"), University.slug.label("university_slug"),
            University.country_name, University.country_code, University.city,
        )
        .select_from(Course)
        .join(University, Course.university_id == University.id)
        .outerjoin(Country, University.country_id == Country.id)
        .where(*conds)
        .order_by(*order, Course.id)
        .limit(page_size)
        .offset((page - 1) * page_size)
    ).mappings().all()

    levels = {s.name.split()[0].rstrip("'s").lower(): s for s in db.scalars(select(StudyLevel))}
    items = []
    for r in rows:
        lv = levels.get((r["level"] or "").split(" ")[0].rstrip("'s").lower())
        items.append(
            schemas.CourseCard(
                id=r["id"], name=r["name"], duration=r["duration"], intake=intake_months(r["start_dates"]),
                course_url=r["course_url"], study_level=lv.name if lv else (r["level"] or ""), study_level_slug=lv.slug if lv else "",
                university_name=r["university_name"], university_slug=r["university_slug"],
                country_name=r["country_name"], country_code=r["country_code"], city=r["city"],
            )
        )
    return schemas.CoursePage(items=items, total=total, page=page, page_size=page_size, pages=max(1, -(-total // page_size)))

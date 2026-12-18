import re
import unicodedata
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import case, func, literal, or_, select, tuple_
from sqlalchemy.orm import Session, selectinload

from app.db.database import get_db
from app.db.visibility import is_visible, visible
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


# Every course belongs to one of the site's study levels (study_levels.slug). The university's own wording (courses.level)
# decides, except that the course name can make it an MBA, a Foundation or a Pathway programme.
WORD = r"\m(?:{})\M"
LEVEL_RULES = (  # (study level slug, regex on the course NAME) - checked first, in this order
    ("mba", WORD.format("MBA|Master of Business Administration")),
    ("foundation", r"^foundation (?:program|programme|studies|year|course|certificate|diploma)|\mfoundation (?:program|programme|studies|year)\M"),
    ("pathway", r"^pathway|\mpathway (?:program|programme|diploma|course)"),
)
LEVEL_WORDING = {  # courses.level (lower case) -> study level slug; "Not classified" has none
    "bachelor": "bachelors", "master": "masters", "doctorate": "phd", "diploma": "diploma",
    "graduate certificate": "pg", "graduate diploma": "pg", "certificate": "diploma", "associate degree": "diploma",
}


def level_slug_expr():
    """SQL expression: the study level slug of a course (NULL when it has none)."""
    return case(
        *[(Course.name.op("~*")(rx), slug) for slug, rx in LEVEL_RULES],
        *[(func.lower(Course.level) == w, slug) for w, slug in LEVEL_WORDING.items()],
        else_=None,
    )


def level_names(db: Session) -> dict[str, str]:
    return {slug: name for slug, name in db.execute(select(StudyLevel.slug, StudyLevel.name))}


def _fee(c: Course) -> str | None:
    text = (c.course_fee_text or c.university_fee_text or "").strip()
    return (text[:117] + "...") if len(text) > 120 else (text or None)


def _card_fee(course_text: str | None, uni_text: str | None, uni_audience: str | None) -> str | None:
    """Short fee for a course card: the course's own fee, else the university's international-student statement, else its first one."""
    if (course_text or "").strip():
        parts, aud = [p.strip() for p in course_text.split("||")], []
    else:
        parts, aud = [p.strip() for p in (uni_text or "").split("||")], [a.strip().lower() for a in (uni_audience or "").split("||")]
    parts = [p for p in parts if p]
    if not parts:
        return None
    pick = next((p for i, p in enumerate(parts) if i < len(aud) and "international" in aud[i]), parts[0])
    return (pick[:87].rstrip() + "...") if len(pick) > 90 else pick


def course_slug(name: str, university_slug: str, course_id: uuid.UUID | None = None) -> str:
    """Address of a course page: the course name, then the university ("bachelor-of-nursing-southern-cross-university").
    Course names repeat across universities, so the university slug is part of it. Computed, not stored: nothing to migrate.
    When one university lists the same name more than once (other level / page), pass course_id: the first 8 characters of
    the id go after the name so every course keeps its own address."""
    ascii_name = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode()
    words = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")[:120].strip("-")
    if course_id is not None:
        words = f"{words}-{str(course_id)[:8]}" if words else str(course_id)[:8]
    return f"{words}-{university_slug}" if words else university_slug


def repeated_names(db: Session, pairs) -> set[tuple]:
    """Of these (university_id, course name) pairs, the ones that more than one course row has."""
    pairs = list(set(pairs))
    if not pairs:
        return set()
    return {(r[0], r[1]) for r in db.execute(
        select(Course.university_id, Course.name).where(tuple_(Course.university_id, Course.name).in_(pairs))
        .group_by(Course.university_id, Course.name).having(func.count() > 1))}


def slug_of(c: Course, university_slug: str, repeated: set[tuple]) -> str:
    return course_slug(c.name, university_slug, c.id if (c.university_id, c.name) in repeated else None)


def _row(c: Course, university_slug: str = "", repeated: set[tuple] = frozenset()) -> schemas.UniversityCourse:
    return schemas.UniversityCourse(
        id=c.id, slug=slug_of(c, university_slug, repeated) if university_slug else "", name=c.name, level=c.level, duration=c.duration, intake=intake_months(c.start_dates),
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

    # per subject: the specializations (slug -> courses) this university really has courses in (same join the subject + specialization pages use)
    spec_rows = db.execute(
        select(course_subjects.c.subject_id, Specialization.slug, func.count(func.distinct(Course.id)))
        .select_from(Course)
        .join(course_subjects, course_subjects.c.course_id == Course.id)
        .join(course_specializations, course_specializations.c.course_id == Course.id)
        .join(Specialization, (Specialization.id == course_specializations.c.specialization_id) & (Specialization.subject_id == course_subjects.c.subject_id))
        .where(*where)
        .group_by(course_subjects.c.subject_id, Specialization.slug)
    ).all()
    spec_counts: dict = {}
    for subject_id, spec_slug, n in spec_rows:
        spec_counts.setdefault(subject_id, {})[spec_slug] = n

    shown = list(top) + [c for _, cs in grouped.values() for c in cs[:per_subject]]
    rep_names = repeated_names(db, ((c.university_id, c.name) for c in shown))
    return schemas.UniversityCourses(
        total=total,
        courses=[_row(c, slug, rep_names) for c in top],
        subjects=[
            schemas.UniversitySubjectCourses(
                subject=schemas.SubjectOut.model_validate(s), total=len(cs), courses=[_row(c, slug, rep_names) for c in cs[:per_subject]],
                specializations=spec_counts.get(s.id, {})
            )
            for s, cs in grouped.values()
        ],
    )


@router.get("/courses", response_model=schemas.CoursePage)
def list_courses(
    q: str | None = Query(None, max_length=200),  # course name search: every word must appear in the name
    country: str | None = Query(None, max_length=150),
    university: str | None = Query(None, max_length=200),
    university_slug: str | None = Query(None, max_length=200),  # exactly one university (its page), instead of a name search
    subject: str | None = Query(None, max_length=200),  # subject slug: courses matched to it (course_subjects)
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
    for word in (q or "").split()[:8]:
        conds.append(Course.name.ilike(f"%{like_escape(word)}%", escape="\\"))
    if country:
        conds.append(or_(Country.slug == country, Course.country_code == country.upper()))
    if university and university.strip():
        conds.append(University.name.ilike(f"%{like_escape(university.strip())}%", escape="\\"))
    if university_slug:
        conds.append(University.slug == university_slug)
    if subject:
        conds.append(
            Course.id.in_(
                select(course_subjects.c.course_id)
                .join(Subject, Subject.id == course_subjects.c.subject_id)
                .where(Subject.slug == subject)
            )
        )
    if city:
        conds.append(func.lower(University.city) == city.strip().lower())
    if level:
        conds.append(level_slug_expr() == level)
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
            Course.id, Course.university_id, Course.name, Course.duration, Course.start_dates, Course.course_url, Course.level, level_slug_expr().label("level_slug"),
            Course.course_fee_text, Course.university_fee_text, Course.university_fee_audience,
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

    names = level_names(db)
    rep_names = repeated_names(db, ((r["university_id"], r["name"]) for r in rows))
    items = []
    for r in rows:
        lslug = r["level_slug"] or ""
        items.append(
            schemas.CourseCard(
                id=r["id"], slug=course_slug(r["name"], r["university_slug"], r["id"] if (r["university_id"], r["name"]) in rep_names else None), name=r["name"], duration=r["duration"], intake=intake_months(r["start_dates"]),
                fee=_card_fee(r["course_fee_text"], r["university_fee_text"], r["university_fee_audience"]), course_url=r["course_url"], study_level=names.get(lslug) or (r["level"] or ""), study_level_slug=lslug,
                university_name=r["university_name"], university_slug=r["university_slug"],
                country_name=r["country_name"], country_code=r["country_code"], city=r["city"],
            )
        )
    return schemas.CoursePage(items=items, total=total, page=page, page_size=page_size, pages=max(1, -(-total // page_size)))


@router.get("/courses/{course_ref}", response_model=schemas.CourseOut)
def get_course(course_ref: str, db: Session = Depends(get_db)):
    """One course, by its address (<course name>-<university slug>) or, for old links, by its id."""
    opts = (selectinload(Course.university), selectinload(Course.specializations).selectinload(Specialization.subject))
    c = None
    try:
        c = db.scalar(select(Course).where(Course.id == uuid.UUID(course_ref), visible(db, Course.status)).options(*opts))
    except ValueError:  # not an id: an address
        ref = course_ref.strip().lower()
        unis = db.scalars(select(University).where(literal(ref).like(func.concat("%-", University.slug)), visible(db, University.status))).all()
        for u in sorted(unis, key=lambda x: len(x.slug), reverse=True):  # the longest university slug that fits
            rep_names = repeated_names(db, [(u.id, n) for n in db.scalars(select(Course.name).where(Course.university_id == u.id).group_by(Course.name).having(func.count() > 1))])
            for cand in db.scalars(select(Course).where(Course.university_id == u.id, visible(db, Course.status)).order_by(Course.id).options(*opts)):
                if slug_of(cand, u.slug, rep_names) == ref:
                    c = cand
                    break
            if c:
                break
    if not c or not is_visible(db, c.university.status):
        raise HTTPException(status_code=404, detail="Course not found")
    u = c.university
    lslug = db.scalar(select(level_slug_expr()).where(Course.id == c.id)) or ""
    lname = level_names(db).get(lslug) or (c.level or "")
    country_slug = db.scalar(select(Country.slug).where(Country.id == u.country_id)) if u.country_id else None
    matched = db.scalars(
        select(Subject)
        .join(course_subjects, course_subjects.c.subject_id == Subject.id)
        .where(course_subjects.c.course_id == c.id, visible(db, Subject.status))
        .order_by(Subject.display_order, Subject.name)
    ).all()
    return schemas.CourseOut(
        id=c.id, slug=slug_of(c, u.slug, repeated_names(db, [(u.id, c.name)])), name=c.name, duration=c.duration, intake=intake_months(c.start_dates), course_url=c.course_url,
        study_level=lname, study_level_slug=lslug,
        university_name=u.name, university_slug=u.slug, country_name=u.country_name, country_code=u.country_code, city=u.city,
        name_en=c.name_en, study_mode=c.study_mode, language_of_instruction=c.language_of_instruction, start_dates=c.start_dates,
        credits=c.credits, entry_requirements=c.entry_requirements, application_deadline=c.application_deadline,
        source_page_url=c.source_page_url, fee_status=c.fee_status, course_fee_text=c.course_fee_text,
        course_fee_audience=c.course_fee_audience, course_fee_source_url=c.course_fee_source_url,
        university_fee_text=c.university_fee_text, university_fee_audience=c.university_fee_audience,
        university_fee_basis=c.university_fee_basis, university_fee_source_url=c.university_fee_source_url,
        needs_verification=c.needs_verification, university_website=u.website, country_slug=country_slug,
        subjects=[schemas.SubjectOut.model_validate(s) for s in matched],
        specializations=[
            schemas.CourseSpecialization(name=sp.name, slug=sp.slug, subject_name=sp.subject.name, subject_slug=sp.subject.slug)
            for sp in sorted(c.specializations, key=lambda x: x.name)
        ],
    )

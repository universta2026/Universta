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


def _card_fee(course_text: str | None, uni_text: str | None, uni_audience: str | None, level_slug: str = "", course_name: str = "") -> str | None:
    """Short fee for a course card or table row: the amount from the fee texts (same rules as the course page), no long text."""
    return fee_headline(course_text, uni_text, uni_audience, level_slug, course_name)


def level_slug_of(name: str | None, level: str | None) -> str:
    """Python twin of level_slug_expr() for rows already loaded."""
    for slug, rx in LEVEL_RULES:
        if re.search(rx.replace(r"\m", r"\b").replace(r"\M", r"\b"), name or "", re.I):
            return slug
    return LEVEL_WORDING.get((level or "").lower(), "")


_CUR = r"(?:€|EUR|AU\$|A\$|NZ\$|US\$|C\$|\$|£|GBP|AUD|NZD|USD|CHF|FJD|PGK|SBD|TOP|RUB|₽|K)"
_AMT = r"\d{1,3}(?:[.,\s]\d{3})+(?:[.,]\d{1,2}|,-)?|\d+(?:[.,]\d{1,2}|,-)?"                  # '1,234.50', '1.234,50', '745,-'
_POST = r"(?:€|euros?|EUR|AUD|NZD|USD|GBP|CHF|RUB|roubles?|rubles?|₽)"
_MONEY = re.compile(
    rf"(?:{_CUR}\s?(?:{_AMT})(?:\s*(?:-|–|to)\s*{_CUR}?\s?(?:{_AMT}))?|(?:{_AMT})(?:\s*(?:-|–|to)\s*(?:{_AMT}))?\s?{_POST})", re.I)
_PER = re.compile(r"^\W{0,3}(?:\(?\s*)?(?:per|por|pro|a|/|each)\s*(year|annum|academic year|semester|term|trimester|month|credit(?: point)?|ECTS(?: credit)?|unit|subject|course|module)\b"
                  r"|^\W{0,3}(?:total|in total|for the (?:whole|entire) (?:course|programme))\b", re.I)


# an amount right after these words is not the tuition fee (deposit, semester contribution, application / exam fee ...)
_NOT_TUITION = re.compile(r"semester (?:fee|contribution)|semesterbeitrag|student (?:services|union)|administrative|administration fee|reserva|deposit|"
                          r"application fee|enrol(?:l)?ment fee|registration fee|exam(?:ination)? fee|prüfungsgebühr|resource fee|reduced|concession|"
                          r"amenities|insurance|ticket|accommodation|living|visa|health cover|scholarship|discount|reduction|book", re.I)
_NO_TUITION = re.compile(r"\bno (?:tuition|study) fees?\b|tuition[- ]free|free of tuition|do(?:es)? not charge (?:any )?tuition|keine studiengebühren|"
                         r"weder .{0,60}studiengebühren|\bab 0 ?€|\bfrom (?:€ ?0|0 ?€)\b|financed by (?:your|the) (?:practice|company) partner|"
                         r"studiengebühren .{0,60}abgeschafft|tuition fees (?:were|have been) abolished|übernimmt die studiengebühren|covers (?:the |all )?tuition fees", re.I)
# currency named once for a whole price list: '2025 fee schedule, per semester (SBD$): Bachelor of Fisheries 7,650';
# Spanish / Catalan price tables are in euros even when no € sign is printed ('Precio ... Grado en Derecho 5.040', 'Preu ... 10.708,20')
_LIST_CUR = re.compile(r"\((?:in )?(AUD|A\$|NZD|NZ\$|SBD\$?|FJD|PGK|TOP|USD|US\$|EUR|€|GBP|£|CHF)\)|\b(AUD|NZD|SBD|FJD|PGK|USD|EUR|GBP|A\$|NZ\$)\s*:|"
                       r"\b(precios?|preus?|honorarios|importe|tasas)\b", re.I)
_ANNUAL = re.compile(r"\b(?:annual|yearly)\b[^.$€£]{0,80}?(?:fees?|tuition|cost)[^.$€£]{0,100}?(?=(?:AU\$|A\$|NZ\$|US\$|\$|€|£|AUD|NZD|USD|EUR|GBP)\s?\d)", re.I)
# an amount labelled for international students: 'Scotland £12,550; Rest of UK £12,550; International £32,800'
_INTL = re.compile(r"\b(?:international|overseas|non-EU|non EU)(?: students?)?(?: fees?)?\s*[:\-–]?\s*(?:fee\s*)?", re.I)
_BARE = re.compile(r"(?<![\w.,$€£])\d{1,3}(?:[,.]\d{3})+(?:[.,]\d{2})?(?![\w%])")
_LEVEL_WORDS = {"bachelors": r"bachelor|undergraduate", "masters": r"master|postgraduate|graduate", "mba": r"mba|master|postgraduate",
                "phd": r"doctora|phd|research degree", "diploma": r"diploma|certificate|vocational", "pg": r"graduate (?:certificate|diploma)|postgraduate"}


def _amounts(p: str, tuition: bool = True) -> list[tuple[str, float]]:
    """Every fee amount in a text as (display text, numeric value). tuition=True skips deposits, semester contributions, exam fees ...;
    tuition=False returns only those non-tuition amounts."""
    out = []
    for m in _MONEY.finditer(p):
        amount = re.sub(r"\s+", " ", m.group(0)).strip()
        digits = re.sub(r"\D", "", amount)
        if len(digits) < 3 or re.fullmatch(r"(?:19|20)\d\d", digits):        # '$4', years like '2026' are not fees
            continue
        if bool(_NOT_TUITION.search(p[max(0, m.start() - 45): m.start()])) == tuition:
            continue
        per = _PER.search(p[m.end(): m.end() + 30])
        unit = (per.group(1) or "total") if per else None
        unit = unit if unit and "ECTS" in unit else unit.lower() if unit else None
        out.append((f"{amount} {'total' if unit == 'total' else 'per ' + unit}" if unit else amount, _value(amount)))
    return out


def _value(amount: str) -> float:
    """Numeric value of the first number in '22.500 €', '$1,234.50', '1.234,50 €', 'AU$36,000–AU$50,000'."""
    n = re.search(r"\d[\d.,\s]*", amount).group(0).strip().replace(" ", "")
    if re.search(r"[.,]\d{1,2}$", n):                         # decimal part
        n = re.sub(r"[.,]", "", n[:-3]) + "." + n[-2:] if n[-3] in ".," else re.sub(r"[.,]", "", n[:-2]) + "." + n[-1:]
    else:
        n = re.sub(r"[.,]", "", n)
    try:
        return float(n)
    except ValueError:
        return 0.0


def _amount(p: str) -> str | None:
    a = _amounts(p)
    return a[0][0] if a else None


_STOP = {"bachelor", "bachelors", "master", "masters", "degree", "programme", "program", "course", "university", "studies", "science",
         "arts", "with", "and", "the", "for", "honours", "diploma", "certificate", "graduate", "official", "online"}


def _name_words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-zà-ÿ]{4,}", s.lower())} - _STOP


def fee_headline(course_text: str | None, uni_text: str | None, uni_audience: str | None, level_slug: str = "", course_name: str = "") -> str | None:
    """Short fee for the course page header, always a number when the published fee text has one:
    1. the course's own fee text                       -> '€8,410 per year'
    2. a university line that names this course        -> '22.500 €'
    3. a university statement for this study level     -> 'Typical: AU$36,000–AU$50,000 per year'
    4. 'No tuition fees' when the university says so (Germany ...)
    5. any other university tuition amounts            -> 'From €6,300' (lowest listed) or the single amount
    6. only a semester contribution / admin fee        -> 'Semester fee: €331.80'
    None when nothing is published (the page then shows 'Not available - Contact a consultant')."""
    course_parts = [p.strip() for p in (course_text or "").split("||") if p.strip()]
    for p in course_parts:
        a = _amount(p)
        if a:
            return a
    uni_parts = [p.strip() for p in (uni_text or "").split("||") if p.strip()]
    if not course_parts and not uni_parts:
        return None
    # a line of the university fee text that names this course ('Master in Finance: Price: 22.500 €')
    own = _name_words(course_name)
    if own:
        for p in uni_parts:
            for seg in re.split(r"\s*[|;]\s*|(?<=[.)])\s+(?=[A-Z])", p):
                head = seg.split(":")[0] if ":" in seg else seg[:80]
                if own <= _name_words(head) or (len(own) >= 2 and len(own & _name_words(head)) >= len(own) - 0):
                    a = _amount(seg)
                    if a:
                        return a
    if any(_NO_TUITION.search(p) for p in course_parts + uni_parts):
        return "No tuition fees"
    lvl = _LEVEL_WORDS.get(level_slug)
    if lvl:
        aud = [a.strip().lower() for a in (uni_audience or "").split("||")]
        order = sorted(range(len(uni_parts)), key=lambda i: 0 if i < len(aud) and "international" in aud[i] else 1)
        for i in order:
            p = uni_parts[i]
            # a general statement for the level ('Bachelor's degrees can range ... per year'), not a price list of named programmes
            if re.search(rf"(?:{lvl})\w*(?:'s)?\s+(?:degrees?|programmes?|programs?|courses?|students?)\b[^.:]{{0,60}}?(?:range|cost|from|between|are|is|:)", p, re.I) \
                    and p.count(":") <= 1 and len(_MONEY.findall(p)) <= 2:
                a = _amount(p)
                if a and re.search(r"per |total", a):
                    return f"Typical: {a}"
    # other tuition amounts the university publishes: one amount as-is, several -> the lowest, as 'From ...'
    aud = [a.strip().lower() for a in (uni_audience or "").split("||")]
    intl = [p for i, p in enumerate(uni_parts) if i < len(aud) and "international" in aud[i]]
    for p in uni_parts + course_parts:                           # an explicitly annual tuition figure beats per-unit / per-credit prices
        m = _ANNUAL.search(p)
        if m:
            a = _amounts(p[m.end(): m.end() + 40])
            if a and a[0][1] >= 1000:
                return a[0][0] if re.search(r"per |total", a[0][0]) else f"{a[0][0]} per year"
    for p in uni_parts:                                          # 'International £32,800' inside a list of home / international rates
        for m in _INTL.finditer(p):
            a = _amounts(p[m.end(): m.end() + 40])
            if a and a[0][1] >= 50 and _MONEY.match(p[m.end():].lstrip()):
                return a[0][0]
    for group in (intl, uni_parts, course_parts):
        found = [a for p in group for a in _amounts(p) if a[1] >= 50]          # ignore tiny numbers (per-credit cents, '$8')
        if found:
            if len({a[0] for a in found}) == 1:
                return found[0][0]
            low = min(found, key=lambda a: a[1])
            return f"From {low[0]}"
    # price list whose currency is named once in a heading: numbers without a symbol next to them
    for p in course_parts + uni_parts:
        cur = _LIST_CUR.search(p)
        if cur:
            raw = (cur.group(1) or cur.group(2) or "EUR").upper()
            sym = {"EUR": "€", "€": "€", "GBP": "£", "£": "£", "SBD$": "SBD"}.get(raw, raw)
            nums = [(m.group(0), _value(m.group(0))) for m in _BARE.finditer(p[cur.end():]) if _value(m.group(0)) >= 100]
            if nums:
                low = min(nums, key=lambda x: x[1])
                per = re.search(r"per (year|semester|trimester|term|unit|subject|credit)", p, re.I)
                return f"{'From ' if len(nums) > 1 else ''}{sym} {low[0]}{' per ' + per.group(1).lower() if per else ''}"
    # no tuition amount at all: show the semester contribution / admin fee that is published
    for p in course_parts + uni_parts:
        extra = _amounts(p, tuition=False)
        if extra:
            return f"Semester fee: {extra[0][0]}" if re.search(r"semester|semesterbeitrag", p, re.I) else f"Fees from {extra[0][0]}"
    return None                                                    # fee text without any number: the header says 'Not available'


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
    lslug = level_slug_of(c.name, c.level)
    return schemas.UniversityCourse(
        id=c.id, slug=slug_of(c, university_slug, repeated) if university_slug else "", name=c.name, level=c.level, study_level_slug=lslug, duration=c.duration, intake=intake_months(c.start_dates),
        fee=_card_fee(c.course_fee_text, c.university_fee_text, c.university_fee_audience, lslug, c.name), course_url=c.course_url,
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
                fee=_card_fee(r["course_fee_text"], r["university_fee_text"], r["university_fee_audience"], lslug, r["name"]), course_url=r["course_url"], study_level=names.get(lslug) or (r["level"] or ""), study_level_slug=lslug,
                university_name=r["university_name"], university_slug=r["university_slug"],
                country_name=r["country_name"], country_code=r["country_code"], city=r["city"],
            )
        )
    return schemas.CoursePage(items=items, total=total, page=page, page_size=page_size, pages=max(1, -(-total // page_size)))


@router.get("/courses/{course_ref}", response_model=schemas.CourseOut)
def get_course(course_ref: str, db: Session = Depends(get_db)):
    """One course, by its address (<course name>-<university slug>) or, for old links, by its id."""
    opts = (selectinload(Course.university), selectinload(Course.content), selectinload(Course.specializations).selectinload(Specialization.subject))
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
        fee=fee_headline(c.course_fee_text, c.university_fee_text, c.university_fee_audience, lslug, c.name),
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
        content=schemas.CourseContentOut.model_validate(c.content) if c.content else None,
        specializations=[
            schemas.CourseSpecialization(name=sp.name, slug=sp.slug, subject_name=sp.subject.name, subject_slug=sp.subject.slug)
            for sp in sorted(c.specializations, key=lambda x: x.name)
        ],
    )

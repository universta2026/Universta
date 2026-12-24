"""Facts for a university page that are spread over other tables (GET /universities/<slug>/profile).

Sources, and how they are labelled on the page:
  * university-level text the crawler stored with the university's courses (course_contents rows whose field_sources say
    "<field>:university-level"): entry requirements, how to apply, scholarships, intakes, English-test scores, admissions contact.
  * the university's courses: number of courses / subjects / study levels, intake months, application fee in the fee text.
  * the country (countries.cost_body, country_sections): living costs, national scholarships and accepted language tests.
    These are COUNTRY facts and the page says so ("in Spain"); they are never presented as the university's own.
Nothing is estimated: a field with no source is None and the page shows "Not available - Contact a consultant".
"""
import html
import re
from collections import Counter

from sqlalchemy import text
from sqlalchemy.orm import Session

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MON = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DAY = r"(?:\d{1,2}(?:st|nd|rd|th)?\.?\s+(?:of\s+)?)?"
SEP = rf"(?:\s*(?:,|&|and|or|/|\+|;)\s*|\s+(?=\d{{1,2}}(?:st|nd|rd|th)?\.?\s+{MON}))"
LIST_D = rf"{DAY}{MON}\.?(?:\s+(?:19|20)\d\d)?(?:{SEP}{DAY}{MON}\.?(?:\s+(?:19|20)\d\d)?)*"
INTAKE = re.compile(rf"(?:(?:main |next |upcoming )?intakes?(?: dates?)?|(?:course |next |programme )?start dates?|starting dates?|classes start|"
                    rf"start of (?:studies|study|the programme|classes)|study start|begin(?:ning)? of studies|commencement)\s*[:\-–]\s*({LIST_D})", re.I)
NOT_INTAKE = re.compile(r"deadline|apply by|application|closing date|until|submit|enrol|decision|registration|interview|open day|webinar|event", re.I)

# English tests: name, then a score within a few words ('IELTS Academic 6.5', 'TOEFL iBT: 90', 'PTE Academic of 58')
TESTS = [("IELTS", r"IELTS(?:\s+Academic)?", 4.0, 9.0), ("TOEFL iBT", r"TOEFL(?:\s+iBT)?", 40, 120), ("PTE Academic", r"PTE(?:\s+Academic)?", 30, 90),
         ("Duolingo English Test", r"Duolingo(?:\s+English\s+Test)?", 70, 160), ("Cambridge C1 Advanced", r"(?:Cambridge\s+)?C1\s+Advanced|CAE", 160, 210)]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?:phone|tel\.?|telephone|call(?: us)?|teléfono|telefon)\s*:?\s*((?:\+|00)\d{1,3}[\s()/.-]*\d[\d\s()/.-]{6,16}\d|0\d{2,5}[\s/-]\d[\d\s/-]{4,12}\d)", re.I)
CONTACT_BOX = re.compile(r"admission|international|study|studium|info|apply|enquir|inquir|bewerb|zulassung|studienberatung|"
                         r"studierendensekretariat|future|prospective|student\.?(?:office|services)|secretar|admisiones|informacion|matricula", re.I)
APP_FEE = re.compile(r"application (?:fee|charge)|bewerbungsgebühr|tasa de (?:solicitud|preinscripción)", re.I)
NO_APP_FEE = re.compile(r"no application fee|application (?:is )?free(?: of charge)?|free (?:of charge )?application|without (?:an )?application fee", re.I)


def _months(s: str) -> list[str]:
    out = []
    for tok in re.findall(MON, s, re.I):
        m = next(x for x in MONTHS if x.lower().startswith(tok.lower()[:3]))
        if m not in out:
            out.append(m)
    return out


def _clean(t: str, limit: int = 700) -> str:
    """Readable text for the page: no HTML, no stray separators, cut at a sentence end near `limit`."""
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or ""))
    t = re.sub(r"\s*\|\s*", ". ", t)
    t = re.sub(r"\s{2,}", " ", t).strip(" .")
    if len(t) <= limit:
        return t + ("." if t and t[-1].isalnum() else "")
    cut = t[:limit]
    end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    return (cut[: end + 1] if end > limit * 0.4 else cut.rsplit(" ", 1)[0] + "…")


# a stored text only counts for a section when it is really about that topic (the crawler's field labels are not always right)
TOPIC = {
    "eligibility": re.compile(r"entry requirement|admission|entry|eligib|qualification|prerequisite|access requirement|requirements for|"
                              r"who can apply|ielts|toefl|zulassung|voraussetzung|hochschulreife|requisitos|acceso|bachillerato", re.I),
    "admission": re.compile(r"\bapply|application|^\s*enrol|enrol(?:l)?ment (?:process|procedure|steps|requirements)|submit|admission process|"
                            r"how to (?:apply|enrol)|bewerb|einschreib|solicitud|^\s*matrícula|preinscripci", re.I),
    "scholarships": re.compile(r"scholarship|bursar|grant|funding|financial aid|fee waiver|stipend|stipendi|becas?\b|ayudas", re.I),
}
NOISE = re.compile(r"vorherige seite|nächste seite|previous page|next page|cookie|javascript|sample timetable|menu|"
                   r"^\s*(?:topic|module|unit|chapter|lesson|tema|bloque)\s*\d", re.I)       # syllabus lines are not admission text


def _most_common(texts: list[str], topic: str | None = None) -> str | None:
    texts = [t.strip() for t in texts if t and len(t.strip()) > 60 and not NOISE.search(t)]
    if topic:
        # a text with a heading ('How to apply: ...') is judged by its heading, otherwise by its opening words
        def about(t: str) -> bool:
            head = t.split(":", 1)[0] if 0 < t.find(":") < 100 else t[:200]
            return bool(TOPIC[topic].search(head))
        texts = [t for t in texts if about(t)]
    return Counter(texts).most_common(1)[0][0] if texts else None


def _domain(url: str | None) -> str | None:
    m = re.search(r"https?://(?:www\.)?([^/]+)", url or "")
    return m.group(1).lower() if m else None


def english_tests(texts: list[str]) -> list[str]:
    """['IELTS 6.0', 'TOEFL iBT 80'] - the lowest score each test is asked with in the university's pages ('from' the minimum)."""
    found = {}
    blob = " ".join(texts)
    for name, rx, lo, hi in TESTS:
        for m in re.finditer(rf"\b(?:{rx})\b[^0-9.]{{0,30}}?(\d{{1,3}}(?:[.,]\d)?)", blob, re.I):
            v = float(m.group(1).replace(",", "."))
            if lo <= v <= hi:
                found[name] = min(found.get(name, v), v)
    return [f"{n} {('%g' % v)}" for n, v in found.items()]


def application_fee(texts: list[str]) -> str | None:
    from app.routers.courses import _amounts                      # same money parser as the course pages
    for t in texts:
        if NO_APP_FEE.search(t):
            return "No application fee"
    for t in texts:
        for m in APP_FEE.finditer(t):
            a = _amounts(t[m.end(): m.end() + 60], tuition=False) + _amounts(t[m.end(): m.end() + 60])
            if a:
                return a[0][0]
    return None


def country_living_costs(cost_body: str | None) -> list[str]:
    """Bullet points of the country's cost section that are about living costs / accommodation."""
    items = [html.unescape(re.sub(r"<[^>]+>", "", li)).strip() for li in re.findall(r"<li>(.*?)</li>", cost_body or "", re.S)]
    return [i for i in items if re.search(r"living|accommodation|rent|housing|a month|per month|monthly", i, re.I)]


def build_profile(db: Session, uni) -> dict:
    """uni: a University row. Returns the page facts (None = not available)."""
    rows = db.execute(text("""
        select cc.eligibility, cc.admission, cc.scholarships, cc.intakes, cc.field_sources, c.start_dates
        from courses c left join course_contents cc on cc.course_id = c.id
        where c.university_id = :u and c.status = 'published'"""), {"u": uni.id}).all()

    def uni_level(field: str) -> list[str]:
        idx = {"eligibility": 0, "admission": 1, "scholarships": 2, "intakes": 3}[field]
        return [r[idx] for r in rows if r[idx] and f"{field}:university-level" in (r[4] or "")]

    all_text = [t for r in rows for t in r[:4] if t]
    # intakes: months from the courses' start dates + labelled intake fields of the university-level text
    months = set()
    for r in rows:
        if r[5]:
            months.update(_months(r[5]))
    for t in uni_level("intakes"):
        for m in INTAKE.finditer(t):
            if not NOT_INTAKE.search(t[max(0, m.start() - 60): m.start()]):
                months.update(_months(m.group(1)))

    dom = _domain(uni.website)
    emails = [e for e in EMAIL.findall(" ".join(all_text)) if not re.search(r"example|domain|\.(png|jpg)$", e, re.I)]
    # an admissions / international-office address on the university's own domain (not a lecturer's or a test centre's)
    email = next((e for e in emails if dom and dom.split(".", 1)[-1] in e.lower() and CONTACT_BOX.search(e.split("@")[0])), None)
    phone = next((m.group(1).strip() for t in all_text for m in PHONE.finditer(t)
                  if len(re.sub(r"\D", "", m.group(1))) >= 8 and not re.fullmatch(r"(?:19|20)\d\d\s*[-–/]\s*(?:19|20)?\d\d", m.group(1).strip())), None)

    fee_texts = [t for (t,) in db.execute(text("""
        select coalesce(course_fee_text,'') || ' || ' || coalesce(university_fee_text,'') from courses
        where university_id = :u and status = 'published' and (course_fee_text is not null or university_fee_text is not null) limit 200"""),
        {"u": uni.id}).all()]

    country = db.execute(text("select name, cost_body from countries where id = :c"), {"c": uni.country_id}).first() if uni.country_id else None
    sections = db.execute(text("""select section, title, url from country_sections
        where country_id = :c and status = 'published' and section in ('scholarship', 'exam') order by display_order, title"""),
        {"c": uni.country_id}).all() if uni.country_id else []
    counts = db.execute(text("""
        select count(*) courses,
               (select count(distinct cs.subject_id) from course_subjects cs join courses c2 on c2.id = cs.course_id
                where c2.university_id = :u and c2.status = 'published') subjects,
               array_remove(array_agg(distinct c.level), null) levels
        from courses c where c.university_id = :u and c.status = 'published'"""), {"u": uni.id}).first()

    entry = _most_common(uni_level("eligibility"), "eligibility")
    apply_ = _most_common(uni_level("admission"), "admission")
    schol = _most_common(uni_level("scholarships"), "scholarships") or _most_common([r[2] for r in rows if r[2]], "scholarships")
    return {
        "courses_total": counts.courses or 0,
        "subjects_total": counts.subjects or 0,
        "levels": sorted(l for l in (counts.levels or []) if l and l != "Not classified"),
        "intakes": [m for m in MONTHS if m in months],
        "english_tests": english_tests(all_text) or None,
        "entry_requirements": _clean(entry) if entry else None,
        "how_to_apply": _clean(apply_) if apply_ else None,
        "scholarships": _clean(schol) if schol else None,
        "application_fee": application_fee(fee_texts + all_text),
        "email": email,
        "phone": phone,
        "country_name": country.name if country else None,
        "country_living_costs": country_living_costs(country.cost_body) if country else [],
        "country_scholarships": [{"title": t, "url": u} for s, t, u in sections if s == "scholarship"][:6],
        "country_language_tests": [t for s, t, _ in sections if s == "exam"][:8],
    }

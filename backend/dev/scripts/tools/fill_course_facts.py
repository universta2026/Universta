"""Fill the course page header facts (duration, intake) from text we already crawled from the official course pages.

course_contents holds the text of each course's official page (about / intakes / eligibility / admission). The header
of a course page reads courses.duration and courses.start_dates, which are almost always empty. This tool reads the stored
page text and takes a value ONLY when the page states it explicitly next to a clear label, e.g.
    "Duration: 4 semesters", "Standard period of study: 6 semesters", "2 years full-time", "Course length: 18 months"
    "Intakes: February, May & September", "Start date: September 2027", "Start of studies: winter semester"
Nothing is guessed: when the text does not say it plainly, the column stays empty and the page shows "Not available".
Values are written only into EMPTY columns (never overwrites).

Dry-run by default; --apply writes after a backup CSV; --restore <backup.csv> undoes it.
Usage:  python scripts/tools/fill_course_facts.py [--apply] [--restore BACKUP.csv] [--sample N]
"""
import argparse
import csv
import random
import re
import sys
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "europe_courses_etl" / "data" / "cleaning"

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MON = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
NUM = r"(?:\d+(?:[.,]\d)?(?:\s*(?:-|–|to)\s*\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|twelve|eighteen|twenty-four)"
UNIT = r"(?:years?|semesters?|trimesters?|terms?|months?|weeks?|academic years?)"

# ---------------------------------------------------------------- duration
DUR_LABELLED = re.compile(
    rf"(?:duration(?: of (?:the )?(?:programme|program|course|studies|study))?|standard period of study|regular period of study|period of study|"
    rf"length of (?:the )?(?:programme|program|course)|course length|programme length|program length|study duration|duration of study|"
    rf"course duration|programme duration|study form / duration|study format / duration)\s*(?:what's this\s*)?(?:full[- ]time|part[- ]time)?\s*[:\-–/]?\s*"
    rf"(?:approx\.?\s*|approximately\s*|typically\s*)?({NUM}\s*{UNIT}(?:\s*\(\s*{NUM}\s*{UNIT}\s*\))?)", re.I)
DUR_MODE = re.compile(rf"\b({NUM}\s*{UNIT})\s*(?:\(\s*)?(?:of\s+)?(full[- ]time|part[- ]time)\b", re.I)                 # '2 years full-time'
DUR_MODE2 = re.compile(rf"\b(full[- ]time|part[- ]time)\s*[:,/]?\s*({NUM}\s*{UNIT})\b", re.I)                          # 'Full-time: 3 years'


def clean_dur(v: str) -> str | None:
    v = re.sub(r"\s+", " ", v).strip(" .,;")
    n = re.match(r"(\d+(?:[.,]\d)?)", v)
    unit = re.search(r"(year|semester|trimester|term|month|week)", v, re.I).group(1).lower()
    if n:                                                               # sanity limits: ignore '120 months', '0 years' ...
        x = float(n.group(1).replace(",", "."))
        lim = {"year": (0.5, 8), "semester": (1, 14), "trimester": (1, 16), "term": (1, 16), "month": (3, 72), "week": (4, 156)}[unit]
        if not lim[0] <= x <= lim[1]:
            return None
    return v[:1].upper() + v[1:] if not v[0].isdigit() else v


# a duration phrase next to these words describes something else (credit, internship, a stay abroad, work experience ...)
NOT_DUR = re.compile(r"equivalent|credit|worth|exemption|advanced standing|recogni[sz]|internship|placement|abroad|exchange|experience|"
                     r"after|within|at least|minimum|maximum|up to|per|each|every|first|last|remaining|thesis|project|module|"
                     r"semester (?:fee|contribution)|visa|work|employ|deadline|valid|older than|ago", re.I)


def _ok(t: str, m: re.Match) -> bool:
    return not NOT_DUR.search(t[max(0, m.start() - 45): m.start()]) and not NOT_DUR.search(t[m.end(): m.end() + 25])


REQ_CTX = re.compile(r"completed|qualification|prior|previous|requirement|plus|at least|degree of|equivalent|holders?|applicants?", re.I)


def win(t: str, m: re.Match) -> str:
    return t[max(0, m.start() - 250): m.end() + 80]


def find_duration(texts: list[str], course: str = "", prose: list[str] = ()) -> str | None:
    """texts: labelled fields are trusted; prose (course description only) is used for 'N years full-time' phrases."""
    for t in texts:
        for m in DUR_LABELLED.finditer(t):
            v = clean_dur(m.group(1))
            if v and not NOT_DUR.search(t[m.end(): m.end() + 25]) and not foreign(win(t, m), course):
                mode = re.match(r"\s*(?:\(\s*)?(full[- ]time|part[- ]time)", t[m.end(): m.end() + 15], re.I)
                return f"{v} {mode.group(1).lower().replace(' ', '-')}" if mode else v
    for t in prose:
        for rx, gv, gm in ((DUR_MODE, 1, 2), (DUR_MODE2, 2, 1)):
            for m in rx.finditer(t):
                v = clean_dur(m.group(gv))
                if v and _ok(t, m) and not REQ_CTX.search(t[max(0, m.start() - 80): m.start()]) and not foreign(win(t, m), course):
                    return f"{v} {m.group(gm).lower().replace(' ', '-')}"
    return None


# ---------------------------------------------------------------- intake
LIST = rf"{MON}\.?(?:\s*(?:,|&|and|or|/|\+)\s*{MON}\.?)*"
# labelled fields only ('Start Date: March, July', 'INTAKES: February, June', 'Next intake: February 2027', 'Start of studies: 1 October')
DAY = r"(?:\d{1,2}(?:st|nd|rd|th)?\.?\s+(?:of\s+)?)?"
SEP = rf"(?:\s*(?:,|&|and|or|/|\+|;)\s*|\s+(?=\d{{1,2}}(?:st|nd|rd|th)?\.?\s+{MON}))"
LIST_D = rf"{DAY}{MON}\.?(?:\s+(?:19|20)\d\d)?(?:{SEP}{DAY}{MON}\.?(?:\s+(?:19|20)\d\d)?)*"
INTAKE_LABELLED = re.compile(
    rf"(?:(?:main |next |upcoming )?intakes?(?: dates?)?|(?:course |next |programme )?start dates?|starting dates?|classes start|"
    rf"start of (?:studies|study|the programme|classes)|study start|begin(?:ning)? of studies|commencement)\s*[:\-–]\s*({LIST_D})", re.I)
INTAKE_SEMESTER = re.compile(r"(?:intakes?|start of studies|study start|start(?:ing)? date|begin(?:ning)? of studies)\s*[:\-–]\s*"
                             r"((?:(?:in\s+the\s+|every\s+|each\s+)?(?:winter|summer)(?:\s*(?:and|&|/|or)\s*(?:winter|summer))?\s*(?:semester|term)s?))", re.I)
NOT_INTAKE = re.compile(r"deadline|apply by|application|closing date|until|submit|holiday|break|exam|enrol|decision|registration|"
                        r"interview|open day|info|webinar|event|results?|published|period", re.I)
TAGGED = re.compile(r"([A-Z][\w&'’ -]{3,70}?)\s*\((?:[BM]\.\s?[A-Za-z.]+|LL\.[BM]\.|MBA)\)")
STOP = {"bachelor", "master", "degree", "programme", "program", "of", "in", "and", "the", "science", "arts", "studies", "distance", "learning"}


def foreign(window: str, course: str) -> bool:
    """True when the text around a match names a DIFFERENT programme, e.g. a shared university page about another degree."""
    own = {w for w in re.findall(r"[a-zà-ÿ]{4,}", course.lower())} - STOP
    for m in TAGGED.finditer(window):
        words = {w for w in re.findall(r"[a-zà-ÿ]{4,}", m.group(1).lower())} - STOP
        if words and own and not words & own:
            return True
    return False


def norm_months(s: str) -> list[str]:
    out = []
    for tok in re.findall(MON, s, re.I):
        full = next(m for m in MONTHS if m.lower().startswith(tok.lower()[:3]))
        if full not in out:
            out.append(full)
    return sorted(out, key=MONTHS.index)


def find_intake(texts: list[str], course: str = "") -> str | None:
    for t in texts:
        for m in INTAKE_LABELLED.finditer(t):
            ctx = t[max(0, m.start() - 60): m.start()]
            if NOT_INTAKE.search(ctx) or NOT_INTAKE.search(m.group(0)) or foreign(win(t, m), course):
                continue
            months = norm_months(m.group(1))
            if months:
                return ", ".join(months)
    for t in texts:
        m = INTAKE_SEMESTER.search(t)
        if m and not NOT_INTAKE.search(t[max(0, m.start() - 60): m.start()]) and not foreign(win(t, m), course):
            v = re.sub(r"^(?:in\s+the|every|each)\s+", "", m.group(1).strip(), flags=re.I)
            v = re.sub(r"\s+", " ", v).lower()
            return v[:1].upper() + v[1:]
    return None


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--restore", metavar="BACKUP_CSV")
    ap.add_argument("--sample", type=int, default=0, help="print N random extractions with their source snippet")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    eng = create_engine(dotenv_values(ROOT.parent / ".env")["DATABASE_URL"])
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if a.restore:
        with open(a.restore, encoding="utf-8-sig", newline="") as f, eng.begin() as c:
            rows = list(csv.DictReader(f))
            for r in rows:
                c.execute(text("update courses set duration=nullif(:d,''), start_dates=nullif(:s,'') where id=:id"), {"d": r["duration"], "s": r["start_dates"], "id": r["id"]})
        print("restored", len(rows))
        return

    with eng.connect() as c:
        rows = c.execute(text("""
            select c.id, c.name, c.duration, c.start_dates, cc.about, cc.intakes, cc.eligibility, cc.admission, cc.field_sources, cc.verification
            from courses c join course_contents cc on cc.course_id = c.id
            where c.status = 'published' and cc.verification = 'Verified on official course page' and ((c.duration is null or c.duration = '') or (c.start_dates is null or c.start_dates = ''))""")).mappings().all()

    changes = []
    for r in rows:
        src = dict(p.strip().split(":", 1) for p in (r["field_sources"] or "").split(";") if ":" in p)
        texts = [r[k] for k in ("intakes", "about", "admission", "eligibility") if r[k] and src.get(k, "").strip() == "course page"]
        upd = {}
        if not r["duration"]:
            prose = [r["name"]] + [r[k] for k in ("about", "intakes") if r[k] and src.get(k, "").strip() == "course page"]
            d = find_duration(texts, r["name"], prose)
            if d:
                upd["duration"] = d[:100]
        if not r["start_dates"]:
            s = find_intake(texts, r["name"])
            if s:
                upd["start_dates"] = s[:300]
        if upd:
            changes.append((r, upd))

    print(f"courses checked: {len(rows)} | duration found: {sum('duration' in u for _, u in changes)} | intake found: {sum('start_dates' in u for _, u in changes)}")
    with open(OUT / f"facts_changes_{stamp}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "course", "duration", "start_dates"])
        for r, u in changes:
            w.writerow([r["id"], r["name"], u.get("duration", ""), u.get("start_dates", "")])
    if a.sample:
        random.seed(1)
        for r, u in random.sample(changes, min(a.sample, len(changes))):
            print(f"\n## {r['name'][:80]}\n   -> {u}")
            blob = " | ".join(t for t in (r["intakes"], r["about"], r["admission"], r["eligibility"]) if t)
            for v in u.values():
                key = re.escape(v.split(",")[0].split()[0])
                m = re.search(key, blob, re.I)
                if m:
                    print("   src:", blob[max(0, m.start() - 90): m.end() + 60].replace("\n", " "))
    if not a.apply:
        print("DRY RUN - nothing written. Re-run with --apply.")
        return
    backup = OUT / f"facts_backup_{stamp}.csv"
    with open(backup, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "duration", "start_dates"])
        for r, _ in changes:
            w.writerow([r["id"], r["duration"] or "", r["start_dates"] or ""])
    with eng.begin() as c:
        for r, u in changes:
            c.execute(text("update courses set " + ", ".join(f"{k}=:{k}" for k in u) + " where id=:id"), {**u, "id": r["id"]})
    print(f"APPLIED {len(changes)} courses. Backup: {backup}")


if __name__ == "__main__":
    sys.exit(main())

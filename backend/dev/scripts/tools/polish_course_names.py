"""Polish course names for display: remove scraped delimiters ('|', ' · ', ' • ') and card metadata.

Examples
  "Master's Degree in Finance | Madrid - Spanish - Full Time"   -> "Master's Degree in Finance"  (+ study_mode, language)
  "Diploma in Business Innovation | UniSC | University of ..."  -> "Diploma in Business Innovation"
  "Bachelor of Music | Piano"                                   -> "Bachelor of Music – Piano"
  "Media Studies Bachelor's programme Bachelor of Arts | Winter Semester B.A." -> "Media Studies (B.A.)"
  "6 Semesters | Full-time | Winter Semester Applied Mathematics (B.Sc.) More about the programme"
                                                                -> "Applied Mathematics (B.Sc.)"  (+ duration, study_mode)
  "MASTER IN MANAGEMENT | FINANCE (M.SC.)"                      -> "Master in Management – Finance (M.Sc.)"
  "Children&#039;s Literature MA" / "Diploma Of Accounting"     -> "Children's Literature MA" / "Diploma of Accounting"

Facts found in the removed text (study mode, language, duration, credits, start) are written to their own columns,
but only where those columns are still empty. Rows that are not courses at all (student projects, staff names,
info events, menu text, truncated titles) are set to status 'archived' (never shown, never deleted).

name and name_en are kept identical (same as clean_course_names.py). Dry-run by default;
--apply writes after saving a backup CSV; --restore <backup.csv> undoes it.

Usage:  python scripts/tools/polish_course_names.py [--apply] [--restore BACKUP.csv]
"""
import argparse
import csv
import html
import re
import sys
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parent))
from course_name_rules2 import stage2  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "europe_courses_etl" / "data" / "cleaning"
DASH = " – "

# ------------------------------------------------------------------ vocab
CITY = r"(?:Madrid|Barcelona|Valencia|Seville|Sevilla|Málaga|Malaga|Canarias|Tres Cantos|Alcobendas|Online)"
LANG = r"(?:Spanish|English|German|French|Italian|Portuguese|Catalan)"
MODE = r"(?:Full[- ]?Time|Part[- ]?Time|Hybrid|Online|Blended|Distance|Face to face|In person|On-campus|Dual)"
MODE_WORDS = re.compile(r"\b(?:full[- ]?time|part[- ]?time|hybrid|online|blended|distance|face to face|in person|on-campus|dual|while working|extra-occupational)\b", re.I)
DEGREE_WORD = re.compile(r"\b(?:Bachelor|Master|MBA|PhD|Doctor|Diploma|Certificate|Degree|Licen|Grado|Graduate|Postgraduate|Foundation|Associate)\b|\((?:[BM]\.?\s?[A-Z][A-Za-z.]*|LL\.?[BM]\.?|MBA|PhD)\)", re.I)

# a whole segment that is only metadata -> (column, value-extractor) or drop
SEG_CITY_LANG_MODE = re.compile(rf"^(?:({CITY})\s*-\s*)?({LANG})\s*-\s*({MODE})(?:\s*-\s*({CITY}))?$", re.I)
SEG_LANGUAGE = re.compile(r"^Language of instruction:\s*(.+)$", re.I)
SEG_MODE = re.compile(rf"^({MODE}(?:\s+(?:Study|Studies|degree|while working|Study While Working))?)(?:\s+.*)?$", re.I)
SEG_DURATION = re.compile(r"^(\d+(?:[.,-]\d+)?\s*(?:years?|semesters?|months?))$", re.I)
SEG_YEAR = re.compile(r"^(?:19|20)\d\d(?:/\d\d)?$")
SEG_MONTH = re.compile(r"^(?:January|February|March|April|May|June|July|August|September|October|November|December)(?:\s+and\s+\w+)?$", re.I)
SEG_SEMESTER = re.compile(r"^(?:Start:\s*)?(?:Summer|Winter|WS|SS)(?:\s*(?:and|/)\s*(?:Summer|Winter|WS|SS))?\s*[Ss]emesters?\*?\s*(.*)$", re.I)
SEG_LEVEL = re.compile(r"^(?:(?:Undergraduate|Postgraduate)\s*-\s*.+|TAFE|Doctorate|Master's Programme|Bachelor's Programme|Single Degree|Master)$", re.I)
SEG_LEVEL_ABBR = re.compile(r"^(?:Bachelor|Master)\s*\(([^)]+)\)$", re.I)                       # 'Master (LL.M.)'
SEG_CODE = re.compile(r"^(?:[A-Z]{2,4}\d{3,6}[A-Z]?|\d{5}VIC|[A-Z]{2}\d{3})$")                   # national training codes
SEG_DROP = re.compile(
    r"^(?:Curriculum|Study Plan|Internships and Employment|Professional Accreditation|start date|CV Review|Info Session|"
    r"Rank \d+(?:-\d+)? in \w+|no admission restrictions?|open admission|restricted admission|admission restricted|"
    r"with vocational training also without A-levels|being phased out|expiring|copy|Erasmus\+|Online (?:and distance )?degree.*|"
    r"Online(?: and (?:Blended|Distance))?(?:\s+(?:19|20)\d\d)?|Join Meeting|Microsoft Teams|Study Content|Fields of Work|Employers)$", re.I)
BRANDS = re.compile(r"^(?:Creative Campus|Grupo Planeta|Universidad Europea|UE(?:A| Valencia)?|Esneca|ECIB|ACM|UniSC|CEU UF3|UF3|RCUMC|"
                    r"RCU Escorial María Cristina|ISDE - BME|MGIMO|Domuni|ESLSCA|Allensbach University|ESCP Business School|"
                    r"Quadriga Hochschule Berlin|CIHE|University of the Sunshine Coast.*)$", re.I)

# not a course at all -> archive
JUNK = [
    ("student project / exhibition", lambda n, u: u == "Stuttgart University of Applied Sciences" and re.match(r"^(?:Bachelor|Master) [^|]+\|", n)),
    ("student project / exhibition", lambda n, u: u == "Media Design School" and "|" in n),
    ("student project / exhibition", lambda n, u: re.match(r"^Master \d+(?:\.\d)? \|", n)),
    ("staff / contact entry", lambda n, u: re.search(r"\bDipl\.-|\bProf\.? Dr\b|@", n)),
    ("event / info session", lambda n, u: re.search(r"Study Orientation Weeks|Info(?:rmation)? (?:Session|Event)|Join Meeting|Microsoft Teams|\bZoom\b|Talk & Q&A|Individual Advice", n, re.I)),
    ("menu / navigation text", lambda n, u: re.search(r"^(?:Degree Programmes|Study courses|MBA Program(?:me)?s MBA)|^Master programs\W*$|^(?:Bachelor|Master|MBA)(?: Exchange)? \| (?:Full-time Study|Dual.*|Part-time Stud.*|Erasmus\+)$|^Bachelor \(also Teaching\)|^CIHE \||^Certificate of qualification|^an \w+ Master|apply now\s*»?$", n, re.I)),
    ("truncated title", lambda n, u: re.search(r"(?:\.\.\.|…)$|\s(?:in|of|and|or|for|the)$", n, re.I)),
    ("document / portal text", lambda n, u: re.search(r"^master thesis$|application portal|^specific regulations|^completed Bachelor's degree|^Master contributes to", n, re.I)),
    ("not a title", lambda n, u: re.fullmatch(r"[a-z0-9]{15,}", n) or not re.search(r"[A-Za-zÀ-ÿ]{3,}", n) or re.fullmatch(r"\W*\([A-Z.]{2,6}\)\W*|\+?\d+ \(\w+\)", n) or n == uni_tokens(u)[1]),
]

# ------------------------------------------------------------------ casing
SMALL = {"of", "in", "and", "the", "for", "with", "to", "at", "on", "by", "a", "an", "or", "from", "into", "as", "de", "y", "e", "et", "und", "für", "en", "la", "del"}
KEEP_UPPER = {"MBA", "EMBA", "AI", "IT", "ICT", "HR", "UX", "UI", "VFX", "2D", "3D", "ADE", "BIM", "STEM", "ESO", "MBE", "LLM", "LLB", "PGCE", "PGDIP",
              "II", "III", "IV", "VI", "VII", "VIII", "EU", "UK", "USA", "NGO", "SME", "SMES", "ERP", "CRM", "SEO", "ESG", "R&D", "BBA", "DBA", "UN", "UNED", "UCM", "UAM", "UNIR", "UOC", "UPC", "UPM", "USAL", "USC", "UIB", "UMA", "UCLM", "TFG", "TFM", "GIS", "FP", "MIR", "TEFL", "CFA", "NLP", "PR"}
DEGREE_CASE = {"M.SC.": "M.Sc.", "B.SC.": "B.Sc.", "M.A.": "M.A.", "B.A.": "B.A.", "M.ENG.": "M.Eng.", "B.ENG.": "B.Eng.", "M.ED.": "M.Ed.", "B.ED.": "B.Ed.",
               "LL.M.": "LL.M.", "LL.B.": "LL.B.", "PHD": "PhD", "MSC": "MSc", "BSC": "BSc", "MENG": "MEng", "BENG": "BEng", "MPHIL": "MPhil", "MRES": "MRes",
               "BA": "BA", "MA": "MA", "M.SC": "M.Sc.", "B.SC": "B.Sc.", "M.ENG": "M.Eng.", "B.ENG": "B.Eng.", "M.A": "M.A.", "B.A": "B.A.", "B.MUS.": "B.Mus.", "M.MUS.": "M.Mus.", "B.F.A.": "B.F.A.", "M.F.A.": "M.F.A."}


COMMON_SHORT = {"LAW", "ART", "ARTS", "DATA", "FOOD", "LAND", "CARE", "FILM", "EAST", "WEST", "NORTH", "SOUTH", "ASIAN", "MUSIC", "YEAR", "WORK",
                "LIFE", "CITY", "PLAN", "WEB", "SPORT", "GAME", "GAMES", "MEDIA", "SOUND", "DANCE", "DRAMA", "CLASS", "TERM", "OPEN", "DAYS", "GET",
                "TOUCH", "NEW", "HIGH", "TRADE", "BEING", "OUT", "STUDY", "WINE", "FINE", "NURSE", "CHILD", "YOUTH", "SOCIAL", "OR", "AT", "TO",
                "BY", "ON", "AS", "FROM", "WITH", "THE", "AND", "OF", "IN", "FOR", "A", "AN"}


def smart_title(s: str) -> str:
    """'MASTER IN MANAGEMENT – FINANCE (M.SC.)' -> 'Master in Management – Finance (M.Sc.)'."""
    out = []
    for i, tok in enumerate(re.split(r"(\s+|[()/–\-,:+&])", s)):
        if not tok or not re.search(r"\w", tok):
            out.append(tok)
            continue
        up = tok.upper()
        if up in DEGREE_CASE:
            out.append(DEGREE_CASE[up])
        elif up in KEEP_UPPER:
            out.append(up)
        elif tok.lower() in SMALL and any(re.search(r"\w", t) for t in out):
            out.append(tok.lower())
        else:
            low = tok.lower()
            out.append(low[:1].upper() + low[1:])
    return "".join(out)


def fix_case(s: str) -> str:
    letters = [c for c in s if c.isalpha()]
    if len(letters) >= 8 and sum(c.isupper() for c in letters) / len(letters) > 0.8:
        s = smart_title(s)
    else:
        # a shouted run inside a normal title: 'Bachelor's Degree in EAST ASIAN STUDIES', 'Certificate III IN COMMERCIAL COOKERY'
        run = re.compile(r"(?<![\w.])(?:[A-ZÀ-Ý][A-ZÀ-Ý'’&.-]*\s+)+[A-ZÀ-Ý][A-ZÀ-Ý'’&.-]*(?![\w])")

        def fix_run(m):
            words = m.group(0).split()
            letters = sum(len(re.sub(r"[^A-ZÀ-Ý]", "", w)) for w in words)
            if letters < 7 or all(re.sub(r"[^A-Z]", "", w) in KEEP_UPPER or len(w) <= 3 for w in words):
                return m.group(0)
            # short all-caps tokens are usually acronyms (CEF, UCLA, ESGCI) - keep them, unless they are ordinary words
            parts = re.split(r"(\s+)", m.group(0))
            fixed = []
            for i, w in enumerate(parts):
                core = re.sub(r"[^A-ZÀ-Ý]", "", w)
                if not core or w.isspace() or (len(core) <= 5 and core not in COMMON_SHORT and w.lower() not in SMALL):
                    fixed.append(w)
                else:
                    t = smart_title(w)
                    fixed.append(t.lower() if w.lower() in SMALL and (i or m.start()) else t)
            return "".join(fixed)
        s = run.sub(fix_run, s)
        s = re.sub(r"\((?:B|M)\.(?:SC|ENG|A)\.?\)", lambda x: "(" + DEGREE_CASE.get(x.group(0)[1:-1].upper().rstrip(".") + ".", x.group(0)[1:-1]) + ")", s)
    # 'Diploma Of Accounting', 'Building And Construction' -> lower-case joining words inside a title
    s = re.sub(r"(?<=[\w)] )(Of|And|In|For|With|To|At|On)(?= [A-Z(])", lambda m: m.group(1).lower(), s)
    if s[:1].islower():
        s = s[:1].upper() + s[1:]
    return s


# ------------------------------------------------------------------ helpers
def basic(s: str) -> str:
    for _ in range(2):
        s = html.unescape(s)
    s = re.sub(r"[​‌‍﻿]", "", s).replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def tidy(s: str) -> str:
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"\s+\)", ")", s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\s+([,.;:])", r"\1", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"^[\s|·•;:,\-–]+|[\s|·•;:,\-–]+$", "", s)
    return s.strip()


def uni_tokens(uni: str) -> tuple[str, str]:
    words = re.findall(r"[A-Za-zÀ-ÿ]+", uni)
    initials = "".join(w[0] for w in words if w[0].isupper())
    return uni.lower(), initials


def is_brand(seg: str, uni: str) -> bool:
    if BRANDS.match(seg):
        return True
    low, initials = uni_tokens(uni)
    sl = seg.lower()
    if len(sl) > 3 and (sl in low or low in sl):
        return True
    if re.fullmatch(r"[A-Z]{2,6}", seg) and (seg in initials or seg in uni.upper().split()):
        return True
    return False


class Facts(dict):
    def put(self, k, v):
        if v and not self.get(k):
            self[k] = re.sub(r"\s+", " ", v).strip()


def norm_mode(v: str) -> str:
    v = re.sub(r"(?i)full[- ]?time", "Full-time", v.strip())
    v = re.sub(r"(?i)part[- ]?time", "Part-time", v)
    return v[:1].upper() + v[1:]


def classify(seg: str, uni: str, facts: Facts, first: bool = False) -> str | None:
    """Return None when the segment is metadata (facts are stored), else the (possibly trimmed) text to keep."""
    m = re.fullmatch(r"(\d+)\s*ECTS", seg)
    if m:
        facts.put("credits", f"{m.group(1)} ECTS")
        return None
    m = re.fullmatch(r"Start (?:in|every) (.+)", seg, re.I)
    if m:
        facts.put("start", m.group(1))
        return None
    m = SEG_CITY_LANG_MODE.match(seg)
    if m:
        facts.put("language", m.group(2).title())
        facts.put("mode", norm_mode(m.group(3)))
        facts.put("campus", m.group(1) or m.group(4))
        return None
    m = SEG_LANGUAGE.match(seg)
    if m:
        facts.put("language", m.group(1))
        return None
    if SEG_DROP.match(seg) or SEG_LEVEL.match(seg) or SEG_CODE.match(seg) or SEG_YEAR.match(seg) or is_brand(seg, uni):
        if re.search(r"\bonline\b", seg, re.I):
            facts.put("mode", "Online")
        return None
    m = SEG_DURATION.match(seg)
    if m:
        facts.put("duration", m.group(1))
        return None
    if SEG_MONTH.match(seg):
        facts.put("start", seg)
        return None
    m = re.match(r"^Start:\s*(.+)$", seg, re.I)
    if m:
        facts.put("start", m.group(1))
        return None
    m = SEG_SEMESTER.match(seg)
    if m:
        facts.put("start", re.sub(r"\*", "", seg.split(m.group(1))[0] if m.group(1) else seg))
        return f"@@{m.group(1)}" if m.group(1) else None          # rest (degree abbr / school type) handled by caller
    m = SEG_LEVEL_ABBR.match(seg)
    if m:
        return f"@@({m.group(1)})"
    m = SEG_MODE.match(seg)
    if m and not first and not DEGREE_WORD.search(seg):
        facts.put("mode", norm_mode(m.group(1)))
        return None
    if not first and len(MODE_WORDS.findall(seg)) >= 2 and not DEGREE_WORD.search(seg):   # 'English Face to face 4-5 years Full-Time ...'
        return None
    return seg


DEG_ABBR = re.compile(r"\b([BM]\.\s?(?:Sc|A|Ed|Eng|Mus|F\.A)\.|LL\.[BM]\.|MBA)", re.I)


def paderborn(head: str, extra: str) -> str | None:
    """'Media Studies Bachelor's programme Bachelor of Arts' + 'B.A.' -> 'Media Studies (B.A.)'."""
    abbr = DEG_ABBR.search(extra)
    abbr = DEGREE_CASE.get(abbr.group(1).upper().replace(" ", ""), abbr.group(1)) if abbr else None
    m = re.match(r"^(.+?)\s+(?:Bachelor's|Master's) programme\s+(?:Bachelor|Master) of \w+$", head)
    if m and abbr:
        return f"{re.sub(r'\s*\((?:G|BK|SP|HRSGe|GyGe)\)', '', m.group(1))} ({abbr})"
    m = re.match(r"^(.+?)\s+Subject(?: in the .+? programme)?\s+(?:Bachelor|Master) of (?:Arts|Science)$", head)
    if m and abbr:
        return f"{re.sub(r'\s*\((?:G|BK|SP|HRSGe|GyGe)\)', '', m.group(1))} ({abbr})"
    m = re.match(r"^(.+?)\s+(?:Subject in Teacher Training|Teaching subject for .+?)(?:\s+\(?[A-Z][A-Za-z]{0,3}\)?)?\s+(?:Bachelor|Master) of Education$", head, re.I)
    if m and abbr:
        school = re.sub(r"\s*\([A-Za-z]+\)?\s*$", "", extra.split(re.search(DEG_ABBR, extra).group(0), 1)[1]).strip(" *")
        school = smart_title(school.lower()) if school else ""
        subj = re.sub(r"\s+(?:Subject|Teaching)$", "", m.group(1))
        return f"{subj} Teacher Training{DASH + school if school else ''} ({abbr})"
    return None


def clean(raw: str, uni: str):
    """-> (new_name, facts, junk_reason)"""
    facts = Facts()
    s = basic(raw)
    for reason, rule in JUNK:
        if rule(s, uni):
            return s, facts, reason

    # whole-name patterns
    m = re.match(r"^(\d+\s+Semesters)\s*\|\s*(Full-time|Part-time|Dual(?: Study)?)\s*\|\s*(?:Winter|Summer)(?:/(?:Winter|Summer))? Semester\s+(.+?)(?:\s+More about the programme)?$", s, re.I)
    if m:                                                           # Mittweida cards
        facts.put("duration", m.group(1)); facts.put("mode", m.group(2))
        s = m.group(3)
    s = re.sub(r"\s+(?:to the (?:page|side) for more details|More about the programme)\b", "", s, flags=re.I)
    m = re.match(r"^(.+?\([^)]*\))\s+Start:\s*(.+?)(?:\s*\|.*)?$", s)       # Saarland: 'X (B.Sc.) Start: WS/SS | ... | Language of instruction: German'
    if m:
        lang = re.search(r"Language of instruction:\s*(.+)$", s)
        facts.put("start", m.group(2)); facts.put("language", lang.group(1) if lang else None)
        s = m.group(1)
    m = re.search(r"\s*\(([^()]*(?:CRICOS|AQF)[^()]*)\);?$", s)              # '(1.0 Year; AQF Level 8; CRICOS Code: 115635J);'
    if m:
        d = re.search(r"(\d+(?:\.\d+)?\s*Years?)", m.group(1))
        facts.put("duration", d.group(1) if d else None)
        s = s[: m.start()]
    s = re.sub(r"\s*:\s*Rank \d+(?:-\d+)? worldwide.*$", "", s)            # EBS rankings
    s = re.sub(r"\s*:\s*Program$", "", s)
    s = re.sub(r"\s+Programme\s+[-–]\s+Turn Your Passion into a Profession$", "", s)
    s = re.sub(r"\s+located@\w+$", "", s)
    # Russian programme cards: "Bachelor's degree Form: full-time 12.03.02 «Optical Engineering» Beam Energy Devices"
    m = re.match(r"^(Bachelor's|Master's|Specialist(?:'s)?|Postgraduate) degree Form: (.+?) \d\d\.\d\d\.\d\d «\s*(.+?)\s*» ?(.*)$", s)
    if m:
        facts.put("mode", norm_mode(m.group(2)))
        prog, profile = m.group(3), m.group(4).strip()
        lvl = "Specialist" if m.group(1).startswith("Specialist") else m.group(1)
        s = f"{lvl} Degree in {prog}" + (f"{DASH}{profile}" if profile and profile.lower() != prog.lower() else "")
    # card text after the title: "Master Applied Ethics (M.A.) 4 semesters (90 ECTS) ... learn more »"
    m = re.match(r"^(.+?\((?:[BM]\.\s?[A-Z][A-Za-z.]*|LL\.[BM]\.|MBA)\))\s+(\d+\s+[Ss]emesters)\s*(?:\((\d+)\s*ECTS\))?.*?(?:learn more\s*»)?$", s)
    if m:
        facts.put("duration", m.group(2)); facts.put("credits", f"{m.group(3)} ECTS" if m.group(3) else None)
        s = re.sub(r"^(?:Health and Nursing|Business and Law|Engineering|Social Sciences|Design|Media)\s+(?:(?:Bachelor|Master)\s+)?(?=\S)", "", m.group(1))
    s = re.sub(r"\s*(?:learn more|read more|more info)\s*»\s*$", "", s, flags=re.I)
    # guillemets: trailing «…» becomes a sub-title, paired ones become quotes, stray ones go
    s = re.sub(r"\s*«\s*([^«»]+?)\s*»?\s*$", lambda x: f"{DASH}{x.group(1)}", s)
    s = re.sub(r"«\s*([^«»]+?)\s*»", r"“\1”", s)
    s = re.sub(r"\s*[«»]\s*", " ", s).strip()
    s = re.sub(r"\s+Start:\s*Coming soon$", "", s, flags=re.I)
    s = re.sub(r"(?i)(?<=\w) FACULTY OF [\w ]+$", "", s) if re.match(r"(?i)^(?:BACHELOR|DOUBLE DEGREE|MASTER|UNIVERSITY MASTER)", s) else s
    m = re.match(r"^(.+?) \((?:Bachelor|Master)\) ((?:Bachelor|Master) of [A-Z]\w+(?: [A-Z]\w+)?) \((\d+) LP\s*\)(?:,\s*admission .*)?$", s)
    if m:                                                           # '(Master) Master of Science (120 LP ), admission restricted (...)'
        facts.put("credits", f"{m.group(3)} ECTS")
        s = f"{m.group(1)}{DASH}{m.group(2)}"

    # split on delimiters (only spaced bullets, so 'Col·legi' / 'Ing•Bau' stay)
    parts = [p.strip() for p in re.split(r"\s*\|\s*|\s+[·•]\s*|\s*[·•]\s+", s) if p.strip()]
    if len(parts) > 1 or s.endswith(";"):
        keep = []
        for i, p in enumerate(parts):
            r = classify(p, uni, facts, first=i == 0)
            if r is not None:
                keep.append(r)
        head = keep[0] if keep and not keep[0].startswith("@@") else ""
        extras = [k[2:] for k in keep if k.startswith("@@")]
        rest = [k for k in keep[1:] if not k.startswith("@@")]
        if head and extras:
            p = paderborn(head, extras[0])
            if p:
                head, extras = p, []
            else:
                abbr = DEG_ABBR.search(extras[0])
                if abbr and abbr.group(1).lower().replace(" ", "") not in head.lower().replace(" ", ""):
                    head = f"{head} ({DEGREE_CASE.get(abbr.group(1).upper(), abbr.group(1))})"
                elif extras[0].startswith("("):
                    head = f"{head} {extras[0]}"
        # a second full degree title (two programmes glued together) -> keep the first one only
        rest = [r for r in rest if not (DEGREE_WORD.search(head) and (re.match(r"^(?:Bachelor|Master|MBA|Doctor|PhD|Diploma|University Master)", r)
                                                                  or (re.search(r"\([BM]\.", r) and re.search(r"\([BM]\.", head))))]
        # trailing mode words inside the title ('Master Ethics Part-time while working', 'PhD in Management Face to face')
        if head:
            mm = re.search(rf"\s+({MODE}(?:\s+while working)?)(?:\s+\d.*)?$", head, re.I)
            if mm and not re.search(r"\bOnline$", head):
                facts.put("mode", norm_mode(mm.group(1)))
                head = head[: mm.start()]
            ex = re.search(r"\s+(?:also\s+)?extra-occupational$", head)
            if ex:
                facts.put("mode", "Part-time alongside work"); head = head[: ex.start()]
            head = re.sub(r"\s+([BM]\.\s?(?:Sc|A|Eng|Ed|Mus)\.)$", lambda x: f" ({x.group(1)})", head)   # 'Master Film M.A.' -> 'Master Film (M.A.)'
            pt = re.search(r"\s+part-time$", head)
            if pt:
                facts.put("mode", "Part-time"); head = head[: pt.start()]
        s = head
        if rest:
            joined = DASH.join([head] + rest) if head else DASH.join(rest)
            s = joined if len(joined) <= 140 else (head or rest[0])
        if not s:
            s = basic(raw)
        # Victoria University course codes left in the title: 'Bachelor of Biomedicine HBBM'
        if re.search(r"Victoria University|TAFE|Kangan", uni):
            s = re.sub(r"\s+(?:[A-Z]{4}|[A-Z]{3}\d{5})$", "", s)
        # bullets inside the head (Munich School of Philosophy): '4-8 semesters', '120 ECTS'
        for p in parts[1:]:
            if re.fullmatch(r"\d+(?:-\d+)?\s*semesters", p, re.I):
                facts.put("duration", p)
            elif re.fullmatch(r"\d+\s*ECTS", p):
                facts.put("credits", p)

    s = fix_case(tidy(s))
    s, reason = stage2(s, uni, facts)                # second-stage rules: card fields, sentences, menus, CVs ...
    s = fix_case(tidy(s)) if not reason else s
    return (s or basic(raw)), facts, reason


# ------------------------------------------------------------------ main
COLS = {"mode": "study_mode", "language": "language_of_instruction", "duration": "duration", "credits": "credits", "start": "start_dates"}
LIMITS = {"study_mode": 60, "language_of_instruction": 100, "duration": 100, "credits": 60, "start_dates": 300}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--restore", metavar="BACKUP_CSV")
    a = ap.parse_args()
    eng = create_engine(dotenv_values(ROOT.parent / ".env")["DATABASE_URL"])
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fields = ["name", "name_en", "status", *COLS.values()]

    if a.restore:
        with open(a.restore, encoding="utf-8-sig", newline="") as f, eng.begin() as c:
            rows = list(csv.DictReader(f))
            for r in rows:
                c.execute(text("update courses set " + ", ".join(f"{k}=nullif(:{k},'')" for k in fields if k != "name") + ", name=:name where id=:id"),
                          {k: r[k] for k in ["id", *fields]})
        print("restored", len(rows), "rows")
        return

    with eng.connect() as c:
        rows = c.execute(text("select c.id, c.country_code, u.name uni, " + ", ".join("c." + k for k in fields) +
                              " from courses c join universities u on u.id = c.university_id where c.status <> 'archived'")).mappings().all()

    changes, junk = [], []
    for r in rows:
        new, facts, reason = clean(r["name"], r["uni"])
        if reason:
            junk.append({"id": r["id"], "country": r["country_code"], "uni": r["uni"], "name": r["name"], "reason": reason})
            continue
        upd = {}
        if new != r["name"]:
            upd["name"] = new[:500]
        if new != r["name"] and (r["name_en"] or "") in ("", r["name"]) or (r["name_en"] and basic(r["name_en"]) != r["name_en"]):
            upd["name_en"] = new[:500]
        for k, col in COLS.items():
            if facts.get(k) and not r[col]:
                upd[col] = facts[k][: LIMITS[col]]
        if upd:
            changes.append({"id": r["id"], "country": r["country_code"], "uni": r["uni"], "old": r["name"], "new": upd.get("name", r["name"]), "upd": upd})

    with open(OUT / f"polish_changes_{stamp}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "country", "university", "old name", "new name", "other columns filled"])
        for x in changes:
            w.writerow([x["id"], x["country"], x["uni"], x["old"], x["new"], "; ".join(f"{k}={v}" for k, v in x["upd"].items() if k not in ("name", "name_en"))])
    with open(OUT / f"polish_archived_{stamp}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "country", "university", "name", "why archived"])
        for x in junk:
            w.writerow([x["id"], x["country"], x["uni"], x["name"], x["reason"]])
    print(f"rows: {len(rows)} | renamed/filled: {len(changes)} | archived as non-course: {len(junk)}")
    print("reports ->", OUT / f"polish_changes_{stamp}.csv")

    if not a.apply:
        print("DRY RUN - nothing written. Re-run with --apply.")
        return
    backup = OUT / f"polish_backup_{stamp}.csv"
    touched = {x["id"] for x in changes} | {x["id"] for x in junk}
    with open(backup, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", *fields])
        for r in rows:
            if r["id"] in touched:
                w.writerow([r["id"], *[r[k] or "" for k in fields]])
    with eng.begin() as c:
        for x in changes:
            c.execute(text("update courses set " + ", ".join(f"{k}=:{k}" for k in x["upd"]) + " where id=:id"), {**x["upd"], "id": x["id"]})
        for x in junk:
            c.execute(text("update courses set status='archived' where id=:id"), {"id": x["id"]})
    print(f"APPLIED {len(changes)} updates, archived {len(junk)}. Backup: {backup}")


if __name__ == "__main__":
    sys.exit(main())

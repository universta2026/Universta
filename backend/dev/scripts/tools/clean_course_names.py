"""Clean + English-ify the `courses` table names.

What it does (dry-run by default; pass --apply to write):
  1. Repairs mojibake (double-encoded UTF-8 such as 'MÃ¡ster', 'â' for a dash, 'Í' for '|').
  2. Translates leftover non-English fragments (manual overrides + small token map). Titles that the ETL already
     translated (name_en) are used as the base; English-source rows (AU/NZ/Pacific) use `name`.
  3. Strips scraped noise: dates, clock times, intake/year suffixes, website nav text, card metadata tails
     ("Bachelor 180 ECTS | Full time DE" -> credits / study_mode columns when those are empty).
  4. Flags rows that are NOT courses (events, staff contacts, CV lines, regulation PDFs, blog posts,
     foreign-credential reference entries). They are listed in a CSV, never deleted.
  5. Writes the clean English title to BOTH `name` and `name_en` (UI headlines `name`). The original
     is saved to a backup CSV first, so it is reversible with --restore <backup.csv>.

Usage:  python scripts/tools/clean_course_names.py [--apply] [--restore BACKUP.csv]
"""
import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "europe_courses_etl" / "data" / "cleaning"

# ---------------------------------------------------------------- mojibake
_CP = "cp1252"
_SEQ = re.compile(r"[Â-ô][\u0080-¿ŒœŠšŸŽžƒˆ˜–-›€™¡-¿]+")


def _fix_seq(m: re.Match) -> str:
    try:
        return m.group(0).encode(_CP).decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return m.group(0)


def fix_mojibake(s: str) -> str:
    if re.search(r"[ÃÂâ]", s):
        s = _SEQ.sub(_fix_seq, s)
    s = re.sub(r"\s[âÂ]\s", " – ", s)          # dash whose 2 trailing bytes were lost
    s = re.sub(r"\sÍ\s", " | ", s)         # 'Í' used as a separator in a scraped card
    s = s.replace("­", "")                # soft hyphen ('Trans­formation')
    return s


# ---------------------------------------------------------------- translation
MANUAL = {  # original/fixed title -> English
    "Grado en Finanzas, Contabilidad y Auditoría (con la opción de Mención Dual)": "Bachelor's Degree in Finance, Accounting and Auditing (with the Dual Mention option)",
    "Bachelor of Science und »Hebamme mit staatlicher Berufszulassung«": "Bachelor of Science and \"Midwife with state professional licence\"",
    "Grado en Administración y Dirección de Empresas, Mención Internacional": "Bachelor's Degree in Business Administration and Management, International Mention",
    "I nformationstechnik und Digitalisierung (B. Eng.)": "Information Technology and Digitalisation (B.Eng.)",
    "nformationstechnik und Digitalisierung (B. Eng.)": "Information Technology and Digitalisation (B.Eng.)",
    "Bachelor Technische Gebäudeausrüstung mit Digitaler Infrastruktur (TGA mit DI)": "Bachelor Building Services Engineering with Digital Infrastructure",
    "MBA Leadership & Coaching, Weiterbildung Coaching-Kompetenzen | Quadriga Hochschule Berlin": "MBA Leadership & Coaching, Continuing Education in Coaching Skills | Quadriga Hochschule Berlin",
    "MBA Leadership & Digital Transformation, Weiterbildung PR und Kommunikationsmanagement | Quadriga Hochschule Berlin": "MBA Leadership & Digital Transformation, Continuing Education in PR and Communication Management | Quadriga Hochschule Berlin",
    "MBA mit Fokus Public Affairs & Leadership, Weiterbildung Public Affairs & Politikmanagement | Quadriga Hochschule Berlin": "MBA with a Focus on Public Affairs & Leadership, Continuing Education in Public Affairs & Political Management | Quadriga Hochschule Berlin",
    "Bachelor of Science inklusiv staatlich anerkannter Berufszulassung": "Bachelor of Science including state-recognised professional licence",
    "Diploma of Advanced Studies (DAS) Qualifizierung zur Lehrkraft für Deutsch als Zweit- und Fremdsprache": "Diploma of Advanced Studies (DAS) Qualification as a Teacher of German as a Second and Foreign Language",
    "Englischsprachige Literatur und Kultur - Master of Arts (M.A.)": "English-Language Literature and Culture - Master of Arts (M.A.)",
    "Bachelor of Arts (B.A.) Licenciatura en Gerenciamiento Económico Intercultural": "Bachelor of Arts (B.A.) Degree in Intercultural Economic Management",
    "Zwei gleichwertige national anerkannte Studienabschlüsse an beiden Partneruniversitäten: Master of Laws (LL.M.) und Master en droit": "Master of Laws (LL.M.) - two equivalent, nationally recognised degrees at both partner universities (LL.M. and Master en droit)",
    "Bachelor (Licence) en théologie": "Bachelor (Licence) in Theology",
    "Bachelor parcours CAP AGROBIO": "Bachelor - CAP AGROBIO Track",
    "Bachelor + DU Outils juridiques du manager": "Bachelor + University Diploma (DU) in Legal Tools for Managers",
    "Bachelor + DU Psychologie appliquée au management": "Bachelor + University Diploma (DU) in Psychology Applied to Management",
    "Bachelor + DU Psychologie appliquée au management à Lyon": "Bachelor + University Diploma (DU) in Psychology Applied to Management, Lyon",
    "Bachelor Contrôle de Gestion ou Licence Pro": "Bachelor in Management Control or Professional Licence",
    "Diplôme Universitaire (DU) Créativité & Résilience : méthodes pour construire le monde de demain": "University Diploma (DU) Creativity & Resilience: Methods for Building Tomorrow's World",
    "Diplôme Universitaire (DU) World Foreign Policy": "University Diploma (DU) World Foreign Policy",
    "Diplôme Universitaire (DU)": "University Diploma (DU)",
    "Diplôme universitaire (DU) droit français et européen enseigné en anglais avec spécialité en droit fiscal, droit des affaires et compliance": "University Diploma (DU) in French and European Law taught in English, specialising in Tax Law, Business Law and Compliance",
    "Master Master Grande École - Chief Negotiation Officer (CNO®)": "Master Grande École - Chief Negotiation Officer (CNO®)",
    "Master 2 « Économie et Finance »": "Master 2 \"Economics and Finance\"",
    "Licence": "Bachelor's Degree (Licence)",
    "Master FEADéP": "Master FEADéP",
    "DU Audit de IAE ANGERS en partenariat avec l'EFFA": "University Diploma (DU) in Audit, IAE Angers, in partnership with EFFA",
    "Bachelor IA & Sport Business – parcours AI Product Builder": "Bachelor AI & Sport Business – AI Product Builder Track",
    "Mastère AI for Sports": "Master AI for Sports",
    "Bachelor en Communication - Post-Bac+2 Formation initiale": "Bachelor in Communication - Post-Bac+2, Initial Training",
    "Master InMICS 2ème cycle Espace Tranversal de Création": "Master InMICS 2nd Cycle, Transversal Creation Space",
}

TOKENS = [  # (regex, replacement) for leftover foreign words inside otherwise-English titles
    (r"\bVollzeit\b", "Full time"), (r"\bTeilzeit\b", "Part time"), (r"\bberufsbegleitend\b", "part-time alongside work"),
    (r"\bklassisch\b", "classic"), (r"\bkooperativ\b", "cooperative"), (r"\bMehr erfahren\b", ""),
    (r"\b[Zz]ur Seite für mehr Details\b", ""), (r"\bzur Seite\b", ""), (r"\bUnterpunkte zu [„\"“].*?[”\"“] anzeigen\b", ""),
    (r"\bWechsel in diese Prüfungsordnung\b", ""), (r"\bStudienstart\b", ""), (r"\bBerufschancen\b", ""),
    (r"\bStudienplan( ab Wintersemester \d{4}/\d{2})?\b", ""), (r"\bWichtige Dokumente\b", ""),
    (r"\bAbschlussvorträge\b", ""), (r"\bstudium\+", ""), (r"\bStudiengänge\b", ""),
    (r"\bTrade Fair\b.*$", ""), (r"\bLearn more\b", ""), (r"\bMore information\b", ""),
    (r"\bWiSe\b", "WS"), (r"\bSoSe\b", "SS"),
]

# ---------------------------------------------------------------- noise
MONTH = r"\b(?:Jan(?:uary|uar)?|Feb(?:ruary|ruar)?|Mar(?:ch)?|M[aä]rz|Apr(?:il)?|May|Mai|Jun[ei]?|Jul[iy]?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Okt(?:ober)?|Nov(?:ember)?|Dec(?:ember)?|Dez(?:ember)?)\b"
TIME = r"\d{1,2}:\d{2}(?:\s*(?:am|pm|Uhr|h))?(?:\s*[-–]\s*\d{1,2}:\d{2}(?:\s*(?:am|pm|Uhr|h))?)?"
NOISE = [
    (re.compile(r"\s*[:\-–|]?\s*\bSchedule\b.*$", re.I), ""),
    (re.compile(r"\s*\((?:Version\s*\d+,\s*)?\d{1,2}\s+" + MONTH + r"\s+(?:19|20)\d\d\)(?:\s*\d+)?\s*$"), ""),
    (re.compile(r"^\s*\d{1,2}\.\d{1,2}\.(?:\d{2}|\d{4})?\s*[:\-–]\s*"), ""),            # '18.01.27 - ' / '04.12.: '
    (re.compile(r"^\s*(?:19|20)\d\d\s+(?:Mon|Tue|Die|Wed|Mit|Thu|Don|Fri|Fre|Sat|Sam|Sun|Son)\w*\s+\d{1,2}\s+" + MONTH + r"\s+" + TIME + r"\s*"), ""),
    (re.compile(r"\s*[-–|,]?\s*(?:\w{2,3}\.,?\s*)?\d{1,2}\.?\s+" + MONTH + r"\.?(?:\s+(?:19|20)\d\d)?\s*(?:" + TIME + r")?", re.I), ""),   # '14. Dezember', 'Di., 12. Januar 2027 17:00 - 18:00 Uhr'
    (re.compile(r"\s*[-–]?\s*" + TIME), ""),                                              # clock times
    (re.compile(r"\s*\(?\bavailable\s+\d{1,2}/\d{1,2}/\d{4}\)?", re.I), ""),
    (re.compile(r"\s*[-–,|(]?\s*(?:Year\s*\d(?:\s*(?:,|&|and)\s*\d)*\s*[-–]\s*)?(?:Semester\s*\d\s*)?(?:19|20)\d\d(?:\s*[-–/]\s*(?:19|20)?\d{2,4})?\)?\.?\s*$"), ""),   # trailing '- 2026', '- Semester 2 2026', ', 2012.', '(2024)'
    (re.compile(r"\s*[-–]\s*Year\s*\d(?:\s*(?:,|&|and)\s*\d)*\s*[-–]?\s*$"), ""),
    (re.compile(r"\s*\((?:Version\s*\d+,\s*)?\d{1,2}\s+" + MONTH + r"\s+(?:19|20)\d\d\)(?:\s*\d+)?\s*$"), ""),   # '(Version 1, 29 July 2025) 7'
    (re.compile(r"\s+(?:from|ab)\s+(?:19|20)\d\d(?:/\d{2})?\b.*$", re.I), ""),
    (re.compile(r"\s+" + MONTH + r"\.?\s+(?:19|20)\d\d\b.*$", re.I), ""),                 # 'September 2019', 'January 2027 Online' (intake month + trailing delivery text)
    (re.compile(r"\s*\([^()]*\b(?:19|20)\d\d\b[^()]*\b(?:academic year|curriculum|study plan|edition|intake|cohort)[^()]*\)", re.I), ""),
    (re.compile(r"\s*\((?:New|Old)\s+(?:19|20)\d\d\s+curriculum\)", re.I), ""),
    (re.compile(r"\s+(?:19|20)\d\d\s*$"), ""),                                            # bare trailing year
    (re.compile(r"\s*\((?:19|20)\d\d\)\s*"), " "),                                          # '(2026)' anywhere
]
TAIL = re.compile(r"\s*\b(Bachelor|Master)\b(?:\s+(\d+)\s*ECTS)?\s*\|\s*(Full[ -]time|Part[ -]time|Dual|Cooperative|In parallel to work|Vollzeit)(?:\s+(Cooperative|Dual))?((?:\s+(?:EN|DE))*)\s*$", re.I)


def split_card_tail(s: str):
    m = TAIL.search(s)
    if not m:
        return s, None, None, None
    mode = " / ".join(x for x in (m.group(3), m.group(4)) if x).replace("Vollzeit", "Full time")
    lang = {"EN": "English", "DE": "German"}
    langs = ", ".join(lang[x] for x in m.group(5).split()) or None
    return s[: m.start()], (f"{m.group(2)} ECTS" if m.group(2) else None), mode, langs


def tidy(s: str) -> str:
    s = re.sub(r"\s*[|\-–,:]\s*$", "", s)          # dangling separators
    s = re.sub(r"^\s*[|\-–,:]\s*", "", s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"\s+([,.;:])", r"\1", s)
    return s.strip(" .") if s.endswith(" .") else s.strip()


def clean_title(raw: str, en: str | None):
    """Return (clean_english, credits, study_mode, language) for a row."""
    base = fix_mojibake(en if en else raw)
    base = MANUAL.get(base, base)
    base = MANUAL.get(base.replace("’", "'"), base)
    base, credits, mode, lang = split_card_tail(base)
    for rx, rep in TOKENS:
        base = re.sub(rx, rep, base)
    for _ in range(3):                      # a couple of passes: dates can sit behind other dates
        before = base
        for rx, rep in NOISE:
            base = rx.sub(rep, base)
        base = tidy(base)
        if base == before:
            break
    return (base or fix_mojibake(raw)), credits, mode, lang


# ---------------------------------------------------------------- non-course detection
JUNK = [
    ("event / info session", re.compile(r"Info[- ]?(?:session|stand|veranstaltung|termin|event|abend|tag)|Online[- ]?(?:Studienberatung|Infotermin)|Information (?:Event|Session|Stand)|Study (?:Advice|Orientation)|Taster Lecture|Schnuppervorlesung|Open Day|Webinar|Study Orientation Weeks|Vocatium|Last places|\bZoom\b", re.I)),
    ("staff / contact entry", re.compile(r"@|\+\d{2}\s?\(?\d|\bProf\.?\s+Dr\b|Studiengangsleit|Studiengangskoordin|Programme Director|Dipl\.-")),
    ("regulation / document / nav text", re.compile(r"Study Regulations|Examination Regulations|Prüfungsordnung|Studien- und Pr|Module handbook|Unterpunkte|Wichtige Dokumente|\bPDF\b|Wechsel in diese|^Master of Philosophy Master's degree /|Certificate of (?:enrol|accept|Residency)", re.I)),
    ("blog / article / question", re.compile(r"\?\s*$|\bvs\.?\b|différences|differences|comparatif|comprendre les", re.I)),
    ("CV line / person bio", re.compile(r"^(?:PhD|Doctorate|Doctorado|Master(?:'s)?|Bachelor(?:'s)?|Diploma|Certificate|MBA)\b.*(?:,|\()\s*(?:19|20)\d\d(?:\s*[–-]\s*(?:19|20)\d\d)?\)?\.?$|Universit\w+ .*(?:19|20)\d\d\)?\.?$", re.I)),
    # only unambiguous markers of an admissions "equivalent qualification" list (e.g. Cambridge / Loughborough country pages)
    ("foreign-credential reference entry", re.compile(r"\[subject area\]|\(?also known as|\bwhen awarded\b|\bup to and including\b|\bawarded (?:from|post)\b|\bpost-?\s?(?:19|20)\d\d|\bpre-?\s?(?:19|20)\d\d|\bat least \d+ years|\bwhen studied for\b|\(\d+(?:\+|-\d)? years?\)|\bfrom \d{4} onwards", re.I)),
]
PERSON = re.compile(r"^[A-ZÀ-Ý][\wÀ-ÿ'’.-]+(?:\s+(?:y|de la|del|de|da|von|van|dos)\s+|\s+)(?:[A-ZÀ-Ý][\wÀ-ÿ'’.-]+\s*(?:y\s+)?){1,3}$")
PARTICLE = re.compile(r"\s(?:y|de|del|de la|da|dos|von|van)\s|[ñáéíóúãõç]")
DEGREE = re.compile(r"Bachelor|Master|MBA|PhD|Doctor|Dipl[oô]m|Pharmacien|Certificate|Licen|Grado|Grau|Degree|Programme|Program|Course|Studies|Engineering|Science|\b(?:B|M)\.?\s?(?:A|Sc|Eng|Ed)\b|Foundation|Honours|Associate|Postgraduate|Graduate", re.I)


def junk_reason(cleaned: str, raw: str, en: str | None, country: str = "") -> str | None:
    for label, rx in JUNK:
        if rx.search(cleaned) or rx.search(raw) or (en and rx.search(en)):
            return label
    if country not in ("AU", "NZ") and not DEGREE.search(cleaned) and PERSON.match(cleaned) and PARTICLE.search(cleaned):
        return "person name"
    if len(cleaned) < 4 or re.fullmatch(r"[\W\d]+", cleaned):
        return "empty / too short"
    return None


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--restore", metavar="BACKUP_CSV")
    a = ap.parse_args()
    eng = create_engine(dotenv_values(ROOT.parent / ".env")["DATABASE_URL"])
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if a.restore:
        with open(a.restore, encoding="utf-8", newline="") as f, eng.begin() as c:
            rows = list(csv.DictReader(f))
            for r in rows:
                c.execute(text("update courses set name=:n, name_en=nullif(:e,''), credits=nullif(:cr,''), study_mode=nullif(:sm,''), language_of_instruction=nullif(:li,'') where id=:i"),
                          {"n": r["name"], "e": r["name_en"], "cr": r["credits"], "sm": r["study_mode"], "li": r["language_of_instruction"], "i": r["id"]})
        print("restored", len(rows), "rows")
        return

    with eng.connect() as c:
        rows = c.execute(text("select id, country_code, name, name_en, credits, study_mode, language_of_instruction from courses")).mappings().all()

    changes, junk, stats = [], [], {}
    for r in rows:
        clean, cr, mode, lang = clean_title(r["name"], r["name_en"])
        reason = junk_reason(clean, r["name"], r["name_en"], r["country_code"])
        if reason:
            junk.append((r["id"], r["country_code"], r["name"], clean, reason))
        new_cr = r["credits"] or cr
        new_mode = r["study_mode"] or mode
        new_lang = r["language_of_instruction"] or lang
        if (clean, new_cr, new_mode, new_lang) != (r["name"], r["credits"], r["study_mode"], r["language_of_instruction"]) or r["name_en"] != clean:
            changes.append({"id": r["id"], "country": r["country_code"], "old_name": r["name"], "old_name_en": r["name_en"] or "",
                            "new": clean, "credits": new_cr, "study_mode": new_mode, "language": new_lang})
        stats[r["country_code"]] = stats.get(r["country_code"], 0) + 1

    with open(OUT / f"changes_{stamp}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "country", "old name", "old name_en", "new name (English, clean)"])
        for x in changes: w.writerow([x["id"], x["country"], x["old_name"], x["old_name_en"], x["new"]])
    with open(OUT / f"non_courses_{stamp}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "country", "name as stored", "clean title", "why flagged"])
        w.writerows(junk)
    print(f"rows: {len(rows)} | would change: {len(changes)} | flagged non-course: {len(junk)}")
    print("reports ->", OUT)

    if not a.apply:
        print("DRY RUN - nothing written. Re-run with --apply.")
        return
    with open(OUT / f"backup_{stamp}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "name", "name_en", "credits", "study_mode", "language_of_instruction"])
        for r in rows: w.writerow([r["id"], r["name"], r["name_en"] or "", r["credits"] or "", r["study_mode"] or "", r["language_of_instruction"] or ""])
    with eng.begin() as c:
        for x in changes:
            c.execute(text("update courses set name=:n, name_en=:n, credits=:cr, study_mode=:sm, language_of_instruction=:li where id=:i"),
                      {"n": x["new"][:500], "cr": x["credits"], "sm": x["study_mode"], "li": x["language"], "i": x["id"]})
    print("APPLIED", len(changes), "updates. Backup:", OUT / f"backup_{stamp}.csv")


if __name__ == "__main__":
    sys.exit(main())

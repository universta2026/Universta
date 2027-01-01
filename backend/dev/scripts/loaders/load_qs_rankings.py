"""Load QS World University Rankings into universities.qs_rank / qs_year / qs_source.

Usage (from backend/, with the venv):
    python load_qs_rankings.py            # dry run: matches, writes the Excel log, changes nothing in the database
    python load_qs_rankings.py --apply    # also writes the matched ranks to the database

Matching is by country + normalized name (exact, then QS acronym, then a strict fuzzy match flagged "fuzzy").
Every QS row, matched or not, is written to ../DATA_LOG.xlsx (sheet "QS ranking") so the team can review it.
"""
import difflib
import os
import re
import sys
import unicodedata
from datetime import date

import openpyxl
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # backend/
sys.path.insert(0, os.path.dirname(HERE))
ROOT = os.path.dirname(os.path.dirname(HERE))  # repo root
QS_FILE_DIR = os.path.join(ROOT, "data", "reference")
QS_FILE = os.path.join(QS_FILE_DIR, "2027 QS World University Rankings 1.1 (For qs.com).xlsx")
LOG_FILE = os.path.join(ROOT, "data", "logs", "DATA_LOG.xlsx")
YEAR = 2027
SOURCE = "QS World University Rankings 2027 (v1.1, qs.com Excel)"

# QS country name -> name used in our `universities.country_name`
COUNTRY_ALIAS = {
    "united states of america": "united states",
    "china (mainland)": "china",
    "hong kong sar, china": "hong kong",
    "macau sar, china": "macao",
    "korea, republic of": "south korea",
    "republic of korea": "south korea",
    "iran (islamic republic of)": "iran",
    "russian federation": "russia",
    "brunei darussalam": "brunei",
    "czech republic": "czechia",
    "turkiye": "turkey",
    "viet nam": "vietnam",
}


def strip_accents(s: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def norm(s: str) -> str:
    s = strip_accents(s or "").lower().replace("&", " and ")
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(r"\b(the|of|de|la|di|der)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_country(s: str) -> str:
    s = strip_accents(s or "").lower().strip()
    return COUNTRY_ALIAS.get(s, s)


def tokens(s: str) -> str:
    return " ".join(sorted(norm(s).split()))


# QS name -> exact name in our table, for cases the automatic matching cannot know
MANUAL = {
    "Purdue University": "Purdue University West Lafayette",
    "ETH Zurich": "Federal Institute of Technology Zurich",
    "Nanyang Technological University, Singapore (NTU Singapore)": "Nanyang Technological University",
    "The University of New South Wales (UNSW Sydney)": "UNSW Sydney",
    "KAIST": "Korea Advanced Institute of Science and Technology",
    "Université PSL": "Université de recherche Paris sciences et lettres",
    "Queen's University at Kingston": "Queen's University",
    "KFUPM": "King Fahd University of Petroleum and Minerals",
    "Trinity College Dublin, The University of Dublin": "Trinity College Dublin",
    "RWTH Aachen University": "Aachen University",
    "Alma Mater Studiorum - Università di Bologna": "University of Bologna",
    "Khalifa University": "Khalifa University of Science and Technology",
    "Wageningen University & Research": "Wageningen University and Research Centre",
    "Radboud University": "Radboud University Nijmegen",
    "Jagiellonian University": "Jagiellonian University in Cracow",
    "Central European University": "Central European University Private University",
    "University of Göttingen": "Georg August Göttingen University",
}

# QS names whose automatic match was reviewed and found to be a different university
REJECT = {
    "Tomsk State University",
    "Universidad Anáhuac México",
    "Islamic Azad University",
    "Universitas Negeri Yogyakarta",
    "Martin-Luther-Universität Halle-Wittenberg",
}


def acronym_of(name: str):
    m = re.search(r"\(([^)]+)\)\s*$", name or "")
    return norm(m.group(1)) if m else None


def read_qs():
    ws = openpyxl.load_workbook(QS_FILE, read_only=True).active
    out = []
    for r in ws.iter_rows(min_row=4, values_only=True):
        if r[3]:
            out.append({"rank": str(r[1]).strip(), "name": r[3].strip(), "country": r[4].strip(), "prev": r[2]})
    return out


def main(apply: bool):
    load_dotenv(os.path.join(os.path.dirname(HERE), ".env"))
    eng = create_engine(os.environ["DATABASE_URL"])
    qs = read_qs()
    print(f"QS rows: {len(qs)}")

    with eng.connect() as c:
        db = c.execute(text("select id, slug, name, name_local, acronym, country_name, status from universities")).all()
    by_country: dict[str, list] = {}
    for u in db:
        by_country.setdefault(norm_country(u.country_name), []).append(u)

    NORMS = {u.id: [(nm, norm(nm), tokens(nm)) for nm in (u.name, u.name_local) if nm] for u in db}
    results, used = [], set()
    for q in qs:
        cands = by_country.get(norm_country(q["country"]), [])
        qn, qa = norm(q["name"]), acronym_of(q["name"])
        hit, how = None, ""
        for u in cands:
            if u.id not in used and norm(u.name) == qn:
                hit, how = u, "exact"
                break
        if not hit and q["name"] in MANUAL:
            for u in cands:
                if u.id not in used and u.name == MANUAL[q["name"]]:
                    hit, how = u, "manual"
                    break
        if not hit:
            for u in cands:
                if u.id not in used and (tokens(u.name) == tokens(q["name"]) or (u.name_local and tokens(u.name_local) == tokens(q["name"]))):
                    hit, how = u, "exact (word order)"
                    break
        if not hit:  # QS short name equals our acronym (UCL, KFUPM ...), only when the name also looks alike
            for u in cands:
                if u.id not in used and u.acronym and norm(u.acronym) == qn and u.status == "published":
                    hit, how = u, "acronym"
                    break
        if not hit and qa:
            for u in cands:
                if u.id not in used and u.acronym and norm(u.acronym) == qa and difflib.SequenceMatcher(None, norm(u.name), qn).ratio() > 0.6:
                    hit, how = u, "acronym"
                    break
        if not hit:
            best, score = None, 0.0
            qt = tokens(q["name"])
            for u in cands:
                if u.id in used:
                    continue
                for nm, nn, nt in NORMS[u.id]:
                    best_here = 0.0
                    for a, b in ((nn, qn), (nt, qt)):
                        m = difflib.SequenceMatcher(None, a, b)
                        if m.real_quick_ratio() >= 0.92 and m.quick_ratio() >= 0.92:
                            best_here = max(best_here, m.ratio())
                    if best_here > score:
                        best, score = u, best_here
            if best and score >= 0.92:
                hit, how = best, f"fuzzy {score:.2f}"
        if hit and q["name"] in REJECT:
            hit, how = None, ""
        if hit:
            used.add(hit.id)
        results.append((q, hit, how))

    matched = [r for r in results if r[1]]
    print(f"matched {len(matched)} / {len(qs)}  (exact {sum(r[2]=='exact' for r in matched)}, "
          f"other {sum(r[2] not in ('exact',) and not r[2].startswith('fuzzy') for r in matched)}, fuzzy {sum(r[2].startswith('fuzzy') for r in matched)})")
    print("unmatched:", len(qs) - len(matched))

    write_log(results, applied=apply)

    if apply:
        with eng.begin() as c:
            for q, u, how in matched:
                c.execute(
                    text("update universities set qs_rank=:r, qs_year=:y, qs_source=:s where id=:id"),
                    {"r": q["rank"], "y": YEAR, "s": SOURCE, "id": u.id},
                )
        print(f"database updated: {len(matched)} universities")
    else:
        print("dry run only: nothing written to the database (use --apply)")


def write_log(results, applied: bool):
    wb = openpyxl.load_workbook(LOG_FILE) if os.path.exists(LOG_FILE) else openpyxl.Workbook()
    if "QS ranking" in wb.sheetnames:
        del wb["QS ranking"]
    ws = wb.create_sheet("QS ranking")
    ws.append(["QS rank 2027", "QS name", "QS country", "Match", "DB name", "DB slug", "DB status", "Applied to DB", "Date"])
    for q, u, how in results:
        ws.append([q["rank"], q["name"], q["country"], how or "NOT FOUND",
                   u.name if u else None, u.slug if u else None, u.status if u else None,
                   "yes" if (u and applied) else "no", date.today().isoformat()])
    ws.freeze_panes = "A2"
    if "Updated universities" in wb.sheetnames:
        del wb["Updated universities"]
    wu = wb.create_sheet("Updated universities")
    wu.append(["University (our name)", "Slug", "Country", "QS rank 2027", "QS name", "Match", "Date"])
    for q, u, how in results:
        if u:
            wu.append([u.name, u.slug, u.country_name, q["rank"], q["name"], how, date.today().isoformat()])
    wu.freeze_panes = "A2"
    for col, w in zip("ABCDEFG", (55, 55, 24, 14, 48, 18, 12)):
        wu.column_dimensions[col].width = w
    for col, w in zip("ABCDEFGHI", (12, 48, 24, 12, 48, 48, 12, 14, 12)):
        ws.column_dimensions[col].width = w
    if "Summary" not in wb.sheetnames:
        s = wb.create_sheet("Summary", 0)
        s.append(["Date", "What was added", "Table.column", "Source", "Rows updated", "Notes"])
        s.column_dimensions["B"].width = 50
        s.column_dimensions["C"].width = 28
        s.column_dimensions["D"].width = 50
    if applied:
        n = sum(1 for _, u, _ in results if u)
        wb["Summary"].append([date.today().isoformat(), "QS World University Rankings 2027 (rank on university cards)",
                              "universities.qs_rank, qs_year, qs_source", SOURCE, n,
                              f"{len(results)} QS rows, {len(results) - n} not matched (see sheet 'QS ranking'). Script: backend/load_qs_rankings.py"])
    if "Sheet" in wb.sheetnames and len(wb.sheetnames) > 1:
        del wb["Sheet"]
    try:
        wb.save(LOG_FILE)
        print("log written:", LOG_FILE)
    except PermissionError:  # the file is open in Excel
        alt = LOG_FILE.replace(".xlsx", f"_{date.today().isoformat()}_new.xlsx")
        wb.save(alt)
        print("DATA_LOG.xlsx is open in Excel, so the log was written to", alt)


if __name__ == "__main__":
    main("--apply" in sys.argv)

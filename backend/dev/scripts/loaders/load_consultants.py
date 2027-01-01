"""Load study-abroad consultants into consultants / consultant_details.

    python load_consultants.py [--file PATH] [--directories DIR] [--cities PATH] [--status STATUS] [--dry-run]

Sources:
  --file         data/consultant_details_template.xlsx, sheet "Consultants": one row per office. Listing ID, name, state, city
                 and address are the listing; Study Destinations .. Checked On go to consultant_details.
  --directories  data/Study Abroad Consultants - Claud/*.xlsx (the state directories the template was made from). They add
                 the website, Google Maps link, local area, district, pincode, phones, email, branches, whether study abroad
                 services are confirmed, and the research date. A template row is matched on name + city + address
                 (name + state + address when the directory has no city).
  --cities       optional JSON {"State|City": [lat, lon]} (frontend/.preview/cities.json, GeoNames) for "consultants near you".

The template is the FULL state of consultant_details: an empty cell clears that column (the section is then hidden on the
page). Re-running is safe: rows are matched on Listing ID. status: existing rows keep theirs, new rows get --status
(default published, because the listings are already shown on the site). Rows in the database that are not in the template
are reported, never deleted. Everything runs in one transaction.
"""
import argparse
import glob
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

import psycopg
from dotenv import dotenv_values
from openpyxl import load_workbook
from psycopg.types.json import Jsonb

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BACKEND = Path(__file__).resolve().parents[2]
DATA = BACKEND.parent.parent / "data"
STATUSES = {"draft", "pending_review", "published", "archived"}
SERVICES = {
    "University shortlisting", "Application help", "SOP and LOR help", "Visa help", "Scholarship help",
    "Education loan help", "Accommodation help", "Pre-departure help",
}
COACHING = {"IELTS", "TOEFL", "PTE", "Duolingo", "GRE", "GMAT", "SAT"}  # or a language, such as German
SIZES = {"name": 300, "state": 100, "city": 150, "area": 200, "district": 150, "pincode": 20, "website": 500,
         "map_url": 500, "email": 300, "directory_source_url": 1000, "source_url": 1000}
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def text(v) -> str:
    if v is None:
        return ""
    return re.sub(r"\s+", " ", str(v)).strip()


def split(v, sep=";") -> list[str]:
    return [x for x in (text(p) for p in text(v).split(sep)) if x]


def found_in(status: str) -> str:
    s = status.lower()
    if "website" in s and "maps" in s:
        return "both"
    if "maps" in s:
        return "maps"
    if s.startswith("verified") and "website" in s:
        return "website"
    if "partial" in s:
        return "partial"
    return "directory"


def research_date(wb) -> date | None:
    """'How this directory was built (research date: 26 Oct 2026)' on the Method & Legend sheet."""
    if "Method & Legend" not in wb.sheetnames:
        return None
    m = re.search(r"research date:\s*(\d{1,2})\s+([A-Za-z]{3})[a-z]*\s+(\d{4})", text(wb["Method & Legend"]["A1"].value))
    return date(int(m[3]), MONTHS[m[2].lower()], int(m[1])) if m and m[2].lower() in MONTHS else None


def read_directories(folder: Path) -> list[dict]:
    rows = []
    for f in sorted(glob.glob(str(folder / "*.xlsx"))):
        if Path(f).name.startswith("~$"):
            continue
        wb = load_workbook(f, read_only=True, data_only=True)
        researched = research_date(wb)
        it = wb["Consultant Directory"].iter_rows(values_only=True)
        head = [text(h) for h in next(it)]
        for r in it:
            row = {h: text(v) for h, v in zip(head, r)}
            if row.get("Consultant Name"):
                row["_researched"] = researched
                rows.append(row)
    return rows


def directory_fields(d: dict) -> dict:
    source = d.get("Source URL", "")
    website = d.get("Website", "")
    return {
        "area": d.get("Office Local Area") or None,
        "district": d.get("District") or None,
        "pincode": d.get("Pincode") or None,
        "website": website if website.startswith(("http://", "https://")) else None,
        "map_url": source if re.search(r"maps\.google\.|google\.[a-z.]+/maps", source) else None,
        "email": d.get("Email Address") or None,
        "phones": [p for p in (text(x) for x in re.split(r"[,;/|]", d.get("Phone Number", ""))) if re.search(r"\d{5}", p)],
        "has_branches": d.get("Has Multiple Branches? (Yes/No)", "").lower().startswith("yes"),
        "study_abroad_confirmed": d.get("Study-Abroad Focus Confirmed", "").lower().startswith("yes"),
        "found_in": found_in(d.get("Verification Status", "")),
        "directory_source_url": source or None,
        "researched_on": d["_researched"],
    }


def details_fields(r: dict, problems: list[str]) -> dict:
    lid = r["Listing ID"]
    services = split(r["Services"])
    for s in services:
        if s not in SERVICES:
            problems.append(f"{lid}: service '{s}' is not one of the fixed words")
    partners = []
    for p in split(r["Partner Universities"]):
        name, _, country = (text(x) for x in p.partition("|"))
        if not country:
            problems.append(f"{lid}: partner '{p}' needs 'University name | Country'")
        partners.append({"name": name, "country": country or None})
    coaching = split(r["Coaching"])
    for c in coaching:
        if c not in COACHING and not re.fullmatch(r"[A-Z][a-z]+", c):
            problems.append(f"{lid}: coaching '{c}' is not a test name or a language")
    gallery = split(r["Gallery Photo URLs"])
    for g in gallery:
        if not g.startswith("https://"):
            problems.append(f"{lid}: photo link must start with https:// ({g})")
    source = text(r["Source URL"])
    if source and not source.startswith(("http://", "https://")):
        problems.append(f"{lid}: Source URL is not a link ({source})")
    checked = r["Checked On"]
    if isinstance(checked, datetime):
        checked = checked.date()
    elif text(checked):
        try:
            checked = date.fromisoformat(text(checked))
        except ValueError:
            problems.append(f"{lid}: Checked On must be YYYY-MM-DD ({checked})")
            checked = None
    else:
        checked = None
    return {
        "destinations": split(r["Study Destinations"]) or None,
        "about": text(r["About"]) or None,
        "services": services or None,
        "partner_universities": partners or None,
        "coaching": coaching or None,
        "gallery": gallery or None,
        "source_url": source or None,
        "checked_on": checked,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=str(DATA / "consultant_details_template.xlsx"))
    ap.add_argument("--directories", default=str(DATA / "Study Abroad Consultants - Claud"))
    ap.add_argument("--cities")
    ap.add_argument("--status", default="published", choices=sorted(STATUSES))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    ws = load_workbook(args.file, read_only=True, data_only=True)["Consultants"]
    it = ws.iter_rows(values_only=True)
    head = [text(h) for h in next(it)]
    template = [dict(zip(head, r)) for r in it if r and isinstance(r[0], (int, float)) and r[0] > 0]

    directory = read_directories(Path(args.directories))
    by_city, by_state = {}, {}
    for d in directory:
        by_city.setdefault((d["Consultant Name"], d["Office City"], d["Complete Office Address"]), d)
        by_state.setdefault((d["Consultant Name"], d["Office State"], d["Complete Office Address"]), d)
    cities = json.loads(Path(args.cities).read_text(encoding="utf-8")) if args.cities else {}

    problems: list[str] = []
    listings, details, seen = [], [], set()
    for r in template:
        lid = int(r["Listing ID"])
        if lid in seen:
            problems.append(f"{lid}: Listing ID is used twice")
            continue
        seen.add(lid)
        name, state, city, address = (text(r[k]) for k in ("Consultant Name", "State", "City", "Office Address"))
        d = by_city.get((name, city, address)) or by_state.get((name, state, address))
        if d is None:
            problems.append(f"{lid}: '{name}' ({city}) is not in the state directories; only the template columns are loaded")
        row = {"id": lid, "name": name, "state": state, "city": city, "address": address,
               **(directory_fields(d) if d else {"phones": [], "has_branches": False, "study_abroad_confirmed": False,
                                                 "found_in": "directory"})}
        lat_lon = cities.get(f"{state}|{city}")
        row["latitude"], row["longitude"] = (lat_lon if lat_lon else (None, None))
        for col, size in SIZES.items():
            if row.get(col) and len(row[col]) > size:
                problems.append(f"{lid}: {col} is longer than {size} characters")
        listings.append(row)
        details.append({"consultant_id": lid, **details_fields(r, problems)})

    hard = [p for p in problems if "longer than" in p or "used twice" in p]
    for p in problems[:50]:
        print("  !", p)
    if len(problems) > 50:
        print(f"  ! ... and {len(problems) - 50} more")
    if hard:
        sys.exit("Fix the problems above first; nothing was written.")

    cols = ["id", "name", "state", "city", "area", "address", "district", "pincode", "latitude", "longitude", "website",
            "map_url", "email", "phones", "has_branches", "study_abroad_confirmed", "found_in", "directory_source_url",
            "researched_on"]
    dcols = ["consultant_id", "destinations", "about", "services", "partner_universities", "coaching", "gallery",
             "source_url", "checked_on"]
    wrap = lambda v: Jsonb(v) if isinstance(v, (list, dict)) else v  # noqa: E731

    url = dotenv_values(BACKEND.parent / ".env")["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")
    conn = psycopg.connect(url, connect_timeout=15)
    with conn.cursor() as cur:
        cur.execute("SELECT id FROM consultants")
        before = {r[0] for r in cur.fetchall()}
        cur.executemany(
            f"INSERT INTO consultants ({', '.join(cols)}, status) VALUES ({', '.join(['%s'] * (len(cols) + 1))}) "
            "ON CONFLICT (id) DO UPDATE SET " + ", ".join(f"{c} = EXCLUDED.{c}" for c in cols[1:]) + ", updated_at = now()",
            [tuple(wrap(row.get(c)) for c in cols) + (args.status,) for row in listings],
        )
        cur.executemany(
            f"INSERT INTO consultant_details ({', '.join(dcols)}, status) VALUES ({', '.join(['%s'] * (len(dcols) + 1))}) "
            "ON CONFLICT (consultant_id) DO UPDATE SET " + ", ".join(f"{c} = EXCLUDED.{c}" for c in dcols[1:]) + ", updated_at = now()",
            [tuple(wrap(row[c]) for c in dcols) + (args.status,) for row in details],
        )
        # new rows made in Directus continue after the highest Listing ID
        cur.execute("SELECT setval(pg_get_serial_sequence('consultants', 'id'), (SELECT max(id) FROM consultants))")

    extra = sorted(before - seen)
    summary = {
        "template rows": len(listings), "new": len(seen - before), "updated": len(seen & before),
        "matched to a directory": sum(1 for r in listings if r.get("researched_on") or r.get("directory_source_url")),
        "with coordinates": sum(1 for r in listings if r["latitude"] is not None),
        "with destinations": sum(1 for r in details if r["destinations"]),
        "with about": sum(1 for r in details if r["about"]),
        "in the database but not in the template": len(extra),
        "warnings": len(problems),
    }
    if extra:
        print("  not in the template (kept):", extra[:20], "..." if len(extra) > 20 else "")
    if args.dry_run:
        conn.rollback()
        print("dry run (rolled back):", summary)
    else:
        conn.commit()
        print("loaded:", summary)
    conn.close()


if __name__ == "__main__":
    main()

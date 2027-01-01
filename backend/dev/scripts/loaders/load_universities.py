"""
Loads the universities Excel files (backend/Universities data/<Continent>/<Country>.xlsx)
into the `universities` table.

Each country file has two sheets that are loaded:
  - "Institutions by City"  -> needs_verification = false
  - "Needs Verification"    -> needs_verification = true
Country is taken from the continent index file (_<Continent>_Index.xlsx: name + ISO code)
and linked to `countries` by ISO code. Territories that are not in `countries`
(Hong Kong, Puerto Rico ...) are loaded with country_id = NULL.

Usage (from the backend folder, after `alembic upgrade head`):
    python load_universities.py            # refuses to run if the table already has rows
    python load_universities.py --replace  # deletes all universities first (also their subject links)

Rows load as 'draft' (the website shows only 'published'). Add a flag to publish while loading:
    python load_universities.py --publish       # publish the verified rows ("Institutions by City")
    python load_universities.py --publish-all   # publish the "Needs Verification" rows too
(The same can be done later in Directus or with sql/publish_universities.sql.)
"""
import glob
import os
import re
import sys
import unicodedata
import uuid

import openpyxl
from sqlalchemy import text

from app.db.database import engine

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(BACKEND))
BASE = os.path.join(BACKEND, "Universities data")

COLUMNS = [
    "id", "country_id", "country_code", "country_name", "continent", "name", "slug", "name_local",
    "acronym", "city", "region", "other_campus_cities", "institution_type", "official_category",
    "ownership", "founded_year", "website", "total_students", "international_students",
    "international_students_status", "data_confidence", "needs_verification", "sources",
    "ror_id", "wikidata_id", "official_register_id", "display_order", "status",
]


def clean(v, maxlen=None):
    if v is None:
        return None
    v = str(v).strip()
    if not v:
        return None
    return v[:maxlen] if maxlen else v


def to_int(v):
    try:
        return int(v) if v is not None and str(v).strip() != "" else None
    except (TypeError, ValueError):
        return None


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def main():
    replace = "--replace" in sys.argv
    publish_all = "--publish-all" in sys.argv
    publish = publish_all or "--publish" in sys.argv

    with engine.begin() as conn:
        existing = conn.execute(text("select count(*) from universities")).scalar()
        if existing and not replace:
            sys.exit(f"universities already has {existing} rows. Use --replace to reload.")
        countries = {
            r[0].upper(): r[1]
            for r in conn.execute(text("select country_code, id from countries where country_code is not null"))
        }

    # (continent, iso) -> country name, from the index files
    index = {}
    for f in glob.glob(os.path.join(BASE, "**", "_*_Index.xlsx"), recursive=True):
        continent = os.path.basename(f)[1:-len("_Index.xlsx")]
        ws = openpyxl.load_workbook(f, read_only=True).worksheets[0]
        for r in list(ws.iter_rows(values_only=True))[1:]:
            if r[0] and r[1] and r[5]:
                index[(continent, r[5])] = (r[0], str(r[1]).upper())

    used_slugs = set()
    rows = []
    for (continent, fname), (country_name, iso) in sorted(index.items()):
        path = glob.glob(os.path.join(BASE, "**", continent, fname), recursive=True)
        if not path:
            print("missing file:", continent, fname)
            continue
        wb = openpyxl.load_workbook(path[0], read_only=True)
        for sheet, needs_ver in (("Institutions by City", False), ("Needs Verification", True)):
            if sheet not in wb.sheetnames:
                continue
            data = list(wb[sheet].iter_rows(values_only=True))
            if not data:
                continue
            h = {name: i for i, name in enumerate(data[0])}

            def g(r, col):
                return r[h[col]] if col in h and h[col] < len(r) else None

            for r in data[1:]:
                name = clean(g(r, "Institution Name (English)"))
                if not name:
                    continue
                base = slugify(name) or "university"
                slug = base
                if slug in used_slugs:
                    slug = f"{base}-{iso.lower()}"
                n = 2
                while slug in used_slugs:
                    slug = f"{base}-{iso.lower()}-{n}"
                    n += 1
                used_slugs.add(slug)
                rows.append({
                    "id": uuid.uuid4(),
                    "country_id": countries.get(iso),
                    "country_code": iso,
                    "country_name": country_name,
                    "continent": continent,
                    "name": name[:400],
                    "slug": slug[:450],
                    "name_local": clean(g(r, "Name in Local Language"), 400),
                    "acronym": clean(g(r, "Acronym"), 100),
                    "city": clean(g(r, "City"), 200),
                    "region": clean(g(r, "Region / State"), 200),
                    "other_campus_cities": clean(g(r, "Other Campus Cities")),
                    "institution_type": clean(g(r, "Institution Type"), 120),
                    "official_category": clean(g(r, "Official Category / Level"), 200),
                    "ownership": clean(g(r, "Public / Private"), 30),
                    "founded_year": to_int(g(r, "Founded")),
                    "website": clean(g(r, "Website"), 500),
                    "total_students": to_int(g(r, "Total Students (ISCED 5-7)")),
                    "international_students": to_int(g(r, "International Students")),
                    "international_students_status": clean(g(r, "International Students Status"), 200),
                    "data_confidence": clean(g(r, "Data Confidence"), 20),
                    "needs_verification": needs_ver,
                    "sources": clean(g(r, "Sources"), 300),
                    "ror_id": clean(g(r, "ROR ID"), 40),
                    "wikidata_id": clean(g(r, "Wikidata ID"), 40),
                    "official_register_id": clean(g(r, "Official Register ID"), 100),
                    "display_order": to_int(g(r, "S.No.")) or 0,
                    "status": "published" if publish and (publish_all or not needs_ver) else "draft",
                })

    insert = text(
        f"insert into universities ({', '.join(COLUMNS)}) values ({', '.join(':' + c for c in COLUMNS)})"
    )
    with engine.begin() as conn:  # one transaction: all or nothing
        if replace:
            conn.execute(text("delete from universities"))
        for i in range(0, len(rows), 2000):
            conn.execute(insert, rows[i:i + 2000])
    published = sum(r["status"] == "published" for r in rows)
    print(f"Inserted {len(rows)} universities from {len(index)} countries/territories ({published} published).")


if __name__ == "__main__":
    main()

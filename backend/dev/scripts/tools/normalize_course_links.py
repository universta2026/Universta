"""Point every course link at the university's official homepage only (scheme + host, no path/slug).

Columns rewritten on `courses`: course_url, source_page_url, course_fee_source_url, university_fee_source_url
(the two fee-source columns only where they already hold a link - a link is never invented).

Root = origin of universities.website, else courses.website_crawled. Rows with neither are left untouched and reported.
Dry-run by default; --apply writes (after saving a backup CSV); --restore <backup.csv> puts the old links back.
"""
import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "europe_courses_etl" / "data" / "cleaning"
COLS = ("course_url", "source_page_url", "course_fee_source_url", "university_fee_source_url")


def origin(url: str | None) -> str | None:
    if not url or not url.strip():
        return None
    u = url.strip()
    p = urlsplit(u if "//" in u else "//" + u)
    host = (p.hostname or "").lower()
    if not host or "." not in host:
        return None
    scheme = p.scheme if p.scheme in ("http", "https") else "https"
    port = f":{p.port}" if p.port and p.port not in (80, 443) else ""
    return f"{scheme}://{host}{port}/"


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
            n = 0
            for r in csv.DictReader(f):
                c.execute(text("update courses set " + ", ".join(f"{k}=nullif(:{k},'')" for k in COLS) + " where id=:id"), r)
                n += 1
        print("restored", n, "rows")
        return

    with eng.connect() as c:
        rows = c.execute(text(
            "select c.id::text as id, c.course_url, c.source_page_url, c.course_fee_source_url, c.university_fee_source_url, "
            "u.website, c.website_crawled from courses c join universities u on u.id = c.university_id")).mappings().all()

    updates, no_root, unchanged = [], [], 0
    for r in rows:
        root = origin(r["website"]) or origin(r["website_crawled"])
        if not root:
            no_root.append(r["id"])
            continue
        new = {k: (root if (k in ("course_url", "source_page_url") or r[k]) else None) for k in COLS}
        if all(new[k] == r[k] for k in COLS):
            unchanged += 1
        else:
            updates.append({"id": r["id"], **new})

    print(f"courses: {len(rows)} | to update: {len(updates)} | already root-only: {unchanged} | no official site known (left as is): {len(no_root)}")
    if not a.apply:
        print("DRY RUN - nothing written. Re-run with --apply.")
        return

    bk = OUT / f"links_backup_{stamp}.csv"
    ids = {u["id"] for u in updates}
    with open(bk, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", *COLS])
        for r in rows:
            if r["id"] in ids:
                w.writerow([r["id"], *[r[k] or "" for k in COLS]])
    with eng.begin() as c:
        for i in range(0, len(updates), 2000):
            c.execute(text("update courses set " + ", ".join(f"{k}=:{k}" for k in COLS) + " where id = cast(:id as uuid)"), updates[i:i + 2000])
    print("APPLIED", len(updates), "| backup:", bk)


if __name__ == "__main__":
    sys.exit(main())

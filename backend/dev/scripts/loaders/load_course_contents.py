"""Load course_content_<region>.xlsx into `course_contents`, linked to courses.id.

    python load_course_contents.py oceania [--dry-run]
    python load_course_contents.py europe  [--dry-run]

Excel rows are matched to courses on (university name, course name, level, course URL).
Re-running is safe: upserts on course_id.
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

from dotenv import dotenv_values
from openpyxl import load_workbook
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.models import CourseContent

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).resolve().parents[2]  # backend/dev/
sys.path.insert(0, str(BASE.parent))  # so `import app...` works when run from anywhere
CHUNK = 1000


def clean(v):
    if v is None:
        return None
    s = str(v).replace("\x00", "").strip()
    return s or None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("region", choices=["oceania", "europe"])
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    it = load_workbook(BASE / "Universities data" / f"course_content_{args.region}.xlsx", read_only=True).active.iter_rows(values_only=True)
    h = {n: i for i, n in enumerate(next(it))}
    rows = [r for r in it if r[h["Course Name"]]]
    print("excel rows:", len(rows))

    engine = create_engine(dotenv_values(BASE.parent / ".env")["DATABASE_URL"], connect_args={"connect_timeout": 15})
    with engine.connect() as c:
        ids = defaultdict(list)
        for r in c.execute(text("select c.id, u.name un, c.name, c.level, c.course_url "
                                "from courses c join universities u on u.id = c.university_id")):
            ids[(r.un, r.name, r.level, r.course_url)].append(r.id)

    out, unmatched = {}, 0
    for r in rows:
        key = (r[h["University"]], r[h["Course Name"]], r[h["Level"]], r[h["Course URL"]])
        cids = ids.get(key)
        if not cids:
            unmatched += 1
            continue
        rec = dict(
            study_level_label=clean(r[h["Levels (Study Level)"]]),
            about=clean(r[h["About"]]), eligibility=clean(r[h["Eligibility"]]),
            intakes=clean(r[h["Intakes"]]), scholarships=clean(r[h["Scholarships"]]),
            documents=clean(r[h["Documents"]]), admission=clean(r[h["Admission"]]),
            verification=clean(r[h["Verification"]]), field_sources=clean(r[h["Field Sources"]]),
        )
        for cid in cids:
            out[cid] = {"course_id": cid, **rec}
    print(f"matched courses: {len(out)} | unmatched excel rows: {unmatched}")
    if args.dry_run:
        return

    data = list(out.values())
    with engine.begin() as c:
        for i in range(0, len(data), CHUNK):
            st = pg_insert(CourseContent.__table__).values(data[i:i + CHUNK])
            upd = {k: st.excluded[k] for k in data[0] if k != "course_id"}
            c.execute(st.on_conflict_do_update(index_elements=["course_id"], set_=upd))
    print("loaded", len(data))


if __name__ == "__main__":
    main()

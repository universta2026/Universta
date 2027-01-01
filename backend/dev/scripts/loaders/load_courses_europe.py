"""Load Europe courses (+ subject / specialization matches + fees) into `courses`.

    python load_courses_europe.py --dry-run
    python load_courses_europe.py

Source: Universities data/Europe_courses_subject_matches.xlsx, sheet "Courses + Subjects" (one row per crawled listing,
already carrying the match and fee columns). The crawler listed the same course on many pages, so rows are collapsed to
one course per (university id, name, level, course URL); the row whose source page IS the course page wins, else the first.
Re-running is safe: upsert on `dedupe_key` = sha1(university_id|name|level|course_url), same as the Oceania loader.
Nothing is invented: a column stays NULL when the workbook has no value.
"""
import argparse
import hashlib
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from dotenv import dotenv_values
from openpyxl import load_workbook
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.models import Course, course_specializations, course_subjects

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).resolve().parents[2]  # backend/dev/
sys.path.insert(0, str(BASE.parent))  # so `import app...` works when run from anywhere
FILE = BASE / "Universities data" / "Europe_courses_subject_matches.xlsx"
CHUNK = 2000


def clean(v):
    if v is None:
        return None
    s = str(v).replace("\x00", "").strip()
    return s or None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--status", default="published")
    args = ap.parse_args()

    it = load_workbook(FILE, read_only=True)["Courses + Subjects"].iter_rows(values_only=True)
    h = {n: i for i, n in enumerate(next(it))}
    rows = list(it)
    G = lambda r, n: r[h[n]]
    print("excel rows:", len(rows))

    # collapse repeat listings of one course
    best: dict[tuple, tuple] = {}
    for r in rows:
        name = clean(G(r, "Course / Program Name"))
        if not name:
            continue
        k = (G(r, "University ID (DB)"), name, clean(G(r, "Level (from wording)")), clean(G(r, "Course URL")))
        cur = best.get(k)
        if cur is None or (clean(G(cur, "Source Page URL")) != k[3] and clean(G(r, "Source Page URL")) == k[3]):
            best[k] = r
    print("unique courses:", len(best))

    engine = create_engine(dotenv_values(BASE.parent / ".env")["DATABASE_URL"], connect_args={"connect_timeout": 15})
    with engine.connect() as c:
        subj_id = {r.name: r.id for r in c.execute(text("select id, name from subjects"))}
        spec_id = {(r.sn, r.name): r.id for r in c.execute(text(
            "select sp.id, sp.name, s.name sn from specializations sp join subjects s on s.id = sp.subject_id"))}
        uni_cc = {str(r.id): r.country_code for r in c.execute(text("select id, country_code from universities"))}

    out, links_subj, links_spec = [], [], []
    no_uni = unknown_subj = unknown_spec = 0
    for (uid, name, level, curl), r in best.items():
        if uid not in uni_cc:
            no_uni += 1
            continue
        cid = uuid.uuid4()
        crawled = G(r, "Crawled At (UTC)")
        subs = clean(G(r, "Matched Subject(s) in DB"))
        specs = clean(G(r, "Matched Specialization(s) in DB (Subject > Specialization)"))
        row = {
            "id": cid, "university_id": uuid.UUID(uid), "country_code": uni_cc[uid],
            "name": name[:500], "name_en": (clean(G(r, "Course Name (English translation)")) or "")[:500] or None,
            "level": level, "course_url": curl, "source_page_url": clean(G(r, "Source Page URL")),
            "extraction_method": clean(G(r, "Extraction Method")), "source_evidence": clean(G(r, "Raw Text On Page")),
            "website_crawled": clean(G(r, "Website Crawled")), "website_source": clean(G(r, "Website Source")),
            "crawl_batch": int(G(r, "Batch")) if G(r, "Batch") not in (None, "") else None,
            "crawled_at": datetime.strptime(crawled, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc) if crawled else None,
            "data_confidence": "crawled", "needs_verification": True, "status": args.status,
            "dedupe_key": hashlib.sha1(f"{uid}|{name}|{level}|{curl}".encode()).hexdigest(),
            "matched_subjects_text": subs, "matched_specializations_text": specs,
            "match_count": int(G(r, "No. of DB matches") or 0),
            "match_basis": clean(G(r, "Match basis")), "match_note": clean(G(r, "Note")),
            "fee_status": clean(G(r, "Fee Status")),
            "course_fee_text": clean(G(r, "Course-page fee (official, verbatim)")),
            "course_fee_audience": clean(G(r, "Audience (course page)")),
            "course_fee_source_url": clean(G(r, "Course-page fee source URL")),
            "university_fee_text": clean(G(r, "University fee info for this level (verbatim)")),
            "university_fee_audience": clean(G(r, "Audience (university info)")),
            "university_fee_basis": clean(G(r, "Basis (official / web estimate)")),
            "university_fee_source_url": clean(G(r, "University fee source URL")),
        }
        for s in (subs or "").split("; "):
            if s in subj_id:
                links_subj.append((cid, subj_id[s]))
            elif s:
                unknown_subj += 1
        for sp in (specs or "").split("; "):
            if " > " in sp:
                sn, n = sp.split(" > ", 1)
                if (sn, n) in spec_id:
                    links_spec.append((cid, spec_id[(sn, n)]))
                else:
                    unknown_spec += 1
        out.append(row)

    print(f"to load: {len(out)} courses | no university {no_uni} | subject links {len(links_subj)} | "
          f"specialization links {len(links_spec)} | unknown subject names {unknown_subj} | unknown specialization pairs {unknown_spec}")
    if args.dry_run:
        return

    keep = ("id", "dedupe_key", "university_id", "status", "needs_verification")
    with engine.begin() as conn:
        for i in range(0, len(out), CHUNK):
            stmt = pg_insert(Course.__table__).values(out[i:i + CHUNK])
            stmt = stmt.on_conflict_do_update(index_elements=["dedupe_key"],
                                              set_={k: stmt.excluded[k] for k in out[0] if k not in keep})
            conn.execute(stmt)
        keys = {r["dedupe_key"]: r["id"] for r in out}
        real, ks = {}, list(keys)
        for i in range(0, len(ks), 5000):
            for r in conn.execute(text("select dedupe_key, id from courses where dedupe_key = any(:k)"), {"k": ks[i:i + 5000]}):
                real[r.dedupe_key] = r.id
        new_to_real = {keys[k]: real[k] for k in keys if k in real}
        for table, links, col in ((course_subjects, links_subj, "subject_id"), (course_specializations, links_spec, "specialization_id")):
            lr = [{"course_id": new_to_real[cid], col: oid} for cid, oid in links if cid in new_to_real]
            for i in range(0, len(lr), 5000):
                conn.execute(pg_insert(table).values(lr[i:i + 5000]).on_conflict_do_nothing())
    with engine.connect() as c:
        for q in ("select count(*) from courses", "select count(*) from course_subjects", "select count(*) from course_specializations"):
            print(q.split("from")[1].strip(), c.execute(text(q)).scalar())


if __name__ == "__main__":
    main()

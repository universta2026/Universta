"""Load crawled courses into the `courses` table (+ course_subjects / course_specializations).

    python load_courses.py oceania            # Oceania_courses_ETL / _subject_matches / _fees workbooks
    python load_courses.py oceania --dry-run  # parse and report, write nothing

Sources (all in ./Universities data):
  Oceania_courses_ETL.xlsx             base rows: university id, course name, level, urls, evidence, crawl info
  Oceania_courses_subject_matches.xlsx matched DB subjects / specializations per course
  Oceania_courses_fees.xlsx            fee status, course-page fee, university-level fee info
Re-running is safe: rows are upserted on `dedupe_key` (sha1 of university_id|name|level|course_url).
Nothing is invented: a column stays NULL when the workbooks have no value for it.
"""
import argparse
import hashlib
import sys
import uuid
from collections import defaultdict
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
DATA = BASE / "Universities data"
SETS = {
    "oceania": ("Oceania_courses_ETL.xlsx", "Oceania_courses_subject_matches.xlsx", "Oceania_courses_fees.xlsx"),
}
CHUNK = 2000


def rows_of(path: Path, sheet: str) -> tuple[list[str], list[tuple]]:
    wb = load_workbook(path, read_only=True)
    it = wb[sheet].iter_rows(values_only=True)
    header = list(next(it))
    return header, list(it)


def clean(v):
    if v is None:
        return None
    s = str(v).strip()
    return s or None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set", choices=SETS)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    etl_f, match_f, fee_f = SETS[args.set]

    eh, erows = rows_of(DATA / etl_f, "Courses")
    mh, mrows = rows_of(DATA / match_f, "Course Matches")
    fh, frows = rows_of(DATA / fee_f, "Course Fees")
    e = {h: i for i, h in enumerate(eh)}
    m = {h: i for i, h in enumerate(mh)}
    f = {h: i for i, h in enumerate(fh)}
    print(f"ETL rows {len(erows)} | match rows {len(mrows)} | fee rows {len(frows)}")

    # matches indexed by (university, course, course url)
    match_by_key: dict[tuple, tuple] = {}
    for r in mrows:
        match_by_key[(r[m["University Name (DB)"]], r[m["Course (as on university page)"]], r[m["Course URL"]])] = r
    # fees are row-aligned with the ETL rows (built from them); verify, else fall back to a key lookup
    aligned = len(erows) == len(frows) and all(
        er[e["University ID (DB)"]] == fr[f["University ID (DB)"]] and er[e["Course / Program Name"]] == fr[f["Course"]]
        for er, fr in zip(erows[:500] + erows[-500:], frows[:500] + frows[-500:]))
    fee_by_key = {} if aligned else {(r[f["University ID (DB)"]], r[f["Course"]], r[f["Course URL"]]): r for r in frows}
    print("fee rows aligned with ETL rows:", aligned)

    engine = create_engine(dotenv_values(BASE.parent / ".env")["DATABASE_URL"], connect_args={"connect_timeout": 15})
    with engine.connect() as c:
        subj_id = {r.name: r.id for r in c.execute(text("select id, name from subjects"))}
        spec_id = {(r.sn, r.name): r.id for r in c.execute(text(
            "select sp.id, sp.name, s.name sn from specializations sp join subjects s on s.id = sp.subject_id"))}
        uni_cc = {str(r.id): r.country_code for r in c.execute(text("select id, country_code from universities"))}

    out, links_subj, links_spec, seen = [], [], [], set()
    skipped_dupe = skipped_nouni = unknown_subj = unknown_spec = 0
    for i, r in enumerate(erows):
        uid = r[e["University ID (DB)"]]
        name = clean(r[e["Course / Program Name"]])
        if not name or uid not in uni_cc:
            skipped_nouni += 1
            continue
        level, curl = clean(r[e["Level (from wording)"]]), clean(r[e["Course URL"]])
        base = f"{uid}|{name}|{level}|{curl}"
        key = hashlib.sha1(base.encode()).hexdigest()
        # The crawler can list a course more than once (several pages / listings). Every listing is kept as its own
        # course: the first keeps the original key (so re-runs never duplicate rows already loaded), repeat n gets
        # sha1(base|#n), numbered in workbook order.
        n = 1
        while key in seen:
            n += 1
            key = hashlib.sha1(f"{base}|#{n}".encode()).hexdigest()
        seen.add(key)
        mr = match_by_key.get((r[e["University Name (DB)"]], name, r[e["Course URL"]]))
        fr = frows[i] if aligned else fee_by_key.get((uid, name, r[e["Course URL"]]))
        cid = uuid.uuid4()
        row = {
            "id": cid, "university_id": uuid.UUID(uid), "country_code": uni_cc[uid],
            "name": name[:500], "level": level, "course_url": curl, "source_page_url": clean(r[e["Source Page URL"]]),
            "extraction_method": clean(r[e["Extraction Method"]]), "source_evidence": clean(r[e["Raw Text On Page"]]),
            "website_crawled": clean(r[e["Website Crawled"]]), "website_source": clean(r[e["Website Source"]]),
            "crawl_batch": r[e["Batch"]],
            "crawled_at": datetime.strptime(r[e["Crawled At (UTC)"]], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc) if r[e["Crawled At (UTC)"]] else None,
            "data_confidence": "crawled", "needs_verification": True, "dedupe_key": key, "status": "draft",
            "match_count": 0,
        }
        if mr:
            subs = clean(mr[m["Matched Subject(s) in DB"]])
            specs = clean(mr[m["Matched Specialization(s) in DB (Subject > Specialization)"]])
            row.update(matched_subjects_text=subs, matched_specializations_text=specs,
                       match_count=int(mr[m["No. of specialization matches"]] or 0),
                       match_basis=clean(mr[m["Match basis"]]), match_note=clean(mr[m["Note"]]))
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
        if fr:
            row.update(fee_status=clean(fr[f["Fee Status"]]),
                       course_fee_text=clean(fr[f["Course-page fee (official, verbatim)"]]),
                       course_fee_audience=clean(fr[f["Audience (course page)"]]),
                       course_fee_source_url=clean(fr[f["Course-page fee source URL"]]),
                       university_fee_text=clean(fr[f["University fee info for this level (verbatim)"]]),
                       university_fee_audience=clean(fr[f["Audience (university info)"]]),
                       university_fee_basis=clean(fr[f["Basis (official / web estimate)"]]),
                       university_fee_source_url=clean(fr[f["University fee source URL"]]))
        out.append(row)

    print(f"to load: {len(out)} courses | dupes skipped {skipped_dupe} | no university/name {skipped_nouni} | "
          f"subject links {len(links_subj)} | specialization links {len(links_spec)} | "
          f"unknown subject names {unknown_subj} | unknown specialization pairs {unknown_spec}")
    if args.dry_run:
        return

    update_cols = [c for c in out[0] if c not in ("id", "dedupe_key", "university_id")] if out else []
    with engine.begin() as conn:
        for i in range(0, len(out), CHUNK):
            chunk = out[i:i + CHUNK]
            # same column set in every row of a chunk
            cols = set().union(*[r.keys() for r in chunk])
            chunk = [{k: r.get(k) for k in cols} for r in chunk]
            stmt = pg_insert(Course.__table__).values(chunk)
            stmt = stmt.on_conflict_do_update(
                index_elements=["dedupe_key"],
                set_={k: stmt.excluded[k] for k in cols if k not in ("id", "dedupe_key", "university_id", "status", "needs_verification")})
            conn.execute(stmt)
        # real ids (rows that already existed keep their old id)
        keys = {r["dedupe_key"]: r["id"] for r in out}
        real = {}
        ks = list(keys)
        for i in range(0, len(ks), 5000):
            for r in conn.execute(text("select dedupe_key, id from courses where dedupe_key = any(:k)"), {"k": ks[i:i + 5000]}):
                real[r.dedupe_key] = r.id
        new_to_real = {keys[k]: real[k] for k in keys if k in real}
        for table, links, col in ((course_subjects, links_subj, "subject_id"), (course_specializations, links_spec, "specialization_id")):
            rows = [{"course_id": new_to_real[cid], col: oid} for cid, oid in links if cid in new_to_real]
            for i in range(0, len(rows), 5000):
                conn.execute(pg_insert(table).values(rows[i:i + 5000]).on_conflict_do_nothing())
    with engine.connect() as c:
        print("courses in DB:", c.execute(text("select count(*) from courses")).scalar(),
              "| course_subjects:", c.execute(text("select count(*) from course_subjects")).scalar(),
              "| course_specializations:", c.execute(text("select count(*) from course_specializations")).scalar())


main()

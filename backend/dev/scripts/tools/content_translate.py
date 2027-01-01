"""Translate course_contents text to English in resumable batches (translation itself is done by Claude Code agents).

  export  --limit N [--country DE]   pick the next N not-yet-done courses, write unique non-English texts to
                                     europe_courses_etl/data/content_translate/in_XXX.json  ({id: text})
  status                             how many batch files have an out_XXX.json
  apply   [--apply]                  write out_*.json translations into course_contents (dry-run unless --apply; backup first)
  restore BACKUP.csv                 undo an apply

Rows already translated stay marked in data/content_translate/done_courses.txt so the next run continues where this stopped.
"""
import argparse
import csv
import glob
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "europe_courses_etl" / "data" / "content_translate"
FIELDS = ["study_level_label", "about", "eligibility", "intakes", "scholarships", "documents", "admission"]
BATCH_CHARS = 45000

EN = set("the and of to in for is are with a an on be as or by from at that this your you will can".split())
OTHER = {
    "de": set("der die das und für mit von zum zur ist sind nicht auch sich eine einen werden oder bei den dem des im ein wird auf zu".split()),
    "es": set("el la los las del para con una que por se es en su como más al".split()),
    "fr": set("le les des du et pour avec une dans est sont pas qui sur ou au aux votre vous".split()),
}


def is_foreign(t: str) -> bool:
    if re.search(r"[Ѐ-ӿ]", t):
        return True
    w = re.findall(r"[a-zäöüßáéíóúñàèùâêîôûç]+", t.lower())
    en = sum(x in EN for x in w)
    best = max(sum(x in s for x in w) for s in OTHER.values())
    return best >= 2 and best > en * 1.2


def engine():
    return create_engine(dotenv_values(ROOT.parent / ".env")["DATABASE_URL"])


def done_ids() -> set[str]:
    p = DIR / "done_courses.txt"
    return set(p.read_text().split()) if p.exists() else set()


def cmd_export(a):
    DIR.mkdir(parents=True, exist_ok=True)
    done = done_ids()
    with engine().connect() as c:
        rows = c.execute(text(
            "select cc.id::text as id, " + ", ".join("cc." + f for f in FIELDS) +
            " from course_contents cc join courses c on c.id = cc.course_id join universities u on u.id = c.university_id "
            "where (:cc = '' or c.country_code = :cc) order by u.name, c.id"), {"cc": a.country or ""}).mappings().all()
    picked = [r for r in rows if r["id"] not in done][: a.limit]
    texts: dict[str, str] = {}
    for r in picked:
        for f in FIELDS:
            v = r[f]
            if v and is_foreign(v):
                texts.setdefault(v, None)
    uniq = list(texts)
    start = len(glob.glob(str(DIR / "in_*.json")))
    batches, cur, size = [], {}, 0
    for t in sorted(uniq, key=len):
        k = str(len(cur))
        if cur and size + len(t) > BATCH_CHARS:
            batches.append(cur); cur, size = {}, 0
            k = "0"
        cur[k] = t
        size += len(t)
    if cur:
        batches.append(cur)
    for i, b in enumerate(batches, start):
        (DIR / f"in_{i:03d}.json").write_text(json.dumps(b, ensure_ascii=False, indent=0), encoding="utf-8")
    (DIR / "done_courses.txt").open("a").write("".join(r["id"] + "\n" for r in picked))
    print(f"courses picked: {len(picked)} | unique non-English texts: {len(uniq)} | chars: {sum(map(len, uniq))} | batch files: {len(batches)} (in_{start:03d}..in_{start + len(batches) - 1:03d})")


def cmd_status(_):
    ins = sorted(glob.glob(str(DIR / "in_*.json")))
    outs = {Path(p).name[4:] for p in glob.glob(str(DIR / "out_*.json"))}
    todo = [Path(p).name for p in ins if Path(p).name[3:] not in outs]
    print(f"batches: {len(ins)} | translated: {len(ins) - len(todo)} | missing: {len(todo)}", todo[:10])


def load_maps():
    m, problems = {}, []
    for ip in sorted(glob.glob(str(DIR / "in_*.json"))):
        op = DIR / ("out_" + Path(ip).name[3:])
        src = json.loads(Path(ip).read_text(encoding="utf-8"))
        if not op.exists():
            problems.append((Path(ip).name, "no output file")); continue
        out = json.loads(op.read_text(encoding="utf-8"))
        for k, t in src.items():
            tr = out.get(k)
            if not tr or not tr.strip():
                problems.append((Path(ip).name, f"id {k} missing/empty")); continue
            if len(tr) < 0.3 * len(t) or len(tr) > 3 * len(t) + 50:
                problems.append((Path(ip).name, f"id {k} suspicious length {len(t)}->{len(tr)}")); continue
            if tr.strip() == t.strip() and is_foreign(tr):   # returned unchanged (names like 'Aix-en-Provence' alone are not a failure)
                problems.append((Path(ip).name, f"id {k} still looks non-English")); continue
            m[t] = tr.strip()
    return m, problems


def cmd_apply(a):
    m, problems = load_maps()
    with engine().connect() as c:
        rows = c.execute(text("select id::text as id, " + ", ".join(FIELDS) + " from course_contents")).mappings().all()
    scope = done_ids()  # only the courses that were exported (the agreed batch size), even if other rows share a text
    ch = []
    for r in rows:
        if r["id"] not in scope:
            continue
        new = {f: m[r[f]] for f in FIELDS if r[f] in m}
        if new:
            ch.append((r, new))
    print(f"translations ready: {len(m)} | rows to update: {len(ch)} | problems: {len(problems)}")
    for p in problems[:15]:
        print("  !", *p)
    if not a.apply:
        print("DRY RUN - re-run with --apply"); return
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    bk = DIR / f"backup_{stamp}.csv"
    with open(bk, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["id", *FIELDS])
        for r, _ in ch:
            w.writerow([r["id"], *[r[x] or "" for x in FIELDS]])
    with engine().begin() as c:
        for r, new in ch:
            c.execute(text("update course_contents set " + ", ".join(f"{k}=:{k}" for k in new) + " where id = cast(:id as uuid)"), {**new, "id": r["id"]})
    print("APPLIED", len(ch), "| backup:", bk)


def cmd_restore(a):
    with open(a.backup, encoding="utf-8-sig", newline="") as f, engine().begin() as c:
        n = 0
        for r in csv.DictReader(f):
            c.execute(text("update course_contents set " + ", ".join(f"{k}=nullif(:{k},'')" for k in FIELDS) + " where id = cast(:id as uuid)"), r)
            n += 1
    print("restored", n)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    e = sp.add_parser("export"); e.add_argument("--limit", type=int, required=True); e.add_argument("--country", default="DE")
    sp.add_parser("status")
    p = sp.add_parser("apply"); p.add_argument("--apply", action="store_true")
    r = sp.add_parser("restore"); r.add_argument("backup")
    a = ap.parse_args()
    {"export": cmd_export, "status": cmd_status, "apply": cmd_apply, "restore": cmd_restore}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())

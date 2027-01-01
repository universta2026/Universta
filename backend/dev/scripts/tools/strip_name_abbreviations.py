"""Remove short forms from course names: 'Academia English (AE)' -> 'Academia English'.

A bracketed token is removed ONLY when it is the initials of the words just before it
(stop-words such as of/in/and/de may be skipped), i.e. it is the abbreviation of the name itself.
Anything else in brackets - 'Public Law (LL.B.)', 'Doctor of Philosophy (PhD)', '(UPC)', '(Level 7)' - stays.

Updates courses.name and courses.name_en (kept identical). Dry-run by default;
--apply writes after saving a backup CSV; --restore <backup.csv> undoes it.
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
STOP = {"of", "in", "and", "the", "for", "de", "del", "la", "le", "les", "y", "e", "et", "und", "für", "fur", "en", "du", "des", "di", "da", "do", "&", "a", "on", "to", "with", "at"}
PAREN = re.compile(r"\s*[(\[]\s*([A-Za-z][A-Za-z0-9.&/\- ]{1,14}?)\s*[)\]]")


# degree tags that are ambiguous with plain initials (B.A. vs "Business Administration"): removed only after the real degree name
AMBIGUOUS = {"ba", "ma", "bsc", "msc", "beng", "meng", "bed", "med", "bfa", "mfa", "llb", "llm", "mphil", "mres", "phd"}
DEGREE_PHRASES = {
    "bachelor of arts": "ba", "master of arts": "ma", "bachelor of science": "bsc", "master of science": "msc",
    "bachelor of engineering": "beng", "master of engineering": "meng", "bachelor of education": "bed", "master of education": "med",
    "bachelor of fine arts": "bfa", "master of fine arts": "mfa", "bachelor of laws": "llb", "master of laws": "llm",
    "master of philosophy": "mphil", "master of research": "mres", "doctor of philosophy": "phd",
}


def is_initials(abbr: str, before: str) -> bool:
    a = re.sub(r"[^a-z]", "", abbr.lower())
    if len(a) < 2:
        return False
    tail = re.sub(r"\s+", " ", before.lower()).strip()
    if a in AMBIGUOUS:
        return any(tail.endswith(ph) and tag == a for ph, tag in DEGREE_PHRASES.items())
    words = re.findall(r"[^\W\d_][\w'’]*", before.lower())
    for k in range(1, min(len(words), len(a) + 4) + 1):
        win = words[-k:]
        if "".join(w[0] for w in win) == a or "".join(w[0] for w in win if w not in STOP) == a:
            return True
    return False


def strip_abbr(name: str) -> str:
    out, pos = [], 0
    for m in PAREN.finditer(name):
        before = name[: m.start()]
        # compare against the words since the previous bracket/separator so earlier text does not cause chance matches
        seg = re.split(r"[()\[\]|:;–—]|\s-\s", before)[-1]
        if is_initials(m.group(1), seg):
            out.append(name[pos : m.start()])
            pos = m.end()
    out.append(name[pos:])
    s = "".join(out)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--restore", metavar="BACKUP_CSV")
    a = ap.parse_args()
    eng = create_engine(dotenv_values(ROOT.parent / ".env")["DATABASE_URL"])
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if a.restore:
        with open(a.restore, encoding="utf-8-sig", newline="") as f, eng.begin() as c:
            n = 0
            for r in csv.DictReader(f):
                c.execute(text("update courses set name=:name, name_en=:name_en where id = cast(:id as uuid)"), r)
                n += 1
        print("restored", n)
        return

    with eng.connect() as c:
        rows = c.execute(text("select id::text as id, name, name_en from courses")).mappings().all()
    ch = []
    for r in rows:
        new = strip_abbr(r["name"])
        if new and new != r["name"]:
            ch.append({"id": r["id"], "old": r["name"], "name": new[:500], "name_en": new[:500]})
    rep = OUT / f"abbreviations_removed_{stamp}.csv"
    with open(rep, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "before", "after"])
        for x in ch:
            w.writerow([x["id"], x["old"], x["name"]])
    print(f"courses: {len(rows)} | names with a short form removed: {len(ch)} | report: {rep}")
    if not a.apply:
        print("DRY RUN - nothing written. Re-run with --apply.")
        return
    bk = OUT / f"abbr_backup_{stamp}.csv"
    ids = {x["id"] for x in ch}
    with open(bk, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "name_en"])
        for r in rows:
            if r["id"] in ids:
                w.writerow([r["id"], r["name"], r["name_en"] or ""])
    with eng.begin() as c:
        for i in range(0, len(ch), 2000):
            c.execute(text("update courses set name=:name, name_en=:name_en where id = cast(:id as uuid)"),
                      [{k: x[k] for k in ("id", "name", "name_en")} for x in ch[i : i + 2000]])
    print("APPLIED", len(ch), "| backup:", bk)


if __name__ == "__main__":
    sys.exit(main())

"""Map universities to subjects using OpenAlex research-output data.

Two stages (run from backend/, with the venv):

  python load_openalex_subjects.py fetch [--top20] [--limit N]   # download OpenAlex topics for every university with a ROR id
  python load_openalex_subjects.py map [--top20]           # dry run: compute subject links, write the review CSV, change nothing
  python load_openalex_subjects.py map --apply          # also insert the links into university_subjects

fetch  is resumable: results are cached in "Universities data/openalex_cache/institutions.jsonl" and
       already-cached ROR ids (including ones OpenAlex does not know) are skipped on the next run.
map    uses openalex_crosswalk.csv (OpenAlex subfield -> our subject slugs, edit it freely) and keeps a subject
       when the university has >= --min-works works in it AND it is >= --min-share of the university's topic works.
       Inserts are additive (ON CONFLICT DO NOTHING); nothing is ever deleted.

Notes / limits
  * OpenAlex returns each institution's top 25 topics only, so scores are approximate. Small universities with
    little research output get few or no subjects: they need the course-based sources instead.
  * Subjects with no research equivalent (fashion, maritime, culinary, ...) are only reached through the few
    subfields in the crosswalk; they need a course-based source too.
  * Optional env var OPENALEX_API_KEY is sent if set (raises the rate limits).
"""
import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

from sqlalchemy import create_engine, text

from app.cors.config import settings

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # backend/
sys.path.insert(0, os.path.dirname(HERE))
CACHE_DIR = os.path.join(HERE, "Universities data", "openalex_cache")
CACHE = os.path.join(CACHE_DIR, "institutions.jsonl")
CROSSWALK = os.path.join(HERE, "scripts", "tools", "openalex_crosswalk.csv")
REVIEW_CSV = os.path.join(CACHE_DIR, "university_subjects_preview.csv")
BATCH = 50
API = "https://api.openalex.org/institutions"


def ror_key(v: str) -> str:
    return v.strip().rstrip("/").rsplit("/", 1)[-1].lower()


def http_json(url: str, tries: int = 6):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "universta-etl"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(2 ** attempt)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt < tries - 1:
                time.sleep(2 ** attempt)
                continue
            raise


def load_cache() -> dict:
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    cache[row["ror"]] = row
    return cache


TOP20_FILE = os.path.join(HERE, "Universities data", "Top_20_Study_Destination_Countries.xlsx")


def top20_codes() -> list:
    """Country codes (universities.country_code) of the 'Top 20 Countries' sheet."""
    import openpyxl
    ws = openpyxl.load_workbook(TOP20_FILE, read_only=True)["Top 20 Countries"]
    return [str(r[2]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if r[2]]


def uni_filter(args) -> tuple:
    """SQL fragment + params restricting to the top-20 countries when --top20 is given."""
    if not args.top20:
        return "", {}
    codes = top20_codes()
    print(f"restricted to top-20 countries: {', '.join(codes)}")
    return " AND country_code = ANY(:codes)", {"codes": codes}


def db_engine():
    return create_engine(settings.database_url)


def cmd_fetch(args):
    os.makedirs(CACHE_DIR, exist_ok=True)
    where, params = uni_filter(args)
    with db_engine().connect() as c:
        rors = sorted({ror_key(r[0]) for r in c.execute(text("SELECT ror_id FROM universities WHERE ror_id IS NOT NULL" + where), params) if r[0].strip()})
    cache = load_cache()
    todo = [r for r in rors if r not in cache]
    if args.limit:
        todo = todo[: args.limit]
    print(f"{len(rors)} ROR ids in DB, {len(cache)} cached, {len(todo)} to fetch")
    key = os.environ.get("OPENALEX_API_KEY")
    t0 = time.time()
    with open(CACHE, "a", encoding="utf-8") as out:
        for i in range(0, len(todo), BATCH):
            chunk = todo[i : i + BATCH]
            params = {
                "filter": "ror:" + "|".join(f"https://ror.org/{r}" for r in chunk),
                "per-page": str(BATCH),
                "select": "ror,display_name,works_count,topics",
            }
            if key:
                params["api_key"] = key
            data = http_json(API + "?" + urllib.parse.urlencode(params, safe=":/|,"))
            found = {}
            for inst in data["results"]:
                found[ror_key(inst["ror"])] = {
                    "ror": ror_key(inst["ror"]),
                    "name": inst["display_name"],
                    "works_count": inst["works_count"],
                    "topics": [
                        {"count": t["count"], "subfield": t["subfield"]["id"].rsplit("/", 1)[-1]}
                        for t in inst.get("topics") or []
                    ],
                }
            for r in chunk:  # unknown ROR ids are cached too so they are not asked again
                out.write(json.dumps(found.get(r) or {"ror": r, "missing": True}, ensure_ascii=False) + "\n")
            out.flush()
            done = i + len(chunk)
            print(f"  {done}/{len(todo)}  ({time.time() - t0:.0f}s)", end="\r")
            time.sleep(0.12)
    print("\nfetch done")


def cmd_map(args):
    if not os.path.exists(CACHE):
        sys.exit("No cache yet: run the 'fetch' stage first.")
    cross = {}
    with open(CROSSWALK, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cross[r["subfield_id"]] = [s for s in r["subjects"].split(";") if s]
    cache = load_cache()
    eng = db_engine()
    where, params = uni_filter(args)
    with eng.connect() as c:
        subj = {slug: sid for sid, slug in c.execute(text("SELECT id, slug FROM subjects"))}
        unis = c.execute(text("SELECT id, name, ror_id FROM universities WHERE ror_id IS NOT NULL" + where), params).all()
    bad = {s for subs in cross.values() for s in subs if s not in subj}
    if bad:
        sys.exit(f"Crosswalk has subject slugs that are not in the DB: {sorted(bad)}")

    links, per_subject = [], Counter()
    n_found = n_with_subject = 0
    for uid, name, ror in unis:
        inst = cache.get(ror_key(ror))
        if not inst or inst.get("missing"):
            continue
        n_found += 1
        total = sum(t["count"] for t in inst["topics"])
        score = defaultdict(int)
        for t in inst["topics"]:
            for s in cross.get(t["subfield"], ()):
                score[s] += t["count"]
        kept = [(s, w) for s, w in score.items() if w >= args.min_works and total and w / total >= args.min_share]
        if kept:
            n_with_subject += 1
        for s, w in sorted(kept, key=lambda x: -x[1]):
            links.append((uid, name, ror, s, w, round(w / total, 3)))
            per_subject[s] += 1

    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(REVIEW_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["university_id", "university", "ror", "subject", "works", "share"])
        w.writerows(links)

    print(f"universities with ROR id: {len(unis)}   found in OpenAlex: {n_found}   got >=1 subject: {n_with_subject}")
    print(f"links: {len(links)}   review file: {REVIEW_CSV}")
    for s, n in per_subject.most_common():
        print(f"  {n:6d}  {s}")

    if not args.apply:
        print("\nDry run, nothing written. Re-run with --apply to insert.")
        return
    rows = [{"u": uid, "s": subj[s]} for uid, _, _, s, _, _ in links]
    with eng.begin() as c:
        for i in range(0, len(rows), 5000):
            c.execute(
                text("INSERT INTO university_subjects (university_id, subject_id) VALUES (:u, :s) "
                     "ON CONFLICT (university_id, subject_id) DO NOTHING"),
                rows[i : i + 5000],
            )
    print(f"inserted up to {len(rows)} links (existing pairs skipped)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--top20", action="store_true", help="only universities of the top-20 countries in the Excel sheet")
    f.add_argument("--limit", type=int, default=0, help="only fetch the first N missing ROR ids (for testing)")
    m = sub.add_parser("map")
    m.add_argument("--top20", action="store_true", help="only universities of the top-20 countries in the Excel sheet")
    m.add_argument("--min-works", type=int, default=30)
    m.add_argument("--min-share", type=float, default=0.03)
    m.add_argument("--apply", action="store_true")
    args = p.parse_args()
    {"fetch": cmd_fetch, "map": cmd_map}[args.cmd](args)


if __name__ == "__main__":
    main()

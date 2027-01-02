"""Scholarship research pipeline. Run from this folder.

python main.py status          where we are and which batch is next
python main.py fetch N         read every page quoted in records/batch_N.json
python main.py ingest N        check batch N, save it, update the workbook, back it up
python main.py export          rebuild all files in output/
python main.py check           test the finished files
python main.py links           test every official URL (about a minute)"""
import csv
import json
import logging
import re
import sys
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from urllib.parse import urlsplit

from openpyxl import load_workbook

from crawler.website_crawler import ROOT, Crawler
from database import store as DB
from exports import export as X
from processors import schema as S
from processors.deduplicator import same
from processors.validator import check

RANK = {"Unverified": 0, "Partially Verified": 1, "Verified": 2, "Discontinued": 3}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")


def by_host(urls) -> list[list[str]]:
    groups = defaultdict(list)
    for u in dict.fromkeys(urls):
        groups[urlsplit(u).netloc].append(u)
    return list(groups.values())


def read_all(urls, fresh=False) -> list[dict]:
    """Different sites at the same time, one page at a time within a site."""
    def run(group):
        c = Crawler()
        return [c.fetch(u, fresh) for u in group]
    with ThreadPoolExecutor(8) as pool:
        return [p for group in pool.map(run, by_host(urls)) for p in group]


def fetch(n: int):
    batch = json.loads(DB.records(n).read_text(encoding="utf-8"))
    pages = read_all(e["url"] for r in batch["records"] for e in r.get("evidence", []))
    for p in pages:
        if p["error"]:
            print("NOT READ", p["url"], p["error"])
    print(f"{sum(not p['error'] for p in pages)} of {len(pages)} pages read")


def ingest(n: int):
    db, today = DB.load(), date.today().isoformat()
    batch = json.loads(DB.records(n).read_text(encoding="utf-8"))
    names, duplicates, kept = {c["country_name"] for c in X.countries()}, [], []
    for p in batch.get("providers", []):
        pid = DB.id_for(db, "provider", p["provider_name"])
        db["providers"][p["provider_name"]] = {"provider_id": pid, "verification_status": "Verified", **p}
    for rec in batch["records"]:
        key = rec["key"]
        row, issues = check(rec, names)
        if fatal := [i for i in issues if i["type"] in ("Invalid value", "Missing required field", "Invalid URL")]:
            raise SystemExit(f"{key}: fix the record first: {fatal}")
        if twin := next((k for k, e in db["rows"].items() if k != key and same(row, e["row"]) == "exact"), None):
            duplicates.append(key)
            print(f"duplicate left out: {key} = {twin}")
            continue
        old = db["rows"].get(key)
        if old and (RANK[row["verification_status"]], len(row)) < (RANK[old["row"]["verification_status"]], 0):
            kept.append(key)
            print(f"kept the earlier, better checked version of {key}")
            continue
        row = {"scholarship_id": DB.id_for(db, "scholarship", key), **row, "scholarship_slug": old["row"]["scholarship_slug"] if old else slug(rec.get("slug") or key)}
        stamps = ("created_at", "updated_at", "last_verified_date", "application_status")
        changed = not old or {k: v for k, v in old["row"].items() if k not in stamps} != {k: v for k, v in row.items() if k not in stamps}
        row["created_at"] = old["row"]["created_at"] if old else today
        row["updated_at"] = today if changed else old["row"]["updated_at"]
        if row["provider_name"] not in db["providers"]:
            db["providers"][row["provider_name"]] = {"provider_id": DB.id_for(db, "provider", row["provider_name"]), "provider_name": row["provider_name"], "provider_type": row["provider_type"],
                                                     "country": (row.get("host_country") or [None])[0] if len(row.get("host_country") or []) == 1 else None,
                                                     "website_url": "{0.scheme}://{0.netloc}".format(urlsplit(row["official_source_url"])), "verification_status": "Partially Verified"}
        quotes = defaultdict(list)
        for e in rec.get("evidence", []):
            quotes[e["url"]].append(e)
        sources = []
        for u in dict.fromkeys([row["official_source_url"], *quotes, *(row.get("additional_source_urls") or [])]):
            q = quotes.get(u, [])
            official = all(e.get("official", True) for e in q)
            sources.append({"source_id": DB.id_for(db, "source", f"{key}|{u}"), "source_name": (q[0].get("source") if q else None) or (row["provider_name"] if official else urlsplit(u).netloc), "source_url": u,
                            "source_type": "Official" if official else "Third party", "country": (row.get("host_country") or [None])[0], "date_accessed": row["last_verified_date"], "source_reliability": "High" if official else "Medium",
                            "verification_notes": " | ".join(f"“{e['quote']}”" for e in q) or ("Read by hand, no quote kept" if rec.get("read_by_hand") else "Linked, not quoted")})
        db["rows"][key] = {"batch": n, "row": row, "issues": issues, "sources": sources}
    mine = [e["row"] for e in db["rows"].values() if e["batch"] == n]
    before = db["batches"].get(str(n), {})
    status = "Completed" if all(c["status"] == "Completed" for c in batch.get("coverage", {}).values()) else "In Progress"
    db["batches"][str(n)] = {"name": batch["name"], "status": status, "start_date": before.get("start_date") or batch.get("start_date") or today, "completion_date": today, "records_found": len(batch["records"]),
                             "records_verified": sum(r["verification_status"] == "Verified" for r in mine), "records_rejected": len(batch.get("rejected", [])), "duplicate_count": len(duplicates), "excel_updated": "Yes", "backup_created": "Yes",
                             "notes": batch.get("notes"), "coverage": batch.get("coverage", {}), "rejected": batch.get("rejected", [])}
    X.export(db)  # the store is saved only when the workbook could be written
    DB.save(db)
    print(f"batch {n}: {len(mine)} saved, {len(duplicates)} duplicates, {len(kept)} kept. Backup: {X.backup(n)}")
    for r in mine:
        print(f"  {r['scholarship_id']} {r['verification_status']:<18} {r['application_status']:<13} {r['scholarship_name'][:70]}")
    for e in db["rows"].values():
        for i in e["issues"]:
            if e["batch"] == n and i["severity"] == "high":
                print("  !!", e["row"]["scholarship_name"][:50], "|", i["type"], "|", i["field"], "|", i["detail"][:160])
    run_checks()


def run_checks():
    """The finished files, read back from disk."""
    db = DB.load()
    wb = load_workbook(X.WORKBOOK, read_only=True)
    sheet = lambda n: [dict(zip(X.HEADERS[n], r)) for r in list(wb[n].iter_rows(values_only=True))[1:]]
    rows, providers, sources = sheet("MASTER_SCHOLARSHIPS"), sheet("PROVIDERS"), sheet("SOURCES")
    ids = [r["scholarship_id"] for r in rows]
    with (X.OUT / "scholarship_import.csv").open(encoding="utf-8", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    tests = {
        "every saved row is in the workbook": len(rows) == len(db["rows"]),
        "CSV equals workbook": len(csv_rows) == len(rows) and all(str(r[k] if r[k] is not None else "") == c[k] for r, c in zip(rows, csv_rows) for k in S.NAMES),
        "54 columns in order": next(wb["MASTER_SCHOLARSHIPS"].iter_rows(values_only=True)) == tuple(S.NAMES) and len(S.NAMES) == 54,
        "IDs and slugs unique": len(set(ids)) == len(ids) and len({r["scholarship_slug"] for r in rows}) == len(rows),
        "required fields filled": all(r[k] not in (None, "") for r in rows for k in S.REQUIRED),
        "providers all exist, unique IDs": {r["provider_name"] for r in rows} <= {p["provider_name"] for p in providers} and len({p["provider_id"] for p in providers}) == len(providers),
        "every scholarship has a source": set(ids) == {s["scholarship_id"] for s in sources},
        "lists are valid JSON": all(isinstance(json.loads(r[k]), list) for r in rows for k in S.NAMES if S.TYPE[k] == "list" and r[k]),
        "no exact duplicates": not any(s == "exact" for _, _, s in X.pairs([e["row"] for e in db["rows"].values()])),
        "227 countries": wb["COUNTRIES"].max_row == 228,
    }
    for name, ok in tests.items():
        print("ok  " if ok else "FAIL", name)
    if not all(tests.values()):
        raise SystemExit(1)


def links():
    urls = [u for e in DB.load()["rows"].values() for u in (e["row"]["official_source_url"], e["row"].get("application_url")) if u]
    pages = read_all(urls)
    for p in pages:
        if p["error"]:
            print(p["error"][:60], p["url"])
    print(f"{sum(not p['error'] for p in pages)} of {len(pages)} URLs read")


def status():
    db = DB.load()
    for n, group in enumerate([None, *X.batches()]):
        b = db["batches"].get(str(n))
        if b:
            print(f"{n:>3} {b['status']:<12} {b['records_found']:>3} records  {b['name']}")
    todo = [(n, g) for n, g in enumerate(X.batches(), 1) if str(n) not in db["batches"]]
    print(f"{len(db['rows'])} scholarships. {len(todo)} of {len(X.batches())} batches not started.")
    if todo:
        print(f"Next: batch {todo[0][0]} ({', '.join(c['country_name'] for c in todo[0][1])}). Write records/batch_{todo[0][0]:03d}.json, then: python main.py fetch {todo[0][0]} && python main.py ingest {todo[0][0]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.ERROR)
    command, *args = sys.argv[1:] or ["status"]
    actions = {"status": status, "fetch": fetch, "ingest": ingest, "export": lambda: X.export(DB.load()), "check": run_checks, "links": links}
    if command not in actions or (command in ("fetch", "ingest") and not args):
        raise SystemExit(__doc__)
    actions[command](*map(int, args))

"""Europe courses ETL - entry point (Spain, Germany, Russia, United Kingdom, France - in that order).

    python run_pipeline.py                      # run the next batch of 50 pending universities
    python run_pipeline.py --batches 3          # run the next 3 batches
    python run_pipeline.py --all                # run until nothing is pending
    python run_pipeline.py --only ES            # only these country codes (ES DE RU GB FR)
    python run_pipeline.py --batch-size 5       # small test batch
    python run_pipeline.py --retry-unreachable  # re-queue universities whose site was unreachable
    python run_pipeline.py --rebuild-excel      # only regenerate the workbook from saved checkpoints
    python run_pipeline.py --status             # show progress
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor

import config
import crawler
import extract_db
import load_excel


def _run_batch(batch_no: int, batch: list, args) -> None:
    started = load_excel.utc_now()
    fetcher = crawler.Fetcher(save_raw=args.save_raw)
    print(f"\n=== Batch {batch_no}: {len(batch)} universities ===", flush=True)

    def work(u):
        try:
            return u, crawler.crawl_university(fetcher, u)
        except Exception as exc:                                         # keep the batch alive
            r = crawler.CrawlResult(status="error", notes=f"{type(exc).__name__}: {exc}"[:200])
            return u, r

    unis_out, courses_out = [], []
    with ThreadPoolExecutor(max_workers=config.WORKERS) as pool:
        for i, (u, r) in enumerate(pool.map(work, batch), 1):
            crawled_at = load_excel.utc_now()
            # TRANSFORM guard: a record without name or source page is dropped, never repaired.
            valid = [c for c in r.courses if c.get("name") and c.get("source_page_url")]
            unis_out.append({"university_id": u.id, "university_name": u.name, "country_name": u.country_name,
                             "country_code": u.country_code, "city": u.city, "website_db": u.website_db,
                             "website_used": u.site_url, "website_source": u.website_source,
                             "status": r.status, "notes": r.notes, "pages_fetched": r.pages_fetched,
                             "crawled_at": crawled_at})
            for c in valid:
                courses_out.append({"university_id": u.id, **c})
            print(f"[{i:>3}/{len(batch)}] {u.country_code} {u.name[:55]:<55} {r.status:<20} courses={len(valid):<4} pages={r.pages_fetched}", flush=True)

    govt = []
    for cc, sources in config.GOVT_SOURCES.items():
        for s in sources:
            found, st = crawler.crawl_govt_listing(fetcher, s["url"])
            govt += [{"country_code": cc, "source_name": s["name"], **c} for c in found]

    n_status = lambda *names: sum(1 for u in unis_out if u["status"] in names)
    load_excel.save_checkpoint(batch_no, {
        "run": {"batch": batch_no, "started": started, "finished": load_excel.utc_now(),
                "universities": len(unis_out), "with_courses": n_status("ok_courses_found"),
                "courses": len(courses_out), "no_website": n_status("no_website_in_db"),
                "unreachable_or_blocked": n_status("unreachable", "blocked_by_robots", "error"),
                "options": f"batch_size={args.batch_size}; only={args.only}"},
        "universities": unis_out, "courses": courses_out, "govt_courses": govt})
    print(f"Batch {batch_no} saved: {len(courses_out)} courses from {n_status('ok_courses_found')} universities", flush=True)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch-size", type=int, default=config.BATCH_SIZE)
    ap.add_argument("--batches", type=int, default=1, help="how many batches to run now")
    ap.add_argument("--all", action="store_true", help="run until nothing is pending")
    ap.add_argument("--only", nargs="+", default=None, help="country codes to run, e.g. --only ES")
    ap.add_argument("--limit-total", type=int, default=None,
                    help="only the first N universities of the ordered list are in scope (e.g. 323)")
    ap.add_argument("--top", type=int, default=None, help="per country only the top N universities (QS-ranked first, then others with a website)")
    ap.add_argument("--retry-unreachable", action="store_true")
    ap.add_argument("--save-raw", action="store_true", help="keep gzip'd raw HTML under data/raw")
    ap.add_argument("--rebuild-excel", action="store_true")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    if args.rebuild_excel:
        print("Workbook:", load_excel.build_workbook())
        return 0

    unis = extract_db.fetch_universities(args.only, args.limit_total, args.top)   # EXTRACT
    done = load_excel.done_university_ids(args.retry_unreachable, set(extract_db.load_overrides()))
    pending = [u for u in unis if u.id not in done]
    if args.status:
        print(f"In scope: {len(unis)} | done: {len(unis) - len(pending)} | pending: {len(pending)}")
        return 0

    n = 10**9 if args.all else args.batches
    while pending and n > 0:
        batch, pending = pending[: args.batch_size], pending[args.batch_size:]
        _run_batch(load_excel.next_batch_number(), batch, args)            # EXTRACT (crawl) + TRANSFORM + checkpoint
        try:
            print("Workbook:", load_excel.build_workbook())                # LOAD
        except PermissionError:                                            # file open in Excel: checkpoints are safe
            print("Workbook NOT updated (file is open in Excel) - run --rebuild-excel after closing it", flush=True)
        n -= 1
    if not pending:
        print("Nothing pending.")
    else:
        print(f"{len(pending)} universities still pending - run again for the next batch.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

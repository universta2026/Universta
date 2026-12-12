# Oceania courses ETL

Crawls the official websites of the Oceania universities stored in the project database and logs the
qualifications/programmes they publish into `../Universities data/Oceania_courses_ETL.xlsx`.

## ETL stages

| Stage | File | What it does |
|---|---|---|
| Extract (DB) | `extract_db.py` | Reads universities where `continent = 'Oceania'` (names + websites exactly as in the DB). Australia is queued last and only with `--include-australia`. |
| Extract (web) | `crawler.py` | Fetches the DB website, follows links/sitemap entries that look like course pages. Honours `robots.txt` (and Crawl-delay), 1 request/second/host, max 25 pages and 150 s per university. |
| Transform | `parse_courses.py` | Keeps only text that literally appears on the page and looks like a qualification title (Bachelor of…, Master of…, Diploma in…, Certificate IV in…, Doctor of…, schema.org `Course`). Generic labels ("Our degrees") and call-to-action text are rejected. Deduplicated per university. |
| Load | `load_excel.py` | Writes a JSON checkpoint per batch (`data/checkpoints`) and rebuilds the workbook from all checkpoints. |
| Orchestrate | `run_pipeline.py` | Batches of 50, resumable. |

## No fabricated data
* Course names are copied from fetched pages; the page URL and the raw text are stored next to every row.
* Nothing is inferred from URLs, nothing is generated, no LLM is used.
* `Level` is read from the wording of the name only (otherwise "Not classified").
* A university with 0 courses is *not* evidence it has none: see `University Status` for the reason
  (no website in DB, unreachable, blocked by robots.txt, JavaScript-rendered site, ...).

## Run
```
python -m venv .venv && .venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python run_pipeline.py --status
.venv\Scripts\python run_pipeline.py                 # next batch of 50
.venv\Scripts\python run_pipeline.py --all           # everything pending
.venv\Scripts\python run_pipeline.py --include-australia --all
.venv\Scripts\python run_pipeline.py --retry-unreachable
.venv\Scripts\python run_pipeline.py --rebuild-excel
```
The Excel file must be closed in Excel while a batch finishes (it is rewritten after every batch).

## Government / regulator sources
`config.GOVT_SOURCES` is intentionally empty. Add `{"name": ..., "url": ...}` listing pages per country code
only after checking them yourself; results go to the `Govt Source Courses` sheet and are not attributed to a university.

## Known limits
Pure `requests` crawler: pages that need JavaScript to show courses (many portals / course finders) yield 0 courses.
A headless-browser stage (Playwright) would be the next step for those.

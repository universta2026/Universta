"""LOAD: batch checkpoints (JSON, resumable) + the consolidated Excel workbook."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

import config

RETRYABLE = {"unreachable"}


def next_batch_number() -> int:
    config.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    nums = [int(p.stem.split("_")[1]) for p in config.CHECKPOINT_DIR.glob("batch_*.json")]
    return max(nums, default=0) + 1


def save_checkpoint(batch_no: int, payload: dict) -> None:
    config.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    (config.CHECKPOINT_DIR / f"batch_{batch_no:03d}.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")


def _load_all() -> list[dict]:
    config.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(config.CHECKPOINT_DIR.glob("batch_*.json"))]


def done_university_ids(retry_unreachable: bool = False, override_ids: set[str] = frozenset()) -> set[str]:
    done: dict[str, str] = {}
    for cp in _load_all():
        for u in cp["universities"]:
            done[u["university_id"]] = u["status"]
    # a university skipped for "no website" is re-queued once a website has been found for it
    return {i for i, s in done.items()
            if not (retry_unreachable and s in RETRYABLE) and not (s == "no_website_in_db" and i in override_ids)}


def build_workbook() -> str:
    """Rebuild the Excel file from all checkpoints (a later batch overrides an earlier one per university)."""
    status_rows: dict[str, dict] = {}
    course_rows: dict[str, list[dict]] = {}
    govt_rows: list[dict] = []
    runs: list[dict] = []
    for cp in _load_all():
        runs.append(cp["run"])
        for u in cp["universities"]:
            status_rows[u["university_id"]] = {**u, "batch": cp["run"]["batch"]}
            course_rows[u["university_id"]] = []
        for c in cp["courses"]:
            course_rows[c["university_id"]].append({**c, "batch": cp["run"]["batch"]})
        govt_rows = cp.get("govt_courses", govt_rows) or govt_rows

    wb = Workbook()
    ws = wb.active
    ws.title = "Courses"
    ws.append(["University Name (DB)", "Country (DB)", "City (DB)", "University Website (DB)", "Course / Program Name",
               "Level (from wording)", "Course URL", "Source Page URL", "Extraction Method", "Raw Text On Page",
               "Crawled At (UTC)", "Batch", "University ID (DB)", "Website Crawled", "Website Source"])
    for sid, rows in course_rows.items():
        u = status_rows[sid]
        for c in sorted(rows, key=lambda r: r["name"].lower()):
            ws.append([u["university_name"], u["country_name"], u["city"], u["website_db"], c["name"], c["level"],
                       c["course_url"], c["source_page_url"], c["method"], c["evidence"], u["crawled_at"],
                       u["batch"], sid, u.get("website_used"), u.get("website_source", "database")])

    wu = wb.create_sheet("University Status")
    wu.append(["University Name (DB)", "Country (DB)", "City (DB)", "Website (DB)", "Crawl Status", "Courses Found",
               "Pages Read", "Notes", "Crawled At (UTC)", "Batch", "University ID (DB)", "Website Crawled", "Website Source"])
    for sid, u in sorted(status_rows.items(), key=lambda kv: (kv[1]["country_name"], kv[1]["university_name"])):
        wu.append([u["university_name"], u["country_name"], u["city"], u["website_db"], u["status"],
                   len(course_rows[sid]), u["pages_fetched"], u["notes"], u["crawled_at"], u["batch"], sid,
                   u.get("website_used"), u.get("website_source", "database")])

    wg = wb.create_sheet("Govt Source Courses")
    wg.append(["Country Code", "Source Name", "Course / Program Name", "Level (from wording)", "Course URL", "Source Page URL", "Raw Text On Page"])
    for g in govt_rows:
        wg.append([g["country_code"], g["source_name"], g["name"], g["level"], g["course_url"], g["source_page_url"], g["evidence"]])

    wr = wb.create_sheet("Run Log")
    wr.append(["Batch", "Started (UTC)", "Finished (UTC)", "Universities", "With courses", "Courses", "No website", "Unreachable/blocked", "Options"])
    for r in runs:
        wr.append([r["batch"], r["started"], r["finished"], r["universities"], r["with_courses"], r["courses"],
                   r["no_website"], r["unreachable_or_blocked"], r["options"]])

    wn = wb.create_sheet("Notes")
    for line in [
        "Every course row is text copied from a page that was actually fetched; the page URL is in 'Source Page URL'.",
        "'Raw Text On Page' is the original text the name was taken from (for audit).",
        "Nothing is inferred from URLs, nothing is generated; 'Level' is read from the wording of the name only.",
        "Universities and their websites come from the project database only.",
        "Course names are copied in the language of the university page (Spanish, German, Russian, French, English); the level is read from the wording (e.g. Grado, Master, Licence, Studiengang with B.Sc./M.Sc.).",
        "A university with 0 courses is NOT proof it offers none: its site may be JavaScript-rendered, blocked by robots.txt, or unreachable (see University Status).",
        "robots.txt is honoured; requests are rate-limited per host.",
    ]:
        wn.append([line])

    for w in (ws, wu, wg, wr):
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
        w.freeze_panes = "A2"
        w.auto_filter.ref = w.dimensions
        for row in w.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(vertical="top", wrap_text=False)
    for sheet, widths in ((ws, (40, 18, 16, 30, 55, 18, 55, 55, 20, 60, 20, 7, 38, 34, 50)),
                          (wu, (40, 18, 16, 30, 22, 13, 11, 55, 20, 7, 38, 34, 50))):
        for col, wd in zip("ABCDEFGHIJKLMNO", widths):
            sheet.column_dimensions[col].width = wd
    wn.column_dimensions["A"].width = 150

    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(config.OUTPUT_XLSX)
    return str(config.OUTPUT_XLSX)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

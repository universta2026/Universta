"""Writes every deliverable from database/store.json: the workbook, the CSV files, the JSON Schema, the SQL, the data dictionary and the batch reports."""
import csv
import json
import shutil
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from processors import schema as S
from processors.deduplicator import pairs
from processors.validator import quality, status_today

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
WORKBOOK = OUT / "GLOBAL_SCHOLARSHIP_DATABASE.xlsx"
PROVIDER = ["provider_id", "provider_name", "provider_type", "country", "website_url", "official_contact_url", "description", "verification_status"]
COUNTRY = ["country_id", "country_name", "iso2_code", "iso3_code", "region", "continent", "research_status", "scholarships_found", "last_researched_date"]
TRACKER = ["batch_id", "batch_name", "countries_included", "status", "start_date", "completion_date", "records_found", "records_verified", "records_rejected", "duplicate_count", "excel_updated", "backup_created", "notes"]
SOURCE = ["source_id", "scholarship_id", "source_name", "source_url", "source_type", "country", "date_accessed", "source_reliability", "verification_notes"]
QUALITY = ["issue_id", "issue_type", "severity", "scholarship_id", "scholarship_name", "field", "detail"]


def countries() -> list[dict]:
    return json.loads((ROOT / "config/countries.json").read_text(encoding="utf-8"))


def batches(size: int = 10) -> list[list[dict]]:
    c = countries()
    return [c[i:i + size] for i in range(0, len(c), size)]


def tables(store: dict) -> dict[str, list[dict]]:
    today = date.today().isoformat()
    rows = [{**e["row"], "application_status": status_today(e["row"], today)} for e in store["rows"].values()]
    rows.sort(key=lambda r: r["scholarship_id"])
    by_key = {e["row"]["scholarship_id"]: e for e in store["rows"].values()}

    researched = {iso: {**info, "date": b["completion_date"]} for b in store["batches"].values() for iso, info in b.get("coverage", {}).items()}
    found = Counter(c for r in rows for c in {*(r.get("host_country") or []), *(r.get("eligible_countries") or [])})
    country_rows = [{**{k: c[k] for k in COUNTRY[:6]}, "research_status": researched.get(c["iso2_code"], {}).get("status", "Not Started"), "scholarships_found": found[c["country_name"]],
                     "last_researched_date": researched.get(c["iso2_code"], {}).get("date")} for c in countries()]

    tracker = []
    for n, group in enumerate([None, *batches()]):
        b = store["batches"].get(str(n), {})
        tracker.append({"batch_id": f"BATCH-{n:03d}", "batch_name": b.get("name") or f"{group[0]['country_name']} to {group[-1]['country_name']}", "countries_included": [c["country_name"] for c in group] if group else [],
                        "status": b.get("status", "Not Started"), **{k: b.get(k) for k in TRACKER[4:]}})

    sources, issues = [], []
    for r in rows:
        e = by_key[r["scholarship_id"]]
        sources += [{"scholarship_id": r["scholarship_id"], **s} for s in e["sources"]]
        issues += [{**i, "scholarship_id": r["scholarship_id"], "scholarship_name": r["scholarship_name"]} for i in [*e["issues"], *quality(r)]]
    issues += [{"type": "Possible duplicate", "severity": "medium", "field": "scholarship_name", "scholarship_id": a["scholarship_id"], "scholarship_name": a["scholarship_name"],
                "detail": f"Compare with {b['scholarship_id']} {b['scholarship_name']}"} for a, b, _ in pairs(rows)]
    for b in store["batches"].values():
        issues += [{"type": "Rejected lead", "severity": "info", "field": "", "scholarship_name": x["name"], "detail": f"{x['reason']} {x.get('url', '')}".strip()} for x in b.get("rejected", [])]
    order = {"high": 0, "medium": 1, "low": 2, "info": 3}
    issues.sort(key=lambda i: (order[i["severity"]], i["type"]))
    issues = [{"issue_id": n, "issue_type": i["type"], **{k: i.get(k) for k in QUALITY[2:]}} for n, i in enumerate(issues, 1)]

    enums = [{"enumeration": k, "value": v} for k, values in {"provider_type": S.PROVIDER_TYPES, "funding_type": S.FUNDING_TYPES, "education_level": S.LEVELS, "application_status": S.APPLICATION_STATUSES, "verification_status": S.VERIFICATION,
             "scholarship_category": S.CATEGORIES, "deadline_type": S.DEADLINE_TYPES, "data_confidence": S.CONFIDENCE, "renewable": S.RENEWABLE, "gender_eligibility": S.GENDER, "research_status": S.RESEARCH}.items() for v in values]
    return {"MASTER_SCHOLARSHIPS": rows, "PROVIDERS": sorted(store["providers"].values(), key=lambda p: p["provider_id"]), "COUNTRIES": country_rows, "BATCH_TRACKER": tracker, "SOURCES": sources, "DATA_QUALITY": issues, "ENUMERATIONS": enums}


HEADERS = {"MASTER_SCHOLARSHIPS": S.NAMES, "PROVIDERS": PROVIDER, "COUNTRIES": COUNTRY, "BATCH_TRACKER": TRACKER, "SOURCES": SOURCE, "DATA_QUALITY": QUALITY, "ENUMERATIONS": ["enumeration", "value"]}


def flat(v):
    """Lists become JSON arrays, unknown stays empty."""
    if v in (None, "", []):
        return None
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v


def write_workbook(data: dict):
    wb = Workbook()
    wb.remove(wb.active)
    for name, heads in HEADERS.items():
        ws = wb.create_sheet(name)
        ws.append(heads)
        for cell in ws[1]:
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F3864")
        for r, row in enumerate(data[name], 2):
            for c, h in enumerate(heads, 1):
                v = flat(row.get(h))
                if v is None:
                    continue
                cell = ws.cell(r, c)
                if isinstance(v, str):
                    cell.value, cell.data_type = ILLEGAL_CHARACTERS_RE.sub("", v)[:32000], "s"  # "s": a text starting with = must not become a formula
                else:
                    cell.value = v
                cell.alignment = Alignment(vertical="top")
        ws.freeze_panes = "C2" if name == "MASTER_SCHOLARSHIPS" else "A2"
        ws.auto_filter.ref = ws.dimensions
        for c, h in enumerate(heads, 1):
            longest = max([len(h) + 4, *(len(str(flat(row.get(h)) or "")) for row in data[name][:200])])
            ws.column_dimensions[get_column_letter(c)].width = min(longest + 1, 45)
    tmp = WORKBOOK.with_suffix(".tmp.xlsx")
    wb.save(tmp)
    check = load_workbook(tmp, read_only=True)  # only replace the old workbook when the new one opens and is complete
    assert check.sheetnames == list(HEADERS) and all(check[n].max_row == len(data[n]) + 1 for n in HEADERS), "workbook incomplete"
    check.close()
    tmp.replace(WORKBOOK)


def write_csv(name: str, heads: list[str], rows: list[dict]):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(heads)
        w.writerows([["" if flat(r.get(h)) is None else flat(r.get(h)) for h in heads] for r in rows])


def write_schema():
    kinds = {"str": {"type": "string"}, "list": {"type": "array", "items": {"type": "string"}, "uniqueItems": True}, "int": {"type": "integer", "minimum": 0}, "number": {"type": "number", "minimum": 0}, "date": {"type": "string", "format": "date"}}
    props = {}
    for name, kind, allowed, required, text in S.COLUMNS:
        p = json.loads(json.dumps(kinds[kind]))
        if allowed:
            (p["items"] if kind == "list" else p)["enum"] = allowed
        if not required:
            p = {"anyOf": [p, {"type": "null"}]}
        props[name] = {**p, "description": text}
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": "Scholarship", "type": "object", "additionalProperties": False, "required": S.REQUIRED, "properties": props}
    (OUT / "scholarship_schema.json").write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")


def write_dictionary():
    lines = ["# Data dictionary", "", "Generated by `python main.py export`. Do not edit by hand.", "", "## MASTER_SCHOLARSHIPS / scholarship_import.csv", "", "| # | Column | Type | Required | Allowed values | Meaning |", "|---|---|---|---|---|---|"]
    names = {"str": "text", "list": "JSON array of texts", "int": "whole number", "number": "number", "date": "date (YYYY-MM-DD)"}
    lines += [f"| {n} | `{c}` | {names[k]} | {'yes' if r else 'no'} | {', '.join(a) if a else ''} | {t} |" for n, (c, k, a, r, t) in enumerate(S.COLUMNS, 1)]
    for sheet in list(HEADERS)[1:]:
        lines += ["", f"## {sheet}", "", ", ".join(f"`{h}`" for h in HEADERS[sheet])]
    (ROOT / "DATA_DICTIONARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def backup(number: int) -> str:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    folder = OUT / "backups"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"batch_{number:03d}_{stamp}.xlsx"
    shutil.copy2(WORKBOOK, target)
    return target.name


def report(store: dict, number: int, data: dict):
    b, rows = store["batches"][str(number)], data["MASTER_SCHOLARSHIPS"]
    mine = [e["row"] for e in store["rows"].values() if e["batch"] == number]
    count = Counter(r["verification_status"] for r in mine)
    status = Counter(c["research_status"] for c in data["COUNTRIES"])
    names = {c["iso2_code"]: c["country_name"] for c in data["COUNTRIES"]}
    lines = [f"# Batch {number:03d}: {b['name']}", "", f"Finished {b['completion_date']}", "", "| | |", "|---|---|", f"| Leads looked at | {b['records_found'] + b['records_rejected']} |", f"| Records added or updated | {len(mine)} |",
             *[f"| {v} | {count[v]} |" for v in S.VERIFICATION], f"| Rejected leads | {b['records_rejected']} |", f"| Exact duplicates left out | {b['duplicate_count']} |", f"| Scholarships in the workbook now | {len(rows)} |",
             f"| Countries: completed / in progress / not started | {status['Completed']} / {status['In Progress']} / {status['Not Started']} |"]
    if b.get("coverage"):
        lines += ["", "## Countries", "", "| Country | Status | What was checked |", "|---|---|---|"] + [f"| {names[i]} | {c['status']} | {c['note']} |" for i, c in b["coverage"].items()]
    lines += ["", "## Records", "", "| ID | Name | Provider | Verification | Status today |", "|---|---|---|---|---|"] + [f"| {r['scholarship_id']} | {r['scholarship_name']} | {r['provider_name']} | {r['verification_status']} | {r['application_status']} |" for r in mine]
    if b.get("rejected"):
        lines += ["", "## Rejected leads", ""] + [f"- **{x['name']}**: {x['reason']}" for x in b["rejected"]]
    (OUT / "batch_reports").mkdir(parents=True, exist_ok=True)
    (OUT / f"batch_reports/batch_{number:03d}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def export(store: dict) -> dict:
    data = tables(store)
    write_workbook(data)
    write_csv("scholarship_import.csv", S.NAMES, data["MASTER_SCHOLARSHIPS"])
    write_csv("provider_import.csv", PROVIDER, data["PROVIDERS"])
    write_csv("country_import.csv", COUNTRY, data["COUNTRIES"])
    write_csv("source_import.csv", SOURCE, data["SOURCES"])
    write_schema()
    write_dictionary()
    for n in store["batches"]:
        report(store, int(n), data)
    return data

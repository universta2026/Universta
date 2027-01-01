"""Load a filled visa template (data/visa_data.xlsx, made from data/visa_data_template.xlsx) into visa_guides / visa_pairs.

    python load_visa_template.py [--file PATH] [--dry-run] [--status draft|pending_review|published]

The workbook is the FULL state of the visa pages:
  - Guide: one row per destination. Every column is written; an empty cell clears that column (the page then shows
    "Not available"). status: an empty cell keeps the row's current status (new rows get --status, default draft).
  - List sheets (Updates, Documents, Steps, Fees, FAQ ...): the rows of a country, in sheet order, replace that list.
    A country with no rows in a sheet gets an empty list.
  - Pair + Pair list sheets: the same, per destination + home country. A Pair row with nothing filled besides the
    currency is skipped.
Rows whose first cell starts with "EXAMPLE" are ignored. country_name is read-only. Cell lengths are checked against the
database columns before anything is written, and the whole load runs in one transaction.
"""
import argparse
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

import psycopg2
from dotenv import dotenv_values
from openpyxl import load_workbook
from psycopg2.extras import Json

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BACKEND = Path(__file__).resolve().parents[2]
DEFAULT = BACKEND.parent.parent / "data" / "visa_data.xlsx"

GUIDE_COLS = {  # column -> varchar size (None = text / date)
    "visa_name": 200, "code": 100, "authority": 200, "authority_url": 500, "portal": 200, "last_verified": None,
    "validity": 300, "fee_amount": 200, "fee_note": 300, "processing_range": 200, "processing_note": 300,
    "funds_amount": 200, "funds_note": 300, "work_hours": 200, "work_note": 300, "interview": 300, "biometrics": 300,
    "health_cover": 500, "english": 500, "post_study": 300, "can_do_study": None, "can_do_stay": None,
    "can_do_work": None, "can_do_family": None,
}
PAIR_COLS = {"currency": 10, "fee_home": 200, "funds_home": 200, "apply_route": None, "processing_home": None, "last_verified": None}
# sheet -> (db column, item keys; one key = plain string list)
GUIDE_LISTS = {
    "Updates": ("updates", ["date", "text"]), "Visa types": ("types", ["name", "code", "for", "validity"]),
    "Eligibility": ("eligibility", ["text"]), "Documents": ("documents", ["type", "document", "note"]),
    "Steps": ("steps", ["title", "text", "time"]), "Fees": ("fees", ["item", "amount", "note"]),
    "Processing by level": ("processing_by_level", ["level", "time"]), "Work rules": ("work_rules", ["text"]),
    "Post-study options": ("post_study_options", ["name", "duration", "note"]), "FAQ": ("faq", ["q", "a"]),
    "Official links": ("links", ["label", "url"]),
}
PAIR_LISTS = {
    "Pair where to apply": ("apply_at", ["city", "place", "what"]),
    "Pair extra documents": ("extra_documents", ["type", "document", "note"]),
    "Pair money": ("money", ["item", "destination_amount", "home_amount", "note"]),
    "Pair checks": ("checks", ["title", "text"]), "Pair refusal reasons": ("refusal_reasons", ["text"]),
    "Pair FAQ": ("faq", ["q", "a"]),
}
STATUSES = {"draft", "pending_review", "published", "archived"}
# texts that must never reach the live page (template rule 8)
FORBIDDEN = ("research lead", "rewrite before publishing", "details not collected")


def cell(v):
    if v is None:
        return None
    if isinstance(v, (datetime, date)):
        return (v.date() if isinstance(v, datetime) else v).isoformat()
    s = " ".join(str(v).replace("\x00", "").split())
    return s or None


def rows(ws):
    """(row number, {header: value}) for the data rows, without the EXAMPLE row and empty rows."""
    head = [c.value for c in ws[1]]
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        vals = {h: cell(v) for h, v in zip(head, r) if h}
        first = vals.get(head[0])
        if first is None or str(first).upper().startswith("EXAMPLE"):
            continue
        yield i, vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", type=Path, default=DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--status", default="draft", choices=sorted(STATUSES - {"archived"}), help="status of NEW rows")
    args = ap.parse_args()

    wb = load_workbook(args.file, data_only=True)
    url = dotenv_values(BACKEND.parent / ".env")["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")
    conn = psycopg2.connect(url, connect_timeout=15)
    cur = conn.cursor()
    cur.execute("SELECT slug, id FROM countries")
    ids = dict(cur.fetchall())
    errors = []

    def check(sheet, i, col, v, limit=None):
        if v and limit and len(v) > limit:
            errors.append(f"{sheet} row {i}: {col} is {len(v)} characters, the column holds {limit}")
        if v and any(f in v.lower() for f in FORBIDDEN):
            errors.append(f"{sheet} row {i}: {col} contains placeholder text: {v[:60]}")

    def slug_ok(sheet, i, s):
        if s not in ids:
            errors.append(f"{sheet} row {i}: unknown country slug '{s}'")
            return False
        return True

    # ---- guides ------------------------------------------------------------------------------------------------
    guides = {}
    for i, r in rows(wb["Guide"]):
        s = r["country_slug"]
        if not slug_ok("Guide", i, s):
            continue
        if s in guides:
            errors.append(f"Guide row {i}: '{s}' appears twice")
        for col, limit in GUIDE_COLS.items():
            check("Guide", i, col, r.get(col), limit)
        if r.get("status") and r["status"] not in STATUSES:
            errors.append(f"Guide row {i}: status '{r['status']}' is not one of {sorted(STATUSES)}")
        guides[s] = r
    glists = {col: defaultdict(list) for col, _ in GUIDE_LISTS.values()}
    for sheet, (col, keys) in GUIDE_LISTS.items():
        for i, r in rows(wb[sheet]):
            s = r["country_slug"]
            if not slug_ok(sheet, i, s):
                continue
            if s not in guides:
                errors.append(f"{sheet} row {i}: '{s}' has no row in the Guide sheet")
            vals = [r.get(k) for k in keys]
            for k, v in zip(keys, vals):
                check(sheet, i, k, v)
            if not vals[0] and not vals[-1]:
                continue
            glists[col][s].append(vals[0] if len(keys) == 1 else {k: v or "" for k, v in zip(keys, vals)})

    # ---- pairs -------------------------------------------------------------------------------------------------
    pairs = {}
    for i, r in rows(wb["Pair"]):
        d, h = r["destination_slug"], r.get("home_slug")
        if not (slug_ok("Pair", i, d) and slug_ok("Pair", i, h)):
            continue
        for col, limit in PAIR_COLS.items():
            check("Pair", i, col, r.get(col), limit)
        pairs[(d, h)] = r
    plists = {col: defaultdict(list) for col, _ in PAIR_LISTS.values()}
    for sheet, (col, keys) in PAIR_LISTS.items():
        for i, r in rows(wb[sheet]):
            d, h = r["destination_slug"], r.get("home_slug")
            if not (slug_ok(sheet, i, d) and slug_ok(sheet, i, h)):
                continue
            vals = [r.get(k) for k in keys]
            for k, v in zip(keys, vals):
                check(sheet, i, k, v)
            plists[col][(d, h)].append(vals[0] if len(keys) == 1 else {k: v or "" for k, v in zip(keys, vals)})
            pairs.setdefault((d, h), {"destination_slug": d, "home_slug": h})

    if errors:
        print(f"{len(errors)} problem(s), nothing written:")
        for e in errors[:80]:
            print("  ", e)
        raise SystemExit(1)

    # ---- write -------------------------------------------------------------------------------------------------
    def upsert(table, keys, values, status):
        cols = list(keys) + list(values)
        sets = [f"{c} = EXCLUDED.{c}" for c in values] + ["updated_at = now()"]
        if status:
            sets.append("status = EXCLUDED.status")
        sql = (f"INSERT INTO {table} ({', '.join(cols + ['status'])}) VALUES ({', '.join(['%s'] * (len(cols) + 1))}) "
               f"ON CONFLICT ({', '.join(keys)}) DO UPDATE SET {', '.join(sets)}")
        cur.execute(sql, [*keys.values(), *values.values(), status or args.status])

    for s, r in guides.items():
        vals = {c: r.get(c) for c in GUIDE_COLS}
        vals.update({col: Json(glists[col].get(s, [])) for col, _ in GUIDE_LISTS.values()})
        upsert("visa_guides", {"country_id": ids[s]}, vals, r.get("status"))
    skipped = 0
    for (d, h), r in pairs.items():
        vals = {c: r.get(c) for c in PAIR_COLS}
        vals.update({col: Json(plists[col].get((d, h), [])) for col, _ in PAIR_LISTS.values()})
        if not any(v for k, v in vals.items() if k not in ("currency",) and not (isinstance(v, Json) and not v.adapted)):
            skipped += 1
            continue
        upsert("visa_pairs", {"destination_country_id": ids[d], "home_country_id": ids[h]}, vals, r.get("status"))

    summary = (f"guides {len(guides)}, pairs {len(pairs) - skipped} (skipped {skipped} empty), "
               + ", ".join(f"{c} {sum(len(v) for v in glists[c].values())}" for c in glists))
    if args.dry_run:
        conn.rollback()
        print("dry run (rolled back):", summary)
    else:
        conn.commit()
        print("loaded:", summary)


if __name__ == "__main__":
    main()

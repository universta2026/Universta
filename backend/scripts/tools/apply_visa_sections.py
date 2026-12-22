"""Write official-source visa sections (data/reference/visa_sections_official_*.json) into visa_data_per_country.xlsx.

    python apply_visa_sections.py [--dry-run]

Fills the columns "How to apply (steps)", "Documents", "Who can apply", "Official links" and, only when it is still empty,
"Processing time". A value we could not find on an official page is written as "Not available" (load_visa.py then loads it as
empty and the site shows "Not available"). Existing values of the original columns are never overwritten. Then run:
    python backend/scripts/loaders/load_visa.py --status published
"""
import argparse
import json
import re
import sys
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[3]
XLSX = ROOT / "data" / "reference" / "visa_data_per_country.xlsx"
NA = "Not available"
EMPTY = re.compile(r"^\s*(not found|not covered|not available|n/?a\b)", re.I)


def clean(s):
    return str(s).replace("|", "/").replace("\n", " ").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = {}
    for f in sorted((ROOT / "data" / "reference").glob("visa_sections_official_*.json")):
        data.update(json.loads(f.read_text(encoding="utf-8"))["countries"])
    wb = load_workbook(XLSX)
    ws = wb["Visa data"]
    h = {c.value: c.column for c in ws[1]}
    done = 0
    for r in range(2, ws.max_row + 1):
        dest = ws.cell(row=r, column=h["Destination country"]).value
        if dest not in data:
            continue
        d = data[dest]

        def put(col, value):
            c = ws.cell(row=r, column=h[col], value=value)
            c.alignment = Alignment(wrap_text=True, vertical="top")

        put("How to apply (steps)", "\n".join(f"{clean(s['title'])} | {clean(s['text'])} | {clean(s.get('time') or '')}" for s in d["steps"]) or NA)
        put("Documents", "\n".join(f"{clean(x['type'])} | {clean(x['document'])} | {clean(x.get('note') or '')}" for x in d["documents"]) or NA)
        put("Who can apply", "\n".join(clean(x) for x in d["eligibility"]) or NA)
        # official links: keep the ones already there, add the new sources (no duplicates)
        have = ws.cell(row=r, column=h["Official links"]).value or ""
        urls = {ln.split("|")[-1].strip() for ln in have.splitlines() if "|" in ln}
        lines = [ln for ln in have.splitlines() if ln.strip()]
        for s in d["sources"]:
            if s["url"] not in urls:
                lines.append(f"{clean(s['label'])} | {s['url']}")
        if lines:
            put("Official links", "\n".join(lines))
        # processing time: only when empty
        cur = ws.cell(row=r, column=h["Processing time"]).value
        if (cur is None or EMPTY.match(str(cur))) and d.get("processing"):
            put("Processing time", d["processing"])
        done += 1
    missing = [k for k in data if k not in {ws.cell(row=r, column=h['Destination country']).value for r in range(2, ws.max_row + 1)}]
    print("countries applied:", done, "| not in the sheet:", missing)
    if not args.dry_run:
        wb.save(XLSX)
        print("saved", XLSX.name)


if __name__ == "__main__":
    main()

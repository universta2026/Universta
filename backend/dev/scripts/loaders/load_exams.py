"""Load the study-abroad exams into exam_categories, exam_places, exams, exam_place_map, exam_sections.

    python load_exams.py [--file PATH] [--status STATUS] [--dry-run] [--json PATH]

Source: data/exams_data.xlsx (one sheet per table, first row = column names; its README, Tables and Columns sheets
describe them). The sheet's 28 tables become 5: lists that are only read whole for one exam, or one section, are written
as JSONB arrays in sort_order, with the sheet's column names as keys (see app/models/models.py). exam_notes go to
page_content (page_key "exams", section_key "notes").

Rules: an empty cell is NULL (never guessed); lists are ordered by sort_order; prices, times and scores stay text.
A place whose name differs from countries.name only in accents or punctuation (Curaçao / Curacao) takes the countries
spelling, so the exam pages find its flag and country data. Places with no country row are kept as they are.
Every check runs before anything is written. Problems that would break a page (missing required value, unknown key,
duplicate key, text too long) stop the load.

The sheet is the FULL state of every exam in it: its sections, place list and page lists are replaced (rows are updated
in place, so their ids stay; edits made in Directus since the last load are overwritten). Re-running is safe.
status: existing exams keep theirs, new exams get --status (default published, because the pages are already live).
Exams in the database but not in the sheet are reported, never deleted. Everything runs in one transaction.
--json writes what would be loaded to a file and does not touch the database (for checking against the frontend).
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BACKEND = Path(__file__).resolve().parents[2]
DATA = BACKEND.parent.parent / "data"
STATUSES = {"draft", "pending_review", "published", "archived"}
POINT_KINDS = {"study": "study", "practise": "practise", "rule": "rules"}  # sheet kind -> exam_sections column

# exams: plain columns, (name, required, max length or None for text)
EXAM_COLS = [
    ("slug", True, 60), ("sort_order", True, "int"), ("name", True, 255), ("full_name", False, 255),
    ("category_id", True, 30), ("language", False, 40), ("used_for", True, None), ("used_in_more_places", True, "bool"),
    ("run_by", False, 255), ("about", False, None), ("duration", False, 255), ("fee_usd", True, 255),
    ("validity", False, 255), ("official_url", False, None), ("schedule_note", True, None), ("ways_note", False, None),
    ("fees_intro", True, None), ("fees_note", True, None), ("extra_fees_note", False, None),
    ("details_checked_on", True, 255),
]
SECTION_COLS = [
    ("section_id", True, 80), ("sort_order", True, "int"), ("name", True, 255), ("time_text", True, 255),
    ("questions_text", True, 255), ("summary", True, None), ("marking", False, None), ("example_title", False, 255),
    ("example_answer", False, None),
]
# exam lists: sheet -> (exams column, item columns; one column = a list of plain strings)
EXAM_LISTS = {
    "exam_intro": ("intro", ["text"]),
    "exam_need": ("need", ["situation", "answer"]),
    "exam_versions": ("versions", ["name", "who", "differs"]),
    "exam_schedule": ("schedule", ["section", "time_text", "work"]),
    "exam_ways": ("ways", ["name", "where_text", "how", "results"]),
    "exam_test_day": ("test_day", ["text"]),
    "exam_fees": ("fees", ["what", "local_price", "usd_price"]),
    "exam_extra_fees": ("extra_fees", ["what", "when_needed", "price"]),
    "exam_score_steps": ("score_steps", ["title", "text"]),
    "exam_levels": ("levels", ["score", "level", "meaning"]),
    "exam_targets": ("targets", ["where_text", "score", "detail", "source_url"]),
    "exam_after_result": ("after_result", ["title", "text"]),
    "exam_booking_steps": ("booking_steps", ["title", "text"]),
    "exam_faq": ("faq", ["question", "answer"]),
    "exam_sources": ("sources", ["url"]),
}
# columns that may be empty inside list items (all others are required)
OPTIONAL_ITEM_COLS = {("exam_schedule", "work"), ("exam_extra_fees", "when_needed")}
SECTION_LISTS = {
    "exam_section_parts": ("parts", ["part", "what_happens", "amount"]),
    "exam_section_types": ("types", ["type", "task"]),
    "exam_section_criteria": ("criteria", ["name", "meaning"]),
    "exam_section_example_text": ("example_text", ["text"]),
}
EXAM_LIST_COLS = [col for col, _ in EXAM_LISTS.values()] + ["score_tables"]
SECTION_LIST_COLS = [col for col, _ in SECTION_LISTS.values()] + list(POINT_KINDS.values())


def cell(v):
    """Text as in the sheet (trimmed); empty = None. Numbers come back as text without a trailing .0."""
    if v is None:
        return None
    if isinstance(v, bool):
        return v
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = str(v).strip()
    return s or None


def read_sheet(wb, name: str, problems: list[str]) -> list[dict]:
    if name not in wb.sheetnames:
        problems.append(f"sheet {name} is missing")
        return []
    rows = wb[name].iter_rows(values_only=True)
    head = [cell(h) for h in next(rows)]
    out = []
    for i, r in enumerate(rows, start=2):
        if all(cell(c) is None for c in r):
            continue
        d = {h: cell(c) for h, c in zip(head, r) if h}
        d["_where"] = f"{name} row {i}"
        out.append(d)
    return out


def check(row: dict, cols, problems: list[str]) -> dict:
    """Required values, integers, booleans and lengths of one row; returns the cleaned values."""
    out = {}
    for col, required, kind in cols:
        v = row.get(col)
        if v is None:
            if required:
                problems.append(f"{row['_where']}: {col} is empty")
            out[col] = None
            continue
        if kind == "int":
            try:
                v = int(v)
            except (TypeError, ValueError):
                problems.append(f"{row['_where']}: {col} is not a whole number ({v})")
        elif kind == "bool":
            if not isinstance(v, bool):
                if str(v).lower() not in ("true", "false"):
                    problems.append(f"{row['_where']}: {col} must be True or False ({v})")
                v = str(v).lower() == "true"
        elif isinstance(kind, int) and len(str(v)) > kind:
            problems.append(f"{row['_where']}: {col} is longer than {kind} characters")
        out[col] = v
    return out


def ordered(rows: list[dict], key, problems: list[str]) -> dict:
    """Group list rows by key (exam slug or (slug, section_id)) and sort each group by sort_order."""
    groups = defaultdict(list)
    for r in rows:
        try:
            r["sort_order"] = int(r.get("sort_order"))
        except (TypeError, ValueError):
            problems.append(f"{r['_where']}: sort_order is missing or not a whole number")
            continue
        groups[key(r)].append(r)
    for k, g in groups.items():
        g.sort(key=lambda r: r["sort_order"])
        orders = [r["sort_order"] for r in g]
        if len(set(orders)) != len(orders):
            problems.append(f"{g[0]['_where']}: sort_order is used twice for {k}")
    return groups


def items(sheet: str, rows: list[dict], cols: list[str], problems: list[str]) -> list:
    out = []
    for r in rows:
        for c in cols:
            if r.get(c) is None and (sheet, c) not in OPTIONAL_ITEM_COLS:
                problems.append(f"{r['_where']}: {c} is empty")
        # always an object, also for one column ({"text": ...}): the Directus list editor only edits lists of objects
        out.append({c: r.get(c) for c in cols})
    return out


def build(path: Path) -> tuple[dict, list[str]]:
    """Read the workbook into the rows of the 5 tables plus the notes. Returns (data, problems)."""
    wb = load_workbook(path, read_only=True, data_only=True)
    problems: list[str] = []
    sheet = lambda name: read_sheet(wb, name, problems)  # noqa: E731

    categories = [check(r, [("id", True, 30), ("sort_order", True, "int"), ("tab_label", True, 255),
                            ("title", True, 255), ("intro", True, None)], problems) for r in sheet("exam_categories")]
    notes = [check(r, [("id", True, 100), ("text", True, None)], problems) for r in sheet("exam_notes")]
    places = [check(r, [("name", True, 120), ("languages", True, None), ("entrance", False, None)], problems)
              for r in sheet("exam_places")]
    exams = [check(r, EXAM_COLS, problems) for r in sheet("exams")]

    def unique(rows, key, what):
        seen = set()
        for r in rows:
            k = key(r)
            if k in seen:
                problems.append(f"{what} {k} is used twice")
            seen.add(k)
        return seen

    category_ids = unique(categories, lambda r: r["id"], "exam_categories.id")
    place_names = unique(places, lambda r: r["name"], "exam_places.name")
    slugs = unique(exams, lambda r: r["slug"], "exams.slug")
    unique(notes, lambda r: r["id"], "exam_notes.id")
    for e in exams:
        if e["category_id"] not in category_ids:
            problems.append(f"exams {e['slug']}: category_id {e['category_id']} is not in exam_categories")
        for col in EXAM_LIST_COLS:
            e[col] = []

    def known_exam(r) -> bool:
        if r.get("exam_slug") not in slugs:
            problems.append(f"{r['_where']}: exam_slug {r.get('exam_slug')} is not in exams")
            return False
        return True

    by_slug = {e["slug"]: e for e in exams}

    # where each exam is used, in the sheet's row order
    place_map, seen_pairs = [], set()
    counter = defaultdict(int)
    for r in sheet("exam_place_map"):
        if not known_exam(r):
            continue
        if r.get("place_name") not in place_names:
            problems.append(f"{r['_where']}: place_name {r.get('place_name')} is not in exam_places")
            continue
        pair = (r["exam_slug"], r["place_name"])
        if pair in seen_pairs:
            problems.append(f"{r['_where']}: {pair} is listed twice")
            continue
        seen_pairs.add(pair)
        counter[r["exam_slug"]] += 1
        place_map.append({"exam_slug": r["exam_slug"], "place_name": r["place_name"], "sort_order": counter[r["exam_slug"]]})

    # lists of an exam
    for name, (col, cols) in EXAM_LISTS.items():
        rows = [r for r in sheet(name) if known_exam(r)]
        for slug, g in ordered(rows, lambda r: r["exam_slug"], problems).items():
            by_slug[slug][col] = items(name, g, cols, problems)

    # score tables: headings head_1..head_6, rows col_1..col_6, both cut to the number of headings
    tables = {}
    for r in sheet("exam_score_tables"):
        if not known_exam(r):
            continue
        heads = [r.get(f"head_{i}") for i in range(1, 7)]
        n = next((i for i, h in enumerate(heads) if h is None), 6)
        if n < 2 or any(h is not None for h in heads[n:]):
            problems.append(f"{r['_where']}: headings must be head_1, head_2 ... with no gap")
        if not r.get("title"):
            problems.append(f"{r['_where']}: title is empty")
        try:
            no = int(r.get("table_no"))
        except (TypeError, ValueError):
            problems.append(f"{r['_where']}: table_no is not a whole number")
            continue
        if (r["exam_slug"], no) in tables:
            problems.append(f"{r['_where']}: table {no} of {r['exam_slug']} is listed twice")
        tables[(r["exam_slug"], no)] = {"title": r.get("title"), "intro": r.get("intro"), "note": r.get("note"),
                                        "heads": heads[:n], "rows": []}
    rows = sheet("exam_score_table_rows")
    for r in rows:
        try:
            r["table_no"] = int(r.get("table_no"))
        except (TypeError, ValueError):
            r["table_no"] = None
    rows = [r for r in rows if known_exam(r)]
    for (slug, no), g in ordered(rows, lambda r: (r["exam_slug"], r["table_no"]), problems).items():
        t = tables.get((slug, no))
        if t is None:
            problems.append(f"{g[0]['_where']}: table {no} of {slug} is not in exam_score_tables")
            continue
        for r in g:
            cols = [r.get(f"col_{i}") for i in range(1, 7)]
            if r.get("col_1") is None:
                problems.append(f"{r['_where']}: col_1 is empty")
            if any(c is not None for c in cols[len(t["heads"]):]):
                problems.append(f"{r['_where']}: has more columns than its table has headings")
            t["rows"].append([c or "" for c in cols[: len(t["heads"])]])
    for (slug, no) in sorted(tables, key=lambda k: (k[0], k[1])):
        by_slug[slug]["score_tables"].append(tables[(slug, no)])

    # sections and their lists
    sections = []
    for r in sheet("exam_sections"):
        if not known_exam(r):
            continue
        s = {"exam_slug": r["exam_slug"], **check(r, SECTION_COLS, problems)}
        for col in SECTION_LIST_COLS:
            s[col] = []
        sections.append(s)
    section_keys = unique(sections, lambda s: (s["exam_slug"], s["section_id"]), "exam_sections")
    by_section = {(s["exam_slug"], s["section_id"]): s for s in sections}

    def known_section(r) -> bool:
        if not known_exam(r):
            return False
        if (r["exam_slug"], r.get("section_id")) not in section_keys:
            problems.append(f"{r['_where']}: section {r.get('section_id')} of {r['exam_slug']} is not in exam_sections")
            return False
        return True

    for name, (col, cols) in SECTION_LISTS.items():
        rows = [r for r in sheet(name) if known_section(r)]
        for key, g in ordered(rows, lambda r: (r["exam_slug"], r["section_id"]), problems).items():
            by_section[key][col] = items(name, g, cols, problems)
    points = []
    for r in sheet("exam_section_points"):
        if r.get("kind") not in POINT_KINDS:
            problems.append(f"{r['_where']}: kind must be study, practise or rule ({r.get('kind')})")
        elif known_section(r):
            points.append(r)
    for (slug, sid, kind), g in ordered(points, lambda r: (r["exam_slug"], r["section_id"], r["kind"]), problems).items():
        by_section[(slug, sid)][POINT_KINDS[kind]] = items("exam_section_points", g, ["text"], problems)
    for s in sections:
        if s["example_text"] and not s["example_title"]:
            problems.append(f"exam_sections {s['exam_slug']}/{s['section_id']}: has example text but no example_title")
    sections.sort(key=lambda s: (s["exam_slug"], s["sort_order"] or 0))

    for e in exams:
        if not any(s["exam_slug"] == e["slug"] for s in sections):
            problems.append(f"exams {e['slug']}: has no sections")

    data = {"categories": categories, "places": places, "exams": exams, "place_map": place_map,
            "sections": sections, "notes": notes}
    return data, problems


def name_key(s: str) -> str:
    """Curaçao = Curacao, Côte d'Ivoire = Côte d’Ivoire: no accents, case or punctuation."""
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def match_countries(data: dict, countries: set[str]) -> list[tuple[str, str]]:
    """Spell each place as in countries.name when only the accents or punctuation differ. Returns the renames."""
    by_key = defaultdict(list)
    for c in countries:
        by_key[name_key(c)].append(c)
    renames = {}
    for p in data["places"]:
        found = by_key.get(name_key(p["name"]), [])
        if p["name"] not in countries and len(found) == 1:
            renames[p["name"]] = found[0]
    for p in data["places"]:
        p["name"] = renames.get(p["name"], p["name"])
    for m in data["place_map"]:
        m["place_name"] = renames.get(m["place_name"], m["place_name"])
    return sorted(renames.items())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", type=Path, default=DATA / "exams_data.xlsx")
    ap.add_argument("--status", default="published", choices=sorted(STATUSES))
    ap.add_argument("--dry-run", action="store_true", help="run everything, then roll back")
    ap.add_argument("--json", type=Path, help="write the rows to this file instead of the database")
    args = ap.parse_args()

    data, problems = build(args.file)
    for p in problems[:50]:
        print("  !", p)
    if len(problems) > 50:
        print(f"  ! ... and {len(problems) - 50} more")
    if problems:
        sys.exit("Fix the problems above first; nothing was written.")
    counts = {k: len(v) for k, v in data.items()}
    if args.json:
        args.json.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print("written to", args.json, counts)
        return

    import psycopg
    from dotenv import dotenv_values
    from psycopg.types.json import Jsonb

    wrap = lambda v: Jsonb(v) if isinstance(v, (list, dict)) else v  # noqa: E731

    def upsert(cur, table, rows, cols, key, extra_insert=""):
        names = ", ".join(cols) + (", status" if extra_insert else "")
        marks = ", ".join(["%s"] * (len(cols) + (1 if extra_insert else 0)))
        rest = [c for c in cols if c not in key]
        update = ", ".join(f"{c} = EXCLUDED.{c}" for c in rest) + (", updated_at = now()" if extra_insert else "")
        sql = f"INSERT INTO {table} ({names}) VALUES ({marks}) ON CONFLICT ({', '.join(key)}) DO UPDATE SET {update}"
        cur.executemany(sql, [tuple(wrap(r[c]) for c in cols) + ((extra_insert,) if extra_insert else ()) for r in rows])

    url = dotenv_values(BACKEND.parent / ".env")["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")
    conn = psycopg.connect(url, connect_timeout=15)
    with conn.cursor() as cur:
        cur.execute("SELECT name FROM countries")
        countries = {r[0] for r in cur.fetchall()}
        renames = match_countries(data, countries)
        for old, new in renames:
            print(f"  place '{old}' is spelled '{new}' as in countries")
        cur.execute("SELECT slug FROM exams")
        before = {r[0] for r in cur.fetchall()}
        slugs = [e["slug"] for e in data["exams"]]

        upsert(cur, "exam_categories", data["categories"], ["id", "sort_order", "tab_label", "title", "intro"], ["id"])
        upsert(cur, "exam_places", data["places"], ["name", "languages", "entrance"], ["name"])
        # an older load may have used the sheet's spelling: those rows are now under the countries spelling
        if renames:
            cur.execute("DELETE FROM exam_places WHERE name = ANY(%s)", ([old for old, _ in renames],))
        upsert(cur, "exams", data["exams"], [c for c, _, _ in EXAM_COLS] + EXAM_LIST_COLS, ["slug"],
               extra_insert=args.status)
        # the sheet is the full state of each exam in it: rows are updated in place (their id, which Directus uses, stays),
        # and places / sections of these exams that are no longer in the sheet are removed
        upsert(cur, "exam_place_map", data["place_map"], ["exam_slug", "place_name", "sort_order"],
               ["exam_slug", "place_name"])
        upsert(cur, "exam_sections", data["sections"], ["exam_slug"] + [c for c, _, _ in SECTION_COLS] + SECTION_LIST_COLS,
               ["exam_slug", "section_id"])
        cur.execute(
            "DELETE FROM exam_place_map m WHERE m.exam_slug = ANY(%s) AND NOT EXISTS "
            "(SELECT 1 FROM unnest(%s::text[], %s::text[]) AS k(e, p) WHERE k.e = m.exam_slug AND k.p = m.place_name)",
            (slugs, [m["exam_slug"] for m in data["place_map"]], [m["place_name"] for m in data["place_map"]]),
        )
        cur.execute(
            "DELETE FROM exam_sections s WHERE s.exam_slug = ANY(%s) AND NOT EXISTS "
            "(SELECT 1 FROM unnest(%s::text[], %s::text[]) AS k(e, i) WHERE k.e = s.exam_slug AND k.i = s.section_id)",
            (slugs, [s["exam_slug"] for s in data["sections"]], [s["section_id"] for s in data["sections"]]),
        )
        # notes: page text of /exams, editable like any other page text
        cur.executemany(
            "INSERT INTO page_content (id, page_key, section_key, content_key, content_value, status) "
            "VALUES (gen_random_uuid(), 'exams', 'notes', %s, %s, 'published') "
            "ON CONFLICT (page_key, section_key, content_key) DO UPDATE SET content_value = EXCLUDED.content_value, "
            "updated_at = now()",
            [(n["id"], n["text"]) for n in data["notes"]],
        )

    not_in_countries = sorted(p["name"] for p in data["places"] if p["name"] not in countries)
    extra = sorted(before - set(slugs))
    summary = {**counts, "new exams": len(set(slugs) - before), "updated exams": len(set(slugs) & before),
               "places spelled as in countries": len(renames), "places not in countries": len(not_in_countries),
               "exams in the database but not in the sheet": len(extra)}
    if not_in_countries:
        print("  places with no row in countries (kept, shown without a country link):", not_in_countries[:30],
              "..." if len(not_in_countries) > 30 else "")
    if extra:
        print("  exams not in the sheet (kept):", extra)
    if args.dry_run:
        conn.rollback()
        print("dry run (rolled back):", summary)
    else:
        conn.commit()
        print("loaded:", summary)
    conn.close()


if __name__ == "__main__":
    main()

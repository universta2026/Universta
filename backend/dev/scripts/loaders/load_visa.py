"""SUPERSEDED: the visa data now lives in data/visa_data.xlsx (template format) and is loaded with
load_visa_template.py. Re-running this script brings back the long research texts and the "research lead" placeholders.

Load data/reference/visa_data_per_country.xlsx (sheet "Visa data") into visa_guides and visa_pairs.

    python load_visa.py [--dry-run] [--status draft|pending_review|published]

Rows are "home country -> destination country" (today only India). Blue columns (see sheet "Visa columns guide") go to
visa_guides (one row per destination); green columns go to visa_pairs (destination + home), created only when a
pair-specific value besides the currency is filled. Texts such as "Not found in search ..." are treated as empty.
Rows are written with status=draft by default (is_reviewed stays false): a reviewer checks them in Directus and publishes.
Because every Excel row is "India -> destination", each row also fills visa_pairs for (destination, India): the amounts quoted
in INR (fee_home / funds_home), the processing time and the authority / where to apply, unless the explicit pair columns are filled.
Re-runnable: upserts on country_id / (destination, home); only non-empty Excel cells overwrite the database.
"""
import argparse
import re
import sys
from datetime import date
from pathlib import Path

import psycopg2
from dotenv import dotenv_values
from openpyxl import load_workbook
from psycopg2.extras import Json

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).resolve().parents[2]  # backend/
XLSX = BASE.parent.parent / "data" / "reference" / "visa_data_per_country.xlsx"

NOT_FOUND = re.compile(r"^\s*(not found|not covered|not available|n/?a\b|-+\s*$)", re.I)

# original column -> visa_guides column
ORIGINAL = {
    "Visa / permit name": "visa_name",
    "Visa application fee": "fee_amount",
    "Processing time": "processing_range",
    "Funds / financial proof": "funds_amount",
    "Work rights during study": "work_hours",
}
# new text columns -> table column
GUIDE_TEXT = {
    "Visa code": "code", "Portal": "portal", "Authority (name)": "authority", "Authority URL": "authority_url",
    "Validity": "validity", "Fee note": "fee_note", "Processing note": "processing_note", "Funds note": "funds_note",
    "Work note": "work_note", "Interview": "interview", "Biometrics": "biometrics", "Health cover": "health_cover",
    "English requirement": "english", "Post-study visa": "post_study", "Can do: study": "can_do_study",
    "Can do: stay": "can_do_stay", "Can do: work": "can_do_work", "Can do: family": "can_do_family",
}
GUIDE_LISTS = {  # column -> (table column, item keys; [] = plain lines)
    "Latest rule changes": ("updates", ["date", "text"]),
    "Visa types": ("types", ["name", "code", "for", "validity"]),
    "Who can apply": ("eligibility", []),
    "Documents": ("documents", ["type", "document", "note"]),
    "How to apply (steps)": ("steps", ["title", "text", "time"]),
    "Fees and related costs": ("fees", ["item", "amount", "note"]),
    "Processing time by level": ("processing_by_level", ["level", "time"]),
    "Work rules": ("work_rules", []),
    "Post-study options": ("post_study_options", ["name", "duration", "note"]),
    "FAQ": ("faq", ["q", "a"]),
    "Official links": ("links", ["label", "url"]),
}
PAIR_TEXT = {
    "Home currency": "currency", "Fee in home currency": "fee_home", "Funds in home currency": "funds_home",
    "How to apply from home country": "apply_route", "Processing time for home country": "processing_home",
}
PAIR_LISTS = {
    "Where to apply": ("apply_at", ["city", "place", "what"]),
    "Extra documents (home country)": ("extra_documents", ["type", "document", "note"]),
    "Fees and funds in both currencies": ("money", ["item", "destination_amount", "home_amount", "note"]),
    "What officers check": ("checks", ["title", "text"]),
    "Common refusal reasons": ("refusal_reasons", []),
    "FAQ (home country)": ("faq", ["q", "a"]),
}
LIMITS = {  # varchar sizes of the tables
    "visa_name": 200, "code": 100, "authority": 200, "authority_url": 500, "portal": 200, "validity": 300,
    "fee_amount": 200, "fee_note": 300, "processing_range": 200, "processing_note": 300, "funds_amount": 200,
    "funds_note": 300, "work_hours": 200, "work_note": 300, "interview": 300, "biometrics": 300, "health_cover": 500,
    "english": 500, "post_study": 300, "currency": 10, "fee_home": 200, "funds_home": 200,
}


def clean(v):
    if v is None:
        return None
    s = str(v).replace("\x00", "").strip()
    return None if not s or NOT_FOUND.match(s) else s


INR = re.compile(r"\b(INR|Rs\.?)\s?[\d,]|₹")
NOT_A_FEE = re.compile(r"tourist|not reliable|not applicable|not the|reverse|are for|not for|not clearly|unreliable", re.I)  # caveats, not amounts
LEAD = re.compile(r"^(Sources conflict|Agencies|Agency|Conflicting|About)\s*:?\s*", re.I)


def inr_part(text):
    """The parts of a quoted figure that are in rupees ("INR 500 (...) vs JPY 15,000" -> "INR 500 (...)"), else None."""
    if not text:
        return None
    parts = [LEAD.sub("", x.strip()) for x in re.split(r"\s+vs\s+|;\s*|\s+or\s+", text)]
    keep = [x for x in parts if INR.search(x) and not NOT_A_FEE.search(x)]
    return " / ".join(keep) or None


def parse_date(v):
    if v is None or str(v).strip() == "":
        return None
    if hasattr(v, "date"):
        return v.date()
    return date.fromisoformat(str(v).strip()[:10])


def parse_list(v, keys):
    s = clean(v)
    if not s:
        return None
    items = []
    for line in (ln.strip() for ln in s.splitlines()):
        if not line:
            continue
        if not keys:
            items.append(line)
            continue
        parts = [p.strip() for p in line.split("|")]
        items.append({k: parts[i] if i < len(parts) else "" for i, k in enumerate(keys)})
    return items or None


def upsert(cur, table, keys, values):
    cols = list(keys) + list(values)
    sets = ", ".join(f"{c} = EXCLUDED.{c}" for c in values) + ", updated_at = now()"
    sql = (f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))}) "
           f"ON CONFLICT ({', '.join(keys)}) DO UPDATE SET {sets}")
    cur.execute(sql, [*keys.values(), *values.values()])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--status", default="draft", choices=["draft", "pending_review", "published"])
    args = ap.parse_args()

    ws = load_workbook(XLSX, read_only=True)["Visa data"]
    it = ws.iter_rows(values_only=True)
    h = {n: i for i, n in enumerate(next(it)) if n}
    rows = [r for r in it if r[h["Destination country"]]]
    print("excel rows:", len(rows))

    url = dotenv_values(BASE.parent / ".env")["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")
    conn = psycopg2.connect(url, connect_timeout=15)
    cur = conn.cursor()
    cur.execute("SELECT name, id FROM countries")
    ids = dict(cur.fetchall())

    def get(r, name):
        return r[h[name]] if name in h else None

    guides = pairs = skipped = 0
    for r in rows:
        dest, home = clean(get(r, "Destination country")), clean(get(r, "Home country"))
        if dest not in ids or home not in ids:
            print("  SKIP (country not in database):", home, "->", dest)
            skipped += 1
            continue

        g = {}
        for col, field in {**ORIGINAL, **GUIDE_TEXT}.items():
            if (v := clean(get(r, col))) is not None:
                g[field] = v
        if (d := parse_date(get(r, "Last verified"))) is not None:
            g["last_verified"] = d
        for col, (field, keys) in GUIDE_LISTS.items():
            if (v := parse_list(get(r, col), keys)) is not None:
                g[field] = v
        # fallbacks from the original columns (research leads that have no better column yet)
        if "fees" not in g and (v := clean(get(r, "Other fees"))):
            g["fees"] = [{"item": "Other fees", "amount": v, "note": ""}]
        if "post_study_options" not in g and (v := clean(get(r, "Extra notes (post-study, quirks)"))):
            g["post_study_options"] = [{"name": "Post-study and other notes (research lead, rewrite before publishing)", "duration": "", "note": v}]
        for f, limit in LIMITS.items():
            if f in g and len(g[f]) > limit:
                raise SystemExit(f"{dest}: {f} is {len(g[f])} characters, the column holds {limit}")
        g = {k: Json(v) if isinstance(v, list) else v for k, v in g.items()}

        p = {}
        for col, field in PAIR_TEXT.items():
            if (v := clean(get(r, col))) is not None:
                p[field] = v
        if (d := parse_date(get(r, "Pair last verified"))) is not None:
            p["last_verified"] = d
        for col, (field, keys) in PAIR_LISTS.items():
            if (v := parse_list(get(r, col), keys)) is not None:
                p[field] = Json(v)
        # India-specific values taken from the original columns (explicit pair columns win)
        derived = {
            "fee_home": inr_part(clean(get(r, "Visa application fee"))),
            "funds_home": inr_part(clean(get(r, "Funds / financial proof"))),
            "processing_home": clean(get(r, "Processing time")),
            "apply_route": clean(get(r, "Issuing authority & official site")),
        }
        for k, v in derived.items():
            if v and k not in p:
                p[k] = v if k != "apply_route" else f"Apply through: {v}"
        has_own = any(k not in ("currency", "last_verified") for k in p)

        if args.dry_run:
            print(f"  {home} -> {dest}: guide {len(g)} fields" + (f", pair {len(p)} fields" if has_own else ""))
            guides += 1
            pairs += has_own
            continue
        upsert(cur, "visa_guides", {"country_id": ids[dest]}, {**g, "status": args.status, "is_reviewed": False})
        guides += 1
        if has_own:
            upsert(cur, "visa_pairs", {"destination_country_id": ids[dest], "home_country_id": ids[home]},
                   {**p, "status": args.status, "is_reviewed": False})
            pairs += 1

    if args.dry_run:
        conn.rollback()
    else:
        conn.commit()
    print(f"{'dry run: ' if args.dry_run else ''}guides {guides}, pairs {pairs}, skipped {skipped}")


if __name__ == "__main__":
    main()

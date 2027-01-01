"""Fill data/visa_data_template.xlsx with the visa data, restructured to the template, and save it as data/visa_data.xlsx.

    python build_visa_data.py

Sources, in order:
  1. the database (visa_guides / visa_pairs): official lists already researched (documents, steps, eligibility, links),
     authority and visa name;
  2. scripts/tools/visa_restructure/part1-3.py: every country's fee / processing / funds / work rewritten to ONE short
     figure + a note, the "Other fees" paragraphs split into Fees rows, visa types, extra eligibility and work rules.
     No new facts: only the research already in the database, reshaped;
  3. scripts/tools/visa_restructure/main8.py: the 8 main destinations, every sheet, checked on the official sites.
The research-lead placeholders ("Post-study and other notes (research lead, rewrite before publishing)") are dropped.
Then load the file with:  python backend/scripts/loaders/load_visa_template.py
"""
import importlib.util
import re
import shutil
import sys
from pathlib import Path

import psycopg2
from dotenv import dotenv_values
from openpyxl import load_workbook

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BACKEND = Path(__file__).resolve().parents[2]
ROOT = BACKEND.parent.parent
TEMPLATE = ROOT / "data" / "visa_data_template.xlsx"
OUT = ROOT / "data" / "visa_data.xlsx"
HERE = Path(__file__).resolve().parent / "visa_restructure"
HOME = "india"  # every pair in the database today is <destination> + India


def load_module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.DATA


def db_rows():
    url = dotenv_values(BACKEND.parent / ".env")["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")
    cur = psycopg2.connect(url, connect_timeout=15).cursor()
    cur.execute("SELECT slug, name FROM countries ORDER BY slug")
    names = dict(cur.fetchall())
    cur.execute("SELECT c.slug, to_jsonb(g) FROM visa_guides g JOIN countries c ON c.id = g.country_id")
    guides = dict(cur.fetchall())
    cur.execute("""SELECT d.slug, to_jsonb(p) FROM visa_pairs p JOIN countries d ON d.id = p.destination_country_id
                   JOIN countries h ON h.id = p.home_country_id WHERE h.slug = %s""", (HOME,))
    pairs = dict(cur.fetchall())
    return names, guides, pairs


def tidy(s):
    return re.sub(r"\s+", " ", str(s)).strip() if s not in (None, "") else None


def sentence(s):
    s = tidy(s)
    return None if not s else (s if s.endswith((".", "!", "?")) else s + ".")


def apply_route(text, note):
    """'Apply through: A | B: url' -> 'Apply through A, or B (url).' plus the India note."""
    out = []
    if text:
        parts = [p.strip() for p in re.sub(r"^Apply through:\s*", "", text).split("|") if p.strip()]
        nice = []
        for p in parts:
            m = re.match(r"^(.*?):\s*([\w.-]+\.[a-z]{2,}[\w/.-]*)\s*(.*)$", p)
            nice.append(f"{m.group(1)} ({m.group(2)}){(' ' + m.group(3)) if m.group(3) else ''}" if m else p)
        out.append("Apply through " + ", or ".join(nice) + ".")
    if note:
        out.append(sentence(note))
    return " ".join(out) or None


def derived_faq(name, g):
    """FAQ answers built only from this country's own facts (fee, processing, funds, work)."""
    faq = []

    def both(pair):
        a, n = pair
        return f"{a}{f' ({n[0].lower() + n[1:]})' if n else ''}"

    if g.get("fee") and g["fee"][0] not in ("Not published", "Not confirmed"):
        faq.append((f"How much does a {name} student visa cost?",
                    f"{both(g['fee'])}. Fees change, so confirm the amount with the embassy or the official site before you pay."))
    if g.get("p"):
        faq.append((f"How long does a {name} student visa take?",
                    f"{both(g['p'])}. Apply well before your course starts."))
    if g.get("m"):
        faq.append((f"How much money do I need to show for a {name} student visa?", f"{both(g['m'])}."))
    if g.get("w"):
        faq.append((f"Can I work while studying in {name}?",
                    f"{both(g['w'])}. Check the conditions printed on your visa or permit."))
    return faq


SCALAR = {"visa_name": "v", "code": "c", "post_study": "ps", "fee": "f", "processing": "p", "funds": "m", "work": "w"}
LIST = {"eligibility": "e", "work_rules": "r", "post_study_options": "s", "types": "t"}
CAN_DO = ("can_do_study", "can_do_stay", "can_do_work", "can_do_family")


def merge_verified(o, ver):
    """Verified official facts replace the restructured research value of the same field."""
    o = dict(o)
    for field, (value, note, _src, _quote) in ver.items():
        base = field.rstrip("+")
        if base in SCALAR:
            o[SCALAR[base]] = (value, note or "") if base in ("fee", "processing", "funds", "work") else value
        elif base in LIST:
            o[LIST[base]] = list(o.get(LIST[base], [])) + [value if isinstance(value, tuple) else value]
        elif base not in CAN_DO:
            o[base] = value
    if all(c in ver for c in CAN_DO):  # the page shows the boxes only when all four are filled
        o["can_do"] = tuple(ver[c][0] for c in CAN_DO)
    return o


def main():
    global VERIFIED, BLOCKED, CHECKED_ON, LOG, PAIR_V
    vmod_spec = importlib.util.spec_from_file_location("verified", HERE / "verified.py")
    vmod = importlib.util.module_from_spec(vmod_spec)
    vmod_spec.loader.exec_module(vmod)
    VERIFIED, BLOCKED, CHECKED_ON, LOG = vmod.V, vmod.BLOCKED, vmod.CHECKED_ON, []
    PAIR_V = getattr(vmod, "PAIR", {})
    names, guides, pairs = db_rows()
    over = {**load_module("part1"), **load_module("part2"), **load_module("part3")}
    main8 = load_module("main8")
    missing = [s for s in guides if s not in over and s not in main8]
    if missing:
        raise SystemExit(f"no restructured entry for: {missing}")

    G, LISTS, P, PLISTS = {}, {k: [] for k in ("Updates", "Visa types", "Eligibility", "Documents", "Steps", "Fees",
                                               "Processing by level", "Work rules", "Post-study options", "FAQ",
                                               "Official links")}, {}, {k: [] for k in (
        "Pair where to apply", "Pair extra documents", "Pair money", "Pair checks", "Pair refusal reasons", "Pair FAQ")}
    for slug in sorted(guides):
        db = guides[slug]
        o = main8.get(slug) or over[slug]
        o = {k.rstrip("_"): v for k, v in o.items()}
        o = merge_verified(o, VERIFIED.get(slug, {}))
        for field, (value, note, src, quote) in VERIFIED.get(slug, {}).items():
            shown = " | ".join(x for x in value if x) if isinstance(value, tuple) else value
            LOG.append((slug, field.rstrip("+"), shown, note, src, quote, CHECKED_ON))
        for page in BLOCKED.get(slug, []):
            LOG.append((slug, "(page not readable)", None, "Nothing filled from this page", page, None, CHECKED_ON))
        name = names[slug]
        fee, proc, funds, work = o.get("f"), o.get("p"), o.get("m"), o.get("w")
        can = o.get("can_do") or (None,) * 4
        visa_name = o.get("v") or db.get("visa_name")
        if len(visa_name or "") > 60:  # a sentence, not a name: keep the name, the details are in types / eligibility
            visa_name = re.split(r" \(| / ", visa_name)[0]
        G[slug] = {
            "visa_name": visa_name, "code": o.get("c"),
            "authority": o.get("authority") or db.get("authority"), "authority_url": o.get("authority_url") or db.get("authority_url"),
            "portal": o.get("portal"), "last_verified": None, "validity": o.get("validity"),
            "fee_amount": fee and fee[0], "fee_note": fee and fee[1] or None,
            "processing_range": proc and proc[0], "processing_note": proc and proc[1] or None,
            "funds_amount": funds and funds[0], "funds_note": funds and funds[1] or None,
            "work_hours": work and work[0], "work_note": work and work[1] or None,
            "interview": o.get("interview"), "biometrics": o.get("biometrics"), "health_cover": o.get("health_cover"),
            "english": o.get("english"), "post_study": o.get("ps"),
            "can_do_study": can[0], "can_do_stay": can[1], "can_do_work": can[2], "can_do_family": can[3],
        }
        for d, t in o.get("updates", []):
            LISTS["Updates"].append((slug, d, t))
        for t in o.get("t", []):
            LISTS["Visa types"].append((slug, *t))
        elig = (o.get("e") if slug in main8 else (db.get("eligibility") or []) + o.get("e", []))
        seen = set()
        for e in elig:
            if e.lower() not in seen:
                seen.add(e.lower())
                LISTS["Eligibility"].append((slug, e))
        for d in o.get("docs") or db.get("documents") or []:
            LISTS["Documents"].append((slug, d["type"], d["document"], d.get("note") or None) if isinstance(d, dict) else (slug, *d))
        for s in o.get("steps") or db.get("steps") or []:
            LISTS["Steps"].append((slug, s["title"], s["text"], s.get("time") or None) if isinstance(s, dict) else (slug, *s))
        if fee:
            LISTS["Fees"].append((slug, "Visa application fee", fee[0], fee[1] or None))
        for item, amount, note in o.get("x", []):
            LISTS["Fees"].append((slug, item, amount, note or None))
        for lv, tm in o.get("levels", []):
            LISTS["Processing by level"].append((slug, lv, tm))
        for r in o.get("r", []):
            LISTS["Work rules"].append((slug, r))
        for n, dur, note in o.get("s", []):
            LISTS["Post-study options"].append((slug, n, dur, note or None))
        for q, a in o.get("faq") or derived_faq(name, o):
            LISTS["FAQ"].append((slug, q, a))
        links = o.get("links") or [(l["label"], l["url"]) for l in db.get("links") or []]
        seen = set()
        for label, url in links:
            if url.rstrip("/") not in seen:
                seen.add(url.rstrip("/"))
                LISTS["Official links"].append((slug, label, url))

        # ---- India pair ------------------------------------------------------------------------------------------
        pr = dict(o.get("pair") or {})
        dbp = pairs.get(slug, {})
        proc_txt = pr.get("processing_home") or (
            sentence(f"{proc[0]}{f'; {proc[1][0].lower() + proc[1][1:]}' if proc[1] else ''}") if proc else None)
        # A verified fee replaces the old research rupee figure: keep a rupee amount only when the verified one is in rupees,
        # otherwise leave fee_home empty so the India page shows the verified destination fee.
        vfee = VERIFIED.get(slug, {}).get("fee")
        if vfee and not pr.get("fee_home"):
            o["fi"] = vfee[0] if re.search(r"\bINR\b|\bRs\b|₹|Indian", f"{vfee[0]} {vfee[1] or ''}") else None
        P[slug] = {
            "currency": "INR", "fee_home": pr.get("fee_home") or o.get("fi"), "funds_home": pr.get("funds_home"),
            "apply_route": pr.get("apply_route") or apply_route(dbp.get("apply_route"), o.get("in")),
            "processing_home": proc_txt, "last_verified": None,
        }
        # India-specific facts checked on the destination's embassy / official visa centre pages for India (verified.PAIR)
        pv = PAIR_V.get(slug, {})
        for field, (value, note, src, quote) in pv.items():
            base = field.rstrip("+")
            shown = " | ".join(x for x in value if x) if isinstance(value, tuple) else value
            LOG.append((slug, f"India: {base}", shown, note, src, quote, CHECKED_ON))
            if base in ("fee_home", "funds_home", "processing_home", "apply_route"):
                P[slug][base] = value if not note or base in ("fee_home", "funds_home") else f"{sentence(value)} {sentence(note)}"
            else:  # list fields: verified rows are added after any existing ones
                pr[base] = list(pr.get(base, [])) + [value]
        for a in pr.get("apply_at", []):
            PLISTS["Pair where to apply"].append((slug, HOME, *a))
        for d in pr.get("extra_documents", []):
            PLISTS["Pair extra documents"].append((slug, HOME, *d))
        money = pr.get("money") or ([("Visa fee", fee[0], o["fi"], "Changes with the exchange rate")] if fee and o.get("fi") else [])
        for m in money:
            PLISTS["Pair money"].append((slug, HOME, *m))
        for c in pr.get("checks", []):
            PLISTS["Pair checks"].append((slug, HOME, *c))
        for r in pr.get("refusal_reasons", []):
            PLISTS["Pair refusal reasons"].append((slug, HOME, r))
        pfaq = list(pr.get("faq", []))
        if o.get("adv"):
            pfaq.append((f"Is it safe to travel to {name} to study?",
                         f"Check the travel advisory of the Ministry of External Affairs and the Indian mission covering {name} before you plan your studies, and register with the mission when you arrive."))
        for q, a in pfaq:
            PLISTS["Pair FAQ"].append((slug, HOME, q, a))

    # ---- write the workbook -----------------------------------------------------------------------------------------
    shutil.copyfile(TEMPLATE, OUT)
    wb = load_workbook(OUT)

    def clear(ws):
        if ws.max_row >= 3:
            ws.delete_rows(3, ws.max_row - 2)

    ws = wb["Guide"]
    head = [c.value for c in ws[1]]
    formula = ws.cell(row=3, column=head.index("required_missing") + 1).value
    clear(ws)
    for i, slug in enumerate(sorted(G), start=3):
        row = {"country_slug": slug, "country_name": names[slug], **G[slug], "status": None,
               "required_missing": re.sub(r"(?<=[A-Z])3(?=\D)", str(i), formula) if formula else None}
        ws.append([row.get(h) for h in head])
    for sheet, rows in LISTS.items():
        ws = wb[sheet]
        clear(ws)
        for r in rows:
            ws.append(list(r))
    ws = wb["Pair"]
    head = [c.value for c in ws[1]]
    clear(ws)
    main_first = [s for s in main8 if s in P] + [s for s in sorted(P) if s not in main8]
    for slug in main_first:
        ws.append([{"destination_slug": slug, "home_slug": HOME, "status": None, **P[slug]}.get(h) for h in head])
    for sheet, rows in PLISTS.items():
        ws = wb[sheet]
        clear(ws)
        for r in rows:
            ws.append(list(r))
    # Verification log: where every officially checked value comes from (not loaded into the database)
    ws = wb.create_sheet("Verification log", 1)
    ws.append(["country_slug", "field", "value", "note", "official source", "exact text on the page", "checked on"])
    for r in LOG:
        ws.append(list(r))
    for col, width in zip("ABCDEFG", (22, 20, 50, 40, 70, 80, 12)):
        ws.column_dimensions[col].width = width
    wb.save(OUT)
    print("verification log", len(LOG), "rows")
    print("saved", OUT.relative_to(ROOT))
    print("guide rows", len(G), "| pair rows", len(P))
    for k, v in {**LISTS, **PLISTS}.items():
        print(f"  {k:24} {len(v)} rows")


if __name__ == "__main__":
    main()

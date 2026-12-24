"""Europe: translate-then-match.

Input : Universities data/Europe_courses_ETL.xlsx  (sheet Courses - every column is carried over unchanged)
        data/translate/out_*.json                  (English translation of each unique course title; ids index data/translate/all_titles.json)
Output: Universities data/Europe_courses_subject_matches.xlsx
        = all original columns + 'Course Name (English translation)' + matched DB subjects / specializations.

Matching rules (nothing is invented):
  * a DB specialization matches if its name appears, as a whole phrase (plural s tolerated), in the ENGLISH translation;
  * the subject is the DB parent of a matched specialization, or the subject name itself for Law / Engineering
    ("Science" only as '<award> of Science'); a shorter phrase inside a longer matched phrase is dropped;
  * courses without a match keep empty match columns (they are still listed).
"""
import json
import re
import sys
from collections import Counter, defaultdict

from dotenv import dotenv_values
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from sqlalchemy import create_engine, text

import config

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = config.OUTPUT_DIR / "Europe_courses_subject_matches.xlsx"
TR = config.DATA_DIR / "translate"


def norm(s: str) -> str:
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def load_translations() -> dict[str, str]:
    titles = json.loads((TR / "all_titles.json").read_text(encoding="utf-8"))
    tr = {}
    for p in sorted(TR.glob("out_*.json")):
        for k, v in json.loads(p.read_text(encoding="utf-8")).items():
            if isinstance(v, str) and v.strip():
                tr[titles[int(k)]] = v.strip()
    return tr


LEVEL_GROUP = {"Bachelor": "undergraduate", "Associate Degree": "undergraduate",
               "Master": "postgraduate coursework", "Graduate Certificate": "postgraduate coursework",
               "Graduate Diploma": "postgraduate coursework",
               "Diploma": "vocational/diploma/certificate", "Certificate": "vocational/diploma/certificate"}
CAVEATS = {}   # optional: position in fee_need_list.json -> evidence caveat reported by the searching agent
CAV_FILE = config.DATA_DIR / "fee_caveats.json"


def load_fees():
    """course-page fees (data/fees/fees.json) and university-level fee info (data/fee_parts/fee_part_*.json)."""
    ff = config.DATA_DIR / "fees" / "fees.json"
    course_fees = json.loads(ff.read_text(encoding="utf-8")) if ff.exists() else {}
    need = json.loads((config.DATA_DIR / "fee_need_list.json").read_text(encoding="utf-8"))
    cav = json.loads(CAV_FILE.read_text(encoding="utf-8")) if CAV_FILE.exists() else {}
    uni_fee, uni_nf, uni_cav = {}, {}, {}
    for p in sorted((config.DATA_DIR / "fee_parts").glob("fee_part_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for idx, ents in d.get("found", {}).items():
            uid = need[int(idx)]["id"]
            uni_fee[uid] = [e for e in ents if e.get("text") and str(e.get("url", "")).startswith("http")]
            uni_cav[uid] = cav.get(idx, "")
        for idx, why in d.get("not_found", {}).items():
            uni_nf[need[int(idx)]["id"]] = why
    # second round: France / United Kingdom / Russia (top-200 run) - same format, own need list
    n2f = config.DATA_DIR / "fee_need_list2.json"
    if n2f.exists():
        need2 = json.loads(n2f.read_text(encoding="utf-8"))
        for p in sorted((config.DATA_DIR / "fee_parts2").glob("fee_part_*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            for idx, ents in d.get("found", {}).items():
                uid = need2[int(idx)]["id"]
                uni_fee[uid] = [e for e in ents if e.get("text") and str(e.get("url", "")).startswith("http")]
                uni_cav[uid] = d.get("caveats", {}).get(idx, "")
            for idx, why in d.get("not_found", {}).items():
                uni_nf[need2[int(idx)]["id"]] = why
    return course_fees, uni_fee, uni_nf, uni_cav, need


def main():
    translations = load_translations()
    course_fees, uni_fee, uni_nf, uni_cav, need_list = load_fees()
    engine = create_engine(dotenv_values(config.ENV_FILE)["DATABASE_URL"], connect_args={"connect_timeout": 15})
    with engine.connect() as c:
        subjects = {r.id: r.name for r in c.execute(text("select id, name from subjects"))}
        specs = [(r.name, subjects[r.subject_id]) for r in
                 c.execute(text("select name, subject_id from specializations")) if r.subject_id in subjects]
    by_phrase = defaultdict(list)
    for name, subj in specs:
        by_phrase[norm(name)].append((name, subj))
    pats = {p: re.compile(r"(?<![a-z0-9])" + re.escape(p) + r"(?:s|es)?(?![a-z0-9])") for p in by_phrase if p}
    phrases = sorted(pats, key=len, reverse=True)
    sub_direct = {"Law": re.compile(r"(?<![a-z0-9])laws?(?![a-z0-9])"),
                  "Engineering": re.compile(r"(?<![a-z0-9])engineering(?![a-z0-9])"),
                  "Science": re.compile(r"(?<![a-z0-9])(?:bachelor|master|doctor|associate degree|diploma|certificate|graduate certificate|graduate diploma) of science(?![a-z0-9])")}
    sub_direct = {k: v for k, v in sub_direct.items() if k in subjects.values()}

    wb_in = load_workbook(config.OUTPUT_XLSX, read_only=True)
    it = wb_in["Courses"].iter_rows(values_only=True)
    header = list(next(it))
    rows = list(it)
    name_col = header.index("Course / Program Name")
    print("course rows:", len(rows), "| translated titles:", len(translations))

    cache: dict[str, tuple] = {}

    def match(title_en: str):
        if title_en in cache:
            return cache[title_en]
        t = norm(title_en)
        claimed, hits = [], []
        for p in phrases:
            m = pats[p].search(t)
            if not m or any(m.start() < e and s < m.end() for s, e in claimed):
                continue
            claimed.append((m.start(), m.end()))
            for name, subj in by_phrase[p]:
                hits.append((name, subj, p))
        subj_hits = {s for _, s, _ in hits}
        direct = []
        for sname, pat in sub_direct.items():
            m = pat.search(t)
            if m and not any(m.start() < e and s < m.end() for s, e in claimed):
                direct.append(sname)
                subj_hits.add(sname)
        res = (sorted(subj_hits), hits, direct)
        cache[title_en] = res
        return res

    wb = Workbook()
    ws = wb.active
    ws.title = "Courses + Subjects"
    ws.append(header + ["Course Name (English translation)", "Matched Subject(s) in DB",
                        "Matched Specialization(s) in DB (Subject > Specialization)", "No. of DB matches",
                        "Match basis", "Note",
                        "Fee Status", "Course-page fee (official, verbatim)", "Audience (course page)", "Course-page fee source URL",
                        "University fee info for this level (verbatim)", "Audience (university info)",
                        "Basis (official / web estimate)", "University fee source URL"])
    by_subject, by_spec, by_country_subject = Counter(), Counter(), Counter()
    n_match = n_untranslated = 0
    country_col = header.index("Country (DB)")
    url_col = header.index("Course URL")
    level_col = header.index("Level (from wording)")
    uid_col = header.index("University ID (DB)")
    fee_stat = Counter()

    def fee_cols(r):
        f = course_fees.get(r[url_col], {})
        a_txt = a_aud = a_url = ""
        if f.get("status") == "fee_found" and f.get("fees"):
            a_txt = " || ".join(x["text"] for x in f["fees"][:3])
            a_aud = " || ".join(x["audience"] for x in f["fees"][:3])
            a_url = f.get("page_url") or r[url_col]
        grp = LEVEL_GROUP.get(r[level_col])
        ents = [e for e in uni_fee.get(r[uid_col], []) if e.get("level_group") == "any" or (grp and e.get("level_group") == grp)]
        cv = uni_cav.get(r[uid_col], "")
        b_txt = " || ".join(e["text"] for e in ents[:3])
        b_aud = " || ".join(e.get("audience", "") for e in ents[:3])
        b_basis = " || ".join(e.get("basis", "") for e in ents[:3]) + (" | CAVEAT: " + cv if ents and cv else "")
        b_url = " || ".join(e["url"] for e in ents[:3])
        if a_txt:
            st = "Official fee on course page"
        elif ents and all(e.get("basis") == "official" for e in ents):
            st = "University fee page (official), not course-specific"
        elif ents:
            st = "Web estimate (not official), university/level-level"
        elif f.get("status") == "shared_page":
            st = "Not found - course page shared with other courses"
        elif f.get("status") == "no_fee_on_page":
            st = "Not found - no fee printed on course page"
        elif r[uid_col] in uni_nf and "budget" in uni_nf[r[uid_col]].lower():
            st = "Not found - not searched / page not readable"
        elif r[uid_col] in uni_nf:
            st = "Not found - no credible university fee information"
        else:
            st = "Not found - not searched / page not readable"
        fee_stat[st] += 1
        return [st, a_txt, a_aud, a_url, b_txt, b_aud, b_basis, b_url]

    for r in rows:
        orig = r[name_col] or ""
        en = translations.get(orig)
        if en is None:
            n_untranslated += 1
            ws.append(list(r) + ["", "", "", 0, "not translated", ""] + fee_cols(r))
            continue
        subs, hits, direct = match(en)
        if not subs:
            ws.append(list(r) + [en, "", "", 0, "no DB match", ""] + fee_cols(r))
            continue
        n_match += 1
        for s in subs:
            by_subject[s] += 1
            by_country_subject[(r[country_col], s)] += 1
        for name, subj, _ in hits:
            by_spec[(subj, name)] += 1
        basis = []
        if hits:
            basis.append("specialization name found in English translation")
        if direct:
            basis.append("subject name found in English translation")
        generic = any(len(p.split()) == 1 for _, _, p in hits)
        ws.append(list(r) + [en, "; ".join(subs), "; ".join(f"{s} > {n}" for n, s, _ in hits), len(hits),
                             " + ".join(basis) + (" (title translated from original language)" if en != orig else ""),
                             "single-word specialization (broad)" if generic else ""] + fee_cols(r))

    w2 = wb.create_sheet("Subject Summary")
    w2.append(["Subject (DB)", "Courses matched"])
    for s in sorted(subjects.values()):
        w2.append([s, by_subject.get(s, 0)])
    w3 = wb.create_sheet("Specialization Summary")
    w3.append(["Subject (DB)", "Specialization (DB)", "Courses matched"])
    for (s, n), k in sorted(by_spec.items(), key=lambda kv: (-kv[1], kv[0])):
        w3.append([s, n, k])
    w4 = wb.create_sheet("Country x Subject")
    w4.append(["Country (DB)", "Subject (DB)", "Courses matched"])
    for (cn, s), k in sorted(by_country_subject.items()):
        w4.append([cn, s, k])
    wn = wb.create_sheet("Notes")
    for line in [
        f"Course rows: {len(rows)}; matched to at least one DB subject/specialization: {n_match}; no match: {len(rows) - n_match - n_untranslated}; not translated: {n_untranslated}.",
        "Course names were translated to English (Spanish, Catalan, German, Russian, French) by a language model, title by title; proper nouns, acronyms and codes were kept. Translations can contain errors - the original name is kept in 'Course / Program Name'.",
        "A DB subject/specialization is linked only when its name appears as a whole phrase in the English translation. No subjects were searched on the web or inferred from course content.",
        "Courses with no match have empty match columns (no match is not a claim that no subject applies).",
        "'single-word specialization (broad)': the matched specialization is one word (e.g. Management); treat as broad.",
        "A course can match several specializations/subjects; subject totals therefore exceed the number of matched courses.",
        "FEES: 'Course-page fee' is text copied word for word from the course's own official page (URL given); the audience is recorded only if the page says it near the fee. 'University fee info' comes from a web search per university (official fee pages, or a labelled web estimate) and is NOT the fee of that exact course. Currency is as published (mostly EUR). Nothing is converted, averaged or calculated.",
        "German public universities mostly charge no tuition (only a semester contribution) - such statements are recorded as found. Confirm every figure on the official page; fees change yearly.",
    ]:
        wn.append([line])
    for w in (ws, w2, w3, w4):
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
        w.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    wn.column_dimensions["A"].width = 150
    wb.save(OUT)
    for k, v in fee_stat.most_common():
        print(f"{v:>6}  {k}")
    print("saved", OUT, "| matched", n_match, "| untranslated", n_untranslated)
    for s, k in by_subject.most_common(12):
        print(f"{k:>6}  {s}")


main()

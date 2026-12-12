"""Build Oceania_courses_fees.xlsx from the course list + data/fees/fees.json (course-page fees) +
data/fee_parts/fee_part_*.json (university-level fee info found by web search; indexes into data/fee_need_list.json).

Columns keep three kinds of fee information apart:
  A  'Course-page fee (official, verbatim)'     - printed on that course's own official page
  B  'University fee info for this level'       - official university fee page, or a labelled web estimate
  Fee Status says which of A/B (if any) exists.  Nothing is calculated or averaged."""
import json
import sys
from collections import Counter, defaultdict

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

import config

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = config.OUTPUT_DIR / "Oceania_courses_fees.xlsx"
CAVEATS = {   # position in fee_need_list.json -> caveat reported by the searching agent
    40: "quote from a search-result excerpt of the institution's own schedule, page not fetched",
    42: "text paraphrases several rows of the university's fee table",
    46: "fee-to-programme mapping inferred from column order and duration",
    92: "figure taken from a search-result snippet of an official PDF (PDF not parsed)",
    96: "figure taken from a search-result snippet of an official PDF (PDF not parsed)",
    99: "successor institution (Western Sydney University) used; snippet of official PDF",
    0: "RMIT-wide fee page, not per-unit", 1: "RMIT-wide fee page, not per-unit", 3: "RMIT-wide fee page, not per-unit",
    4: "RMIT-wide fee page, not per-unit", 5: "RMIT-wide fee page, not per-unit",
}
LEVEL_GROUP = {"Bachelor": "undergraduate", "Associate Degree": "undergraduate",
               "Master": "postgraduate coursework", "Graduate Certificate": "postgraduate coursework",
               "Graduate Diploma": "postgraduate coursework",
               "Diploma": "vocational/diploma/certificate", "Certificate": "vocational/diploma/certificate"}


def main():
    fees = json.loads((config.DATA_DIR / "fees" / "fees.json").read_text(encoding="utf-8"))
    need = json.loads((config.DATA_DIR / "fee_need_list.json").read_text(encoding="utf-8"))
    uni_fee: dict[str, list[dict]] = {}
    uni_cav: dict[str, str] = {}
    uni_nf: dict[str, str] = {}
    for p in sorted((config.DATA_DIR / "fee_parts").glob("fee_part_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        for idx, entries in d.get("found", {}).items():
            uni_cav[need[int(idx)]["id"]] = CAVEATS.get(int(idx), "")
            uni_fee[need[int(idx)]["id"]] = [e for e in entries if e.get("text") and str(e.get("url", "")).startswith("http")]
        for idx, why in d.get("not_found", {}).items():
            uni_nf[need[int(idx)]["id"]] = why

    wb_in = load_workbook(config.OUTPUT_XLSX, read_only=True)
    rows = list(wb_in["Courses"].iter_rows(min_row=2, values_only=True))
    wb = Workbook()
    ws = wb.active
    ws.title = "Course Fees"
    ws.append(["University Name (DB)", "Country (DB)", "Course", "Level", "Course URL",
               "Fee Status", "Course-page fee (official, verbatim)", "Audience (course page)", "Course-page fee source URL",
               "University fee info for this level (verbatim)", "Audience (university info)",
               "Basis (official / web estimate)", "University fee source URL", "University ID (DB)"])
    stat = Counter()
    for r in rows:
        uni, country, course, level, curl, uid = r[0], r[1], r[4], r[5], r[6], r[12]
        f = fees.get(curl, {})
        a_txt = a_aud = a_url = ""
        if f.get("status") == "fee_found" and f["fees"]:
            a_txt = " || ".join(x["text"] for x in f["fees"][:3])
            a_aud = " || ".join(x["audience"] for x in f["fees"][:3])
            a_url = f.get("page_url") or curl
        grp = LEVEL_GROUP.get(level)
        ents = [e for e in uni_fee.get(uid, []) if e.get("level_group") == "any" or (grp and e.get("level_group") == grp)]
        b_txt = " || ".join(e["text"] for e in ents[:3])
        b_aud = " || ".join(e.get("audience", "") for e in ents[:3])
        b_basis = " || ".join(e.get("basis", "") for e in ents[:3]) + (" | CAVEAT: " + uni_cav[uid] if uni_cav.get(uid) else "")
        b_url = " || ".join(e["url"] for e in ents[:3])
        if a_txt:
            status = "Official fee on course page"
        elif ents and all(e.get("basis") == "official" for e in ents):
            status = "University fee page (official), not course-specific"
        elif ents:
            status = "Web estimate (not official), university/level-level"
        elif f.get("status") == "shared_page":
            status = "Not found - course page shared with other courses"
        elif f.get("status") == "no_fee_on_page":
            status = "Not found - no fee printed on course page"
        else:
            status = "Not found - page not readable (blocked/error/document)"
        stat[status] += 1
        ws.append([uni, country, course, level, curl, status, a_txt, a_aud, a_url, b_txt, b_aud, b_basis, b_url, uid])

    w2 = wb.create_sheet("Summary")
    w2.append(["Fee Status", "Courses"])
    for k, v in stat.most_common():
        w2.append([k, v])
    w3 = wb.create_sheet("University Fee Info")
    w3.append(["University Name (DB)", "Level group", "Audience", "Fee text (verbatim)", "Basis", "Source URL", "University ID (DB)", "Caveat"])
    names = {n["id"]: n["name"] for n in need}
    for uid, ents in uni_fee.items():
        for e in ents:
            w3.append([names.get(uid), e.get("level_group"), e.get("audience"), e["text"], e.get("basis"), e["url"], uid, uni_cav.get(uid, "")])
    for uid, why in uni_nf.items():
        w3.append([names.get(uid), "", "", "NOT FOUND: " + why, "", "", uid])
    wn = wb.create_sheet("Notes")
    for line in [
        "Course-page fee: text copied word for word from the course's own official page (URL given). Audience is recorded only if the page text near the fee says it; otherwise 'not stated'/'both/unclear'.",
        "University fee info: found by web search for the 100 universities with the most unfilled courses. 'official' = from the university's own site; 'web estimate' = approximate figure from another web source, NOT official.",
        "University-level fee info is not the fee of the specific course; it shows the published fee for that level (undergraduate / postgraduate coursework / vocational). Doctorate and 'Not classified' levels only get entries marked 'any'.",
        "Nothing is calculated, averaged or inferred. Courses with a shared listing page are left without a course-page fee because the fee cannot be tied to one course.",
        "Fees change every year and differ by student type and campus; confirm on the official page before relying on any figure.",
    ]:
        wn.append([line])
    for w in (ws, w2, w3):
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
        w.freeze_panes = "A2"
        w.auto_filter.ref = w.dimensions
    for col, wd in zip("ABCDEFGHIJKLMN", (40, 16, 50, 16, 50, 40, 60, 18, 50, 60, 18, 18, 50, 38)):
        ws.column_dimensions[col].width = wd
    wn.column_dimensions["A"].width = 160
    wb.save(OUT)
    print("saved", OUT, "| universities with fee info:", len(uni_fee), "| not found:", len(uni_nf))
    for k, v in stat.most_common():
        print(f"{v:>6}  {k}")


main()

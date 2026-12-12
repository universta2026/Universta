"""Match the crawled Oceania course names against the DB `subjects` and `specializations` tables.

Rules (nothing is inferred or invented):
  * A specialization is matched only if its DB name appears, as a whole phrase (plural 's' tolerated on the last word),
    inside the course name text taken from the university's own page.
  * The subject is the DB parent of a matched specialization, or - for the subject names Law and Engineering - the word
    itself in the course name; "Science" only in the form "<award> of Science".
  * When one matched phrase lies inside a longer matched phrase (e.g. "Science" inside "Computer Science") only the
    longer one is kept.
  * Courses with no match are NOT given a subject; they are counted, not listed as matches.
Reads the Courses sheet of Oceania_courses_ETL.xlsx and writes Oceania_courses_subject_matches.xlsx.
"""
import re
import sys
from collections import Counter, defaultdict

from dotenv import dotenv_values
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from sqlalchemy import create_engine, text

import config

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = config.OUTPUT_DIR / "Oceania_courses_subject_matches.xlsx"


def norm(s: str) -> str:
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    engine = create_engine(dotenv_values(config.ENV_FILE)["DATABASE_URL"], connect_args={"connect_timeout": 15})
    with engine.connect() as c:
        subjects = {r.id: r.name for r in c.execute(text("select id, name from subjects"))}
        specs = [(r.name, subjects[r.subject_id]) for r in
                 c.execute(text("select name, subject_id from specializations")) if r.subject_id in subjects]

    # phrase -> [(display name, subject)]
    by_phrase: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for name, subj in specs:
        by_phrase[norm(name)].append((name, subj))
    # pattern per phrase (plural tolerated on last word)
    pats = {p: re.compile(r"(?<![a-z0-9])" + re.escape(p) + r"(?:s|es)?(?![a-z0-9])") for p in by_phrase if p}
    phrases = sorted(pats, key=len, reverse=True)
    sub_direct = {"Law": re.compile(r"(?<![a-z0-9])laws?(?![a-z0-9])"),
                  "Engineering": re.compile(r"(?<![a-z0-9])engineering(?![a-z0-9])"),
                  "Science": re.compile(r"(?<![a-z0-9])(?:bachelor|master|doctor|associate degree|diploma|certificate|graduate certificate|graduate diploma) of science(?![a-z0-9])")}
    sub_direct = {k: v for k, v in sub_direct.items() if k in subjects.values()}

    wb_in = load_workbook(config.OUTPUT_XLSX, read_only=True)
    rows = list(wb_in["Courses"].iter_rows(min_row=2, values_only=True))
    print("course rows read:", len(rows))

    matched_rows, n_unmatched = [], 0
    by_subject, by_spec = Counter(), Counter()
    by_country_subject = Counter()
    for r in rows:
        (uni, country, city, site_db, course, level, curl, surl, *_rest) = r[:8]
        t = norm(course or "")
        claimed: list[tuple[int, int]] = []
        hit_specs: list[tuple[str, str, str]] = []     # (spec, subject, phrase)
        for p in phrases:
            m = pats[p].search(t)
            if not m:
                continue
            if any(m.start() < e and s < m.end() for s, e in claimed):
                continue
            claimed.append((m.start(), m.end()))
            for name, subj in by_phrase[p]:
                hit_specs.append((name, subj, p))
        subj_hits = {s for _, s, _ in hit_specs}
        direct = []
        for sname, pat in sub_direct.items():
            m = pat.search(t)
            if m and not any(m.start() < e and s < m.end() for s, e in claimed):
                direct.append(sname)
                subj_hits.add(sname)
        if not subj_hits:
            n_unmatched += 1
            continue
        for s in subj_hits:
            by_subject[s] += 1
            by_country_subject[(country, s)] += 1
        for name, subj, _ in hit_specs:
            by_spec[(subj, name)] += 1
        spec_txt = "; ".join(f"{s} > {n}" for n, s, _ in hit_specs)
        basis = []
        if hit_specs:
            basis.append("specialization name found in course name")
        if direct:
            basis.append("subject name found in course name")
        generic = any(len(p.split()) == 1 for _, _, p in hit_specs)
        matched_rows.append([uni, country, city, course, level, "; ".join(sorted(subj_hits)), spec_txt,
                             len(hit_specs), " + ".join(basis),
                             "single-word specialization (broad)" if generic else "", curl, surl])

    wb = Workbook()
    ws = wb.active
    ws.title = "Course Matches"
    ws.append(["University Name (DB)", "Country (DB)", "City (DB)", "Course (as on university page)", "Level",
               "Matched Subject(s) in DB", "Matched Specialization(s) in DB (Subject > Specialization)",
               "No. of specialization matches", "Match basis", "Note", "Course URL", "Source Page URL"])
    for m in sorted(matched_rows, key=lambda x: (x[1], x[0], x[3].lower())):
        ws.append(m)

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
        f"Course rows read from Oceania_courses_ETL.xlsx: {len(rows)}; with at least one DB match: {len(matched_rows)}; with no match: {n_unmatched}.",
        "Subjects/specializations are the DB names, unchanged. A course is linked only when the DB name appears in the course name as it is written on the university's page.",
        "Nothing is inferred from the course's content, level or the university; courses with no match have no subject here (not a claim that none exists).",
        "'single-word specialization (broad)': the matched DB specialization is one word (e.g. Management); treat as a broad match.",
        "A course can match several specializations/subjects; the subject-wise counts therefore add up to more than the number of matched courses.",
        "Only course names were available (no module lists), so subjects taught inside a course are NOT listed.",
    ]:
        wn.append([line])
    for w in (ws, w2, w3, w4):
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
        w.freeze_panes = "A2"
        w.auto_filter.ref = w.dimensions
    for col, wd in zip("ABCDEFGHIJKL", (40, 18, 16, 55, 18, 40, 70, 12, 38, 30, 55, 55)):
        ws.column_dimensions[col].width = wd
    w2.column_dimensions["A"].width = 50; w3.column_dimensions["A"].width = 45; w3.column_dimensions["B"].width = 40
    w4.column_dimensions["A"].width = 24; w4.column_dimensions["B"].width = 50
    wn.column_dimensions["A"].width = 150
    wb.save(OUT)
    print("saved", OUT, "| matched", len(matched_rows), "| unmatched", n_unmatched)
    for s, k in by_subject.most_common(): print(f"{k:>6}  {s}")
    print("top specs:", by_spec.most_common(15))


main()

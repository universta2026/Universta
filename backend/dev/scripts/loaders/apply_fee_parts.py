"""Apply university-level fee info (found by web search) to courses that have no fee yet.

    python apply_fee_parts.py oceania

Reads  oceania_courses_etl/data/fee_need_list_db.json  (position -> university id)
       oceania_courses_etl/data/fee_parts2/fee_part_*.json  (agent results, keyed by position)
       oceania_courses_etl/data/fee_caveats2.json (optional: position -> evidence caveat)
Only courses with BOTH course_fee_text and university_fee_text empty are updated; nothing else is touched.
Entries are matched to a course by level group (Bachelor -> undergraduate, Master / Graduate -> postgraduate
coursework, Diploma / Certificate -> vocational/diploma/certificate) or level_group 'any'.  Nothing is converted
or averaged; text is stored exactly as found.
"""
import json
import sys
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).resolve().parents[2]  # backend/dev/
sys.path.insert(0, str(BASE.parent))  # so `import app...` works when run from anywhere
PIPE = {"oceania": BASE / "oceania_courses_etl", "europe": BASE / "europe_courses_etl"}
LEVEL_GROUP = {"Bachelor": "undergraduate", "Associate Degree": "undergraduate",
               "Master": "postgraduate coursework", "Graduate Certificate": "postgraduate coursework",
               "Graduate Diploma": "postgraduate coursework",
               "Diploma": "vocational/diploma/certificate", "Certificate": "vocational/diploma/certificate"}
OFFICIAL = "University fee page (official), not course-specific"
ESTIMATE = "Web estimate (not official), university/level-level"


def main():
    which = sys.argv[1]
    d = PIPE[which] / "data"
    need = json.loads((d / "fee_need_list_db.json").read_text(encoding="utf-8"))
    cav_f = d / "fee_caveats2.json"
    cav = json.loads(cav_f.read_text(encoding="utf-8")) if cav_f.exists() else {}
    found, nf = {}, {}
    for p in sorted((d / "fee_parts2").glob("fee_part_*.json")):
        part = json.loads(p.read_text(encoding="utf-8"))
        for k, v in part.get("found", {}).items():
            found[k] = [e for e in v if e.get("text") and str(e.get("url", "")).startswith("http")]
        nf.update(part.get("not_found", {}))
    print(f"universities with fee info: {len(found)} | not found: {len(nf)}")

    engine = create_engine(dotenv_values(BASE.parent / ".env")["DATABASE_URL"], connect_args={"connect_timeout": 15})
    updated = by_status = 0
    stat = {OFFICIAL: 0, ESTIMATE: 0}
    with engine.begin() as conn:
        for pos, entries in found.items():
            uid = need[int(pos)]["id"]
            courses = conn.execute(text(
                "select id, level from courses where university_id = :u and course_fee_text is null and university_fee_text is null"),
                {"u": uid}).all()
            for cid, level in courses:
                grp = LEVEL_GROUP.get(level)
                ents = [e for e in entries if e.get("level_group") == "any" or (grp and e.get("level_group") == grp)][:3]
                if not ents:
                    continue
                official = all(e.get("basis") == "official" for e in ents)
                status = OFFICIAL if official else ESTIMATE
                cv = cav.get(pos, "")
                basis = " || ".join(e.get("basis", "") for e in ents) + (f" | CAVEAT: {cv}" if cv else "")
                conn.execute(text("""update courses set fee_status = :s, university_fee_text = :t, university_fee_audience = :a,
                                     university_fee_basis = :b, university_fee_source_url = :u, updated_at = now() where id = :id"""),
                             {"s": status, "t": " || ".join(e["text"] for e in ents),
                              "a": " || ".join(e.get("audience", "") for e in ents), "b": basis,
                              "u": " || ".join(e["url"] for e in ents), "id": cid})
                stat[status] += 1
                updated += 1
        # courses of universities where nothing credible was found keep their 'Not found' status; make that explicit
        for pos in nf:
            conn.execute(text("""update courses set fee_status = 'Not found - no credible university fee information'
                                 where university_id = :u and course_fee_text is null and university_fee_text is null"""),
                         {"u": need[int(pos)]["id"]})
    print("courses updated:", updated, stat)
    with engine.connect() as c:
        for r in c.execute(text("select fee_status, count(*) n from courses group by 1 order by 2 desc")):
            print(f"{r.n:>6}  {r.fee_status}")


main()

"""Merge EXACT duplicate courses: same university + name (case-insensitive) + level AND identical page content,
details, fees and matched subjects. One row is kept; subject/specialization links are unioned onto it.

Groups whose rows DIFFER (different content/fees) are never touched here - they may be different courses or
mis-labelled crawler rows and need a separate decision (see --report-differing).

Dry-run by default.  --apply: backs the removed rows (and their links/contents) up into new tables
bak_merge_<stamp>_* inside the same database, then deletes them.  --country DE limits the run.
Undo: --restore <stamp>  (re-inserts the backed-up rows).
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[2]

SIG = """
with g as (
  select c.id, c.country_code cc, c.university_id uid, lower(c.name) nm, coalesce(c.level,'') lv,
    (select count(*) from jsonb_each(to_jsonb(c)) j where j.value <> 'null'::jsonb) fill,
    (cc.id is not null)::int has_content,
    md5(coalesce(cc.about,'')||'|'||coalesce(cc.eligibility,'')||'|'||coalesce(cc.admission,'')||'|'||coalesce(cc.documents,'')||'|'||coalesce(cc.intakes,'')||'|'||coalesce(cc.scholarships,'')) csig,
    md5(coalesce(c.duration,'')||coalesce(c.start_dates,'')||coalesce(c.study_mode,'')||coalesce(c.language_of_instruction,'')||coalesce(c.credits,'')||coalesce(c.entry_requirements,'')||coalesce(c.course_fee_text,'')||coalesce(c.university_fee_text,'')||coalesce(c.matched_subjects_text,'')) fsig,
    c.created_at
  from courses c left join course_contents cc on cc.course_id = c.id
  where (:cc = '' or c.country_code = :cc)
), s as (
  select cc, uid, nm, lv, count(*) n, count(distinct csig) dc, count(distinct fsig) df from g group by 1,2,3,4 having count(*) > 1
), ranked as (
  select g.*, s.dc, s.df, s.n,
         row_number() over (partition by g.cc, g.uid, g.nm, g.lv order by g.has_content desc, g.fill desc, g.created_at, g.id) rn
  from g join s using (cc, uid, nm, lv)
)
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--country", default="")
    ap.add_argument("--restore", metavar="STAMP")
    a = ap.parse_args()
    eng = create_engine(dotenv_values(ROOT.parent / ".env")["DATABASE_URL"])

    if a.restore:
        s = a.restore
        with eng.begin() as c:
            c.execute(text(f"insert into courses select * from bak_merge_{s}_courses"))
            c.execute(text(f"insert into course_contents select * from bak_merge_{s}_contents on conflict do nothing"))
            c.execute(text(f"insert into course_subjects select * from bak_merge_{s}_subjects on conflict do nothing"))
            c.execute(text(f"insert into course_specializations select * from bak_merge_{s}_specs on conflict do nothing"))
        print("restored from", s)
        return

    with eng.connect() as c:
        rows = c.execute(text(SIG + "select cc, count(*) filter (where rn>1 and dc=1 and df=1) removable, "
                              "count(distinct (uid,nm,lv)) filter (where dc=1 and df=1) groups_identical, "
                              "count(*) filter (where rn>1 and (dc>1 or df>1)) left_differing from ranked group by cc order by 2 desc"),
                         {"cc": a.country}).all()
    print("country | removable exact duplicates | identical groups | extra rows in DIFFERING groups (left untouched)")
    for r in rows:
        print(" ", *r)
    print("TOTAL removable:", sum(r[1] for r in rows))
    if not a.apply:
        print("DRY RUN - nothing changed. Re-run with --apply.")
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    with eng.begin() as c:
        c.execute(text(SIG + "select id, (select id from ranked w where w.cc=r.cc and w.uid=r.uid and w.nm=r.nm and w.lv=r.lv and w.rn=1) win, rn "
                       "into temp table merge_map from ranked r where dc=1 and df=1"), {"cc": a.country})
        c.execute(text("delete from merge_map where rn = 1"))
        n = c.execute(text("select count(*) from merge_map")).scalar()
        c.execute(text(f"create table bak_merge_{stamp}_courses as select c.* from courses c join merge_map m on m.id=c.id"))
        c.execute(text(f"create table bak_merge_{stamp}_contents as select x.* from course_contents x join merge_map m on m.id=x.course_id"))
        c.execute(text(f"create table bak_merge_{stamp}_subjects as select x.* from course_subjects x join merge_map m on m.id=x.course_id"))
        c.execute(text(f"create table bak_merge_{stamp}_specs as select x.* from course_specializations x join merge_map m on m.id=x.course_id"))
        # union links onto the kept row
        c.execute(text("insert into course_subjects (course_id, subject_id) select distinct m.win, x.subject_id from course_subjects x join merge_map m on m.id=x.course_id on conflict do nothing"))
        c.execute(text("insert into course_specializations (course_id, specialization_id) select distinct m.win, x.specialization_id from course_specializations x join merge_map m on m.id=x.course_id on conflict do nothing"))
        # a kept row without content takes one loser's content
        c.execute(text("""update course_contents cc set course_id = pick.win from (
              select distinct on (m.win) m.win, x.id cid from course_contents x join merge_map m on m.id=x.course_id
              where not exists (select 1 from course_contents k where k.course_id = m.win) order by m.win, m.rn) pick
              where cc.id = pick.cid"""))
        c.execute(text("delete from courses where id in (select id from merge_map)"))
        left = c.execute(text("select count(*) from courses")).scalar()
    print(f"APPLIED: removed {n} exact-duplicate courses | courses now: {left} | undo: --restore {stamp}")


if __name__ == "__main__":
    sys.exit(main())

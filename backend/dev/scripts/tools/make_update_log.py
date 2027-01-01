"""Writes a Word log of the international_student overrides: one row per (home, destination) with the fields filled in."""
import json
import subprocess
import sys
from datetime import datetime

import docx
from docx.enum.section import WD_ORIENT
from docx.shared import Pt

OUT = sys.argv[1]
CONTAINER = subprocess.check_output(["docker", "ps", "--filter", "publish=5433", "-q"], text=True).split()[0]
FIELDS = ["title", "meta_title", "intro", "overview", "eligibility_title", "eligibility_body", "specializations_intro",
          "courses_intro", "courses", "universities_intro", "universities", "exams_intro", "exams", "scholarships_intro", "scholarships",
          "application_title", "application_body", "visa_title", "visa_body", "cost_title", "cost_body", "intakes_intro", "intakes", "faq"]
SECTION = {  # field -> section name shown in the log
    "eligibility_title": "Eligibility", "eligibility_body": "Eligibility", "exams_intro": "Exams", "exams": "Exams",
    "scholarships_intro": "Scholarships", "scholarships": "Scholarships", "application_title": "Application", "application_body": "Application",
    "visa_title": "Visa", "visa_body": "Visa", "cost_title": "Cost", "cost_body": "Cost", "intakes_intro": "Intakes", "intakes": "Intakes",
    "title": "Page head", "meta_title": "Page head", "intro": "Page head", "overview": "Page head", "faq": "FAQ",
    "specializations_intro": "Specializations", "courses_intro": "Courses", "courses": "Courses", "universities_intro": "Universities", "universities": "Universities"}
ORDER = ["Page head", "Eligibility", "Specializations", "Courses", "Universities", "Exams", "Scholarships", "Application", "Visa", "Cost", "Intakes", "FAQ"]

cols = ",".join(f"(i.{f} is not null and i.{f}::text not in ('', '[]')) as \"{f}\"" for f in FIELDS)
sql = (f"select json_agg(t) from (select h.name as home, d.name as dest, coalesce(s.name,'All subjects') as subj, i.status, i.is_reviewed, "
       f"{cols} from international_student i join countries h on h.id=i.home_country_id join countries d on d.id=i.destination_country_id "
       f"left join subjects s on s.id=i.subject_id order by h.name, d.name) t")
rows = json.loads(subprocess.check_output(["docker", "exec", "-i", CONTAINER, "psql", "-U", "abroad", "-d", "abroad", "-Atc", sql], text=True))

doc = docx.Document()
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = sec.page_height, sec.page_width
doc.styles["Normal"].font.size = Pt(10)
doc.add_heading("International student pages: update log", 1)
doc.add_paragraph(f"Generated {datetime.now():%Y-%m-%d %H:%M}. One row per home country and destination country: the sections that were filled in from the "
                  f"international_student table. Rows are published; none is marked reviewed yet. Amounts are estimates and each section links to the official site.")
t = doc.add_table(rows=1, cols=7)
t.style = "Light Grid Accent 1"
for c, h in zip(t.rows[0].cells, ["#", "Home country", "Destination", "Subject", "Fields updated (sections)", "Status", "Reviewed"]):
    c.text = h
for n, r in enumerate(rows, 1):
    secs = [s for s in ORDER if any(r[f] for f in FIELDS if SECTION[f] == s)]
    cells = t.add_row().cells
    for c, v in zip(cells, [str(n), r["home"], r["dest"], r["subj"], ", ".join(secs), r["status"], "Yes" if r["is_reviewed"] else "No"]):
        c.text = v
doc.save(OUT)
print(len(rows), "rows ->", OUT)

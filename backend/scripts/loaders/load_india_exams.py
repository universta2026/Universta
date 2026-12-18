"""Loads exam overrides for students from India (international_student, all subjects): exams_intro + exams.

    python load_india_exams.py | docker exec -i <postgres container> psql -U abroad -d abroad
Estimates only: typical score ranges, no exact cut-offs or fees. Updates the (destination, India, all-subject) row or creates it.
"""
import json


def eng(score="IELTS around 6.0 to 7.0 overall", extra="", waiver=True):
    sub = f"Most courses ask for an English test; {score}. Requirements are higher for law, medicine and some master's courses."
    if waiver:
        sub += " Some universities accept Indian Class 12 English marks or a medium-of-instruction letter instead."
    return ("English tests: IELTS, TOEFL, PTE" + extra, sub, "https://ielts.org/")


GRE = ("GRE or GMAT (some programmes)", "Often optional or only for competitive master's, MBA and PhD programmes; check each course.", "https://www.ets.org/gre")
SAT = ("SAT or ACT (undergraduate)", "Some undergraduate courses ask for it, many are test-optional; strong Class 12 results usually matter more.", "https://satsuite.collegeboard.org/sat")
NEET = ("NEET (for medicine)", "Indian citizens usually need to qualify NEET to study medicine abroad and be recognised in India; also plan for the licence exam in India after graduating.", "https://neet.nta.nic.in/")
EM = lambda c: (f"Language test for {c} programmes", f"Courses taught in the local language need a language certificate, usually at B1 to C1 level.", None)
ENTR = lambda n: ("University entrance test or interview", n, None)

S = {
 "canada": [eng("IELTS around 6.0 to 6.5 overall; CELPIP is also accepted", " (and CELPIP)"), GRE, ("French tests (TEF, TCF)", "Needed for French-language programmes and some Quebec courses.", "https://www.celpip.ca/")],
 "united-kingdom": [eng("a UKVI-approved test such as IELTS around 6.0 to 7.0 overall"), ("Admissions tests", "Some courses need extra tests, for example for medicine, law or Oxford and Cambridge.", None), GRE],
 "australia": [eng("IELTS around 6.0 to 7.0 overall"), GRE, ("Interview or portfolio", "Some courses ask for an interview, portfolio or admissions test.", None)],
 "germany": [eng("IELTS or TOEFL for English-taught courses"), ("TestDaF or DSH (German-taught courses)", "Needed for German-language programmes, often around B2 to C1 level.", "https://www.testdaf.de/en/"), GRE,
             ("Entrance assessment for some undergraduates", "Depending on your Class 12 qualification, you may need a Studienkolleg place, an entrance assessment or one year of university study first.", None)],
 "united-states": [eng("TOEFL around 80 to 100 or IELTS around 6.5 to 7.0; Duolingo is accepted at many schools", " and Duolingo"), SAT, GRE, ("GMAT (MBA and business master's)", "Some business schools accept GRE instead; others are test-optional.", "https://www.mba.com/exams/gmat-exam")],
 "ireland": [eng("IELTS around 6.0 to 6.5 overall"), GRE],
 "new-zealand": [eng("IELTS around 6.0 to 6.5 overall"), GRE],
 "france": [("French tests (DELF, DALF, TCF)", "Needed for French-taught courses, usually around B2 level, and part of the Campus France process.", "https://www.france-education-international.fr/"), eng("IELTS or TOEFL for English-taught courses"), ("GMAT or GRE (business schools)", "Required by many business schools.", "https://www.mba.com/exams/gmat-exam")],
 "netherlands": [eng("IELTS around 6.0 to 7.0 overall"), ("GMAT or GRE (some programmes)", "Often required for business and economics master's.", "https://www.mba.com/exams/gmat-exam"), ENTR("Some courses are capped and select students by test, interview or lottery.")],
 "singapore": [eng("IELTS around 6.5 or TOEFL equivalents"), SAT, GRE],
 "united-arab-emirates": [eng("IELTS around 5.5 to 6.5 overall"), ("EmSAT or placement test", "Some UAE universities use their own entrance or placement tests.", None)],
 "italy": [eng("IELTS or TOEFL for English-taught courses"), ("TOLC and IMAT", "Used for admission to engineering, economics and medicine in English; check each university.", "https://www.cisiaonline.it/"), ("Italian tests (CILS, CELI, PLIDA)", "Needed for Italian-taught courses.", "https://cils.unistrasi.it/")],
 "sweden": [eng("IELTS around 6.5 overall"), EM("Swedish")],
 "spain": [eng("IELTS or TOEFL"), ("Spanish tests (DELE, SIELE)", "Needed for Spanish-taught courses.", "https://examenes.cervantes.es/en"), ("Recognition of Indian school marks", "Indian undergraduate applicants usually get their Class 12 marks recognised and may sit a university entrance process.", None)],
 "finland": [eng("IELTS around 6.5 overall"), ENTR("Many programmes use entrance exams or portfolios.")],
 "denmark": [eng("IELTS around 6.5 overall"), ENTR("Some courses ask for an interview or test.")],
 "norway": [eng("IELTS around 6.5 overall"), ("Class 12 plus extra study", "Indian applicants for bachelor's courses may need an extra year of study; check Norwegian entry rules for India.", None)],
 "switzerland": [eng("IELTS or TOEFL for English courses"), ENTR("ETH Zurich and some universities ask for entrance exams or very high marks."), GRE],
 "austria": [EM("German"), eng("IELTS or TOEFL for English courses"), ENTR("Competitive courses such as medicine use entrance tests.")],
 "japan": [("JLPT (Japanese)", "Japanese-taught courses ask for JLPT N2 or N1.", "https://www.jlpt.jp/e/"), ("EJU (undergraduate)", "Some undergraduate admissions use the Examination for Japanese University Admission.", "https://www.jasso.go.jp/en/ryugaku/eju/"), eng("IELTS or TOEFL for English courses")],
 "south-korea": [("TOPIK (Korean)", "Korean-taught courses ask for TOPIK level 3 to 5.", "https://www.topik.go.kr/"), eng("IELTS or TOEFL for English courses")],
 "malaysia": [eng("IELTS around 5.5 to 6.5 overall")],
 "poland": [eng("IELTS or TOEFL; Polish certificate for Polish courses"), ENTR("Medicine and some courses use entrance exams.")],
 "hungary": [eng("IELTS or TOEFL, or a university English test"), ENTR("Medicine and other competitive courses use entrance exams in biology or chemistry."), NEET],
 "portugal": [eng("IELTS or TOEFL"), ("Portuguese tests", "Needed for Portuguese-taught courses.", None)],
 "belgium": [eng("IELTS or TOEFL"), EM("French or Dutch"), ENTR("Engineering and medicine often use entrance exams.")],
 "russia": [NEET, ("Entrance test or interview", "Universities may test biology, chemistry or physics; a preparatory year in Russian is common.", None)],
 "georgia": [NEET, ("English proficiency or interview", "Universities check English through a test or interview.", None)],
 "uzbekistan": [NEET, ENTR("Universities may hold interviews or subject tests.")],
 "kazakhstan": [NEET, ENTR("Universities may hold interviews or subject tests.")],
 "kyrgyzstan": [NEET, ENTR("Universities may hold interviews or subject tests.")],
 "philippines": [NEET, ("NMAT or university test", "Medicine usually asks for the National Medical Admission Test or a university test.", None)],
 "china": [NEET, ("HSK (Chinese)", "Needed for Chinese-taught courses.", "https://www.chinesetest.cn/"), eng("IELTS or TOEFL for English courses")],
 "turkey": [eng("IELTS, TOEFL or a university English test"), ("Turkish tests (TOMER)", "Needed for Turkish-taught courses.", None)],
 "cyprus": [eng("IELTS, TOEFL or a university English test")],
 "malta": [eng("IELTS around 6.0 to 6.5 overall")],
 "lithuania": [eng("IELTS or TOEFL"), ENTR("Some courses use interviews or tests.")],
 "latvia": [eng("IELTS or TOEFL"), NEET],
 "estonia": [eng("IELTS or TOEFL"), ENTR("Some courses use interviews or tests.")],
 "czechia": [eng("IELTS or TOEFL"), ("Entrance exams", "Universities, especially in medicine, use entrance exams in biology and chemistry.", None), EM("Czech")],
 "greece": [eng("IELTS or TOEFL"), EM("Greek")],
 "croatia": [eng("IELTS or TOEFL"), NEET],
 "bulgaria": [NEET, ENTR("Medicine uses entrance exams in biology and chemistry.")],
 "romania": [NEET, ENTR("Medicine and pharmacy use entrance exams in biology and chemistry.")],
 "armenia": [NEET, ENTR("Universities may hold interviews or subject tests.")],
 "hong-kong": [eng("IELTS around 6.0 to 6.5 overall"), GRE],
 "taiwan": [eng("IELTS or TOEFL for English courses"), ("TOCFL (Chinese)", "Needed for Chinese-taught courses.", "https://tocfl.edu.tw/")],
 "thailand": [eng("IELTS or TOEFL for English courses")],
 "vietnam": [eng("IELTS or TOEFL for English courses"), EM("Vietnamese")],
 "mauritius": [eng("IELTS or the school English record")],
 "south-africa": [eng("IELTS or TOEFL"), ("Recognition of Class 12", "Universities check that your Class 12 qualification meets entry requirements.", None)],
 "qatar": [eng("IELTS around 6.0 to 6.5 overall")],
 "oman": [eng("IELTS around 5.5 to 6.5 overall")],
 "saudi-arabia": [eng("IELTS or TOEFL"), ("GRE (KAUST)", "KAUST ask for GRE for some graduate programmes.", "https://www.ets.org/gre")],
 "luxembourg": [eng("IELTS or TOEFL"), EM("French or German")],
 "slovakia": [eng("IELTS or TOEFL"), ENTR("Medicine and some courses use entrance exams.")],
}

INTRO = "Tests and exams that students from India usually need for this country. Required scores and rules vary by university, so check the course page and the link on each item."

def q(s: str) -> str:
    return s.replace("'", "''")

rows = []
for slug, items in S.items():
    lst = [{"title": t, "subtitle": s, **({"url": u} if u else {})} for t, s, u in items]
    rows.append(f"('{slug}','{q(json.dumps(lst, ensure_ascii=False))}')")
print("create temp table ev(slug text, items jsonb);")
print("insert into ev values\n" + ",\n".join(rows) + ";")
print(f"""
update international_student i set exams=ev.items, exams_intro='{q(INTRO)}', status='published'
from ev join countries d on d.slug=ev.slug join countries h on h.slug='india'
where i.destination_country_id=d.id and i.home_country_id=h.id and i.subject_id is null;
insert into international_student(id, home_country_id, destination_country_id, subject_id, exams, exams_intro, status, is_reviewed)
select gen_random_uuid(), h.id, d.id, null, ev.items, '{q(INTRO)}', 'published', false
from ev join countries d on d.slug=ev.slug cross join countries h where h.slug='india'
and not exists (select 1 from international_student i where i.destination_country_id=d.id and i.home_country_id=h.id and i.subject_id is null);
select count(*) filter (where exams is not null and jsonb_array_length(exams)>0) from international_student;""")

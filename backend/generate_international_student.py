"""Fill international_student with a page for every (home country, destination country) pair of one subject.

    python generate_international_student.py --subject engineering            # all pairs
    python generate_international_student.py --subject engineering --dest canada --limit 20   # a quick try
    python generate_international_student.py --subject engineering --replace  # overwrite unreviewed rows

What is real and what is generated
- Real, copied from our own data: the destination country's eligibility / application / visa / cost text and its
  exams, scholarships and intakes (countries + country_sections), the subject and its specializations.
- Generated per home country: the "for students from <home>" parts (overview, qualification and document advice,
  visa office, travel and money notes, FAQ). They use only facts we can state safely (the home country's continent,
  whether English is an official language there) and are worded with "check the official site".
  They are NOT researched nationality-specific immigration rules, so every row is stored with is_reviewed = false.
Safe to re-run: existing rows are skipped (or, with --replace, rewritten if nobody has reviewed them yet).
"""
import argparse
import json
import re
import sys
from zlib import crc32

from sqlalchemy import create_engine, text

DB_URL = "postgresql+psycopg://abroad:abroad_pw@127.0.0.1:5433/abroad"

# ISO code -> continent (same grouping as frontend/lib/continents.ts).
CONTINENTS: dict[str, str] = {}
for _name, _codes in {
    "Africa": "DZ AO BJ BW BF BI CV CM CF TD KM CG CD CI DJ EG GQ ER SZ ET GA GM GH GN GW KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW ST SN SC SL SO ZA SS SD TZ TG TN UG ZM ZW",
    "Asia": "AF AM AZ BH BD BT BN KH CN GE IN ID IR IQ IL JP JO KZ KW KG LA LB MY MV MN MM NP KP OM PK PS PH QA SA SG KR LK SY TW TJ TH TL TR TM AE UZ VN YE",
    "Europe": "AL AD AT BY BE BA BG HR CY CZ DK EE FI FR DE GR HU IS IE IT XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SE CH UA GB VA",
    "North America": "AG BS BB BZ CA CR CU DM DO SV GD GT HT HN JM MX NI PA KN LC VC TT US",
    "South America": "AR BO BR CL CO EC GY PY PE SR UY VE",
    "Oceania": "AU FJ KI MH FM NR NZ PW PG WS SB TO TV VU",
}.items():
    for _c in _codes.split():
        CONTINENTS[_c] = _name

# Countries where English is an official language (so schooling is often in English).
ENGLISH_OFFICIAL = set(
    "AU AG BS BB BZ BW CM CA DM SZ FJ GM GH GD GY IN IE JM KE KI LS LR MW MT MH MU FM NA NR NZ NG PK PW PG PH RW "
    "KN LC VC WS SC SL SG SB ZA SS SD TZ TO TT TV UG GB US VU ZM ZW".split()
)

# What a good applicant for the subject usually has behind them. Unlisted subjects use the generic wording.
PREREQ = {
    "engineering": "mathematics and physics (and often chemistry) in your final school years, or a related bachelor's degree for a master's",
    "computing-information-technology": "mathematics and, for many courses, some programming or computing study",
    "business-management": "a strong school or bachelor's record; some courses also ask for work experience or a GMAT/GRE score",
    "health-medicine-veterinary-studies": "biology and chemistry; medicine and veterinary courses also have their own admission tests and interviews",
    "law": "a strong academic record and, for many courses, a written test or interview",
}


def pick(key: str, options: list[str]) -> str:
    """The same inputs always give the same wording, so a re-run does not change pages."""
    return options[crc32(key.encode()) % len(options)]


def an(word: str) -> str:
    return "an" if word[:1].lower() in "aeiou" else "a"


def strip_html(html: str | None) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def build(subject, specs, dest, home, dsec) -> dict:
    S, D, H = subject["name"], dest["name"], home["name"]
    k = f"{home['slug']}|{dest['slug']}|{subject['slug']}"
    hc, dc = CONTINENTS.get((home["country_code"] or "").upper()), CONTINENTS.get((dest["country_code"] or "").upper())
    near = bool(hc and hc == dc)
    english = (home["country_code"] or "").upper() in ENGLISH_OFFICIAL
    s_low = S.lower()
    prereq = PREREQ.get(subject["slug"], f"the school or degree subjects closest to {s_low}")
    spec_names = [s["name"] for s in specs[:6]]

    distance = (
        f"{H} and {D} are both in {dc}, so travel is usually shorter and home visits easier."
        if near
        else f"{H} is in {hc or 'another region'} and {D} is in {dc or 'another region'}, so plan for a long journey and book flights early."
    )

    overview = pick(k + "ov", [
        f"<p>Planning to study {s_low} in {D} from {H}? This page puts the {D} requirements in the order you will meet them as a student from {H}: whether you are eligible, the exams to take, how to apply, the student visa, what it costs and the scholarships worth checking.</p><p>{distance}</p>",
        f"<p>{D} is a popular choice for {s_low} students from {H}. Below is what you need, step by step: your {H} qualifications, the English test, the application, the visa you apply for from {H}, the full cost and the intakes.</p><p>{distance}</p>",
        f"<p>This guide is for students applying from {H} who want to study {s_low} in {D}. It covers eligibility, exams, applications, the visa, costs and funding, using {D}'s own rules and what applicants from {H} usually need to prepare.</p><p>{distance}</p>",
        f"<p>Thinking about {an(s_low)} {s_low} degree in {D} while living in {H}? Start here. You will find the entry requirements, tests, application steps, visa, costs and scholarships for {D}, with notes for applicants from {H}.</p><p>{distance}</p>",
    ])

    elig_note = pick(k + "el", [
        f"<p><strong>For applicants from {H}:</strong> universities in {D} compare your {H} school or degree certificates with their own entry level. For {s_low} they usually look for {prereq}. Ask each university whether it accepts your {H} qualification directly or asks for an equivalence or recognition check.</p>",
        f"<p><strong>Your {H} qualifications:</strong> {D} institutions decide whether your {H} certificates meet their entry level. For {s_low}, expect questions about {prereq}. Check the international admissions page of each university for the list of accepted {H} qualifications and grades.</p>",
        f"<p><strong>Coming from {H}:</strong> bring your final school or degree transcripts from {H}, with the subjects and grades clearly shown. For {s_low}, admissions teams focus on {prereq}. Entry grades differ by university, so confirm them on each course page.</p>",
    ])

    if english:
        exam_intro = pick(k + "ex", [
            f"English is an official language in {H}, and many students there study in English. Some universities in {D} may accept your schooling in English instead of a test, but many still ask for IELTS, TOEFL or PTE. Check each university's English-language policy.",
            f"Students from {H} often have English-medium schooling. Whether {D} universities waive the English test for that depends on the university and the course, so confirm before you book a test.",
        ])
    else:
        exam_intro = pick(k + "ex", [
            f"Most universities in {D} ask applicants from {H} to prove their English with a recognised test. Book a test centre in {H} early, as popular dates fill up, and check the minimum score for {s_low} on each course page.",
            f"If English is not the language of your schooling in {H}, plan for an English test. Accepted tests and minimum scores for {s_low} in {D} are listed below; check which test centres near you in {H} offer them.",
        ])

    docs_note = pick(k + "ap", [
        f"<p><strong>Documents from {H}:</strong> keep scans of your passport, transcripts and certificates ready. If a document is not in English{'' if english else ' (or the language of the course)'}, expect to need a certified translation. Some institutions also ask for documents to be verified or legalised in {H}, so start this early.</p>",
        f"<p><strong>Preparing your {H} paperwork:</strong> order official transcripts and certificates from your school or university in {H} well before the deadline. Translations, certified copies or verification can add weeks, depending on the document and the institution.</p>",
    ])

    visa_note = pick(k + "vi", [
        f"<p><strong>Applying from {H}:</strong> you normally apply through the {D} embassy, consulate or visa application centre that handles applicants from {H}. Appointment waits, biometrics and processing times differ by country, so check the official {D} immigration website for the current rules for {H} citizens before you pay for anything.</p>",
        f"<p><strong>Your visa as a citizen of {H}:</strong> start only after you have your offer letter. Use the official {D} immigration site to see which application route and visa centre apply to {H} citizens, and allow extra time for appointments and document checks.</p>",
        f"<p><strong>From {H} to {D}:</strong> rules and processing times can differ by nationality. Confirm on the official {D} government site what applies to {H} passport holders, and keep your acceptance letter, proof of funds and passport ready for the visa appointment.</p>",
    ])

    cost_note = pick(k + "co", [
        f"<p><strong>Extra costs from {H}:</strong> budget for the flight from {H} to {D}, visa and test fees, and the cost of sending money from {H}. Exchange rates between the {H} currency and the {D} currency can change your real cost during the course. {distance}</p>",
        f"<p><strong>What students from {H} should add:</strong> travel from {H}, document translation and courier costs, and bank transfer or exchange charges when funds move from {H} to {D}. {distance}</p>",
    ])

    intake_intro = pick(k + "in", [
        f"Work backwards from the intake you want. Applicants from {H} usually need extra time for transcripts, the English test and the visa, so start 8 to 12 months before the course begins.",
        f"Choose your intake first, then plan the {H} paperwork, tests and visa around it. Starting about a year ahead gives students from {H} the most room for the visa step.",
    ])

    exams = list(dsec.get("exam", []))
    scholarships = list(dsec.get("scholarship", []))
    scholarships.append({
        "title": f"Funding from {H}",
        "subtitle": f"Check your own country first",
        "body": f"<p>Your government, universities and private foundations in {H} may offer scholarships or education loans for study in {D}. Ask your school or university in {H} and the {D} embassy's education pages.</p>",
        "url": None,
    })
    spec_line = ", ".join(spec_names) if spec_names else s_low

    faq = [
        {"q": f"Do I need a visa to study {s_low} in {D} from {H}?",
         "a": f"Most international students need a student visa for {D}. What applies to citizens of {H} (application route, fees, processing time) is set by {D}'s immigration authority, so check its official site or the {D} embassy that serves {H}."},
        {"q": f"Which documents will I need as a student from {H}?",
         "a": f"Usually your {H} transcripts and certificates, a valid passport, proof of English proficiency, proof of funds and a statement of purpose. Documents not in English may need certified translation."},
        {"q": f"Do I need an English test to study {s_low} in {D} if I am from {H}?",
         "a": (f"English is an official language in {H}, so some universities may accept English-medium schooling instead of a test, but many still ask for IELTS, TOEFL or PTE. Check each university's policy."
               if english else
               f"Most universities in {D} ask for IELTS, TOEFL, PTE or a similar test from applicants whose schooling in {H} was not in English. Check the minimum score on each course page.")},
        {"q": f"Can I get a scholarship to study {s_low} in {D} from {H}?",
         "a": f"Yes, scholarships come from {D}'s government, universities and private bodies, and sometimes from {H} itself. Check eligibility, deadlines and whether the award is open to students from {H}."},
        {"q": f"What does {s_low} cost in {D} for a student from {H}?",
         "a": f"Tuition and living costs depend on the university, the city and the course. Add flights from {H}, visa and test fees and currency exchange. The cost section above shows {D}'s figures."},
    ]

    return {
        "title": f"Study {S} in {D} for students from {H}",
        "meta_title": f"Study {S} in {D} for students from {H} | Universta",
        "intro": f"Everything a student from {H} needs to know to study {s_low} in {D}: eligibility, exams, applications, the student visa, costs and scholarships.",
        "overview": overview,
        "eligibility_title": f"Eligibility criteria for students from {H}",
        "eligibility_body": (dest["eligibility_body"] or "") + elig_note,
        "specializations_intro": f"{S} specializations you can study in {D} as a student from {H}: {spec_line}.",
        "courses_intro": f"Top {s_low} courses in {D} open to applicants from {H}.",
        "courses": dsec.get("course", []),
        "universities_intro": f"Top universities for {s_low} in {D} that welcome students from {H}.",
        "universities": dsec.get("university", []),
        "exams_intro": exam_intro,
        "exams": exams,
        "scholarships_intro": f"{S} scholarships in {D} for students from {H}.",
        "scholarships": scholarships,
        "application_title": f"Application requirements for {D}",
        "application_body": (dest["application_body"] or "") + docs_note,
        "visa_title": f"{D} student visa for students from {H}",
        "visa_body": (dest["visa_body"] or "") + visa_note,
        "cost_title": f"Cost of studying {s_low} in {D} from {H}",
        "cost_body": (dest["cost_body"] or "") + cost_note,
        "intakes_intro": intake_intro,
        "intakes": dsec.get("intake", []),
        "faq": faq,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", required=True, help="subject slug, e.g. engineering")
    ap.add_argument("--dest", help="only this destination country slug")
    ap.add_argument("--limit", type=int, help="stop after this many rows (for a quick try)")
    ap.add_argument("--replace", action="store_true", help="rewrite existing rows that are not reviewed")
    a = ap.parse_args()

    e = create_engine(DB_URL)
    with e.begin() as c:
        subject = c.execute(text("select id, name, slug from subjects where slug=:s and status='published'"), {"s": a.subject}).mappings().one_or_none()
        if not subject:
            sys.exit(f"no published subject '{a.subject}'")
        specs = c.execute(text("select name from specializations where subject_id=:i and status='published' order by display_order, name"), {"i": subject["id"]}).mappings().all()
        countries = c.execute(text("select * from countries where status='published' order by display_order, name")).mappings().all()
        sec_rows = c.execute(text(
            "select country_id, section, title, subtitle, body, url from country_sections "
            "where status='published' and section in ('course','university','exam','scholarship','intake') "
            "order by display_order, title")).mappings().all()
        existing = {(r[0], r[1]) for r in c.execute(text("select home_country_id, destination_country_id from international_student where subject_id=:i"), {"i": subject["id"]}).all()}

    by_country: dict = {}
    for r in sec_rows:
        item = {"title": r["title"], "subtitle": r["subtitle"], "body": r["body"], "url": r["url"]}
        by_country.setdefault(r["country_id"], {}).setdefault(r["section"], []).append(item)

    cols = ["title", "meta_title", "intro", "overview", "eligibility_title", "eligibility_body", "specializations_intro",
            "courses_intro", "courses", "universities_intro", "universities", "exams_intro", "exams", "scholarships_intro",
            "scholarships", "application_title", "application_body", "visa_title", "visa_body", "cost_title", "cost_body",
            "intakes_intro", "intakes", "faq"]
    jsonb = {"courses", "universities", "exams", "scholarships", "intakes", "faq"}
    sql = text(
        "insert into international_student (id, home_country_id, destination_country_id, subject_id, " + ", ".join(cols) + ") "
        "values (gen_random_uuid(), :home, :dest, :subject, " + ", ".join(f"cast(:{c} as jsonb)" if c in jsonb else f":{c}" for c in cols) + ") "
        + ("on conflict (destination_country_id, subject_id, home_country_id) do update set " + ", ".join(f"{c}=excluded.{c}" for c in cols) + ", updated_at=now() where international_student.is_reviewed = false"
           if a.replace else "on conflict do nothing")
    )

    batch, total, done = [], 0, False
    dests = [d for d in countries if not a.dest or d["slug"] == a.dest]
    with e.begin() as c:
        for dest in dests:
            dsec = by_country.get(dest["id"], {})
            for home in countries:
                if home["id"] == dest["id"] or ((home["id"], dest["id"]) in existing and not a.replace):
                    continue
                row = build(subject, specs, dest, home, dsec)
                row.update(home=home["id"], dest=dest["id"], subject=subject["id"])
                for j in jsonb:
                    row[j] = json.dumps(row[j])
                batch.append(row)
                total += 1
                if len(batch) >= 500:
                    c.execute(sql, batch)
                    batch = []
                if a.limit and total >= a.limit:
                    done = True
                    break
            if done:
                break
        if batch:
            c.execute(sql, batch)
    print(f"{subject['name']}: wrote {total} rows ({len(dests)} destination countries)")


if __name__ == "__main__":
    main()

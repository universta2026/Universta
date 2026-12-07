"""Builds the page "Study <subject> in <destination> for students from <home country>" when it is requested.

Layers (nothing per combination is stored):
 1. Destination content, stored once: the country's own eligibility / application / visa / cost text and its
    exams, scholarships, intakes (countries + country_sections).
 2. Wording templates, in this file: the "for students from <home>" sentences. They only state facts we can stand
    behind (the home country's continent, whether English is an official language there) and always point to the
    official sites. They are NOT researched nationality-specific immigration rules.
 3. Reviewed overrides, stored in international_student: where an editor wrote real facts for a home country
    (optionally for one subject only), they replace the generated block.
Because it is built on request, every subject, specialization and level works with no extra rows.
"""
import html
import re
from zlib import crc32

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

# What a good applicant usually brings, per subject (all published subjects). Unlisted ones use the generic wording.
PREREQ = {
    "agriculture-environmental-sciences": "biology, chemistry and, for many courses, mathematics or geography",
    "architecture-built-environment": "mathematics, art or design work and, for many courses, a portfolio",
    "arts-humanities-social-sciences": "a strong written-English record and good results in humanities or social science subjects",
    "business-management": "a strong school or bachelor's record; some courses also ask for work experience or a GMAT/GRE score",
    "computing-information-technology": "mathematics and, for many courses, some programming or computing study",
    "education-pgce-teaching": "a relevant bachelor's degree and, for teacher training, subject knowledge and classroom experience",
    "engineering": "mathematics and physics (and often chemistry) in your final school years, or a related bachelor's degree for a master's",
    "science": "mathematics and the science subject you want to study (physics, chemistry or biology)",
    "creative-arts-design-communication": "a portfolio of your work and a strong statement of purpose",
    "communication-media-journalism": "strong written English, and for many courses a portfolio or writing samples",
    "health-medicine-veterinary-studies": "biology and chemistry; medicine and veterinary courses also have their own admission tests and interviews",
    "law": "a strong academic record and, for many courses, a written test or interview",
    "hospitality-tourism-events": "a good school record and, for some courses, relevant work experience",
    "sports-exercise": "biology or physical education subjects and, for some courses, a fitness or practical assessment",
    "psychology-behavioural-sciences": "a strong school record, often with biology or mathematics, and good written English",
    "fashion-textiles": "a portfolio of design work and a strong statement of purpose",
    "hospitality-culinary-food": "a good school record and, for some courses, practical or kitchen experience",
    "aviation-aerospace": "mathematics and physics; pilot courses also need a medical certificate and have their own assessments",
    "maritime-shipping": "mathematics and physics, and for sea-going courses a medical and eyesight certificate",
    "media-entertainment-gaming": "a portfolio or showreel and, for technical courses, mathematics or programming",
    "public-policy-government-international-studies": "a strong record in social science subjects and good written English",
    "economics-finance": "mathematics, and for many courses economics or statistics at school or degree level",
    "mathematics-statistics": "advanced mathematics at school or degree level",
    "biological-life-sciences": "biology and chemistry at school or degree level",
    "pharmaceutical-pharmaceutical-sciences": "chemistry and biology; pharmacy courses can also require interviews or a licensing route",
    "social-work-community-services": "a good academic record, relevant volunteering or work experience, and good written English",
    "transport-logistics": "mathematics and a good school record; some courses value work experience",
    "energy-oil-gas": "mathematics, physics and chemistry at school level, or a related engineering or science degree",
    "security-defence-emergency-management": "a good academic record; some courses have extra checks or restrictions for international applicants",
    "emerging-interdisciplinary-subjects": "a strong academic record in the fields the course combines",
}


def _pick(key: str, options: list[str]) -> str:
    """The same inputs always give the same wording, so a page does not change between visits."""
    return options[crc32(key.encode()) % len(options)]


def _an(word: str) -> str:
    return "an" if word[:1].lower() in "aeiou" else "a"


def _e(s: str | None) -> str:
    return html.escape(s or "", quote=False)


def compose(
    *,
    subject: dict,       # name, slug
    label: str,          # what the page is about: "Engineering", "Civil Engineering", "Bachelors Civil Engineering"
    dest: dict,          # name, slug, country_code, eligibility_body, application_body, visa_body, cost_body
    home: dict,          # name, slug, country_code
    sections: dict,      # destination's list blocks: course / university / exam / scholarship / intake -> [item dicts]
    specializations: list[str],
) -> dict:
    S, D, H = _e(label), _e(dest["name"]), _e(home["name"])
    k = f"{home['slug']}|{dest['slug']}|{subject['slug']}|{label}"
    hc, dc = CONTINENTS.get((home["country_code"] or "").upper()), CONTINENTS.get((dest["country_code"] or "").upper())
    near = bool(hc and hc == dc)
    english = (home["country_code"] or "").upper() in ENGLISH_OFFICIAL
    s_low = S.lower()
    prereq = PREREQ.get(subject["slug"], f"the school or degree subjects closest to {s_low}")

    distance = (
        f"{H} and {D} are both in {dc}, so travel is usually shorter and home visits easier."
        if near
        else f"{H} is in {hc or 'another region'} and {D} is in {dc or 'another region'}, so plan for a long journey and book flights early."
    )

    overview = _pick(k + "ov", [
        f"<p>Planning to study {s_low} in {D} from {H}? This page puts the {D} requirements in the order you will meet them as a student from {H}: whether you are eligible, the exams to take, how to apply, the student visa, what it costs and the scholarships worth checking.</p><p>{distance}</p>",
        f"<p>{D} is a popular choice for {s_low} students from {H}. Below is what you need, step by step: your {H} qualifications, the English test, the application, the visa you apply for from {H}, the full cost and the intakes.</p><p>{distance}</p>",
        f"<p>This guide is for students applying from {H} who want to study {s_low} in {D}. It covers eligibility, exams, applications, the visa, costs and funding, using {D}'s own rules and what applicants from {H} usually need to prepare.</p><p>{distance}</p>",
        f"<p>Thinking about {_an(s_low)} {s_low} degree in {D} while living in {H}? Start here. You will find the entry requirements, tests, application steps, visa, costs and scholarships for {D}, with notes for applicants from {H}.</p><p>{distance}</p>",
    ])

    elig_note = _pick(k + "el", [
        f"<p><strong>For applicants from {H}:</strong> universities in {D} compare your {H} school or degree certificates with their own entry level. For {s_low} they usually look for {prereq}. Ask each university whether it accepts your {H} qualification directly or asks for an equivalence or recognition check.</p>",
        f"<p><strong>Your {H} qualifications:</strong> {D} institutions decide whether your {H} certificates meet their entry level. For {s_low}, expect questions about {prereq}. Check the international admissions page of each university for the list of accepted {H} qualifications and grades.</p>",
        f"<p><strong>Coming from {H}:</strong> bring your final school or degree transcripts from {H}, with the subjects and grades clearly shown. For {s_low}, admissions teams focus on {prereq}. Entry grades differ by university, so confirm them on each course page.</p>",
    ])

    if english:
        exam_intro = _pick(k + "ex", [
            f"English is an official language in {H}, and many students there study in English. Some universities in {D} may accept your schooling in English instead of a test, but many still ask for IELTS, TOEFL or PTE. Check each university's English-language policy.",
            f"Students from {H} often have English-medium schooling. Whether {D} universities waive the English test for that depends on the university and the course, so confirm before you book a test.",
        ])
    else:
        exam_intro = _pick(k + "ex", [
            f"Most universities in {D} ask applicants from {H} to prove their English with a recognised test. Book a test centre in {H} early, as popular dates fill up, and check the minimum score for {s_low} on each course page.",
            f"If English is not the language of your schooling in {H}, plan for an English test. Accepted tests and minimum scores for {s_low} in {D} are listed below; check which test centres near you in {H} offer them.",
        ])

    docs_note = _pick(k + "ap", [
        f"<p><strong>Documents from {H}:</strong> keep scans of your passport, transcripts and certificates ready. If a document is not in English{'' if english else ' (or the language of the course)'}, expect to need a certified translation. Some institutions also ask for documents to be verified or legalised in {H}, so start this early.</p>",
        f"<p><strong>Preparing your {H} paperwork:</strong> order official transcripts and certificates from your school or university in {H} well before the deadline. Translations, certified copies or verification can add weeks, depending on the document and the institution.</p>",
    ])

    visa_note = _pick(k + "vi", [
        f"<p><strong>Applying from {H}:</strong> you normally apply through the {D} embassy, consulate or visa application centre that handles applicants from {H}. Appointment waits, biometrics and processing times differ by country, so check the official {D} immigration website for the current rules for {H} citizens before you pay for anything.</p>",
        f"<p><strong>Your visa as a citizen of {H}:</strong> start only after you have your offer letter. Use the official {D} immigration site to see which application route and visa centre apply to {H} citizens, and allow extra time for appointments and document checks.</p>",
        f"<p><strong>From {H} to {D}:</strong> rules and processing times can differ by nationality. Confirm on the official {D} government site what applies to {H} passport holders, and keep your acceptance letter, proof of funds and passport ready for the visa appointment.</p>",
    ])

    cost_note = _pick(k + "co", [
        f"<p><strong>Extra costs from {H}:</strong> budget for the flight from {H} to {D}, visa and test fees, and the cost of sending money from {H}. Exchange rates between the {H} currency and the {D} currency can change your real cost during the course. {distance}</p>",
        f"<p><strong>What students from {H} should add:</strong> travel from {H}, document translation and courier costs, and bank transfer or exchange charges when funds move from {H} to {D}. {distance}</p>",
    ])

    intake_intro = _pick(k + "in", [
        f"Work backwards from the intake you want. Applicants from {H} usually need extra time for transcripts, the English test and the visa, so start 8 to 12 months before the course begins.",
        f"Choose your intake first, then plan the {H} paperwork, tests and visa around it. Starting about a year ahead gives students from {H} the most room for the visa step.",
    ])

    scholarships = list(sections.get("scholarship", []))
    scholarships.append({
        "title": f"Funding from {H}",
        "subtitle": "Check your own country first",
        "body": f"<p>Your government, universities and private foundations in {H} may offer scholarships or education loans for study in {D}. Ask your school or university in {H} and the {D} embassy's education pages.</p>",
        "url": None,
    })
    spec_line = ", ".join(_e(n) for n in specializations[:6]) or s_low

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
        "title": f"Study {label} in {dest['name']} for students from {home['name']}",
        "meta_title": f"Study {label} in {dest['name']} for students from {home['name']} | Universta",
        "intro": f"Everything a student from {H} needs to know to study {s_low} in {D}: eligibility, exams, applications, the student visa, costs and scholarships.",
        "overview": overview,
        "eligibility_title": f"Eligibility criteria for students from {home['name']}",
        "eligibility_body": (dest.get("eligibility_body") or "") + elig_note,
        "specializations_intro": f"{S} specializations you can study in {D} as a student from {H}: {spec_line}.",
        "courses_intro": f"Top {s_low} courses in {D} open to applicants from {H}.",
        "courses": sections.get("course", []),
        "universities_intro": f"Top universities for {s_low} in {D} that welcome students from {H}.",
        "universities": sections.get("university", []),
        "exams_intro": exam_intro,
        "exams": sections.get("exam", []),
        "scholarships_intro": f"{S} scholarships in {D} for students from {H}.",
        "scholarships": scholarships,
        "application_title": f"Application requirements for {dest['name']}",
        "application_body": (dest.get("application_body") or "") + docs_note,
        "visa_title": f"{dest['name']} student visa for students from {home['name']}",
        "visa_body": (dest.get("visa_body") or "") + visa_note,
        "cost_title": f"Cost of studying {label.lower()} in {dest['name']} from {home['name']}",
        "cost_body": (dest.get("cost_body") or "") + cost_note,
        "intakes_intro": intake_intro,
        "intakes": sections.get("intake", []),
        "faq": faq,
    }

"""Loads scholarship overrides for students from India (international_student, all subjects): scholarships_intro + scholarships.

    python load_india_scholarships.py | docker exec -i <postgres container> psql -U abroad -d abroad
Updates the existing (destination, India, all-subject) row, or creates one. Wording is estimates only: no exact amounts or dates.
"""
import json

EM = ("Erasmus Mundus Joint Masters", "Fully or largely funded joint master's programmes run by several European universities; open to students of any nationality, including India.",
      "https://erasmus-plus.ec.europa.eu/opportunities/opportunities-for-individuals/students/erasmus-mundus-joint-masters")


def uni(country, url=None):
    return (f"University merit scholarships in {country}", "Most universities give partial tuition waivers or awards for strong grades; some cover living costs for top applicants. Ask each university what it offers to international applicants.", url)


S = {
 "canada": [("Vanier Canada Graduate Scholarships", "For doctoral students; competitive, paid over up to three years. Your university nominates you.", "https://vanier.gc.ca/en/home-accueil.html"),
            ("Lester B. Pearson International Scholarship (University of Toronto)", "Covers tuition and living costs for outstanding undergraduates; the school nominates candidates.", "https://future.utoronto.ca/pearson/"),
            ("Shastri Indo-Canadian Institute grants", "Fellowships and grants for Indian students and researchers in Canada.", "https://www.shastriinstitute.org/"),
            uni("Canada")],
 "united-kingdom": [("Chevening Scholarships", "UK government awards for a one-year master's; India is an eligible country. Usually covers tuition and living costs.", "https://www.chevening.org/scholarship/india/"),
            ("Commonwealth Scholarships", "Largely funded awards for master's and PhD study for citizens of Commonwealth countries, including India.", "https://cscuk.fcdo.gov.uk/"),
            ("GREAT Scholarships", "Partial awards offered by participating UK universities to Indian students for one-year postgraduate courses.", "https://study-uk.britishcouncil.org/scholarships-funding/great-scholarships"),
            uni("the UK")],
 "australia": [("Maitri Scholarships", "For Indian PhD students in STEM-related fields; your Australian university nominates you.", "https://www.dfat.gov.au/geo/india"),
            ("University scholarships", "Australian universities offer merit and international-student awards that reduce tuition for strong applicants.", "https://www.studyaustralia.gov.au/en/plan-your-move/scholarships-and-funding"),
            ("Research Training Program (RTP)", "Funds tuition and a stipend for research degrees at Australian universities; apply through the university.", None)],
 "germany": [("DAAD scholarships", "The German academic exchange service funds master's, doctoral and research stays for Indian students.", "https://www.daad.in/"),
            ("Deutschlandstipendium and university funds", "Some universities offer awards for good grades; most public universities charge little or no tuition.", None), EM],
 "united-states": [("Fulbright-Nehru Master's Fellowships", "Fully funded master's study in the US for Indian citizens with work experience; run by USIEF.", "https://www.usief.org.in/"),
            ("University merit aid and assistantships", "Many US universities give tuition awards, teaching or research assistantships, especially for master's and PhD students.", "https://educationusa.state.gov/your-5-steps-us-study/finance-your-studies"),
            ("Inlaks Shivdasani Foundation scholarships", "For Indian students going to leading universities in the US, the UK and Europe.", "https://www.inlaksfoundation.org/")],
 "ireland": [("Government of Ireland International Education Scholarship", "A one-year award for non-EEA students at an Irish institution, selected through the university.", "https://hea.ie/policy/international/government-of-ireland-international-education-scholarships/"),
            uni("Ireland")],
 "new-zealand": [("University scholarships", "New Zealand universities offer merit awards for postgraduate and undergraduate students from India.", "https://www.studywithnewzealand.govt.nz/"),
            ("Doctoral funding", "International PhD students pay domestic-level fees and often receive a university scholarship or stipend.", None)],
 "france": [("Eiffel Excellence Scholarship", "Funds master's and PhD study at French institutions; the university nominates candidates.", "https://www.campusfrance.org/en/eiffel-scholarship-program-of-excellence"),
            ("Charpak scholarships", "Campus France scholarships for Indian students, run with Indian partners.", "https://india.campusfrance.org/"), EM],
 "netherlands": [("Holland Scholarship", "A partial award for non-EEA bachelor's and master's students at participating Dutch institutions.", "https://www.studyinholland.nl/finances/scholarships"),
            ("University talent grants", "Dutch universities offer merit-based tuition grants for international master's students.", None), EM],
 "singapore": [("Singapore International Graduate Award (SINGA)", "PhD scholarship in science and engineering fields at Singapore institutions.", "https://www.a-star.edu.sg/Scholarships/for-graduate-studies/singapore-international-graduate-award-singa"),
            ("NUS and NTU scholarships", "Merit scholarships for undergraduate and graduate students, including international applicants.", None),
            ("Tuition Grant", "The government subsidises tuition for international students in return for working in Singapore after graduating.", "https://www.moe.gov.sg/")],
 "united-arab-emirates": [uni("the UAE"), ("Khalifa University and other university programmes", "Some UAE universities offer fully funded places for graduate research programmes.", None)],
 "italy": [("Invest Your Talent in Italy", "Italian government scholarships for non-EU students, open to Indian nationals.", "https://studyinitaly.esteri.it/en/"),
            ("Regional scholarships (DSU)", "Regional bodies give needs-based awards that cover tuition and sometimes housing and meals.", "https://www.universitaly.it/")],
 "sweden": [("Swedish Institute Scholarships for Global Professionals", "Fully funded master's study in Sweden for students from selected countries, including India.", "https://si.se/en/apply/scholarships/swedish-institute-scholarships-for-global-professionals/"),
            ("University scholarships", "KTH, Lund, Uppsala and other Swedish universities offer tuition waivers for strong international applicants.", "https://studyinsweden.se/scholarships/")],
 "spain": [EM, uni("Spain")],
 "finland": [("University scholarships", "Aalto, Helsinki, Tampere and other Finnish universities offer tuition waivers and living allowances to strong applicants.", "https://www.studyinfinland.fi/scholarships"), EM],
 "denmark": [("University scholarships", "Danish universities offer merit-based tuition waivers or grants for non-EU master's students.", "https://studyindenmark.dk/study-options/tuition-fees-scholarships"), EM],
 "norway": [("University scholarships", "Tuition applies for most non-EU students; scholarships for them are limited and differ by university.", "https://www.studyinnorway.no/"), EM],
 "switzerland": [("Swiss Government Excellence Scholarships", "For doctoral and postdoctoral research visits to Swiss universities.", "https://www.sbfi.admin.ch/sbfi/en/home/education/scholarships-and-grants/swiss-government-excellence-scholarships.html"),
            ("ETH Zurich Excellence Scholarship", "For outstanding master's students at ETH Zurich.", "https://ethz.ch/en/studies/financial/scholarships/ese.html")],
 "austria": [("OeAD scholarships", "The Austrian exchange service lists scholarships and grants for international students.", "https://oead.at/en/to-austria/scholarships-and-grants"), EM],
 "japan": [("MEXT (Japanese Government) Scholarship", "Funds tuition, a monthly allowance and travel for international students; applied for through the Japanese embassy or university.", "https://www.studyinjapan.go.jp/en/"),
            ("JASSO scholarships", "Monthly support for international students already studying in Japan.", "https://www.jasso.go.jp/en/")],
 "south-korea": [("Global Korea Scholarship (GKS)", "Korean government scholarship for international students, including tuition, a monthly allowance and language training.", "https://www.studyinkorea.go.kr/en/main.do"),
            uni("South Korea")],
 "malaysia": [("Malaysia International Scholarship", "A government award for postgraduate study; apply through the official portal.", "https://educationmalaysia.gov.my/"), uni("Malaysia")],
 "poland": [("NAWA scholarship programmes", "The Polish national agency funds study and research stays for international students.", "https://nawa.gov.pl/en"), EM, uni("Poland")],
 "hungary": [("Stipendium Hungaricum", "Fully funded Hungarian government scholarship covering tuition, a monthly stipend and housing support; Indian applicants apply through the national nominating body.", "https://stipendiumhungaricum.hu/")],
 "portugal": [EM, uni("Portugal")],
 "belgium": [("ARES and VLIR-UOS scholarships", "Belgian government development scholarships; check whether India is eligible this year.", "https://www.ares-ac.be/en"), EM],
 "russia": [("Russian Government Scholarship (quota)", "Funded places at Russian universities for foreign students, offered through the Russian House in India.", "https://education-in-russia.com/"), uni("Russia")],
 "georgia": [uni("Georgia")],
 "uzbekistan": [("Government and university scholarships", "Uzbekistan offers quota places and university awards for foreign students; ask the embassy or university.", None)],
 "kazakhstan": [("Government and university scholarships", "Kazakhstan offers some funded places to foreign students; ask the embassy or university.", None)],
 "kyrgyzstan": [("University scholarships", "Some universities give partial tuition awards to international students; check with each one.", None)],
 "philippines": [uni("the Philippines")],
 "china": [("Chinese Government Scholarship (CSC)", "Covers tuition, housing and a monthly stipend for international students.", "https://www.campuschina.org/"),
            ("Provincial and university scholarships", "Chinese provinces and universities run their own awards for international students.", None)],
 "turkey": [("Turkiye Burslari", "Fully funded Turkish government scholarship for undergraduate, master's and PhD study.", "https://turkiyeburslari.gov.tr/"), uni("Turkey")],
 "cyprus": [uni("Cyprus")],
 "malta": [uni("Malta"), EM],
 "lithuania": [("State and university scholarships", "Lithuania offers some funded places to foreign students; ask the embassy or university.", "https://studyinlithuania.lt/"), EM],
 "latvia": [("State and university scholarships", "Latvia offers some scholarships to international students; ask the university.", "https://www.studyinlatvia.lv/"), EM],
 "estonia": [("University scholarships", "Estonian universities award merit-based tuition waivers.", "https://studyinestonia.ee/"), EM],
 "czechia": [("Government and university scholarships", "Czechia offers merit awards and some government-funded places; check current eligibility.", None), EM],
 "greece": [uni("Greece", "https://studyingreece.edu.gr/"), EM],
 "croatia": [uni("Croatia"), EM],
 "bulgaria": [uni("Bulgaria"), EM],
 "romania": [("Romanian Government Scholarships", "Government-funded places for non-EU students; announced each year by the education ministry.", None), uni("Romania")],
 "armenia": [("State and university scholarships", "Some funded places for international students; ask the university or embassy.", None)],
 "hong-kong": [("Hong Kong PhD Fellowship Scheme", "Generous funding for doctoral students at Hong Kong universities.", "https://cerg1.ugc.edu.hk/hkpfs/"), uni("Hong Kong")],
 "taiwan": [("Taiwan Scholarship", "Government scholarship for international students covering tuition and a monthly allowance.", "https://taiwanscholarship.moe.gov.tw/"), uni("Taiwan")],
 "thailand": [uni("Thailand", "https://www.studyinthailand.org/")],
 "vietnam": [("University scholarships", "Vietnamese universities and the government offer a few funded places for foreign students; check with the university.", None)],
 "mauritius": [("Government and university scholarships", "Mauritius has limited funded places; ask the university.", None)],
 "south-africa": [("University scholarships", "South African universities offer merit awards and postgraduate funding; ask each university.", None)],
 "qatar": [("Education City scholarships", "Partner universities in Qatar Foundation Education City offer merit and need-based awards.", "https://www.qf.org.qa/education")],
 "oman": [uni("Oman")],
 "saudi-arabia": [("KAUST fellowships", "Fully funded graduate fellowships for international students at KAUST.", "https://www.kaust.edu.sa/en/study/financial-support"), uni("Saudi Arabia")],
 "luxembourg": [("University of Luxembourg grants", "Support for international master's and doctoral students.", None), EM],
 "slovakia": [("National Scholarship Programme of the Slovak Republic", "Funds study and research stays for international students.", "https://www.scholarships.sk/"), EM],
}

INTRO = ("Scholarships that students from India can look at for this country. Eligibility, amounts and deadlines change every year, so use the link on each one to check the current details.")

def q(s: str) -> str:
    return s.replace("'", "''")

rows = []
for slug, items in S.items():
    lst = [{"title": t, "subtitle": s, **({"url": u} if u else {})} for t, s, u in items]
    rows.append(f"('{slug}','{q(json.dumps(lst, ensure_ascii=False))}')")
print("create temp table sv(slug text, items jsonb);")
print("insert into sv values\n" + ",\n".join(rows) + ";")
print(f"""
update international_student i set scholarships=sv.items, scholarships_intro='{q(INTRO)}', status='published'
from sv join countries d on d.slug=sv.slug join countries h on h.slug='india'
where i.destination_country_id=d.id and i.home_country_id=h.id and i.subject_id is null;
insert into international_student(id, home_country_id, destination_country_id, subject_id, scholarships, scholarships_intro, status, is_reviewed)
select gen_random_uuid(), h.id, d.id, null, sv.items, '{q(INTRO)}', 'published', false
from sv join countries d on d.slug=sv.slug cross join countries h where h.slug='india'
and not exists (select 1 from international_student i where i.destination_country_id=d.id and i.home_country_id=h.id and i.subject_id is null);
select count(*) filter (where scholarships is not null and jsonb_array_length(scholarships)>0) from international_student;""")

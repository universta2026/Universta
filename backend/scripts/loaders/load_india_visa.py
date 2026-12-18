"""Loads reviewed-style visa overrides for students from India (international_student, all subjects).

Wording uses rough estimates and always links to the official page. Rows are created as published, is_reviewed=false.
    python load_india_visa.py | docker exec -i <postgres container> psql -U abroad -d abroad
Re-runnable: existing (destination, India, all-subject) rows get only visa_title/visa_body updated.
"""
import html

# slug: (title country label, [bullets], official url, link label)
D = {
 "ireland": ("Ireland", [
  "An offer from an Irish institution and, for most courses, an online application for an entry visa at the Irish Embassy's visa centre in India; you also register with immigration after arrival.",
  "Proof of funds for living costs of roughly EUR 10,000 a year, shown through clean bank statements, plus evidence that tuition is paid or can be paid.",
  "Biometrics and, for Indian applicants, closer checks on where the money comes from.",
  "Study permission usually allows about 20 hours of work a week in term time."],
  "https://www.irishimmigration.ie/coming-to-study-in-ireland/", "Irish immigration service"),
 "new-zealand": ("New Zealand", [
  "An offer of place, then a student visa application to Immigration New Zealand, usually online.",
  "Evidence that tuition for the first year is paid, plus living funds of roughly NZD 20,000 a year; money must be genuinely available to you.",
  "Police certificate, medical checks for longer stays, and proof of a return ticket or funds for one.",
  "India has a funds-transfer route that some applicants can use."],
  "https://www.immigration.govt.nz/visas/student-visa", "Immigration New Zealand"),
 "france": ("France", [
  "Most Indian applicants first register with Campus France India (the Etudes en France procedure) and attend an interview before applying at the French visa centre.",
  "A long-stay student visa for stays over 90 days. Show funds of roughly EUR 600 to 900 a month, plus accommodation proof and health insurance.",
  "Validate the visa online within a few months of arriving in France.",
  "Study visas usually allow part-time work of up to about 20 hours a week."],
  "https://india.campusfrance.org/", "Campus France India"),
 "netherlands": ("the Netherlands", [
  "Your university normally files the entry visa (MVV) and residence permit application with IND for you.",
  "You must show funds of roughly EUR 900 to 1,100 a month for living costs; the minimum is updated every year.",
  "Typical documents: passport, admission letter, proof of funds, and academic records. Processing often takes one to three months.",
  "An MVV is collected at the Dutch embassy or application centre before travel."],
  "https://ind.nl/en/study", "IND (Dutch Immigration Service)"),
 "singapore": ("Singapore", [
  "Your institution registers you on the ICA SOLAR system, then you complete the Student's Pass application online.",
  "Expect a processing time of around two to three weeks, a small application fee, and a medical examination.",
  "The in-principle approval letter lets you enter; you finish the formalities with ICA after arrival.",
  "Costs and conditions depend on the school and the course, so confirm with your institution."],
  "https://www.ica.gov.sg/reside/STP", "Immigration and Checkpoints Authority"),
 "united-arab-emirates": ("the UAE", [
  "Your university normally sponsors you and applies for an entry permit, which is later converted into a student residence visa.",
  "After arrival you complete a medical test, fingerprints and the Emirates ID.",
  "Common documents: passport, offer letter, school or degree certificates, bank statements and health insurance.",
  "Total visa-related costs are commonly estimated at a few thousand dirhams; ask your university for its exact figure."],
  "https://icp.gov.ae/en/", "Federal Authority for Identity and Citizenship"),
 "italy": ("Italy", [
  "Pre-enrol on the Universitaly portal; once your university approves it, apply for a type D study visa at the Italian mission or VFS in India.",
  "Some universities ask for a Declaration of Value or CIMEA certificate for your Indian qualifications.",
  "Show enough funds for living costs (several thousand euros a year, depending on your course), accommodation and health insurance.",
  "Visa slots and document lists differ between the Italian offices in India, so check the one that covers your city."],
  "https://www.universitaly.it/", "Universitaly"),
 "sweden": ("Sweden", [
  "Apply online for a residence permit for studies once you are admitted to a full-time programme.",
  "Show living funds of roughly SEK 10,000 to 11,000 a month for your whole stay; bank statements should be recent and the money must not be locked.",
  "Pay any required tuition and application fees, and hold health insurance where requested.",
  "Biometrics are given at a Swedish embassy or application centre."],
  "https://www.migrationsverket.se/en/you-want-to-apply/study.html", "Swedish Migration Agency"),
 "spain": ("Spain", [
  "A national student visa from the Spanish consulate or VFS in India, usually with your admission letter.",
  "Proof of funds (a monthly amount linked to a national income indicator), health insurance and a clean police certificate.",
  "Certificates are often required to be apostilled and translated. Allow several weeks."],
  "https://www.exteriores.gob.es/en/ServiciosAlCiudadano/Paginas/Visados.aspx", "Spanish Ministry of Foreign Affairs"),
 "finland": ("Finland", [
  "Apply online for a residence permit for studies once you hold an offer.",
  "Show funds of roughly EUR 800 a month, often a year at a time, plus health insurance.",
  "Visit a Finnish mission or service point for identification, and expect a few weeks of processing."],
  "https://migri.fi/en/studying-in-finland", "Finnish Immigration Service"),
 "denmark": ("Denmark", [
  "Apply online for a student residence permit after admission, and pay the application fee.",
  "Show funds of roughly DKK 6,000 to 7,500 a month, and prove that tuition is paid where it is charged.",
  "Give biometrics at an application centre in India."],
  "https://www.nyidanmark.dk/en-GB/You-want-to-apply/Study", "Danish Agency for International Recruitment"),
 "norway": ("Norway", [
  "Apply for a student residence permit online once you have an admission letter.",
  "Show funds of roughly NOK 150,000 to 160,000 a year, usually deposited in a Norwegian account, plus proof of housing.",
  "Processing can take several weeks, so apply early."],
  "https://www.udi.no/en/want-to-apply/studies/", "Norwegian Directorate of Immigration"),
 "switzerland": ("Switzerland", [
  "Apply for a student visa at the Swiss representation in India with your admission letter.",
  "Show funds that cover living costs, commonly around CHF 21,000 a year, plus health insurance.",
  "Cantonal authorities approve the permit, so processing can take a couple of months."],
  "https://www.sem.admin.ch/sem/en/home/themen/einreise.html", "State Secretariat for Migration"),
 "austria": ("Austria", [
  "Apply for a residence permit for study at the Austrian embassy or consulate in India.",
  "Show living funds of roughly EUR 1,000 to 1,200 a month, an admission letter and accommodation proof.",
  "Health insurance is required, and processing can take a couple of months."],
  "https://www.migration.gv.at/en/types-of-immigration/permanent-immigration/", "Austrian migration portal"),
 "japan": ("Japan", [
  "A Certificate of Eligibility is usually obtained through your school, then you apply for a student visa at the Japanese embassy or consulate in India.",
  "Prepare bank statements or a sponsor letter showing you can pay for tuition and living costs for the first year.",
  "Language proof for your course (Japanese or English) may be needed."],
  "https://www.studyinjapan.go.jp/en/", "Study in Japan"),
 "south-korea": ("South Korea", [
  "A D-2 student visa from the Korean embassy or consulate in India, using your admission letter.",
  "Show a bank balance of roughly USD 10,000 to 20,000, depending on your university, and pay your first-term tuition.",
  "A medical or health document and criminal record check may be requested."],
  "https://www.studyinkorea.go.kr/en/main.do", "Study in Korea"),
 "malaysia": ("Malaysia", [
  "Your institution applies for an approval letter, then you apply for a student pass and visa.",
  "A medical check, passport and academic documents are needed, plus proof of funds for the first year.",
  "Costs vary by institution; confirm with your university."],
  "https://educationmalaysia.gov.my/", "EMGS (Education Malaysia Global Services)"),
 "poland": ("Poland", [
  "A national visa for study from a Polish consulate or visa centre in India, with your admission letter.",
  "Show funds for living costs of roughly PLN 2,000 to 3,000 a month, plus health insurance.",
  "Documents often need translation; apply well before your course starts."],
  "https://study.gov.pl/", "Study in Poland"),
 "hungary": ("Hungary", [
  "Apply for a student residence permit through the Hungarian embassy or visa centre in India, after admission.",
  "Hungarian universities often give support letters for the application; check with yours.",
  "Show funds for living costs, accommodation proof and health insurance."],
  "https://studyinhungary.hu/", "Study in Hungary"),
 "portugal": ("Portugal", [
  "A national study visa from the Portuguese consulate or its centre in India after admission.",
  "Show funds of roughly the national minimum wage per month, plus accommodation and health insurance.",
  "A criminal record check is requested; allow a few weeks."],
  "https://vistos.mne.gov.pt/en/", "Portuguese visa portal"),
 "belgium": ("Belgium", [
  "A long-stay student visa (type D) from the Belgian embassy or visa centre in India, after admission.",
  "Show funds of roughly EUR 800 to 1,000 a month for living costs, plus health insurance and a clean police certificate.",
  "Some programmes need an academic equivalence check or an additional interview."],
  "https://dofi.ibz.be/en/themes/students", "Belgian Immigration Office"),
 "russia": ("Russia", [
  "Your university requests an official invitation letter, then you apply for a study visa at the Russian embassy or visa centre in India.",
  "An HIV test and medical certificate are usually required, plus passport, admission documents and photos.",
  "Tuition is paid directly to the university; living costs are generally lower than in Western Europe.",
  "Check that your university and course are recognised in India if you plan to return to work or practise there."],
  "https://www.mid.ru/en/", "Russian Ministry of Foreign Affairs"),
 "georgia": ("Georgia", [
  "Apply for a student visa with your admission letter, then obtain a residence permit after arrival.",
  "Show funds for living costs and tuition, accommodation details and health insurance.",
  "Many Indian students go for medical programmes; confirm recognition of your course in India before paying."],
  "https://www.geoconsul.gov.ge/en", "Georgia consular services"),
 "uzbekistan": ("Uzbekistan", [
  "Your university sends an invitation, then you apply for a student visa and register on arrival.",
  "A medical certificate, passport and admission documents are normally needed.",
  "Fees and procedures differ by university, so confirm with the institution."],
  "https://e-visa.gov.uz/", "Uzbekistan e-visa portal"),
 "kazakhstan": ("Kazakhstan", [
  "Your university helps with an invitation and a study visa, then you register with migration authorities on arrival.",
  "A medical certificate and academic documents are normally required.",
  "Living costs are generally modest; confirm tuition and visa costs with the university."],
  "https://www.gov.kz/", "Kazakhstan government portal"),
 "kyrgyzstan": ("Kyrgyzstan", [
  "A university invitation letter is used to obtain a student visa, followed by registration after arrival.",
  "Medical tests and academic documents are normally needed.",
  "Check that your course is recognised in India if you plan to practise there after graduating."],
  "https://www.mfa.gov.kg/en", "Ministry of Foreign Affairs"),
 "philippines": ("the Philippines", [
  "A 9(f) student visa is applied for through your school, with documents from the Bureau of Immigration.",
  "A Special Study Permit may be required for short courses, and an Alien Certificate of Registration card after arrival.",
  "Medical and police clearance are normally required, plus proof of funds for tuition and living costs.",
  "If you study medicine, confirm the course is recognised in India before applying."],
  "https://immigration.gov.ph/", "Bureau of Immigration"),
 "china": ("China", [
  "Apply for an X1 study visa (over 180 days) or X2 (short) at a Chinese visa centre in India.",
  "You need your admission notice and the JW201 or JW202 form from the university, plus a physical examination record.",
  "Convert the visa into a residence permit within 30 days of arrival.",
  "If you plan to practise medicine in India, check the course is recognised first."],
  "https://www.visaforchina.cn/", "Chinese Visa Application Service Center"),
 "turkey": ("Turkey", [
  "Apply for a student visa with your acceptance letter, then get a student residence permit after arrival.",
  "Show funds for living costs and tuition, health insurance and accommodation details.",
  "Admissions are often by the university or the Turkiye Burslari scholarship programme."],
  "https://www.mfa.gov.tr/", "Turkish Ministry of Foreign Affairs"),
 "cyprus": ("Cyprus", [
  "A student visa and, after arrival, a temporary residence permit, using your admission letter.",
  "Show funds and accommodation details, health insurance and a clean police certificate.",
  "Rules differ between the Republic of Cyprus and the north of the island; make sure you check the right authority."],
  "https://www.moi.gov.cy/moi/crmd/crmd.nsf/home_en/home_en", "Civil Registry and Migration Department"),
 "malta": ("Malta", [
  "Apply for a national study visa after admission, then a residence card.",
  "Show proof of funds, health insurance and accommodation; some schools ask for a bank statement of a few thousand euros.",
  "A police clearance certificate is usually required."],
  "https://identitymalta.com/", "Identity Malta"),
 "lithuania": ("Lithuania", [
  "Apply for a national visa for study, then a temporary residence permit after arrival.",
  "Show living funds of a few hundred euros a month, health insurance and a police certificate.",
  "Universities often help new students with the paperwork."],
  "https://www.migracija.lt/en", "Lithuanian Migration Department"),
 "latvia": ("Latvia", [
  "Apply for a national study visa and a residence permit with your admission letter.",
  "Show funds for living costs, health insurance and accommodation.",
  "Allow time for document translation and apostille."],
  "https://www.pmlp.gov.lv/en", "Office of Citizenship and Migration Affairs"),
 "estonia": ("Estonia", [
  "Apply for a temporary residence permit for study after admission.",
  "Show monthly funds of a few hundred euros, plus health insurance.",
  "Some universities help with the application. The first permit is usually for the length of study."],
  "https://www.workinestonia.com/", "Estonia official site"),
 "czechia": ("Czechia", [
  "Apply for a long-stay visa for study at the Czech embassy or visa centre in India.",
  "Show funds for the first year, accommodation proof and health insurance.",
  "Some programmes need your documents translated and legalised."],
  "https://www.mzv.cz/jnp/en/information_for_aliens/index.html", "Czech Ministry of Foreign Affairs"),
 "greece": ("Greece", [
  "A national student visa from the Greek embassy or visa centre in India, then a residence permit after arrival.",
  "Show funds for living costs, insurance and accommodation.",
  "Admission paperwork may require translated and apostilled certificates."],
  "https://www.mfa.gr/en/", "Greek Ministry of Foreign Affairs"),
 "croatia": ("Croatia", [
  "Apply for a temporary stay permit for study with your admission letter.",
  "Show funds for living costs, accommodation and health insurance.",
  "Check with the Croatian embassy or visa centre for the documents needed in India."],
  "https://mup.gov.hr/aliens-281621/281621", "Croatian Ministry of the Interior"),
 "bulgaria": ("Bulgaria", [
  "A long-stay student visa with your admission letter, then a residence permit.",
  "Show funds, accommodation and health insurance.",
  "Many Indian students go for medicine; confirm recognition of the course in India before applying."],
  "https://www.mfa.bg/en", "Bulgarian Ministry of Foreign Affairs"),
 "romania": ("Romania", [
  "First obtain a letter of acceptance for study, then apply for a long-stay study visa at the Romanian embassy or visa centre.",
  "Show funds, accommodation and health insurance.",
  "Medicine is popular with Indian students; confirm recognition of the course in India before paying."],
  "https://www.mae.ro/en", "Romanian Ministry of Foreign Affairs"),
 "armenia": ("Armenia", [
  "Apply for a study visa or residence permit using your admission letter.",
  "Show funds for living costs and a medical certificate.",
  "Confirm recognition of the course in India if you plan to return and practise."],
  "https://www.mfa.am/en/", "Armenian Ministry of Foreign Affairs"),
 "hong-kong": ("Hong Kong", [
  "Your university sponsors the student visa, which you apply for through the Immigration Department.",
  "Show proof of funds for tuition and living costs, and your admission letter.",
  "Student visas allow limited part-time work."],
  "https://www.immd.gov.hk/eng/services/visas/study.html", "Hong Kong Immigration Department"),
 "taiwan": ("Taiwan", [
  "Apply for a resident visa for study at a Taiwan representative office in India after admission.",
  "Show funds, an admission letter, and medical or police records.",
  "Scholarships for international students are common."],
  "https://studyintaiwan.immigration.gov.tw/", "Study in Taiwan"),
 "thailand": ("Thailand", [
  "Apply for a Non-Immigrant ED visa with your admission letter from the Thai embassy or visa centre.",
  "Show funds for living costs and tuition, plus a medical certificate if asked.",
  "Report to immigration after arrival as the visa requires."],
  "https://www.thaievisa.go.th/", "Thailand e-visa"),
 "vietnam": ("Vietnam", [
  "Your school provides an invitation or admission letter; apply for a study visa and temporary residence card.",
  "A health certificate and passport are normally required.",
  "Fees depend on the school; confirm with your institution."],
  "https://evisa.gov.vn/", "Vietnam e-visa portal"),
 "mauritius": ("Mauritius", [
  "Your institution helps you apply for a student permit through the Passport and Immigration Office.",
  "Show funds, admission letter and a police certificate.",
  "Check the permit conditions on work and duration."],
  "https://passport.govmu.org/", "Passport and Immigration Office"),
 "south-africa": ("South Africa", [
  "Apply for a study visa at a South African mission or VFS centre in India with your acceptance letter.",
  "Show funds, medical cover from a registered South African scheme, and a police clearance certificate.",
  "A radiology report or medical certificate may also be asked for."],
  "https://www.dha.gov.za/", "Department of Home Affairs"),
 "qatar": ("Qatar", [
  "Your university sponsors a student visa or residence permit.",
  "A medical test and passport documents are needed.",
  "Costs are usually handled through the university; ask them for details."],
  "https://portal.moi.gov.qa/", "Ministry of Interior"),
 "oman": ("Oman", [
  "A student visa through your university, then a residence permit and health check.",
  "Show admission letter, passport and funds.",
  "Visa details are mostly handled by the institution."],
  "https://www.rop.gov.om/", "Royal Oman Police"),
 "saudi-arabia": ("Saudi Arabia", [
  "A student visa arranged through your university or scholarship programme.",
  "A medical test and Iqama residence ID are required after arrival.",
  "Check the university's international admissions office for steps."],
  "https://visa.mofa.gov.sa/", "Saudi unified visa platform"),
 "luxembourg": ("Luxembourg", [
  "Apply for a temporary authorisation to stay in Luxembourg before travelling, then a residence permit after arrival.",
  "Show funds of roughly EUR 1,000 a month for living costs, health insurance and accommodation.",
  "The university can advise on the application steps."],
  "https://guichet.public.lu/en/citoyens/immigration.html", "Luxembourg government portal"),
 "slovakia": ("Slovakia", [
  "A national visa for study, then a temporary residence permit after arrival.",
  "Show funds for living costs, accommodation and health insurance.",
  "Documents may need translation into Slovak."],
  "https://www.mzv.sk/", "Slovak Ministry of Foreign Affairs"),
}

def esc(s: str) -> str:
    return s.replace("'", "''")

rows = []
for slug, (label, bullets, url, link) in D.items():
    lis = "".join(f"<li>{html.escape(b, quote=False)}</li>" for b in bullets)
    body = (f"<p>Students from India need a visa or permit to study in {html.escape(label, quote=False)}. "
            f"The usual steps and rough amounts are below.</p><ul>{lis}</ul>"
            f'<p>Rules, fees and amounts change often. <a href="{url}" rel="noopener">Check the latest on the official site: {html.escape(link, quote=False)}</a> before you apply.</p>')
    title = f"Student visa for {label} from India"
    rows.append(f"('{slug}','{esc(title)}','{esc(body)}')")

print("create temp table v(slug text, t text, b text);")
print("insert into v values\n" + ",\n".join(rows) + ";")
print("""
update international_student i set visa_title=v.t, visa_body=v.b, status='published'
from v join countries d on d.slug=v.slug join countries h on h.slug='india'
where i.destination_country_id=d.id and i.home_country_id=h.id and i.subject_id is null;
insert into international_student(id, home_country_id, destination_country_id, subject_id, visa_title, visa_body, status, is_reviewed)
select gen_random_uuid(), h.id, d.id, null, v.t, v.b, 'published', false
from v join countries d on d.slug=v.slug cross join countries h where h.slug='india'
and not exists (select 1 from international_student i where i.destination_country_id=d.id and i.home_country_id=h.id and i.subject_id is null);
select count(*) from international_student where visa_body is not null;""")

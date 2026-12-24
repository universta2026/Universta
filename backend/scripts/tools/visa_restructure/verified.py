# Facts checked on official pages (government, immigration authority, embassy / consulate). One entry per fact:
# field: (value, note, source URL, exact quote from the page). A fact goes in ONLY when the page states it; nothing is
# filled from memory, agencies or aggregators. Pages that could not be read (HTTP 403 / bot checks) are listed in BLOCKED.
# Guide fields: visa_name, code, validity, fee, processing, funds, work, interview, biometrics, health_cover, english,
# post_study, portal, can_do_study, can_do_stay, can_do_work, can_do_family. List fields (appended): eligibility,
# work_rules, post_study_options (value = (name, duration, note)), types (value = (name, code, for, validity)).
CHECKED_ON = "2026-12-24"

V = {
    "netherlands": {
        "visa_name": ("Student residence permit for university or higher professional education", None,
                      "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                      "The residence permit is type I, temporary regular residence permit."),
        "validity": ("Length of your study plus 3 months, up to 5 years", None,
                     "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                     "The residence permit for study is valid for 3 months longer than the duration of your study."),
        "fee": ("EUR 254", "Paid through your educational institution",
                "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                "The application costs €254,00."),
        "processing": ("Within 60 days", "IND decision period; can be extended",
                       "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                       "The IND must take a decision within 60 days."),
        "funds": ("EUR 1,130.77 a month", "University or HBO study amount for 2026",
                  "https://ind.nl/en/required-amounts-income-requirements",
                  "These amounts are valid from 1 January 2026 up to and including 31 December 2026."),
        "work": ("16 hours a week", "Or full time in June, July and August; the employer needs a TWV",
                 "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                 "If you want to work, then you must choose: up to 16 hours a week; or fulltime during the months of June, July and August."),
        "portal": ("Your educational institution applies for you", "MVV entry visa needed",
                   "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                   "Only this educational institution can apply for a residence permit for you."),
        "can_do_study": ("Study at a university or university of applied sciences that is a recognised sponsor", None,
                         "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                         "Only this educational institution can apply for a residence permit for you."),
        "can_do_stay": ("Length of your study plus 3 months, up to 5 years", None,
                        "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                        "The residence permit for study is valid for 3 months longer than the duration of your study."),
        "can_do_work": ("Up to 16 hours a week, or full time in June to August", None,
                        "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                        "up to 16 hours a week; or fulltime during the months of June, July and August."),
        "can_do_family": ("Your institution can apply for family members; they may not work", None,
                          "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                          "Your family member is not allowed to work in the Netherlands."),
        "post_study_options": (("Residence permit to look for a job after study (orientation year)", "", "Apply for a different permit once you finish your studies"), None,
                               "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                               "Have you completed your studies? Then you can apply for a different residence permit to:"),
        "post_study": ("Orientation year (search year)", None,
                       "https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education",
                       "Have you completed your studies? Then you can apply for a different residence permit to:"),
    },
    "sweden": {
        "visa_name": ("Residence permit for higher education", None,
                      "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                      "residence permit for higher education in the form of first- or second-cycle studies"),
        "validity": ("1 or 2 years at a time", "Depends on the institution; never longer than your studies",
                     "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                     "You can be granted a residence permit for a maximum of one or two years, depending on which higher education institution"),
        "fee": ("SEK 1,500", "Adults; SEK 750 under 18; paid when you apply, not refunded",
                "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html", "Adults: SEK 1,500"),
        "processing": ("75% within 3 months", "Of recently decided cases; no fixed time",
                       "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                       "75% of recently decided cases have been decided within:3 months"),
        "funds": ("SEK 10,656 a month", "For applications made in 2026; more for a spouse and children",
                  "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                  "at least SEK 10,656 per month, if you applied in 2026"),
        "work": ("15 hours a week", "Bachelor's and master's students, permits granted from 11 June 2026",
                 "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                 "you may work a maximum of 15 hours per week in Sweden. This applies if your residence permit was granted on or after 11 June 2026."),
        "interview": ("May be asked", "At an embassy or consulate, or by video link",
                      "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                      "You may need to present your passport or be interviewed at an embassy"),
        "biometrics": ("Fingerprints and photo", "For the residence permit card, if you need a visa to enter Sweden",
                       "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                       "You need a visa to enter Sweden and must provide fingerprints and be photographed for your residence permit card."),
        "health_cover": ("Comprehensive health insurance for studies under 1 year", "Studies of 1 year or more: you are registered in the population register",
                         "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                         "If you have been admitted to studies that will last less than a year, you need comprehensive health insurance."),
        "portal": ("Migration Agency e-service", "Or a paper application at a Swedish embassy or consulate",
                   "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                   "You must submit your application at a Swedish embassy or consulate-general in the country where you live."),
        "can_do_study": ("Study a first- or second-cycle programme at a higher education institution", None,
                         "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                         "residence permit for higher education in the form of first- or second-cycle studies"),
        "can_do_stay": ("1 or 2 years at a time, never longer than your studies", None,
                        "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                        "You can be granted a residence permit for a maximum of one or two years"),
        "can_do_work": ("Up to 15 hours a week (permits granted from 11 June 2026)", None,
                        "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                        "you may work a maximum of 15 hours per week in Sweden."),
        "can_do_family": ("Spouse, partner and children under 18 can apply", "You and your spouse must both be over 21",
                          "https://www.migrationsverket.se/en/you-want-to-apply/study/higher-education.html",
                          "“Family members” are considered to include spouses, registered partners, cohabiting partners, and children under the age of 18."),
    },
    "spain": {
        "visa_name": ("Study visa", "Also applies for a study stay permit",
                      "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                      "This visa is intended for stays exceeding 90 days in case of studies"),
        "validity": ("Whole stay up to 6 months; 1 year for longer stays", None,
                     "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                     "If the study stay exceeds 6 months, the visa will be valid for 1 year"),
        "processing": ("1 month", "Legal decision period from the day after you apply; can be extended",
                       "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                       "The legal period for reaching a decision is of 1 month from the day after the application submission date"),
        "funds": ("EUR 600 a month", "Minimum for the applicant in 2026",
                  "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                  "In 2026, the minimum amount for the applicant is 600 euros per month"),
        "interview": ("May be asked", "The consulate may call you for a personal interview",
                      "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                      "may also ask the applicant to come in for a personal interview"),
        "health_cover": ("Public or private health insurance from an insurer authorised in Spain", "Must cover all risks of Spain's public health system",
                         "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                         "The insurance policy must cover all the risks insured by Spain's public health system."),
        "portal": ("BLS visa application centre, by appointment", "Apply at least 2 months before the programme starts",
                   "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                   "Applications must be submitted at any BLS VAC with prior appointment"),
        "eligibility": ("Apply at least 2 months before your programme starts", None,
                        "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                        "Visa applications must be submitted, at least, 2 months, before the beginning of the program"),
        "eligibility+": ("Stays over 6 months: apply for a TIE card within 1 month of entry", None,
                         "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx",
                         "students must apply for a Foreigner Identity Card (TIE) within a period of 1 month from their entry into Spain"),
    },
    "italy": {
        "processing": ("Up to 90 days", "Long-term (D) visa applications; longer if a notice of refusal is issued",
                       "https://consmumbai.esteri.it/en/servizi-consolari-e-visti/servizi-per-il-cittadino-straniero/study-in-italy/",
                       "processing time of long-term visa applications (D type) can take up to 90 days"),
        "interview": ("Mandatory video interview", "When you submit your visa application (Mumbai consulate)",
                      "https://consmumbai.esteri.it/en/servizi-consolari-e-visti/servizi-per-il-cittadino-straniero/study-in-italy/",
                      "all students will be required to attend a mandatory video interview upon submitting their visa application"),
        "portal": ("Universitaly pre-enrolment, then VFS", "VFS Mumbai (Mahalaxmi) or Cochin for the Mumbai consulate area",
                   "https://consmumbai.esteri.it/en/servizi-consolari-e-visti/servizi-per-il-cittadino-straniero/study-in-italy/",
                   "can submit their visa application at one of the two VFS centers: Mumbai (Mahalaxmi) and Cochin"),
        "types": (("D visa (study)", "D", "Courses longer than 90 days", ""), None,
                  "https://consmumbai.esteri.it/en/servizi-consolari-e-visti/servizi-per-il-cittadino-straniero/study-in-italy/",
                  "apply for a D-VISA, in case the duration of your course exceeds 90 days"),
    },
}

# Official pages that refused automated reading: nothing was filled from them.
BLOCKED = {
    "japan": ["https://www.mofa.go.jp/j_info/visit/visa/long/visa6.html (403)", "https://www.in.emb-japan.go.jp/long_term%20visas.html (403)",
              "https://www.moj.go.jp/isa/ (403)"],
    "italy": ["https://www.esteri.it/en/servizi-opportunita/ingressosoggiornoinitalia/ (bot check)"],
    "spain": ["https://www.inclusion.gob.es/web/migraciones/estancia-por-estudios (403)", "Embassy consular fees page (503/504)"],
}


# ---- top-40 batch 1 (checked 2026-12-24) ----------------------------------------------------------------------------
def F(value, note, url, quote):
    return (value, note, url, quote)


DK = "https://www.nyidanmark.dk/en-GB/You-want-to-apply/Study/Higher-education"
NO = "https://www.udi.no/en/want-to-apply/studies/studietillatelse/"
MY_IMI = "https://www.imi.gov.my/index.php/en/main-services/pass/student-pass/"
MY_FAQ = "https://educationmalaysia.gov.my/get-in-touch/faq"
AE = "https://www.gdrfad.gov.ae/en/services/f52024e0-b812-11ed-5210-4cd98f768936"
PL = "https://study.gov.pl/visa-application"
SG = "https://www.ica.gov.sg/information-and-e-services/long-term-visit-and-study/student-s-pass/student's-pass-application-renewal/institutes-of-higher-learning"
SG2 = "https://www.ica.gov.sg/information-and-e-services/long-term-visit-and-study/student-s-pass/completion-of-formalities-and-issuance-of-student's-pass"
SUMMARY = " [page reader gave a summary of the page, not its exact words]"

V.update({
    "denmark": {
        "fee": F("DKK 3,060", "Pay with your case order ID before you apply", DK, "Processing fee DKK 3,060,-"),
        "processing": F("2 months", "Up to 3 months if more information is needed", DK, "Normal processing time 2 months"),
        "funds": F("DKK 7,426 a month", "2026 level, for up to 12 months (max DKK 89,112)", DK,
                   "You have sufficient funds, if your disposable amount corresponds to DKK 7,426 (2026 level) per month."),
        "work": F("90 hours a month", "September to May; full time June to August (state-approved programmes)", DK,
                  "90 hours per month during the normal period of study from September to May"),
        "biometrics": F("Required", "Within 14 days of an online application, at a Danish mission or SIRI office", DK,
                        "When you apply for a residence permit, you must have your biometric features recorded."),
        "english": F("Language of instruction", "You must speak and understand it well enough to take part in courses", DK,
                     "You must be able to speak and understand the language of instruction"),
        "validity": F("The period stated on your permit", "Up to the nominal length of your programme", DK,
                      "A residence permit allows you to reside and study in Denmark for the period of time your permit is valid."),
        "portal": F("Online form ST1, after paying the fee", "Your institution fills in part 1", DK,
                    "If you apply online, you must choose the application ST1 below."),
        "post_study": F("Job seeking permit", None, DK,
                        "you will generally be granted a 6-month or 1-year job seeking permit together with your residence permit."),
        "post_study_options": F(("Job seeking permit", "6 months or 1 year", "Bachelor's and master's (applications from 1 October 2026); 3 years after a PhD"), None, DK,
                                "you will generally be granted a 6-month or 1-year job seeking permit together with your residence permit."),
        "work_rules": F("Up to 90 hours a month from September to May", None, DK, "90 hours per month during the normal period of study from September to May"),
        "work_rules+": F("Full time in June, July and August", None, DK, "90 hours per month during the normal period of study from September to May"),
        "work_rules++": F("No work right for non-state-approved programmes applied for from 2 May 2025", None, DK,
                          "Non-state-approved programmes: no work right if applied for on or after 2 May 2025" + SUMMARY),
        "eligibility": F("Admission to a higher education programme in Denmark before you apply", None, DK, "Who can receive a residence permit as a student?"),
    },
    "norway": {
        "visa_name": F("Study permit", None, NO, "If you wish to study or go to school in Norway for more than three months, you must apply for a study permit."),
        "fee": F("NOK 5,400", "Applicants over 18, also renewals", "https://www.udi.no/en/word-definitions/fees/",
                 "Study permit for applicants over the age of 18 (also renewals) NOK 5 400"),
        "funds": F("NOK 170,368 a year", "At least NOK 15,488 a month", NO,
                   "This means at least NOK 15 488 per month, or NOK 170 368 per year for the entire academic year."),
        "work": F("20 hours a week", "While studying; full time in holidays", NO,
                  "you will also be able to work for up to 20 hours a week while you are studying and full-time during holidays."),
        "biometrics": F("Photo and fingerprints", "Taken at the police station for your residence card",
                        "https://www.udi.no/en/answer-pages/answers-study-permits/",
                        "At the police station, the police will take a photo of you and register your fingerprints."),
        "work_rules": F("Up to 20 hours a week while studying", None, NO, "you will also be able to work for up to 20 hours a week while you are studying"),
        "work_rules+": F("Full time during holidays", None, NO, "and full-time during holidays."),
    },
    "malaysia": {
        "visa_name": F("Student Pass", None, MY_IMI, "The Student Pass facility is granted to non-citizen students aged three (3) years and above"),
        "validity": F("Up to 1 year at a time", "The eVAL approval letter is valid for 6 months", MY_FAQ,
                      "The Student Pass is usually issued with a validity of up to one (1) year at a time."),
        "fee": F("RM 60", "Student Pass; the visa fee varies by nationality", MY_IMI, "Student Pass – RM60.00"),
        "processing": F("14 working days", "EMGS client charter, complete applications", MY_FAQ, "The client charter is 14 working days for a complete application."),
        "work": F("20 hours a week", "At approved places, with Immigration approval; official pages differ on term time vs breaks", MY_IMI,
                  "Student Pass holders are allowed to work part-time during their study period, limited to 20 hours per week"),
        "health_cover": F("Health insurance recognised in Malaysia", "At least 12 months of cover", MY_IMI,
                          "Health Insurance Policy recognized in Malaysia with a coverage period of at least 12 months."),
        "portal": F("EMGS portal or STARS (through the institution)", "You must be outside Malaysia when you apply", MY_IMI,
                    "Applications may be submitted online by institutions or students via the STARS system or EMGS portal"),
        "post_study": F("Graduate Pass", None, MY_FAQ, "The Graduate Pass is a Long-Term Visit Pass that allows international students to stay"),
        "post_study_options": F(("Graduate Pass", "Up to 1 year", "India is on the list of eligible nationalities"), None, MY_FAQ,
                                "The Graduate Pass is a Long-Term Visit Pass that allows international students to stay"),
        "eligibility": F("Apply from outside Malaysia", None, MY_IMI, "Applicants MUST BE OUTSIDE MALAYSIA at the time of application submission."),
        "eligibility+": F("Post-arrival medical examination within 7 days of arrival", None, MY_IMI, "Post-Arrival Medical Examination within 7 days" + SUMMARY),
    },
    "united-arab-emirates": {
        "visa_name": F("Student residence permit", None, AE, "Issuing a residency permit to a student"),
        "fee": F("AED 200", "Residence permit fee (Dubai); AED 500 extra if issued inside the country, plus small service fees", AE, "Residence permit fee: AED200"),
        "processing": F("48 hours", "Expected completion time (Dubai GDRFA)", AE, "48.0 Hour(s)"),
        "biometrics": F("Medical examination required", "Approved by the authorities", AE, "A decent medical examination approved by the concerned authorities."),
        "health_cover": F("Health insurance required", None, AE, "Health insurance."),
        "portal": F("Your institution sponsors you", "UAE PASS / smart channels, Amer or Customer Happiness centres (Dubai)", AE,
                    "the educational institution serves as the student's host and guarantor"),
        "eligibility": F("A licensed institution approved by the Ministry of Education or the emirate authority acts as your sponsor", None, AE,
                         "the educational institution serves as the student's host and guarantor"),
    },
    "poland": {
        "visa_name": F("National visa (type D)", None, PL, "a long-stay national visa allowing you to stay in Poland for the period authorised by the visa"),
        "code": F("D", None, PL, "a long-stay national visa"),
        "validity": F("Up to 1 year", "Then a temporary residence permit, usually 15 months for first-year students", PL, "with a maximum validity of one year"),
        "processing": F("Up to 15 days", "Visa application review", PL, "It should take up to 15 days for it to be reviewed."),
        "health_cover": F("Health insurance required", "For the visa and the residence permit", PL,
                          "documents, including application form, travel document (passport), biometric photo, health insurance"),
        "portal": F("e-Konsulat appointment at a Polish consulate", "Residence permits through the MOS portal since 27 April 2026", PL,
                    "In most cases, you will have to register through the website"),
        "types": F(("Temporary residence permit for study", "", "Apply in Poland through the MOS portal", "Usually 15 months at first"), None, PL,
                   "must be submitted electronically through the MOS portal"),
        "eligibility": F("Sufficient means to support yourself", None, PL, "sufficient means to support yourself"),
    },
    "singapore": {
        "visa_name": F("Student's Pass", None, SG, "Apply for or renew a Student's Pass to pursue full-time studies at an approved Institute of Higher Learning in Singapore." + SUMMARY),
        "fee": F("SGD 45", "Non-refundable processing fee; SGD 60 issuance, SGD 30 multiple-journey visa if needed", SG,
                 "You must pay a non-refundable S$45 processing fee." + SUMMARY),
        "processing": F("Within 1 week", "2 weeks if you need a visa", SG, "Within 1 week (Within 2 weeks if Visa is required)." + SUMMARY),
        "biometrics": F("Biometric enrolment in person", "When you complete formalities", SG2, "You must complete your formalities and enrol your biometrics in person." + SUMMARY),
        "portal": F("ICA online application", "Apply 2 to 3 months before the course starts", SG, "2 to 3 months before the course begins" + SUMMARY),
    },
    "switzerland": {
        "processing": F("About 8 to 12 weeks", "Total, national D visa (Swiss representation in Canada page)",
                        "https://www.schweiz-kanada.eda.admin.ch/en/documents-national-visa", "The total processing time is approximately 8-12 weeks."),
    },
})
BLOCKED.update({
    "finland": ["https://migri.fi/en/residence-permit-application-for-studies (403)", "https://migri.fi/en/processing-times (403)", "https://migri.fi/en/fees (403)"],
    "switzerland": ["https://www.sem.admin.ch (404)", "Embassy of Switzerland in India visa page (redirected to the homepage)"],
    "poland": ["https://www.gov.pl/web/india (connection refused)"],
})


# ---- top-40 batch 2 (checked 2026-12-24) ----------------------------------------------------------------------------
AT = "https://oead.at/en/to-austria/entry-and-residence/residence-permit-student-no-mobility-programme"  # OeAD, Austria's federal agency for education
HU = "https://oif.gov.hu/tanulmanyi-cel"
HU_FEES = "https://oif.gov.hu/eljarasi-dijak"
TR_HU = " [Hungarian page; English value is a translation]"
CZ = "https://mzv.gov.cz/jnp/en/information_for_aliens/long_stay_visa/study_long_term.html"
EE = "https://www.politsei.ee/en/instructions/residence-permit-for-study"
EE_D = "https://vm.ee/en/consular-visa-and-travel-information/visa-information/application-long-stay-d-visa"
PT_FEES = "https://vistos.mne.gov.pt/en/national-visas/general-information/fees"
PT_TYPES = "https://vistos.mne.gov.pt/en/national-visas/general-information/type-of-visa"
PT_DOCS = "https://vistos.mne.gov.pt/en/national-visas/necessary-documentation/temporary-stay"
BE = "https://india.diplomatie.belgium.be/en/travel-belgium/visa-belgium"

V.update({
    "austria": {
        "visa_name": F("Residence Permit – Student", "Aufenthaltsbewilligung – Student", AT,
                       "The \"Residence Permit – Student\" is intended for nationals of third countries who have been admitted to study at a higher education institution in Austria."),
        "validity": F("12 months", "Renewable; shorter if your passport expires earlier", AT,
                      "If all requirements are met, the \"Residence Permit – Student\" will be issued for a period of 12 months."),
        "fee": F("EUR 218", "Application fee, not refunded if refused or withdrawn", AT, "For applications one application fee of EUR 218 applies."),
        "processing": F("90 days", "Once all documents are in; plus 90 days if more are needed", AT, "The decision period for the \"Residence Permit-Student\" is 90 days"),
        "funds": F("EUR 722.58 a month", "Under 24; EUR 1,308.39 a month from age 24 (2026); proven 12 months ahead", AT,
                   "Students under 24 years of age: EUR 722.58/month"),
        "work": F("20 hours a week", "With a work permit the employer gets from AMS", AT,
                  "Holders of a \"Residence Permit – Student\" will be able to get a work permit for working for up to 20 hours/week."),
        "health_cover": F("Health insurance covering all risks", "Student self-insurance with ÖGK: EUR 78.84 a month (2026)", AT, "The monthly insurance premium is EUR 78.84"),
        "portal": F("In person at the Austrian embassy or consulate", "Apply at least 3 months before entry; then a visa D valid 4 months", AT,
                    "You have to submit your application in person."),
        "post_study": F("Renewal to look for a job or set up a business", None, AT,
                        "may apply for a renewal of the permit for another 12 months to look for a job or set up a business."),
        "post_study_options": F(("Residence Permit – Student, renewed to look for work", "12 months", "Then you can change to another permit, for example a Red-White-Red Card"), None, AT,
                                "may apply for a renewal of the permit for another 12 months to look for a job or set up a business."),
        "can_do_study": F("Study at a higher education institution in Austria", None, AT, "admitted to study at a higher education institution in Austria."),
        "can_do_stay": F("12 months at a time, renewable", None, AT, "will be issued for a period of 12 months."),
        "can_do_work": F("Up to 20 hours a week with a work permit", None, AT, "able to get a work permit for working for up to 20 hours/week."),
        "can_do_family": F("Spouse, partner and unmarried minor children can apply for a Family Community permit", "Spouses and partners must be at least 21", AT,
                           "Family members are spouses, partners in a civil union and unmarried minors."),
        "eligibility": F("Police clearance certificate not older than 3 months, legalised and translated", None, AT, "Police clearance certificate from your country of residence"),
        "work_rules": F("Up to 20 hours a week, without a labour market check", None, AT, "able to get a work permit for working for up to 20 hours/week."),
        "work_rules+": F("The employer applies to the AMS before you start work", None, AT, "able to get a work permit for working for up to 20 hours/week."),
    },
    "hungary": {
        "visa_name": F("Residence permit for the purpose of studies", "Tanulmányi célú tartózkodási engedély", HU, "tanulmányi célú tartózkodási engedély"),
        "validity": F("At least 1 year, up to 3 years", "Or the course length if shorter than 1 year", HU, "érvényességi ideje legalább 1 év" + TR_HU),
        "fee": F("EUR 110", "Permit and entry visa applied for abroad", HU_FEES,
                 "Tartózkodási engedély kiadására és a tartózkodási engedély átvételére jogosító vízum kiadására irányuló eljárás díja 110 EUR"),
        "processing": F("15 days", "Administrative time; decision within 60 days of submission", HU, "Az ügyintézési idő: 15 nap." + TR_HU),
        "work": F("30 hours a week", "In term; full time up to 90 days a year outside term", HU, "szorgalmi időszakban hetente legfeljebb harminc órában" + TR_HU),
        "biometrics": F("Photo and fingerprints", "Fingerprints for applicants over 6", HU, "hat éves kor feletti kérelmező esetén ujjnyomat rögzítésére" + TR_HU),
        "health_cover": F("Full healthcare cover", "Insurance, an international agreement or funds to pay for care", HU, "egészségügyi ellátások teljes körére biztosítottnak minősül" + TR_HU),
        "english": F("Adequate knowledge of the language of study", "Language exam certificate or proof of studies in that language", HU,
                     "A tanulmányok folytatásához megfelelő nyelvismerettel kell rendelkezni." + TR_HU),
        "portal": F("Hungarian consulate abroad", "Extensions only in Hungary, through Enter Hungary", HU, "a kérelmet külföldön kell benyújtania" + TR_HU),
        "post_study": F("Residence permit for job-seeking or starting a business", None, HU,
                        "álláskeresés vagy vállalkozásindítás céljából tartózkodási engedély iránti kérelmet nyújthat be Magyarországon" + TR_HU),
        "can_do_study": F("Study at a Hungarian higher education institution", None, HU, "tanulmányi célú tartózkodási engedély"),
        "can_do_stay": F("At least 1 year, up to 3 years", None, HU, "érvényességi ideje legalább 1 év" + TR_HU),
        "can_do_work": F("Up to 30 hours a week in term; full time 90 days a year outside term", None, HU, "szorgalmi időszakban hetente legfeljebb harminc órában" + TR_HU),
        "can_do_family": F("Family members cannot get a family reunification permit", "Except a child born in Hungary", HU,
                           "családi együttélés céljából tartózkodási engedélyt nem kaphat" + TR_HU),
        "work_rules": F("Up to 30 hours a week during term", None, HU, "szorgalmi időszakban hetente legfeljebb harminc órában" + TR_HU),
        "work_rules+": F("Full time for up to 90 days a year outside term", None, HU, "szorgalmi időszakon kívül évente legfeljebb kilencven napon teljes munkaidőben" + TR_HU),
        "eligibility": F("Proof that your tuition is paid", None, HU, "tuition-payment proof must be attached" + SUMMARY),
    },
    "czechia": {
        "visa_name": F("Long-term visa for collecting a residence permit for study", None, CZ,
                       "a long-term visa for the purpose of collecting a long-term residence permit for the purpose of study"),
        "code": F("Type D", None, "https://mzv.gov.cz/jnp/en/information_for_aliens/visa_fee_schedule/index.html", "LONG-TERM VISA (type D)"),
        "validity": F("Visa: single entry, 60 days", "Then a residence card from the Ministry of the Interior", CZ, "This visa is issued as single entry for 60 days."),
        "fee": F("CZK 2,500", "Long-term visa (type D)", "https://mzv.gov.cz/jnp/en/information_for_aliens/visa_fee_schedule/index.html", "LONG-TERM VISA (type D) CZK 2,500"),
        "processing": F("60 days", "Legal processing time for the residence permit for study", CZ,
                        "The legal processing time of long-term residence permit for the purpose of study is 60 days."),
        "interview": F("Yes, when you apply", "In person at the consulate", CZ, "Applications are lodged in person. An interview is held and fingerprints are collected."),
        "biometrics": F("Fingerprints", "At the consulate, and again in Czechia for the residence card", CZ, "An interview is held and fingerprints are collected."),
        "health_cover": F("Travel medical insurance", "Needed after approval; officially translated into Czech", CZ,
                          "Foreign nationals are required to take out a travel medical insurance for their stay in the Czech Republic."),
        "portal": F("In person at the Czech consulate", "By appointment", CZ, "Applications are lodged in person."),
        "eligibility": F("Supporting documents in Czech or officially translated into Czech", None, CZ, "Supporting documents must be submitted in Czech."),
    },
    "estonia": {
        "visa_name": F("Residence permit for study", None, EE, "A residence permit for study is a temporary residence permit issued by the Police and Border Guard Board"),
        "validity": F("Up to 5 years", None, EE, "A residence permit for study is issued for up to 5 years."),
        "processing": F("Within 90 days", "The card is issued within 30 days after that", EE,
                        "You will receive a response within 90 days, and the residence permit card will be issued within 30 days thereafter."),
        "fee": F("EUR 120", "Long-stay D visa; the residence permit has a separate state fee", EE_D, "Visa fee is EUR 120, children 6-11 years EUR 60."),
        "funds": F("Four times the subsistence level", "Confirmed by signing the application", EE,
                   "You have sufficient income (four times the subsistence level) to support yourself in Estonia"),
        "work": F("Allowed alongside studies", "If it does not interfere with full-time study", EE,
                  "you may work alongside your studies provided that employment does not interfere with your studies"),
        "biometrics": F("10 fingerprints", "For the D visa application", EE_D, "10 fingerprints of the applicant is collected"),
        "health_cover": F("Health insurance contract", "Confirmed by signing the application", EE, "You have a health insurance contract, confirmed by signing the application."),
        "types": F(("Long-stay D visa", "D", "Entry for study", "Up to 365 days"), None, EE_D,
                   "D-visa may be issued for the period of stay of up to 365 days within twelve consecutive months"),
        "work_rules": F("You may work alongside your studies if it does not interfere with them", None, EE,
                        "you may work alongside your studies provided that employment does not interfere with your studies"),
    },
    "portugal": {
        "visa_name": F("Temporary stay visa for study", "For programmes over 3 months", PT_TYPES, "Temporary stay visa for periods of over 3 months, for study programs, student exchange"),
        "validity": F("Whole authorised stay, multiple entries", "Residence visas: 2 entries, 4 months, then an AIMA permit", PT_TYPES,
                      "They are valid for the entire authorized period of stay and permit multiple entries."),
        "fee": F("EUR 110", "National visa processing fee; Portuguese scholarship holders exempt", PT_FEES, "The fees for processing a national visa application is 110€."),
        "health_cover": F("Valid travel insurance", "Covering medical expenses and urgent care", PT_DOCS,
                          "Valid travel insurance, covering necessary medical expenses, including urgent medical assistance"),
        "eligibility": F("Admission document from the higher education institution", None, PT_DOCS,
                         "Document issued by the higher education or training institution certifying admission to a course"),
        "eligibility+": F("Proof of means of subsistence and accommodation", None, PT_DOCS, "Proof of means of subsistence and accommodation."),
    },
    "belgium": {
        "fee": F("EUR 250", "Handling fee for long-stay (D) visas from 1 July 2026, paid through VFS", BE, "the handling fee for long-term visas will be €250"),
    },
})
BLOCKED.update({
    "belgium": ["https://dofi.ibz.be (CAPTCHA)", "Embassy 'Visa D for Students' PDF (text not readable)"],
    "latvia": ["Latvian embassy New Delhi student page (redirects to a 'websites temporarily unavailable' notice)"],
    "lithuania": ["https://www.migracija.lt/en/esu-studentas1 (page content loads by JavaScript, not readable)"],
    "austria": ["https://www.migration.gv.at (404)", "https://www.oesterreich.gv.at (404)"],
    "czechia": ["https://ipc.gov.cz (connection refused)"],
})


# ---- top-40 batch 3 (checked 2026-12-24) ----------------------------------------------------------------------------
MT = "https://identita.gov.mt/frequently-asked-questions/expatriates/non-eu-non-employment/study/"
HK = "https://www.immd.gov.hk/eng/services/visas/study.html"
HK_IANG = "https://www.immd.gov.hk/eng/services/visas/IANG.html"
CN = "https://visaforchina.cn/CAI4_EN/qianzhengyewu/jichuzhishi/banliliucheng/553119309560418320.html"  # Chinese Visa Application Service Center
GE = "https://sda.gov.ge/en/products/migration-residence-permits/"
KZ = "https://www.gov.kz/memleket/entities/mfa-islamabad/press/article/details/126218?directionId=6356&lang=en"
RU = "https://studyinrussia.ru/en/"  # project of the Russian Ministry of Science and Higher Education

V.update({
    "malta": {
        "visa_name": F("Study residence permit", "Enter on a National Long-Stay Visa (Type D) if you need a visa", MT,
                       "you must obtain a National Long-Stay Visa (Type D) for study purposes from a Maltese embassy or consulate before traveling"),
        "code": F("Type D visa, then form CEA N.01", None, MT, "National Long-Stay Visa (Type D) for study purposes"),
        "validity": F("1 year or the academic programme", "Shorter if the course is shorter", MT, "is typically valid for one year or for the duration of the academic year/program"),
        "processing": F("A few weeks", "Identità's general estimate", MT, "typically it takes a few weeks for a decision"),
        "work": F("20 hours a week", "After the first 90 days, MQF level 5+ courses, with a Jobsplus permit", MT,
                  "students are permitted to work up to 20 hours per week (part-time) while their study residence permit is valid"),
        "interview": F("Only if requested", None, MT, "Identità may contact you if they need any additional information or if an interview is required"),
        "biometrics": F("Photo and fingerprints", "In person at the Expatriates Unit, after you apply online", MT, "book a biometrics slot at the Expatriates Unit (photo & fingerprints)"),
        "health_cover": F("Private health insurance, at least EUR 100,000", "Not needed at UM, MCAST or ITS", MT,
                          "should provide a minimum of €100,000 in coverage for medical treatment and hospitalization in Malta"),
        "english": F("As your course requires", "Confirmed in your acceptance letter", MT, "confirmation that you meet the language proficiency requirements for the course (if applicable)"),
        "portal": F("Identità Expatriates Portal", "Apply online after arriving in Malta", MT, "Apply online via the Identità Expatriates Portal"),
        "post_study": F("Post-study residence permit", None, MT, "allows you to stay in Malta for up to 9 months after graduation to look for a job"),
        "post_study_options": F(("Post-study residence permit (CEA N.03)", "9 months", "Once only, after an MQF level 5+ course; to look for a job"), None, MT,
                                "allows you to stay in Malta for up to 9 months after graduation to look for a job"),
        "work_rules": F("Up to 20 hours a week, after your first 90 days", None, MT, "students are permitted to work up to 20 hours per week (part-time)"),
        "work_rules+": F("Only on MQF level 5+ courses, with an employer-applied permit through Jobsplus; no self-employment", None, MT,
                         "students are permitted to work up to 20 hours per week (part-time) while their study residence permit is valid"),
    },
    "hong-kong": {
        "visa_name": F("Visa / entry permit for study", "Issued as an e-Visa", HK, "A visa/entry permit (in the form of “e-Visa”) will be issued upon successful application."),
        "validity": F("Length of the course, up to 6 years", "And the validity of your passport", HK, "subject to a maximum period of six years upon entry and the validity of the travel document held"),
        "processing": F("6 weeks", None, HK, "It normally takes six weeks to process a visa/entry permit application for study"),
        "funds": F("Course fees and living costs", "Bank statements as proof; no fixed amount", HK, "able to meet the fees for the course, the living expenses for his/her maintenance and accommodation"),
        "work": F("20 hours a week on campus", "Full-time degree students; any work in summer (1 June to 31 August)", HK, "for not more than 20 hours per week"),
        "portal": F("Local sponsor applies with you online", "Forms ID 995A and 995B; the sponsor can be your institution", HK,
                    "A local sponsor can either be the educational institution granting the acceptance or an individual."),
        "post_study": F("Immigration Arrangements for Non-local Graduates (IANG)", None, HK_IANG,
                        "may be granted 24 months' stay on time limitation only without other conditions of stay"),
        "post_study_options": F(("IANG", "24 months", "Apply within 6 months of graduating; no job offer needed. Processing about 2 weeks"), None, HK_IANG,
                                "may be granted 24 months' stay on time limitation only without other conditions of stay"),
        "can_do_study": F("Full-time study at a Hong Kong institution", None, HK, "A visa/entry permit (in the form of “e-Visa”) will be issued upon successful application."),
        "can_do_stay": F("Length of the course, up to 6 years", None, HK, "subject to a maximum period of six years upon entry"),
        "can_do_work": F("Up to 20 hours a week on campus; any work in summer", "Full-time degree students, with a No Objection Letter", HK, "for not more than 20 hours per week"),
        "can_do_family": F("Spouse or partner and unmarried children under 18 can come as dependants", "They may not work without permission", HK,
                           "unmarried dependent children under the age of 18 to the HKSAR under the prevailing dependant policy"),
        "work_rules": F("On-campus part-time work up to 20 hours a week", None, HK, "for not more than 20 hours per week"),
        "work_rules+": F("Summer work from 1 June to 31 August, with no limit on hours or place", None, HK, "employment during the summer months from 1 June to 31 August"),
        "work_rules++": F("Only full-time locally-accredited programmes of 1 year or more at undergraduate level or above; not exchange students", None, HK,
                          "individually by a NOL"),
        "eligibility": F("A local sponsor: your institution or an individual", None, HK, "A local sponsor can either be the educational institution granting the acceptance or an individual."),
    },
    "china": {
        "visa_name": F("X1 Visa (Long-Term Student Visa)", "For study over 180 days", CN, "X1 Visa (Long-Term Student Visa)"),
        "code": F("X1", None, CN, "X1 Visa (Long-Term Student Visa)"),
        "interview": F("May be asked", "Consular officers may ask for interviews or more documents", CN, "Consular officers may require additional documents or interviews."),
        "eligibility": F("JW201 or JW202 form and the admission notice from your school", None, CN, "Admission notice from the school"),
        "eligibility+": F("Apply for a residence permit within 30 days of arrival", None, CN, "The visa holder must apply for a residence permit within 30 days of arrival in China"),
        "types": F(("S1 / S2 family visa", "S1 / S2", "Spouse and children of an X1 student; apply together", ""), None, CN,
                   "If inviting direct relatives (e.g. spouse, children), their S1/S2 visa applications should be submitted together with the X1 application."),
    },
    "georgia": {
        "visa_name": F("Study residence permit", "Issued by the Public Service Development Agency", GE,
                       "which is issued to an adult for the purpose of studying a higher or vocational educational programme"),
        "fee": F("GEL 300", "Residence permit, 30-day service; GEL 450 for 20 days, GEL 600 for 10 days", GE, "30th calendar day GEL 300"),
        "processing": F("30 calendar days", "Faster services: 20 days (GEL 450) or 10 days (GEL 600)", GE, "30th calendar day GEL 300"),
        "funds": F("Double the subsistence minimum", "Monthly bank balance, or legal income in Georgia", GE,
                   "should not be less than the double amount of the minimum subsistence level for the average consumer in Georgia"),
        "eligibility": F("Certificate from an authorised Georgian institution confirming your studies", None, GE,
                         "Certificate issued by an authorized educational institution in Georgia confirming that alien is studying"),
        "eligibility+": F("Apply 40 days before your lawful stay ends", None, GE, "shall apply to the Agency for a Georgian residence permit 40 calendar days before his/her lawful stay"),
    },
    "kazakhstan": {
        "visa_name": F("Study visa (C9)", "Education category (Kazakh embassy page, 2023)", KZ, "You can apply for C9 Visa for the Education category"),
        "code": F("C9", None, KZ, "You can apply for C9 Visa for the Education category"),
        "validity": F("90 days single entry, or 1 year multiple entry", "Kazakh embassy in Islamabad page, June 2023", KZ, "single entry until 90 days/ multiple entries until 1 year"),
        "eligibility": F("Visa Support form approved by the Ministry of Internal Affairs and an admission letter", None, KZ,
                         "Visa Support form approved by the Ministry of Internal Affairs of Kazakhstan"),
    },
    "russia": {
        "eligibility": F("An invitation from the university, then a student visa at a Russian consulate", None, RU, "Obtain an invitation from the university."),
        "eligibility+": F("Passport valid for more than 18 months on entry", None, RU, "Your international passport must remain valid for more than 18 months on the date you enter Russia."),
    },
})
BLOCKED.update({
    "taiwan": ["https://www.roc-taiwan.org/in_en/post/163.html (403)", "BOCA and NIA pages (404)"],
    "cyprus": ["https://www.gov.cy/mip-md/en/documents/students/ (403)"],
    "russia": ["Embassy of Russia in India and in the Netherlands visa pages (connection reset)"],
    "china": ["Chinese Embassy in India visa page (redirects to the homepage)"],
    "georgia": ["MFA study visa D3 PDF (text not readable)", "geoconsul.gov.ge visa categories (404)"],
    "malta": ["Identità student visa document list PDF (text not readable)"],
    "kazakhstan": ["https://www.visa.kz (connection reset)"],
})


# ---- top-40 batch 4 (checked 2026-12-24) ----------------------------------------------------------------------------
KG = "https://www.evisa.e-gov.kg/get_information.php?lng=en"
BD = "https://chennai.mofa.gov.bd/pages/static-pages/6952669a35ce18e1c05aa492"  # Bangladesh Deputy High Commission, Chennai
TR = "https://www.mfa.gov.tr/visa-information-for-foreigners.en.mfa"
MU = "https://passport.govmu.org/passport/?p=1533"
KR = "https://overseas.mofa.go.kr/us-seattle-en/brd/m_23042/view.do?seq=45"

V.update({
    "kyrgyzstan": {
        "visa_name": F("Student visa (type S)", None, KG, "Student Visa (type \"S\") is issued for the purpose of undertaking studies"),
        "code": F("S", None, KG, "Student Visa (type \"S\")"),
        "validity": F("Up to 90 calendar days", "Visa validity; the stay can be shorter", KG, "is issued for the purpose of undertaking studies — with a validity of up to 90 calendar days."),
        "portal": F("e-Visa portal (evisa.e-gov.kg)", "Pay by card; form in English", KG, "pay with your credit/debit card instead of applying through the Kyrgyz mission"),
        "types": F(("Family visa", "FF", "Spouse and children under 18 of a student visa holder; no right to work", "Up to 90 days"), None, KG,
                   "is issued to family members (spouse, children under 18 years of age"),
        "eligibility": F("Documents in Kyrgyz or Russian, or translated into them", None, KG,
                         "All documentation should be presented in Kyrgyz or Russian languages or translated to these languages."),
    },
    "bangladesh": {
        "visa_name": F("Student (S) visa", None, BD, "Student (S) Visa"),
        "code": F("S", None, BD, "Student (S) Visa"),
        "fee": F("No fee for Indian nationals", None, BD, "Visa fee is not applicable for Indian Nationals."),
        "portal": F("Online form at visa.gov.bd, then submit at the mission", None, BD, "Printed copy of duly filled in application form (Apply online on https://www.visa.gov.bd/ link)"),
        "eligibility": F("Offer or admission letter from a government-approved institution in Bangladesh", None, BD,
                         "Copy of the Offer Letter/Admission Letter from government approved educational institution in Bangladesh,"),
        "eligibility+": F("Passport valid at least 6 months with two blank pages", None, BD,
                          "Original passport with one photocopy valid for minimum 06 months and minimum two blank pages for visa stamping"),
        "eligibility++": F("Bank statement if the course is self-funded", None, BD, "Bank Statement if the course is self-funded,"),
    },
    "turkey": {
        "portal": F("Turkish embassy or consulate", "The e-Visa is only for tourism or business", TR, "For other purposes, such as work and study, visas are given by Turkish Embassies or Consulates."),
        "eligibility": F("Register at the nearest police department when you arrive", None, TR,
                         "foreigners who shall reside, work or study in Türkiye, should register themselves at the nearest local police department upon their arrival"),
        "eligibility+": F("Passport valid at least 60 days beyond your visa or permit", None, TR,
                          "travel document (passport) with an expiration date at least 60 days beyond the 'duration of stay' of their visa"),
    },
    "mauritius": {
        "visa_name": F("Entry / residence permit to study", None, MU, "Guidelines for Application and Issuance of Entry/Residence Permit to Study in Mauritius"),
    },
    "south-korea": {
        "visa_name": F("D-2 student visa", None, KR, "D-2 Student Visa & D-4 Language Trainee Visa"),
        "types": F(("Language trainee visa", "D-4", "Korean language courses", ""), None, KR, "D-2 Student Visa & D-4 Language Trainee Visa"),
    },
})
BLOCKED.update({
    "philippines": ["https://immigration.gov.ph/student-visa-9f/ (certificate error)", "Philippine Embassy New Delhi (403)"],
    "uzbekistan": ["https://gov.uz/en/mfa (403)", "https://e-visa.gov.uz (certificate error)"],
    "nepal": ["https://www.nepalimmigration.gov.np (connection refused)", "https://www.immigration.gov.np (certificate error)"],
    "south-korea": ["Embassy of Korea in India notices (redirect loop)", "visa.go.kr and hikorea.go.kr (content loads by JavaScript)"],
    "turkey": ["https://en.goc.gov.tr student residence permit and fees pages (HTTP 500)", "https://e-ikamet.goc.gov.tr (connection reset)"],
    "mauritius": ["Student visa guidelines PDF (text not readable)"],
    "kyrgyzstan": ["mfa.gov.kg visa support documents page (HTTP 502)"],
})


# ---- top-40 batch 5 (checked 2026-12-24) ----------------------------------------------------------------------------
LU = "https://guichet.public.lu/en/citoyens/immigration/vivre/non-luxembourg/immigration/pays-tiers/etudiant/etudiant-pays-tiers.html"
RO = "https://igi.mai.gov.ro/en/studies/"
HR = "https://mvep.gov.hr/services-for-citizens/consular-information-22802/visas-22807/issuance-procedure/applying-for-long-stay-visa-d-and-supporting-documents/259933"
SI = "https://www.gov.si/en/representations/embassy-new-delhi/visa-information/"
SI_ER = "https://www.gov.si/en/topics/entry-and-residence/"
GR = "https://migration.gov.gr/en/migration-policy/metanasteusi-stin-ellada/katigories-adeion-diamonis-politon-triton-choron-dikaiologitika%e2%80%8b/"

V.update({
    "luxembourg": {
        "visa_name": F("Visa D for a residence permit for students", "Then a residence permit before the visa expires", LU, "Visa type D for a residence permit for 'students'"),
        "code": F("Type D", None, LU, "Visa type D for a residence permit for 'students'"),
        "validity": F("Visa D: 6 months", "Apply for the residence permit before it expires", LU, "If the application is approved, you will be granted a visa D with a duration of 6 months."),
        "processing": F("Up to 60 days", "In principle", LU, "In principle, the response time is no more than 60 days."),
        "funds": F("80% of the social inclusion income", "A month, at the rate in force in Luxembourg", LU,
                   "Their monthly resources must amount to at least 80% of the social inclusion income currently in force in Luxembourg."),
        "work": F("15 hours a week", "Monthly average in term; not limited in school holidays", LU, "authorised to undertake paid work ... for up to 15 hours a week on average per month"),
        "health_cover": F("Travel health insurance for the Schengen Area", "For the whole visa period", LU, "travel health insurance valid throughout the territories of the Schengen Area Member States"),
        "portal": F("Luxembourg embassy or consulate", "Before you come to Luxembourg", LU, "You must submit an application for a visa D to the Luxembourg diplomatic or consular representation"),
        "work_rules": F("Up to 15 hours a week on average per month, outside study time", None, LU, "for up to 15 hours a week on average per month"),
        "work_rules+": F("The limit does not apply in school holidays", "Nor to doctoral research or University of Luxembourg assistant contracts", LU,
                         "authorised to undertake paid work ... for up to 15 hours a week on average per month"),
        "work_rules++": F("Your employer files a declaration with the immigration department before hiring you", None, LU,
                          "The employer must file a declaration with the General Department of Immigration" + SUMMARY),
        "eligibility": F("Documents in English, French or German, or officially translated", None, LU,
                         "If the documents are not drawn up in English, French or German, an official translation by a certified translator must be attached."),
    },
    "romania": {
        "visa_name": F("Long-stay visa for studies", "Then a residence permit for studies", RO, "obtaining the long stay visa for studies, from the diplomatic missions and consular offices of Romania."),
        "validity": F("Visa: 90 days, one or more entries", "Then a residence permit", RO, "The long stay visa is granted for a period of 90 days, with one or more entries."),
        "fee": F("EUR 300", "Visa fee, paid where you apply; Romanian state scholars exempt", RO, "The visa fee is 300 EUR and is paid in the State where you make the request."),
        "processing": F("30 days", "IGI opinion for the visa; can be extended by 15 days", RO,
                        "The favorable opinion is issued within 30 days of receiving the request, with the possibility to extend the deadline by 15 days."),
        "funds": F("Minimum gross national salary a month", "For the whole visa period; scholarship holders exempt", RO,
                   "proof of means of support in amount of at least the minimum gross national salary guaranteed in the monthly payment"),
        "work": F("6 hours a day", "Part-time contract, no work permit needed", RO,
                  "can be employed in Romania without a work permit only with an individual employment contract for part-time work, lasting no longer than 6 hours per day."),
        "health_cover": F("Travel medical insurance, at least EUR 30,000", "Valid in EU states, for the visa period", RO, "whose minimum coverage is EUR 30,000;"),
        "portal": F("Romanian mission or consulate, in person", "Residence permit: apply at least 30 days before the visa stay ends", RO,
                    "you will submit personally a number of documents at least 30 days before the expiry of the right to stay granted by the visa."),
        "post_study": F("Extension of residence after graduation", None, RO, "may be extended for 9 months after graduation, job search and employment or business opening formalities"),
        "post_study_options": F(("Extension of the residence permit after graduation", "6 to 9 months", "For job search, employment or business formalities; the page gives both 6 and 9 months"), None, RO,
                                "may be extended for 9 months after graduation, job search and employment or business opening formalities"),
        "eligibility": F("Acceptance by the Romanian institution before you apply for the visa", None, RO,
                         "you must register at the educational institution where you wish to study and be accepted by it."),
        "work_rules": F("Part-time work up to 6 hours a day without a work permit", None, RO, "for part-time work, lasting no longer than 6 hours per day."),
    },
    "croatia": {
        "visa_name": F("Long-stay visa (visa D)", "Then temporary stay for study in Croatia", HR,
                       "A long‑stay visa (visa D) is an authorization for stay in the territory of the Republic of Croatia for up to 30 days"),
        "validity": F("Up to 6 months, stay up to 30 days", "Get a biometric residence permit within 30 days of arrival", HR,
                      "with a validity period of up to six months and an approved duration of stay of up to 30 days"),
        "fee": F("EUR 93", "Visa fee; plus the VFS service fee if you apply through VFS", HR, "evidence of paid visa fee (EUR 93)"),
        "biometrics": F("Fingerprints", "Taken when you apply", HR, "your fingerprints are taken when submitting the application"),
        "health_cover": F("Travel medical insurance, at least EUR 30,000", "For 30 days in Croatia, valid in the Schengen area", HR, "The minimum amount is EUR 30,000"),
        "portal": F("In person at a Croatian embassy, consulate or VFS centre", "Before entering Croatia", HR, "The application shall be submitted in person"),
        "eligibility": F("Apply between 6 months and 15 days before you travel", None, HR, "no earlier than six months before, and no later than 15 days before, the intended beginning of travel"),
        "eligibility+": F("Certificate of enrolment in higher education", None, HR, "is arriving for higher education studies at undergraduate, graduate or postgraduate level"),
    },
    "slovenia": {
        "visa_name": F("Long-stay visa (D), then temporary residence permit", None, SI_ER, "The first residence permit in the Republic of Slovenia is issued as a temporary residence permit"),
        "validity": F("D visa: 90 days to 1 year", None, SI_ER, "is an authorisation for entry and residence for a period from 90 days up to a maximum of one year."),
        "fee": F("EUR 77", "D visa; first temporary residence permit EUR 102, card EUR 15", SI, "Visas - Application - D visa - 77,00 EUR"),
        "biometrics": F("All 10 fingerprints", None, SI, "the applicant is required to submit all 10 fingerprints to be identified"),
        "health_cover": F("Travel medical insurance, at least EUR 30,000", "For the visa period", SI,
                          "Travel medical insurance (which covers the cost of medical services and repatriation at least up to EUR 30,000"),
        "portal": F("Embassy in New Delhi or VFS Global, by appointment", None, SI, "To visit the Consular and Visa Office, a confirmed appointment is required."),
    },
    "greece": {
        "visa_name": F("Residence permit for studies", "Category 3.1.1, Article 33", GR, "RESIDENCE PERMITS FOR STUDY, VOLUNTARY WORK, RESEARCH AND PROFESSIONAL TRAINING"),
    },
})
BLOCKED.update({
    "iceland": ["https://island.is/en/residence-permit-students (403)", "https://island.is/en/o/directorate-of-immigration/fees (403)"],
    "slovakia": ["https://www.mzv.sk foreign students page (403)", "minv.sk study residence page (404)"],
    "bulgaria": ["https://www.mfa.bg visa pages (bot check)", "MFA visa D PDF (text not readable)"],
    "greece": ["Greek Embassy New Delhi visa page (403)"],
    "romania": ["Romanian Embassy New Delhi (HTTP 503)"],
    "croatia": ["MUP temporary stay for study page (wrong page served)"],
})


# ---- next-40 batch A (checked 2026-12-24) ---------------------------------------------------------------------------
TH_DEL = "https://newdelhi.thaiembassy.org/en/page/visa"
TH_DC = "https://washingtondc.thaiembassy.org/en/page/non-immigrant-ed-to-study"
OM = "https://www.rop.gov.om/english/Visas.aspx?VisaName=StudentVisa"
QA = "https://visitqatar.com/intl-en/plan-your-trip/education/student-assistance/visas-and-permits"  # Qatar Tourism (government)

V.update({
    "thailand": {
        "visa_name": F("Non-Immigrant ED (Education) visa", "ED Plus for degree students", TH_DC, "Non-Immigrant Type “ED” and “ED Plus” To Study"),
        "validity": F("3 months, 90 days a stay", "Single entry (Royal Thai Embassy New Delhi); extend at the Immigration Bureau in Thailand", TH_DEL, "Single | 3 months | 90 days | 7,000 INR"),
        "fee": F("INR 7,000", "Single entry, Royal Thai Embassy New Delhi; non-refundable", TH_DEL, "Single | 3 months | 90 days | 7,000 INR"),
        "portal": F("Thailand e-Visa website", "Apply at least 30 working days before travel", TH_DEL, "all applicants are required to apply for a visa through the website"),
        "eligibility": F("Enrolment letter from your school or university", None, TH_DC, "by filling in the information and uploading all required documents online"),
        "eligibility+": F("Apply at least 30 working days before you travel", None, TH_DC, "at least 30 working days before the intended date of travel"),
    },
    "oman": {
        "visa_name": F("Student visa", "Granted to a licensed educational or training institution", OM, "It is granted to a licnensed educational / training institution on its responsibility"),
        "validity": F("Stay of 1 to 2 years from entry", "Use within 6 months of issue; renewable with the institution's letter", OM, "Valid for staying in Oman for a period of 1 to 2 years as of the date of entry."),
        "biometrics": F("Medical certificate", "Required for applicants coming from India", OM, "Original and copy of a medical certificate for those coming from India, Pakistan..."),
        "portal": F("Royal Oman Police e-form, through your institution", "Passport valid at least 6 months", OM,
                    "Application on the electronic form available on the Royal Oman Police website, and signed by the employer"),
        "eligibility": F("Your licensed institution sponsors the visa", None, OM, "It is granted to a licnensed educational / training institution on its responsibility"),
    },
    "qatar": {
        "visa_name": F("Student visa", None, QA, "must apply for a student visa"),
        "processing": F("About 72 hours", "Typical turnaround (Qatar Tourism)", QA, "turnaround typically taking just 72 hours"),
        "funds": F("Proof you can pay your fees", "Financial documents; no fixed amount", QA, "financial documents proving ability to pay student fees"),
        "biometrics": F("Health check: blood test, chest X-ray, HIV test", None, QA, "a health check report (blood test, chest X-ray, HIV test)"),
        "portal": F("Online at qatarevisaonline.com", "With a confirmation letter from your college", QA, "can do this online at qatarevisaonline.com"),
        "eligibility": F("Passport valid for 6 months after your studies end", None, QA, "passport (valid for six months after completion of studies)"),
    },
})
BLOCKED.update({
    "vietnam": ["https://xuatnhapcanh.gov.vn (empty page)", "Embassy of Vietnam New Delhi (connection reset)"],
    "indonesia": ["https://www.imigrasi.go.id C316 page (certificate error)"],
    "saudi-arabia": ["https://www.mofa.gov.sa (connection refused)", "Study in Saudi manual PDF (text not readable)"],
    "kuwait": ["https://kuwaitvisa.moi.gov.kw (no content)", "https://www.mofa.gov.kw (403)"],
    "bahrain": ["https://www.npra.gov.bh student permit page (connection refused)"],
    "qatar": ["https://hukoomi.gov.qa educational residence visa (403)"],
    "oman": ["https://studyinoman.moheri.gov.om study visa page (HTTP 500)"],
})


# ---- next-40 batch B (checked 2026-12-24) ---------------------------------------------------------------------------
LK = "https://www.immigration.gov.lk/pages_e.php?id=18"
LK_FEES = "https://www.immigration.gov.lk/pages_e.php?id=45"
AM = "https://migration.mia.gov.am/en/acquiring-temporary-residence-status"
MV = "https://mnu.edu.mv/international-students/"  # Maldives National University (state university)
MV_NOTE = " [as stated by the Maldives National University]"
ZA = "https://dirco.gov.za/losangeles/study-visa/"
JO = "https://www.mfa.gov.jo/content/Investment-Tourism-Studying-in-Jordan"
TR_AR = " [Arabic page; English is a translation]"

V.update({
    "sri-lanka": {
        "visa_name": F("Residence visa (educational category)", "For university students", LK, "4. Educational Category"),
        "validity": F("1 year, renewable", "Or the period recommended by the ministry or institution", LK,
                      "Your residence visa is valid for one year or time period recommended by the line Ministry or academic institution. It can be renewed."),
        "fee": F("USD 200", "Residence visa for students, a year or part of it", LK_FEES, "For Students (Residence Visa - 1, fee column 200)"),
        "health_cover": F("Health Protection Plan (HPP)", "Required of all residence visa applicants", LK, "All residence visa applicants are requested to undergo Health Protection Plan (HPP)"),
        "portal": F("Department of Immigration and Emigration, Colombo", "With the Ministry of Higher Education recommendation and university letter", LK,
                    "Recommendation from Ministry of Higher Education."),
        "eligibility": F("Recommendation from the Ministry of Higher Education", None, LK, "Recommendation from Ministry of Higher Education."),
        "eligibility+": F("Letter from your university", None, LK, "Letter from the university"),
    },
    "armenia": {
        "visa_name": F("Temporary residence status (study)", "Issued as a temporary residence card", AM, "a document certifying their residence – a temporary residence card"),
        "validity": F("Up to 1 year, extendable", None, AM, "It is issued for a period of up to one year, with the possibility of extension."),
        "fee": F("Free for foreign students", "At Armenian educational institutions (standard fee AMD 105,000)", AM,
                 "foreign students, teaching staff, and lecturers studying or working at educational institutions in Armenia"),
        "processing": F("Within 30 days", "Can be extended by another 30 days", AM, "A residence card is issued within 30 days after the application is submitted."),
        "portal": F("In person at the Migration and Citizenship Service, Yerevan", "Book online at migration.e-gov.am", AM,
                    "apply in person at the Migration and Citizenship Service unit located at 14 Tairov Street"),
        "eligibility": F("Medical certificate", None, AM, "medical certificate" + SUMMARY),
    },
    "maldives": {
        "visa_name": F("Student visa (IM23)", "Applied for after arrival", MV, "Student Visa – Student Visa IM23" + MV_NOTE),
        "code": F("IM23", None, MV, "Student Visa – Student Visa IM23" + MV_NOTE),
        "health_cover": F("Approved health and travel insurance", "MNU: MVR 800 a year through Allied Insurance", MV,
                          "Insurance fee to Allied Insurance of Maldives is MVR 800.00 yearly ($52)" + MV_NOTE),
        "biometrics": F("Medical report", "From a hospital in Malé", MV, "Medical Report (any hospital in Male’)" + MV_NOTE),
        "english": F("Proof of English proficiency", "English is the language of instruction at MNU", MV, "Proof of English Language Proficiency." + MV_NOTE),
        "portal": F("Sponsor declaration (IM21) on the IMUGA portal", "Do not travel before approval; apply for the visa within 30 days of arrival", MV,
                    "you cannot start your journey to the Maldives before the Maldives Immigration approves this visa" + MV_NOTE),
        "eligibility": F("Your sponsor's declaration must be approved before you travel", None, MV,
                         "you cannot start your journey to the Maldives before the Maldives Immigration approves this visa" + MV_NOTE),
    },
    "south-africa": {
        "visa_name": F("Study visa", None, ZA, "This is a kind of a visa issued to foreigners intending to take up studies in South Africa."),
        "health_cover": F("Medical cover with a registered medical scheme", "Renewed every year of study", ZA,
                          "Proof of medical cover renewed annually for the period of study with a medical scheme registered in terms of the Medical Schemes Act."),
    },
    "jordan": {
        "english": F("English test for graduate programmes", "TOEFL, IELTS or similar; teaching is in English", JO,
                     "Applicants to graduate programs must show a passing score on an English test (TOEFL, IELTS, French or German)." + TR_AR),
    },
})
BLOCKED.update({
    "egypt": ["visa2egypt.gov.eg (tourist visas only, no student information)"],
    "israel": ["Israeli embassy student visa pages (connection reset)", "gov.il student visa page (404)"],
    "bhutan": ["https://www.doi.gov.bt student guideline 2026 (connection refused)"],
    "south-africa": ["https://www.dha.gov.za study visa and fee pages (404)"],
    "jordan": ["https://psd.gov.jo services PDF (connection refused)"],
    "armenia": ["https://evisa.mfa.am (content loads by JavaScript)"],
})


# ---- next-40 batch C (checked 2026-12-24) ---------------------------------------------------------------------------
ME = "https://www.gov.me/en/article/temporary-residence"
BY = "https://india.mfa.gov.by/en/consular_issues/visas/"
BY_ALL = "All visa types at the Embassy of Belarus in New Delhi"
AZ = "https://migration.gov.az/en/page/73"

V.update({
    "montenegro": {
        "visa_name": F("Temporary residence permit for higher education", None, ME,
                       "Temporary residence permit for the purpose of high school or higher education may be granted to a foreigner"),
        "validity": F("Up to 1 year", "Renewable", ME, "Temporary residence shall be issued for a period not exceeding one year, unless otherwise provided by the law."),
        "processing": F("Within 40 days", "Of a complete application", ME, "shall be decided within 40 days of filing a complete application"),
        "funds": F("Means of subsistence", "No amount published", ME, "he/she has means of subsistence"),
        "work": F("Not included", "The permit allows a stay but not work", ME, "With exception of work, a foreigner who is granted a temporary residence permit may stay"),
        "health_cover": F("Health insurance required", None, ME, "he/she has health insurance"),
        "portal": F("In person to the Ministry", "With a certificate of study", ME, "shall submit in person an application for the temporary residence permit to the Ministry"),
        "post_study": F("Extension after your studies", None, ME, "may be extended for a period not longer than two years after the expiration of the actual period of education"),
        "post_study_options": F(("Extension of temporary residence after education", "Up to 2 years", "After the actual period of education ends"), None, ME,
                                "may be extended for a period not longer than two years after the expiration of the actual period of education"),
        "eligibility": F("Certificate of study or university attendance", None, ME, "with a certificate of studying or attending university enclosed as a proof"),
    },
    "belarus": {
        "fee": F("EUR 60", BY_ALL + "; payable in INR, EUR 120 urgent", BY, "The visa fee is 60 EUROS payable in INR (120 EUROS for urgent visas)."),
        "processing": F("5 days", BY_ALL + "; express within 48 hours for an extra fee", BY, "5 days – standard processing time"),
        "funds": F("USD 600 a month of stay", BY_ALL + "; officers may ask for proof", BY, "at least US $ 600 for each month of stay per person."),
        "health_cover": F("Medical insurance, at least EUR 10,000", "Valid in Belarus for the whole stay", BY, "the minimum limit of responsibility of the medical insurance is 10 000 Euro."),
        "portal": F("Embassy in New Delhi, in person, appointment by email", "Fees paid in INR at RBL Bank", BY, "To book an appointment, please, send an e-mail only to india.consul@mfa.gov.by"),
        "eligibility": F("Original invitation", None, BY, "invitation (original)" + SUMMARY),
    },
    "azerbaijan": {
        "visa_name": F("Temporary residence permit (full-time study)", None, AZ, "In case they get full-time education at institutions of higher education and technical schools"),
        "eligibility": F("Official letter from your institution with course, completion date and student ID", None, AZ,
                         "an official letter or reference (indicating the course, completion date and student ID number)" + SUMMARY),
    },
})
BLOCKED.update({
    "tajikistan": ["https://mfa.tj visa pages (certificate error)"],
    "ukraine": ["Ukrainian MFA and embassy visa pages (403)"],
    "serbia": ["https://welcometoserbia.gov.rs D visa for education (HTTP 503)"],
    "albania": ["https://punetejashtme.gov.al visa pages (empty)"],
    "north-macedonia": ["UKIM residence permit procedure PDF (text not readable)", "MFA visa regime page (404)"],
    "belarus": ["Embassy study visa PDF (text not readable)"],
    "azerbaijan": ["https://evisa.gov.az (403)"],
})


# ---- next-40 batch D (checked 2026-12-24) ---------------------------------------------------------------------------
CL = "https://serviciomigraciones.cl/en/residencia-temporal-permit/subcategories/students/"
CL_RT = "https://serviciomigraciones.cl/en/residencia-temporal-permit/"
KE = "https://immigration.go.ke/students-pass/"
KE_FNS = "https://fns.immigration.go.ke/infopack/passes/studentpass/"
AR = "https://cancilleria.gob.ar/en/services/visas/student-visa-365-days"
AR_RES = "https://www.argentina.gob.ar/servicio/obtener-una-residencia-transitoria-como-estudiante"
MX = "https://consulmex.sre.gob.mx/leamington/index.php/non-mexicans/visas/117-student-visa"  # Mexican consulate in Leamington, Canada
MD = "https://igm.gov.md/en/services/right-to-stay/studies"
BA = "https://sps.gov.ba/en/information-for-foreigners/stay-of-aliens-in-bih/"
TR_ES = " [Spanish page; English is a translation]"

V.update({
    "chile": {
        "visa_name": F("Residencia Temporal for students", "Students of state-recognised institutions", CL, "Students from state-recognized establishments"),
        "validity": F("Up to 2 years", "Can be extended for 2 more years; enter Chile within 90 days of approval", CL_RT,
                      "The Residencia Temporal permit is issued for a maximum period of two years"),
        "funds": F("Proof of income or livelihood", "Bank deposits, for example; no minimum published", CL, "Provide proof of income or livelihood, through: Bank deposits"),
        "work": F("30 hours a week", "Paid work without extra authorisation", CL, "allowed to engage in lawful paid activities for up to 30 hours per week"),
        "portal": F("SERMIG online portal, from outside Chile", "Portal de Trámites Digitales (in Spanish)", CL,
                    "must be made from outside Chile, by logging in with the account created by the applicant"),
        "can_do_study": F("Study at a state-recognised institution", None, CL, "Students from state-recognized establishments"),
        "can_do_stay": F("Up to 2 years, extendable for 2 more", None, CL_RT, "The Residencia Temporal permit is issued for a maximum period of two years"),
        "can_do_work": F("Up to 30 hours a week of paid work", None, CL, "allowed to engage in lawful paid activities for up to 30 hours per week"),
        "can_do_family": F("Dependants can get a Residencia Temporal permit", None, CL,
                           "Yes, you may be granted a Residencia Temporal permit as a dependent of the holder of this immigration subcategory"),
        "eligibility": F("Passport valid at least 1 year from application", None, CL, "valid passport at least one year from application" + SUMMARY),
        "eligibility+": F("Criminal record certificate under 60 days old (applicants 18+)", None, CL, "criminal record certificate valid max 60 days" + SUMMARY),
        "eligibility++": F("Certificado de Alumno Regular or Certificado de Matrícula", None, CL, "Certificado de Alumno Regular or Certificado de Matrícula" + SUMMARY),
        "work_rules": F("Paid work up to 30 hours a week, without extra authorisation", None, CL, "allowed to engage in lawful paid activities for up to 30 hours per week"),
    },
    "kenya": {
        "visa_name": F("Student's Pass", None, KE, "Authorization issued to a foreigner, who wish to pursue education in an academic or Training institution"),
        "fee": F("USD 100 a year", "Non-East Africans; free for EAC citizens", KE, "Non-East Africans – 100 US Dollar per year"),
        "funds": F("Proof of funds", "For self-sponsored students; no amount published", KE, "Proof of funds (for self-sponsored students)"),
        "work": F("Not allowed", "Any trade or employment on a student's pass is an offence", KE_FNS,
                  "It is an offence while in possession of a student's pass to engage in any form of trade or employment"),
        "portal": F("eFNS online portal", "Your institution completes Form 30; invoice after approval", KE_FNS, "Click on the \"Submit Applications\" tab and select the Student pass tab."),
        "work_rules": F("No trade or employment of any kind on a student's pass", None, KE_FNS,
                        "It is an offence while in possession of a student's pass to engage in any form of trade or employment"),
        "eligibility": F("Form 30 signed and stamped by your institution, with its cover letter", None, KE,
                         "Duly filled, signed and stamped application Form 30 by the educational institution authorized personnel"),
        "eligibility+": F("Documents in other languages translated into English", None, KE, "Documents in foreign languages should be translated into English by either the Embassy, Public Notary"),
    },
    "argentina": {
        "visa_name": F("Student visa", "Then temporary residence as a student", AR, "This visa is for studying in the Argentine Republic for a period less than 365 days."),
        "validity": F("Up to 1 year, extendable", "Temporary residence as a student", AR_RES,
                      "Se otorga residencia transitoria por un plazo máximo de 1 año, prorrogable." + TR_ES),
        "fee": F("USD 150 or EUR 150", "Consular fee, depending on the consulate", AR,
                 "Payment of consular fee: 150 US dollars or euros, depending on the Consular Office where the application is filed."),
        "funds": F("Enough for your stay and studies", "Bank or card statements may be asked", AR, "Proof of sufficient funds to cover stay and study expenses"),
        "interview": F("Consular interview", None, AR, "Consular interview."),
        "portal": F("Argentine consulate, by appointment", None, AR, "please contact the relevant Consular Office in order to make an appointment and submit the required documents."),
        "eligibility": F("Your institution must be registered with RENURE", None, AR, "The educational institution must be duly registered with the National Registry of Petitioners"),
    },
    "mexico": {
        "visa_name": F("Student Temporary Resident Visa", "For studies over 180 days", MX, "must apply in person for a Student Temporary Resident Visa"),
        "validity": F("Single entry", "Then a residence card from INM within 30 days of entry", MX, "valid for one single entry"),
        "interview": F("Yes", "Issuance depends on the interview", MX, "Issuance of the visa is subject to the outcome of the interview."),
        "portal": F("In person at the nearest Mexican consulate", "Book through MiConsulado; apply at least 2 months before travel", MX, "You need to make an appointment via our free system MiConsulado"),
        "eligibility": F("Apply to INM for your residence card within 30 days of entering Mexico", None, MX,
                         "they must, within the first 30 calendar days, apply to the National Migration Institute for the residence card"),
        "eligibility+": F("Original letter of acceptance from your institution", None, MX,
                          "Original and a photocopy of the letter of acceptance from the institution where the applicant intends to study."),
    },
    "moldova": {
        "visa_name": F("Provisional stay for studies", "Enter on a long-stay visa if you need one", MD, "Provisional Stay for the Purpose of Studies"),
        "funds": F("Means of subsistence", "Amount set for the category", MD, "Proof of means of subsistence in the amount corresponding to the category of residence applied for"),
        "health_cover": F("Health insurance valid at least 3 months", "For a new application", MD, "Original and a copy of the health insurance valid for at least 3 months"),
        "portal": F("Online with the General Inspectorate for Migration", "At least 30 days before your authorised stay ends", MD,
                    "The documents must be submitted at least 30 days before the authorized end of foreigner's stay"),
    },
    "bosnia-and-herzegovina": {
        "visa_name": F("Temporary residence permit for education", None, BA, "Education (Article 63 of the Rulebook on Entry and Stay of Aliens)"),
        "validity": F("Up to 1 year", None, BA, "Temporary residence permit may be issued for a period of up to one year, unless otherwise determined by the residence permit."),
        "portal": F("In person outside BiH, at a diplomatic or consular office", "If you entered on a D visa, the first application can be filed in BiH", BA,
                    "As a rule, the application for the first temporary residence permit must be submitted outside Bosnia and Herzegovina through DCR, by applicant in person."),
        "eligibility": F("Documents in other languages translated into an official language of BiH", None, BA,
                         "documents in a foreign language shall be submitted with a translation into one of the official languages in Bosnia and Herzegovina"),
    },
})
BLOCKED.update({
    "brazil": ["Brazilian embassy VITEM IV pages on gov.br (bot check)"],
    "colombia": ["https://www.cancilleria.gov.co student visa pages (403)"],
    "mexico": ["Embassy of Mexico in India (bot check)"],
    "moldova": ["Moldovan embassy in India type D page (certificate error)"],
    "chile": ["Fees by nationality PDF (not readable)"],
    "bosnia-and-herzegovina": ["Higher education documents PDF (not readable)"],
})


# ---- next-40 batch E (checked 2026-12-24) ---------------------------------------------------------------------------
UG = "https://www.immigration.go.ug/services/student-pass"
RW = "https://www.migration.gov.rw/our-services/permit/study-research"
FJ = "https://www.immigration.gov.fj/student-permit-application"
TT = "https://ttconnect.gov.tt/visa-student-permit/"
GH = "https://gis.gov.gh/service/residence-permit-student/"

V.update({
    "uganda": {
        "visa_name": F("Student Pass", "For foreign nationals over 4 enrolled in a Ugandan institution", UG,
                       "this is granted to foreign nationals above the age of 4 years enrolled in a learning institution in Uganda."),
        "validity": F("3, 6 or 12 months", None, UG, "This can be for 3 months, 6 months & 12 months."),
        "fee": F("USD 100", "Paid when you apply; East African nationals exempt", UG, "USD 100 and this is payable at the point of application."),
        "biometrics": F("Biometric capture", "At an immigration office or the border, after approval", UG,
                        "Report to the immigration office/ border for biometric capture with all documents uploaded, payment receipts, approval letter and passport"),
        "portal": F("Uganda immigration online portal", None, UG, "the visas are available online through the Immigration portal"),
        "eligibility": F("Support letter and admission letter from your school", None, UG, "support letter from school; admission letter" + SUMMARY),
        "eligibility+": F("Passport valid at least 6 months", None, UG, "with at least 6 months' validity"),
    },
    "rwanda": {
        "visa_name": F("Student permit (U1)", None, RW, "Permit issued to a foreigner who is in Rwanda for study purposes."),
        "code": F("U1", None, RW, "Student (who is in Rwanda for study purposes)"),
        "validity": F("1 year", "Renewable", RW, "Valid for 1 year"),
        "fee": F("RWF 20,000", "Application fee", RW, "20,000Frw"),
        "portal": F("Irembo online portal", None, RW, "Click here to apply" + SUMMARY),
        "post_study": F("Permit for recent graduates", None, RW, "a foreign student who has just completed studies"),
        "post_study_options": F(("Permit for a student who has just completed studies", "Up to 1 year", "Needs your academic certificate and an employment contract; RWF 20,000"), None, RW,
                                "a foreign student who has just completed studies"),
        "types": F(("Holiday work permit", "P2", "Students of recognised higher institutions working in holidays", "Up to 1 year"), None, RW,
                   "P2 Student (of a recognized institution of high learning in Rwanda working during his/her holidays)"),
        "eligibility": F("School recommendation letter and sponsorship letter", None, RW, "Sponsorship letter"),
        "eligibility+": F("Original police clearance if you are over 18", None, RW, "original police clearance if over 18" + SUMMARY),
    },
    "fiji": {
        "visa_name": F("Student Permit", None, FJ, "Student Permits are issued to foreigners authorizing a person to study at local secondary, tertiary, vocational institutions or universities."),
        "validity": F("1 to 3 years", None, FJ, "Validity: One (01) to three (03) years."),
        "fee": F("FJD 321", "International students; paid once the permit is approved", FJ, "Base fee: International and Secondary school students FJD 321.00"),
        "biometrics": F("Medical report under 3 months old", None, FJ, "Medical reports less than three (3) months from the date of issue."),
        "portal": F("Immi Hub online portal", "International students apply from outside Fiji", FJ,
                    "International students and students attending non-exempted institutions must apply for the Student Permit while out of the country."),
        "eligibility": F("Acceptance letter for the current academic year", None, FJ, "Acceptance letter from school/institution for the current academic year."),
        "eligibility+": F("Sponsor's financial statement (bank statement or pay slip)", None, FJ, "Financial Statement from Sponsor, e.g. Bank Statement/Pay Slip."),
    },
    "trinidad-and-tobago": {
        "visa_name": F("Student Permit", "For full-time academic programmes", TT, "For foreign nationals accepted into full-time academic programmes in Trinidad and Tobago."),
        "fee": F("TTD 200", "Non-CARICOM nationals; non-refundable", TT, "Non-CARICOM Nationals: TTD 200"),
        "portal": F("Online portal (Immigration Division)", "Pay by Visa or Mastercard; permit sent by email", TT,
                    "Go to the official online portal and select Apply for Visa or Apply for Permit."),
        "eligibility": F("Passport valid at least 12 months", None, TT, "Valid passport (minimum 12 months)"),
        "eligibility+": F("Acceptance letter from a designated learning institution", None, TT, "Acceptance letter from a designated learning institution"),
    },
    "ghana": {
        "visa_name": F("Residence permit (student)", None, GH, "RESIDENCE PERMIT (STUDENT)"),
        "validity": F("The length of your studies", None, GH,
                      "is required by law to obtain a student permit to legally reside in the country throughout the length of their study"),
        "portal": F("Ghana Immigration Service", "Application letter from your school to the Comptroller-General", GH,
                    "Application letter from the school addressed to the Comptroller-General"),
        "eligibility": F("Admission letter and school fees receipts", None, GH, "Copies of Admission letter"),
        "eligibility+": F("Non-Citizen Identification card", None, GH, "Copy of Non-Citizen Identification card"),
    },
})
BLOCKED.update({
    "tanzania": ["https://visa.immigration.go.tz guidelines (certificate error)"],
    "nigeria": ["https://immigration.gov.ng student visa R7A (content loads by JavaScript)"],
    "guyana": ["moha.gov.gy student visa PDFs (text not readable)"],
    "ghana": ["https://mfa.gov.gh (HTTP 503)"],
})


# ---- third-40 batch 1 (checked 2026-12-24) --------------------------------------------------------------------------
BB = "https://immigration.gov.bb/pages/studentvisa.aspx"
AG = "https://immigration.gov.ag/frequently-asked-questions/student-permit-faqs/"
BS = "https://www.immigration.gov.bs/applying-to-stay/permit-to-reside/"
BS_FEES = "https://www.immigration.gov.bs/applying-to-stay/immigration-fee-scale/"
JM = "https://www.pica.gov.jm/immigration/extension-of-stays"
JM_VISA = "https://www.pica.gov.jm/immigration/entry-visa-requirements"
KN_EMB = "https://www.embassydc.gov.kn/faqs/"
KN_COL = "https://cfbc.edu.kn/student-visa-requirements-and-processes/"  # Clarence Fitzroy Bryant College (public)
KN_NOTE = " [as stated by Clarence Fitzroy Bryant College]"

V.update({
    "barbados": {
        "visa_name": F("Student visa", "Apply before entering Barbados", BB,
                       "A non-immigrant student desirous of pursuing a course of study in Barbados shall apply for a student visa before entering the island."),
        "validity": F("Provisional up to 4 months, then the rest of your course", None, BB,
                      "a final student visa for the remainder of the student's proposed duration of study will be issued"),
        "fee": F("BBD 300", "Application fee, paid when you apply", BB, "Application fee Bds $300.00"),
        "processing": F("Within 60 working days", "Final decision; provisional answer within 10 working days", BB,
                        "the guardian/parent/agent will be informed within 60 working days of the acceptance of the application"),
        "funds": F("Enough for fees, living and medical costs", "For your study period", BB,
                   "Evidence of financial support adequate for payment of school expense, living and medical expenses."),
        "portal": F("Barbados Immigration Department", "Forms H-1 and H-2, in hard copy", BB,
                    "Student visa applications should be submitted on the prescribed form to the Immigration Department as stated below"),
        "eligibility": F("Police certificate of character from each country you lived in 6+ months in the past 3 years", None, BB,
                         "A Certificate of Character from the Police of each country which you have lived for at least 6 months in the past 3 years."),
    },
    "antigua-and-barbuda": {
        "visa_name": F("Student permit", None, AG, "need a student permit to attend an educational institution in Antigua and Barbuda"),
        "validity": F("1 year at a time", "Renewed every year", AG, "Student permits are usually only granted for one year at a time."),
        "funds": F("Proof of financial support", "No amount published", AG, "Proof of financial support"),
        "work": F("Not allowed", "Unpaid work tied to your studies is allowed; longer internships need a work permit", AG,
                  "No. you cannot engage in gainful or unpaid occupation while being a holder of a student permit"),
        "biometrics": F("Health certificate", None, AG, "Health certificate"),
        "health_cover": F("Health insurance for extensions", "For the extension period", AG, "Evidence of health insurance coverage for the period of extension being sought"),
        "portal": F("Immigration Department, St. John's", None, AG, "Long and Thames Streets, St. John's, Antigua"),
        "work_rules": F("No gainful or unpaid work on a student permit", None, AG, "you cannot engage in gainful or unpaid occupation while being a holder of a student permit"),
        "work_rules+": F("Internships over 3 months need a work permit", None, AG, "A work permit is required if the intended employment is an internship for more than three months"),
    },
    "bahamas": {
        "visa_name": F("Permit to Reside (Annual Permit)", "For students attending school, college or university", BS, "Permit to Reside, also commonly known as an Annual Permit."),
        "fee": F("BSD 300 a year", "Plus a BSD 200 non-refundable processing fee", BS_FEES,
                 "For a residence permit for a person attending an institution of higher learning in The Bahamas on a full-time basis or as a trainee"),
        "processing": F("8 to 12 weeks", "When to ask the Consultation Unit for an update", BS, "within an 8 to 12 week period for an update of the process of the application"),
        "biometrics": F("Medical certificate", "Dated within 30 days of applying; police certificate from age 14", BS, "dated no earlier than 30 days of the application being submitted"),
        "portal": F("Letter and Form 1 to the Director of Immigration", "Stay outside the Bahamas while it is processed", BS,
                    "Persons applying for status in first instance should not be in the country during the processing of the application."),
        "types": F(("Permit to Reside for a dependant", "", "Spouse or children under 18; each applies separately", "BSD 300 a year"), None, BS_FEES,
                   "For a residence permit for a dependent for each year or part thereof $300"),
        "eligibility": F("Stay outside the Bahamas while your first application is processed", None, BS,
                         "Persons applying for status in first instance should not be in the country during the processing of the application."),
    },
    "jamaica": {
        "visa_name": F("Student extension of stay", "Entry stamp in the passport, category Student", JM,
                       "Foreign nationals that are enrolled in an educational institution registered by the Ministry of Education"),
        "processing": F("3 working days", "Extension of stay, all categories", JM, "Extensions of stays are processed within three (3) working days for all the categories."),
        "portal": F("PICA office, within 2 weeks of arrival", None, JM, "Students are required to visit PICA office within 2 weeks of their arrival into the island"),
        "eligibility": F("Indian nationals: no visa required to enter", "PICA list, updated 19 July 2023", JM_VISA, "INDIA (Commonwealth) NO Visa required"),
        "eligibility+": F("Visit the PICA office within 2 weeks of arrival", None, JM, "Students are required to visit PICA office within 2 weeks of their arrival into the island"),
        "eligibility++": F("Return ticket valid for 1 year", None, JM, "Return ticket valid for one (1) year"),
    },
    "saint-kitts-and-nevis": {
        "fee": F("USD 150", "Student visa (Embassy in Washington)", KN_EMB, "The fee is $150.00 (USD)."),
        "validity": F("1 year (August to July)", None, KN_COL, "Do note that Student Visas are valid for 1 year (August to July)." + KN_NOTE),
        "funds": F("At least USD 10,000", "Government requirement", KN_COL,
                   "The Government of St. Kitts and Nevis requires proof that prospective students have a minimum of US$10,000 or more to fund their expenses." + KN_NOTE),
        "biometrics": F("No fingerprints; TB and blood tests", "Health certificate and vaccinations", KN_COL, "Fingerprinting is not a requirement." + KN_NOTE),
        "portal": F("Through your institution, from outside the Federation", None, KN_EMB,
                    "No, you have to leave the Federation and apply for a student visa through the university of you interest."),
    },
})
BLOCKED.update({
    "grenada": ["https://immigration.gov.gd (DNS failure)", "Grenada visa requirements PDF (text not readable)"],
    "dominica": ["dominica.gov.dm (no student visa information published)"],
    "saint-lucia": ["https://www.govt.lc visa pages (redirect without target)", "immigration.gov.lc (DNS failure)"],
})


# ---- third-40 batch 2 (checked 2026-12-24) --------------------------------------------------------------------------
BZ = "https://immigration.gov.bz/permits/student-permit/"
CW = "https://immigrationcur.org/en/dep/stage-studie-2/"
PA = "https://www.panamadigital.gob.pa/InformacionTramite/solicitud-de-permiso-de-residente-temporal-por-razones-de-educacion"
UY = "https://www.gub.uy/ministerio-relaciones-exteriores/en/embassy-of-uruguay-in-sweden/student-visa"  # Uruguayan embassy in Sweden

V.update({
    "belize": {
        "visa_name": F("Student Permit", "Needed before the school year or semester starts", BZ,
                       "Person's interested in achieving an education in Belize must obtain a valid student permit before commencing a school year or semester."),
        "validity": F("1 semester (tertiary)", "1 school year for primary and secondary", BZ, "Tertiary Level school permits are issued to students permit enrolled for one semester."),
        "fee": F("BZ$750", "Per semester or school year, fee group including India (fees from 1 May 2020)", BZ,
                 "India, Nepal, Thailand and Burma Bangladesh, Pakistan & Sri Lanka BZ$750.00"),
        "processing": F("On submission", "A permit sticker is placed in your passport", BZ,
                        "The application is processed on submission and a Student Permit sticker is placed on the student passport."),
        "funds": F("Letter of financial support", "From a parent or sponsor, signed by a Justice of the Peace", BZ,
                   "A letter of Financial Support must be present either by the Parent or Sponsor, the letter must be signed by a Justice of the Peace"),
        "portal": F("In person at the Immigration Office", None, BZ, "You must apply at the Immigration Office."),
        "eligibility": F("Tertiary students from outside the region need a 1-year return ticket", None, BZ, "you must provide a 1 year return ticket."),
    },
    "curacao": {
        "visa_name": F("Residence permit for study", None, CW, "Then you have to submit an application for a residence permit with the purpose of study."),
        "fee": F("XCG 625", "First application, paid before you apply", CW, "For the first application, you have to pay an amount of XCG 625,=."),
        "processing": F("Up to 4 months", "Admission Office decision period", CW, "the Admission Office has 4 months to take a decision on your application"),
        "funds": F("XCG 1,000 a month", "Excluding tuition fees", CW,
                   "Show proof of sufficient means of subsistence (excluding tuition fees) of at least XCG 1.000, = per month"),
        "portal": F("Online, or by email for purposes not on the portal", None, "https://immigrationcur.org/en/dep/submit-application/",
                    "you must scan the application form and other required documents and send them in PDF format"),
        "eligibility": F("Registration at an educational institution in Curaçao", None, CW, "Registration at an educational institution in Curaçao;"),
        "eligibility+": F("Criminal background check under 3 months old", None, CW, "Criminal background check from the last place of residence (not older than 3 months)"),
    },
    "panama": {
        "visa_name": F("Temporary residence permit for education", "For full-time study at institutions recognised by the Ministry of Education", PA,
                       "Solicitud de Permiso de Residente Temporal por Razones de Educación"),
        "work": F("Not allowed", "Except internships and placements your school requires", PA,
                  "esta prohibido laborar, a excepción de las prácticas profesionales y pasantías, requeridas por el centro educativo." + TR_ES),
        "work_rules": F("No work, except internships and placements your school requires", None, PA,
                        "esta prohibido laborar, a excepción de las prácticas profesionales y pasantías, requeridas por el centro educativo." + TR_ES),
        "eligibility": F("Documents in Spanish or translated by an authorised translator, and apostilled", None, PA,
                         "Todo documento debe estar en idioma español de lo contrario debe ser traducido por un traductor público autorizado" + TR_ES),
    },
    "uruguay": {
        "visa_name": F("Student visa", "Then temporary residence in Uruguay", UY, "Student Visa"),
        "validity": F("Single entry, 30 days", "Apply for temporary residence within 30 days of entry", UY, "The student visa will be a single-entry visa."),
        "interview": F("Personal interview with the Consul", None, UY, "Personal interview with the Consul, to be fulfilled."),
        "eligibility": F("Enrolment certificate with the institution's Ministry of Education registration number", None, UY,
                         "the institution's registration or accreditation number from the Ministry of Education and Culture"),
        "eligibility+": F("Apply for temporary residence within 30 days of entry", None, UY,
                          "To process the respective temporary residency, the applicant will have a period of 30 days from the date of entry"),
    },
})
BLOCKED.update({
    "peru": ["gob.pe student status pages (HTTP 418, automated requests refused)"],
    "ecuador": ["gob.ec student temporary residence page (connection refused)"],
    "costa-rica": ["https://migracion.go.cr (HTTP 411)", "rree.go.cr visa PDF (403)"],
    "dominican-republic": ["https://migracion.gob.do study permits (403)"],
    "uruguay": ["No page of the Uruguayan embassy in India found; facts from the embassy in Sweden"],
})


# ---- third-40 batch 3 (checked 2026-12-24) --------------------------------------------------------------------------
ZW = "https://www.zimimmigration.gov.zw/?p=7277"
ET = "https://ics.gov.et/services/student-visa-application/"
SN = "https://www.interieur.gouv.sn/services/services-aux-usagers/carte-d-identite-d-etranger"
TR_FR = " [French page; English is a translation]"

V.update({
    "zimbabwe": {
        "visa_name": F("Student permit (residence permit)", "Form I.F.5", ZW, "Residence permit application form (I.F.5)"),
        "fee": F("USD 200", "Non-refundable; USD 300 per dependant", ZW, "Statutory non-refundable fee of US $200 and US $300/dependent."),
        "biometrics": F("Radiological certificate (chest X-ray)", "Plus a police clearance under 6 months old", ZW, "Radiological certificate"),
        "portal": F("Zimbabwean embassy or mission before travel", "With a Ministry of Education clearance letter", ZW, "Clearance letter from the Ministry of Education"),
        "eligibility": F("Proof of payment of fees in foreign currency", None, ZW, "Proof of payment of fees in foreign currency"),
        "eligibility+": F("Police clearance from your country, under 6 months old", None, ZW, "Police clearance from the country of origin not older than six months"),
        "eligibility++": F("Translations in English", None, ZW, "All translations should be in English and all copies of the original to be tendered"),
    },
    "ethiopia": {
        "visa_name": F("Student visa", None, ET, "The Student Visa is intended for foreign nationals who wish to study in Ethiopia."),
        "funds": F("Proof of sufficient means", "Plus proof of tuition payment or scholarship", ET, "Proof of sufficient financial means to support oneself during the stay"),
        "eligibility": F("Acceptance letter from an accredited Ethiopian institution", None, ET, "Acceptance letter from an accredited educational institution in Ethiopia"),
        "eligibility+": F("Passport valid at least 6 months", None, ET, "Valid passport with at least six months of validity"),
    },
    "senegal": {
        "types": F(("Foreigner identity card (residence)", "", "Students living in Senegal; tax stamp XOF 15,000", ""), None, SN, "Un timbre fiscal de 15 000 F CFA" + TR_FR),
        "eligibility": F("For the residence card: enrolment certificate for the current academic year", None, SN,
                         "Certificat d'inscription scolaire ou universitaire de l'année académique en cours (étudiants)" + TR_FR),
        "eligibility+": F("For the residence card: sponsorship or scholarship certificate from your embassy", None, SN,
                          "Certificat de confirmation de la prise en charge ou de la bourse délivré par l'ambassade de l'intéressé (étudiants)" + TR_FR),
    },
})
BLOCKED.update({
    "zambia": ["zambiaimmigration.gov.zm and mofa.gov.zm (DNS failure)"],
    "botswana": ["gov.bw study visa and residence permit pages (certificate errors)"],
    "namibia": ["https://mha.gov.na (DNS failure)", "NUST study permit announcement PDF (not readable)"],
    "morocco": ["https://consulat.ma visa pages (403)"],
    "tunisia": ["services.interieur.gov.tn (certificate error)", "diplomatie.gov.tn and mes.tn (connection refused)"],
    "senegal": ["diplomatie.sn (DNS failure)", "Senegal embassy in India visa page (redirect without target)"],
    "ethiopia": ["https://www.evisa.gov.et (no readable content)"],
})


# ---- third-40 batch 4 (checked 2026-12-24) --------------------------------------------------------------------------
MO = "https://www.gov.mo/en/services/ps-1479/ps-1479a/"
MN = "https://immigration.gov.mn/en/vizijn-zvshrl/tr-iregch/study/e4/"
BN_UBD = "https://ubd.edu.bn/service-and-administration/registrars-office/international-student-unit/"
BN_UTB = "https://www.utb.edu.bn/external-and-industry-relations-eir/corporate-communications-office-cco/incoming/visa-and-pass/"
BN_NOTE = " [as stated by a Brunei public university]"

V.update({
    "macau": {
        "visa_name": F("Special Authorization to Stay for Non-resident Students", None, MO,
                       "Special Authorization to Stay for Non-resident Students – Application/Renewal"),
        "validity": F("Until the end of your programme", None, MO, "Valid until the end date of the program;"),
        "fee": F("Free", None, MO, "Free of charge"),
        "processing": F("45 days", "From the working day after your documents are confirmed complete", MO,
                        "45days(processed from the next working day after the service unit receives and confirms"),
        "portal": F("Integrated Online System, then the Stay Subdivision in Taipa", "Apply before your current authorisation to stay expires", MO,
                    "should use the “Integrated Online System for Special Authorization to Stay for Non-resident Students”"),
    },
    "mongolia": {
        "visa_name": F("Study visa permission (E1 / E4)", "Up to 90 days; residence permit for longer stays", MN, "Apply for E4 visa permission (up to 90 days)"),
        "validity": F("Visa permission valid 60 days after issue", None, MN, "Visa permission is valid for 60 days after issuance"),
        "fee": F("MNT 2,500", "Visa permission, standard; MNT 5,000 expedited", MN, "Standard- 2500₮"),
        "processing": F("5 working days", "Expedited: 3 working days", MN, "Standard - 5 working days"),
        "funds": F("Proof of sufficient funds", "Tuition, or a legal entity paying for you (E4)", MN, "Proof of sufficient funds (tuition fee, legal entity paying on behalf of applicant)"),
        "biometrics": F("Medical examination", "Tested within 3 months (E4)", MN, "Medical examination (tested within 3 months)"),
        "portal": F("Online form, with a request from the inviting organisation", "Passport valid at least 180 days", MN, "Official request by inviting organization and legal entity"),
        "eligibility": F("Apply for a residence permit if you will stay more than 180 days in a year", None, MN,
                         "Short-term visitor must apply for residence permit if intended stay is more than 180 days in one year"),
    },
    "brunei": {
        "visa_name": F("Student Pass and visa", "Visa on arrival route for students", BN_UBD, "Application for Student Pass and Visa on Arrival (VOA)" + BN_NOTE),
        "fee": F("BND 20", "Single-entry visa; BND 50 multiple entry", BN_UTB, "Single Entry Visa (BND20)" + BN_NOTE),
        "processing": F("Within 2 weeks of arrival", "UTB route; another route says 2 weeks or 30 days", BN_UTB,
                        "within two (2) weeks from their date of arrival in Brunei Darussalam" + BN_NOTE),
        "biometrics": F("Medical fitness certificate", "Before you travel", BN_UBD, "Medical fitness certificate issued by a registered medical practitioner" + BN_NOTE),
        "health_cover": F("Valid insurance before travel", None, BN_UBD, "A copy of valid insurance that includes COVID-19 cover" + BN_NOTE),
        "eligibility": F("Passport valid at least 6 months", None, BN_UBD, "A valid passport (expiry date of not less than six months" + BN_NOTE),
        "eligibility+": F("Check visa rules with the Brunei Embassy or High Commission in your country", None, BN_UBD,
                          "International students are strongly advised to contact the Embassy/High Commission of Brunei Darussalam" + BN_NOTE),
    },
})
BLOCKED.update({
    "cameroon": ["diplocam.cm and evisacam.cm (no student category published)", "dgsn.cm visas page (404)"],
    "mozambique": ["https://migracao.gov.mz (DNS failure)", "https://www.minec.gov.mz (403)"],
    "cambodia": ["mfaic.gov.kh pages (request rejected)", "immigration.gov.kh (no readable content)"],
    "laos": ["immigration.gov.la (content loads by JavaScript)", "laoevisa.gov.la (connection refused)"],
    "myanmar": ["evisa.moip.gov.mm (content loads by JavaScript)", "Myanmar embassy New Delhi (DNS failure)"],
    "brunei": ["immigration.gov.bn (no student pass page found)"],
})


# ---- third-40 batch 5 (checked 2026-12-24) --------------------------------------------------------------------------
PK = "https://pakhcnewdelhi.org.pk/requirements-for-student-visa/"  # High Commission of Pakistan, New Delhi
MC = "https://monservicepublic.gouv.mc/en/themes/nationality-and-residency/residency/new-entrants/how-to-apply-for-a-residence-permit"
MC_RP = "https://monservicepublic.gouv.mc/en/themes/nationality-and-residency/residency/residents/the-residence-permit"
IM = "https://www.gov.im/categories/travel-traffic-and-motoring/immigration/study/"
IM_FEES = "https://www.gov.im/categories/travel-traffic-and-motoring/immigration/visa-application-forms-and-fees"
JE = "https://www.gov.je/Travel/InformationAdvice/Visitors/Pages/ApplyVisa.aspx"
IR = "https://studyiniran.saorg.ir/en/admission-guide"  # Student Affairs Organization, Ministry of Science

V.update({
    "pakistan": {
        "visa_name": F("Student visa", "Needs Ministry of Interior approval first", PK,
                       "Student visas cannot be issued by the High Commission without receiving approval from the Ministry of Interior in advance."),
        "fee": F("Rs. 120 per entry", "For Indian citizens, as printed by the High Commission in New Delhi", PK, "Rs. 120/- per entry for Indian citizens"),
        "funds": F("Sponsorship letter or proof of funds", "For academic and living costs", PK,
                   "Sponsorship Letter or evidence of adequate financial standing to support the academic/living expenses in Pakistan"),
        "portal": F("Your institution applies to the Ministry of Interior", "Then the High Commission in New Delhi issues the visa", PK,
                    "The Student visa is processed by the host/sponsor educational institution with the Ministry of Interior, Islamabad."),
        "eligibility": F("Admission letter from the Pakistani institution", None, PK, "Letter of Admission of the educational institution concerned in Pakistan."),
        "eligibility+": F("Copy of PAN card, Voter ID or Student ID showing your address", None, PK,
                          "Copy of the PAN Card/Voter ID/Student ID along with English translation clearly indicating the address."),
    },
    "monaco": {
        "visa_name": F("Temporary residence permit", "Apply with a French long-stay (type D) visa for Monaco", MC_RP, "Temporary permit (temporaire)"),
        "validity": F("1 year", "Renewable", MC_RP, "It is valid for one year and the fee for issuing a first permit is €80."),
        "fee": F("EUR 80", "First permit; renewal EUR 40", MC_RP, "It is valid for one year and the fee for issuing a first permit is €80."),
        "funds": F("Sufficient financial resources", "Bank reference from a Monaco bank, under 1 month old", MC,
                   "A bank reference in the approved format from a Monaco bank (less than 1 month old)"),
        "interview": F("Personal interview", "After your application is assessed", MC,
                       "Once your application has been assessed, you will be contacted by telephone to arrange a personal interview."),
        "portal": F("French consulate for a type D visa for Monaco, then Monaco's Residency Section", None, MC,
                    "You must apply for a long-stay visa (type D) for Monaco through the French Consulate closest to your most recent place of residence"),
        "eligibility": F("A visa is needed before you apply for the residence permit", None, MC, "You must have a visa in order to apply for a residence permit."),
        "eligibility+": F("Accommodation in Monaco and proof of student status", None, MC, "Accommodation in Monaco which is large enough to accommodate those living there"),
    },
    "isle-of-man": {
        "visa_name": F("Student visa (Student Route)", None, IM, "You can apply for a Student visa to study in the Isle of Man"),
        "work": F("20 hours a week", "In term at degree level (10 below degree level); full time in vacations", IM,
                  "For those on a course of degree level study; part-time during term time for no more than 20 hours per week"),
        "funds": F("Enough to live and pay for your course", "No amount published", IM, "Have enough money to support yourself and pay for your course"),
        "english": F("English at the required level", "IELTS speaking and listening test linked", IM, "Can speak, read, write and understand English to the required level"),
        "portal": F("UK Visas and Immigration online", "With a CAS from an Isle of Man licensed sponsor", IM, "Complete an application for entry clearance to the Isle of Man"),
        "work_rules": F("Up to 20 hours a week in term for degree-level study; 10 hours below degree level", None, IM,
                        "part-time during term time for no more than 20 hours per week"),
        "work_rules+": F("No full-time permanent job or self-employment", None, IM, "Take a full-time permanent job or be self-employed"),
        "types": F(("Leave to remain as a student (in the Isle of Man)", "", "Extend your stay", "GBP 558"), None, IM_FEES,
                   "Application for Leave to Remain as a Student £558"),
        "eligibility": F("Unconditional offer and a CAS from a licensed sponsor", None, IM, "The Student Route applies to students with an unconditional offer"),
        "eligibility+": F("The Student Route does not lead to settlement", None, IM, "Migrants who apply under the Student Route are not eligible to apply for settlement"),
    },
    "jersey": {
        "processing": F("5 weeks", "From your fingerprints and photo appointment", JE,
                        "Processing times start after you attend a visa application centre to give your fingerprints and photo."),
        "biometrics": F("Fingerprints and photo", "At a visa application centre", JE,
                        "Processing times start after you attend a visa application centre to give your fingerprints and photo."),
        "health_cover": F("No UK Immigration Health Surcharge", None, JE, "You don’t need to pay the UK Immigration Health Surcharge (IHS)."),
        "portal": F("UK visa application on GOV.UK", "Sent to Jersey for a decision", JE, "You apply through the UK for a student visa on GOV.UK."),
        "eligibility": F("Working after your studies needs a work permit", "Jersey does not recognise the UK Graduate visa", "https://www.gov.je/Working/WorkPermits/Pages/WorkPermitPolicy.aspx",
                         "Any student wishing to take employment in the Island after their studies will require a work permit." + SUMMARY),
    },
    "iran": {
        "visa_name": F("Education visa", "Apply after university admission", IR, "After university admission, you can apply for a visa through the Visa application website."),
        "types": F(("Family reunification visa", "", "Family of a student, after the education visa is issued", ""), None, IR,
                   "The students can apply for a family reunification visa after the education visa is issued."),
        "eligibility": F("Documents approved by the Iranian embassy or consulate in your country", None, "https://studyiniran.saorg.ir/",
                         "These documents must be approved by the embassy or consulate of the Islamic Republic of Iran in your country."),
    },
})
BLOCKED.update({
    "kosovo": ["mpb.rks-gov.net residence permit page (DNS failure)"],
    "liechtenstein": ["llv.li study permit pages (only menus readable)"],
    "papua-new-guinea": ["ica.gov.pg student visa (redirects to another host)", "PNG High Commission Canberra (DNS failure)"],
    "pakistan": ["https://visa.nadra.gov.pk student visa (403)"],
    "iran": ["Iranian MFA e-visa and embassy New Delhi (redirect loop)"],
})


# ---- India-specific facts for the India pair pages (embassy / official visa centre pages for applicants in India) ----
# field: (value, note, URL, exact quote). Scalars: fee_home, funds_home, processing_home, apply_route.
# Lists (key may end in + to add more rows): apply_at = (city, place, what), extra_documents = (type, document, note), faq = (q, a).
PAIR = {}

NL_IN = "https://www.netherlandsworldwide.nl/visa-the-netherlands/mvv-long-stay/apply-india"
SE_IN = "https://www.swedenabroad.se/en/about-sweden-non-swedish-citizens/india/going-to-sweden/biometrics-and-passport-checks/"
ES_IN = "https://www.exteriores.gob.es/Embajadas/nuevadelhi/en/ServiciosConsulares/Paginas/Consular/Visado-de-estudios.aspx"
IT_IN = "https://consmumbai.esteri.it/en/servizi-consolari-e-visti/servizi-per-il-cittadino-straniero/study-in-italy/"
SG_IN = "https://new-delhi.mfa.gov.sg/consular-services/visa-information/authorised-visa-agents/"

PAIR.update({
    "netherlands": {
        "apply_route": F("After the IND approves your permit, collect your MVV visa sticker at the Dutch embassy in New Delhi or a consulate-general in Bangalore or Mumbai.",
                         "Book through the VFS online appointment system within 3 months of the IND letter", NL_IN,
                         "says whether you can apply for an MVV visa sticker at the Dutch embassy in New Delhi or the consulate-general in Bangalore or Mumbai."),
        "processing_home": F("The MVV visa sticker can take up to 10 working days after your appointment.", None, NL_IN,
                             "It can take up to 10 working days before your MVV visa sticker is ready."),
        "apply_at": F(("New Delhi", "Embassy of the Netherlands", "Collect the MVV visa sticker, by appointment"), None, NL_IN,
                      "at the Dutch embassy in New Delhi or the consulate-general in Bangalore or Mumbai."),
        "apply_at+": F(("Bangalore", "Consulate-General of the Netherlands", "Collect the MVV visa sticker, by appointment"), None, NL_IN,
                       "at the Dutch embassy in New Delhi or the consulate-general in Bangalore or Mumbai."),
        "apply_at++": F(("Mumbai", "Consulate-General of the Netherlands", "Collect the MVV visa sticker, by appointment"), None, NL_IN,
                        "at the Dutch embassy in New Delhi or the consulate-general in Bangalore or Mumbai."),
        "extra_documents": F(("Identity", "Passport valid 6 months from the appointment, with 2 empty pages", "Plus a photocopy of the photo page"), None, NL_IN,
                             "valid for at least 6 months from the date of the appointment and contain at least 2 empty pages"),
        "extra_documents+": F(("Application", "Email from your institution with your V number", "Instead of the IND letter, for students"), None, NL_IN,
                              "The email from your educational institution containing your V number is sufficient."),
    },
    "sweden": {
        "apply_route": F("Give your biometrics at the Embassy of Sweden in New Delhi; no appointment is needed. You must also show your passport in person there before the permit is granted.",
                         None, SE_IN, "Biometrics for permit applications can only be submitted at the Embassy of Sweden in New Delhi."),
        "apply_at": F(("New Delhi", "Embassy of Sweden, 4-5 Nyaya Marg, Chanakyapuri", "Biometrics and passport check, in opening hours"), None, SE_IN,
                      "Biometrics for permit applications can only be submitted at the Embassy of Sweden in New Delhi."),
        "apply_at+": F(("Chennai and Kolkata", "Consulates of Sweden", "Collection of permit cards"), None, "https://www.swedenabroad.se/en/embassies/india-new-delhi/",
                       "Collection of permit cards" + SUMMARY),
        "extra_documents": F(("Identity", "Passport shown in person at the embassy", "Required before the Migration Agency grants a permit"), None, SE_IN,
                             "applicants for a residence permit must present their passport in-person at the Embassy before the Swedish Migration Agency can grant a permit."),
    },
    "spain": {
        "apply_route": F("Apply in person at a BLS visa application centre in India, by appointment, at least 2 months before your programme starts.",
                         "The Embassy in New Delhi accepts applications from its consular district", ES_IN, "Applications must be submitted at any BLS VAC with prior appointment through the following link."),
        "processing_home": F("The legal decision period is 1 month from the day after you apply; it can be longer if an interview or more documents are asked.",
                             None, ES_IN, "The legal period for reaching a decision is of 1 month from the day after the application submission date"),
        "apply_at": F(("BLS visa centres in India", "BLS International (Spain visa centre)", "Submit your application, by appointment"), None, ES_IN,
                      "Applications must be submitted at any BLS VAC with prior appointment through the following link."),
        "extra_documents": F(("Character", "Indian Police Clearance Certificate", "From the Regional Passport Office, apostilled by MEA; stays over 180 days"), None, ES_IN,
                             "Indian Police Clearance Certificate (PCC) must be issued by the Regional Passport Office and apostilled by the Ministry of External Affairs."),
        "extra_documents+": F(("Health", "Medical certificate", "Apostilled by MEA; stays over 180 days, valid 6 months"), None, ES_IN,
                              "It must be apostilled by the Ministry of External Affairs."),
        "extra_documents++": F(("Application", "Proof of residence in the consular district", None), None, ES_IN,
                               "proof of residence in the consular district" + SUMMARY),
    },
    "italy": {
        "apply_route": F("Pre-enrol on Universitaly, then apply for the D visa at VFS by appointment. Students in the Mumbai consulate area apply at VFS Mumbai (Mahalaxmi) or Cochin and attend a mandatory video interview.",
                         None, IT_IN, "can submit their visa application at one of the two VFS centers: Mumbai (Mahalaxmi) and Cochin"),
        "processing_home": F("Long-stay (D) applications can take up to 90 days from when the consulate receives them.", None, IT_IN,
                             "processing time of long-term visa applications (D type) can take up to 90 days from the day they are received"),
        "apply_at": F(("Mumbai (Mahalaxmi) and Cochin", "VFS Global, for the Consulate General in Mumbai", "Submit the visa and attend the video interview"), None, IT_IN,
                      "can submit their visa application at one of the two VFS centers: Mumbai (Mahalaxmi) and Cochin"),
        "extra_documents": F(("Academic", "Declaration of Value (DOV)", "Only if your Italian institution asks for it"), None, IT_IN,
                             "If Declaration of Value (DOV) is required by the Higher Education Institution, kindly refer to the information"),
        "faq": F(("Which states does the Italian consulate in Mumbai cover?",
                  "Chhattisgarh, Madhya Pradesh, Goa, Gujarat, Kerala, Maharashtra, Daman and Diu, and Dadra and Nagar Haveli. Students there apply at VFS Mumbai (Mahalaxmi) or Cochin."), None, IT_IN,
                 "can submit their visa application at one of the two VFS centers: Mumbai (Mahalaxmi) and Cochin"),
    },
    "singapore": {
        "apply_route": F("Indian nationals need an entry visa. Apply through an authorised visa agent of the Singapore High Commission, and for the Student's Pass online with ICA.",
                         None, SG_IN, "The Singapore High Commission's Authorized Visa Agents are located in the following states in India and Nepal."),
        "apply_at": F(("Delhi NCR, West Bengal, Rajasthan, Uttar Pradesh, Punjab", "Authorised visa agents of the Singapore High Commission", "Entry visa application"), None, SG_IN,
                      "The Singapore High Commission's Authorized Visa Agents are located in the following states in India and Nepal."),
    },
})
BLOCKED.update({"finland": BLOCKED.get("finland", []) + ["Embassy of Finland New Delhi and VFS (403)"]})

AT_IN = "https://www.bmeia.gv.at/en/austrian-embassy-new-delhi/travels-to-austria/entry-and-residence/how-to-apply"
AT_IN_V = "https://www.bmeia.gv.at/en/austrian-embassy-new-delhi/travels-to-austria/entry-and-residence/visa"
BE_IN = "https://india.diplomatie.belgium.be/en/travel-belgium/visa-belgium/visa-belgium-if-you-live-india"
PT_IN = "https://novadeli.embaixadaportugal.mne.gov.pt/en/consular-section/visas"
NO_IN = "https://www.norway.no/en/india/services-info/visitors-visa-res-permit/"
CZ_IN = "https://mzv.gov.cz/newdelhi/en/ko/news/temporary_suspension_of_decision_making.html"
CH_IN = "https://www.schweiz-indien.eda.admin.ch/en/embassy-of-switzerland"

PAIR.update({
    "austria": {
        "apply_route": F("Apply for the Residence Permit – Student in person at the Austrian Embassy in New Delhi, by appointment booked by email. After approval, lodge the visa D at VFS Global.",
                         "Consular fees are paid in INR at the current exchange rate", AT_IN, "have to be applied at the Austrian embassy in New Delhi in person"),
        "fee_home": F("EUR 218 permit + EUR 195 visa D, paid in INR", "At the current exchange rate", AT_IN, "Consular fees have to be paid in INR at the current exchange rate."),
        "apply_at": F(("New Delhi", "Austrian Embassy, EP-13 Chandragupta Marg, Chanakyapuri", "Residence permit application in person, by email appointment"), None, AT_IN,
                      "have to be applied at the Austrian embassy in New Delhi in person"),
        "apply_at+": F(("VFS Global centres in India", "VFS Global for Austria", "Lodge the visa D"), None, AT_IN, "D visas have to be lodged at our external service partner VFS."),
        "extra_documents": F(("Character", "Police clearance from India, under 3 months old", "Legalised, then translated into German"), None,
                             "https://oead.at/en/to-austria/entry-and-residence/residence-permit-student-no-mobility-programme",
                             "Police clearance certificate from your country of residence (in individual cases also from your country of origin)"),
        "extra_documents+": F(("Application", "Legalisation of Indian documents", "Can take months; then a sworn German translation"), None,
                              "https://oead.at/en/to-austria/entry-and-residence/residence-permit-student-no-mobility-programme",
                              "it may take several months to legalise the documents required for an application"),
    },
    "belgium": {
        "apply_route": F("Fill in the form on VisaOnWeb, print it and submit it with your documents at a Belgian visa application centre (VFS) in India within 30 days.",
                         "North and East India: Embassy in New Delhi; West and South India: Consulate General in Mumbai", BE_IN,
                         "submitted electronically to the VFS Visa Application Center (VAC)"),
        "fee_home": F("EUR 250 handling fee (paid in INR) + INR 2,750 service fee", "Handling fee at the embassy's exchange rate; not refunded if refused", BE_IN,
                      "Applicants submitting their files at the Belgian VAC shall be levied a service fee of INR 2750/- (inclusive of taxes)."),
        "apply_at": F(("VFS centres in India", "Belgian visa application centre (VFS)", "Submit the D visa, live photo taken"), None, BE_IN,
                      "your picture will be taken live (for all applicants – short stay AND long stay)."),
        "extra_documents": F(("Application", "Legalised Indian public documents", "Police clearance, diplomas, certificates"), None, BE_IN,
                             "have to be legalized before the submission in a visa file."),
        "extra_documents+": F(("Health", "Medical certificate from an embassy-certified doctor", "If your D visa type needs one; doctors in 8 Indian cities"), None, BE_IN,
                              "you might have to present a medical certificate you can obtain via one of the doctors certified by the Embassy / Consulate General of Belgium."),
    },
    "portugal": {
        "apply_route": F("Submit and pay at VFS only, in person, by appointment. Most of India applies at VFS Delhi for the Embassy in New Delhi; residents of Goa, Maharashtra, Daman and Diu, and Dadra and Nagar Haveli apply at the Mumbai, Pune or Goa centres for the Consulate General in Goa.",
                         "You must have lived in the consular area for at least 6 months", PT_IN,
                         "In india, the only service provider authorized to file portuguese visas is VFS."),
        "apply_at": F(("New Delhi", "VFS Delhi Portugal Application Center", "Submit and pay, Embassy jurisdiction"), None, PT_IN,
                      "The visa applications should be submitted and paid only to VFS Delhi Portugal Application Center"),
        "apply_at+": F(("Mumbai, Pune, Goa", "VFS centres for the Consulate General in Goa", "For Goa, Maharashtra, Daman and Diu, Dadra and Nagar Haveli"), None, PT_IN,
                       "your visa application has to be submitted at the Visa Application Centres of Mumbai, Pune and Goa"),
        "extra_documents": F(("Character", "Police Clearance Certificate", "From the Regional Passport Office, apostilled by MEA or an RPO"), None, PT_IN,
                             "it should be authenticated with an Apostille by the MEA or one of the RPO's"),
        "extra_documents+": F(("Health", "Travel insurance from an approved Indian insurer", "List on the embassy page"), None, PT_IN,
                              "Please refer to the list of approved Indian travel insurances:"),
    },
    "norway": {
        "apply_route": F("Book an appointment and hand in your application in person at a VFS centre in India; biometrics are mandatory. Applications go to the Embassy in New Delhi and then to UDI.",
                         None, NO_IN, "All applications must be handed in, in person, at one of the local VFS application centers."),
        "apply_at": F(("VFS centres in India", "VFS Global for Norway", "Hand in the application and give biometrics"), None, NO_IN,
                      "Please note that it is mandatory to give biometrics when applying for residence permit to Norway."),
    },
    "czechia": {
        "apply_route": F("Apply in person at the Embassy of the Czech Republic in New Delhi, with an interview and fingerprints.", None,
                         "https://mzv.gov.cz/jnp/en/information_for_aliens/long_stay_visa/study_long_term.html",
                         "Applications are lodged in person. An interview is held and fingerprints are collected."),
        "processing_home": F("Notice of 17 December 2026: the embassy still accepts applications, but the Ministry of the Interior cannot issue decisions for now.",
                             "The embassy cannot say when this will end", CZ_IN,
                             "the Ministry of the Interior cannot issue decisions on visa or residence applications"),
        "faq": F(("Can I apply for a Czech study visa from India now?",
                  "Yes. The Embassy in New Delhi still accepts long-term visa and residence applications, but its notice of 17 December 2026 says the Ministry of the Interior cannot issue decisions until services are restored."),
                 None, CZ_IN, "The acceptance of applications for long-term visas and residence permits at the Embassy in Delhi remains unaffected."),
    },
    "switzerland": {
        "apply_at": F(("New Delhi", "Embassy of Switzerland", "Pan-India visa support"), "Consulates General also in Mumbai and Bangalore", CH_IN,
                      "provides pan-India visa support, along with consular services"),
    },
})
BLOCKED.update({"hungary": BLOCKED.get("hungary", []) + ["Embassy of Hungary New Delhi (content loads by JavaScript)"]})

CN_IN = "http://in.china-embassy.gov.cn/eng/gdxw/202610/t20261022_12044936.htm"
CN_FEES = "https://www.visaforchina.cn/DEL4_EN/qianzhengyewu/jichuzhishi/feiyongbiaozhunjishixian"
EE_IN = "https://vm.ee/en/consular-visa-and-travel-information/visa-information/application-long-stay-d-visa"
KZ_IN = "https://www.gov.kz/memleket/entities/mfa-delhi/press/article/details/204180?lang=en"
GE_IN = "https://india.mfa.gov.ge/en/"

PAIR.update({
    "china": {
        "apply_route": F("From 26 October 2026 the Chinese Embassy in New Delhi and the Consulate General in Mumbai accept visa applications directly; the Kolkata consular district is handled by the Embassy for now.",
                         None, CN_IN, "the Chinese Embassy in India and the Chinese Consulate General in Mumbai will directly accept and process applications for Chinese visas"),
        "fee_home": F("INR 2,900 visa fee + INR 2,152 service fee", "Single entry, regular service at the visa centre; adjusted every quarter", CN_FEES, "Schedule of Fees (Unit: Rs)"),
        "processing_home": F("Regular service: collection expected on the 6th working day; express on the 4th.", "Chinese Visa Application Service Center, New Delhi", CN_FEES,
                             "Regular Service (6th working day collection Expected)"),
        "apply_at": F(("New Delhi", "Chinese Embassy in India", "Direct visa applications from 26 October 2026"), None, CN_IN,
                      "the Chinese Embassy in India and the Chinese Consulate General in Mumbai will directly accept and process applications for Chinese visas"),
        "apply_at+": F(("Mumbai", "Chinese Consulate General", "Direct visa applications from 26 October 2026"), None, CN_IN,
                       "the Chinese Embassy in India and the Chinese Consulate General in Mumbai will directly accept and process applications for Chinese visas"),
        "faq": F(("Where do Indian students apply for a Chinese X1 visa now?",
                  "From 26 October 2026 the Chinese Embassy in New Delhi and the Consulate General in Mumbai accept applications directly. Applicants in the Kolkata consular district apply through the Embassy for now."),
                 None, CN_IN, "Relevant services within the consular district of the Chinese Consulate General in Kolkata will temporarily be handled by the Chinese Embassy in India."),
    },
    "estonia": {
        "apply_route": F("Apply for the D visa in person at the Embassy of Estonia in New Delhi, which handles applicants from India; 10 fingerprints are taken.",
                         "Fill in the online form at eelviisataotlus.vm.ee first", EE_IN, "must be applied for in person in the applicant's country of residence"),
        "apply_at": F(("New Delhi", "Embassy of Estonia", "D visa application in person, fingerprints"), None, EE_IN, "India ... Embassy of Estonia in New Delhi"),
        "extra_documents": F(("Application", "Indian public documents legalised or apostilled", "And translated into Estonian or English"), None, EE_IN,
                             "must be legalized or certified with an apostille and translated either into Estonian or English"),
    },
    "kazakhstan": {
        "apply_route": F("Book online and submit at the Embassy of Kazakhstan in New Delhi (47B Hanuman Road), Monday, Tuesday, Thursday and Friday 9.30 to 12.30; collect from 15.00 to 16.00.",
                         "Embassy page last updated May 2025", KZ_IN,
                         "Submission of documents (by appointment): Daily (except Wednesdays, Saturdays and Sundays, as well as public holidays) from 09.30 to 12.30 pm."),
        "processing_home": F("5 working days from delivery of the documents.", "General figure on the embassy page", KZ_IN,
                             "From the moment of delivery of the package of documents to the service provider – 5 working days"),
        "apply_at": F(("New Delhi", "Embassy of Kazakhstan, 47B Hanuman Road", "Submit by appointment; collect without one"), None, KZ_IN, "Address: 47B, Hanuman Road, New Delhi"),
    },
    "georgia": {
        "apply_at": F(("New Delhi", "Embassy of Georgia (Consular Section), 169 Jor Bagh", "Consular services; book a visit through geoconsul.gov.ge"), None, GE_IN, "169 Jor Bagh, New Delhi - 110003"),
    },
})
BLOCKED.update({"lithuania": BLOCKED.get("lithuania", []) + ["Embassy of Lithuania New Delhi (403)"],
                "malta": BLOCKED.get("malta", []) + ["High Commission of Malta New Delhi (403)"],
                "cyprus": BLOCKED.get("cyprus", []) + ["High Commission of Cyprus New Delhi (403)"]})

BD_IN = "https://chennai.mofa.gov.bd/pages/static-pages/6952669a35ce18e1c05aa492"
UZ_IN = "https://www.uzbekembassy.in/consular-section/"
MU_IN = "https://passport.govmu.org/passport/?page_id=620"
MU_IN2 = "https://passport.govmu.org/passport/?page_id=605"
KG_IN = "https://www.evisa.e-gov.kg/get_information.php?lng=en"

PAIR.update({
    "bangladesh": {
        "fee_home": F("No visa fee for Indian nationals", None, BD_IN, "Visa fee is not applicable for Indian Nationals."),
        "apply_route": F("Fill in the form online at visa.gov.bd, print it and submit it with your documents at the Bangladesh mission covering your state.",
                         "Students' hotline at the Chennai mission: +91 73057 81777 (WhatsApp)", BD_IN,
                         "Printed copy of duly filled in application form (Apply online on https://www.visa.gov.bd/ link)"),
        "apply_at": F(("Chennai", "Deputy High Commission of Bangladesh", "Student visa application"), None, BD_IN,
                      "addressed to-The Visa Officer, Deputy High Commission for the People's Republic of Bangladesh, Chennai,"),
        "apply_at+": F(("Mumbai", "Deputy High Commission of Bangladesh", "For Maharashtra, Gujarat, Madhya Pradesh and Goa"), None, "https://mumbai.mofa.gov.bd/",
                       "The Mission is accredited to the states of Maharashtra, Gujarat, Madhya Pradesh, and Goa."),
        "extra_documents": F(("Identity", "Copy of Aadhaar or PAN card", None), None, BD_IN, "Copy of Adhaar/PAN card,"),
        "extra_documents+": F(("Application", "Utility bill copy (electricity or gas)", "Proof of address"), None, BD_IN, "Utility Bill Copy (Electricity/Gas),"),
    },
    "uzbekistan": {
        "apply_route": F("The Embassy of Uzbekistan in New Delhi (EP-40, Dr. S. Radhakrishnan Marg, Chanakyapuri) covers India; consular fees are paid into its bank account in INR or USD.",
                         "A personal interview may be required", UZ_IN,
                         "Consular district of the Embassy of Uzbekistan in India: India, Bangladesh, Butan, Nepal, Sri Lanka"),
        "apply_at": F(("New Delhi", "Embassy of Uzbekistan, EP-40 Dr. S. Radhakrishnan Marg", "Visa applications, Monday to Friday"), None, UZ_IN,
                      "Consular district of the Embassy of Uzbekistan in India: India, Bangladesh, Butan, Nepal, Sri Lanka"),
        "extra_documents": F(("Application", "Documents apostilled in India", "Accepted in Uzbekistan without further legalisation"), None, UZ_IN,
                             "All documents apostilled in India are accepted in Uzbekistan without legalization in the Consular section of the Embassy."),
    },
    "mauritius": {
        "fee_home": F("No visa fee", "Visas and extensions are issued free of charge", MU_IN2, "Visas and Extensions of stay are issued free of charge."),
        "processing_home": F("A complete visa application is issued within about 12 working days; apply at least one month before travel.", None, MU_IN,
                             "Visa will be issued as far as practicable within a period of twelve (12) working days"),
        "apply_route": F("Apply through a Mauritius diplomatic or consular office, and travel only after your study application is approved.", None, MU_IN2,
                         "Prospective students are advised to travel to Mauritius only after their application for study/training in Mauritius has been approved."),
    },
    "kyrgyzstan": {
        "apply_route": F("Apply online on the Kyrgyz e-Visa portal and pay by card instead of going to a Kyrgyz mission; do not buy your ticket before approval.",
                         "Register at your place of stay within 5 working days of arrival, unless your country is exempt", KG_IN,
                         "pay with your credit/debit card instead of applying through the Kyrgyz mission"),
    },
})
BLOCKED.update({k: BLOCKED.get(k, []) + [v] for k, v in {
    "russia": "Embassy of Russia New Delhi and Consulate Mumbai (connection reset)",
    "turkey": "Turkish Embassy New Delhi and consulates (DNS failure)",
    "south-korea": "Korean Embassy India and Consulate Mumbai (redirect loop)",
    "philippines": "Philippine Embassy New Delhi visa page (403)"}.items()})

TH_IN = "https://newdelhi.thaiembassy.org/en/page/visa"
LK_ETA = "https://www.eta.gov.lk/slvisa/"
LV_FEES = "https://www.mfa.gov.lv/en/visa-application-fees"
LV_IN = "https://www.mfa.gov.lv/en/india"

V["latvia"] = {"fee": F("EUR 90", "Long-stay visa", LV_FEES, "Long-stay visa / 90 EUR")}
PAIR.update({
    "thailand": {
        "apply_route": F("All applicants apply online on the Thailand e-Visa website; consular services at the Royal Thai Embassy in New Delhi are by appointment only.",
                         "Royal Thai Consulates-General also in Mumbai and Kolkata", TH_IN, "all applicants are required to apply for a visa through the website"),
        "fee_home": F("INR 7,000", "Non-Immigrant ED, single entry (Royal Thai Embassy New Delhi)", TH_IN,
                      "Non-immigrant B/ IB / ED / O/ F / RS / R / M Single 3 months 90 days 7,000 INR"),
        "apply_at": F(("New Delhi", "Royal Thai Embassy", "Consular services by appointment"), None, TH_IN, "Consular services are available by appointment only!!"),
        "apply_at+": F(("Mumbai and Kolkata", "Royal Thai Consulates-General", "Consular appointments and enquiries"), None, "https://mumbai.thaiembassy.org/en/",
                       "For consular appointments and inquiries"),
        "faq": F(("Can I use Thailand's visa exemption to study?", "No. The 30-day visa exemption for Indian ordinary passport holders is for tourism only; students apply for a Non-Immigrant ED visa online."),
                 None, TH_IN, "The 30-day visa exemption for Indian ordinary passport holders for tourism purposes ONLY"),
    },
    "sri-lanka": {
        "apply_route": F("Get an Electronic Travel Authorization (ETA) online before you arrive, then apply for the residence visa (educational category) at the Department of Immigration and Emigration in Colombo.",
                         "The free 30-day ETA for Indians is for tourists", LK_ETA,
                         "are required to obtain an Electronic Travel Authorization (ETA) prior to arrival in Sri Lanka"),
        "apply_at": F(("Colombo", "Department of Immigration and Emigration", "Residence visa application after arrival"), None,
                      "https://www.immigration.gov.lk/pages_e.php?id=18", "You can submit your visa application to the Department of Immigration & Emigration, Colombo."),
    },
    "maldives": {
        "apply_route": F("Your sponsor declaration (IM21) must be approved on the IMUGA portal before you travel; after arriving you have 30 days to apply for the student visa (IM23).",
                         None, "https://mnu.edu.mv/international-students/",
                         "Do remember you cannot start your journey to the Maldives before the Maldives Immigration approves this visa." + MV_NOTE),
    },
    "latvia": {
        "apply_route": F("Book an appointment with the Embassy of Latvia in New Delhi; visits are on site by prior appointment only.", None, LV_IN, "On-site only by prior appointment."),
        "apply_at": F(("New Delhi", "Embassy of Latvia, B8 Anand Niketan", "Consular services by appointment"), None, LV_IN, "On-site only by prior appointment."),
    },
})
BLOCKED.update({k: BLOCKED.get(k, []) + [v] for k, v in {
    "japan": "Embassy of Japan in India and VFS Japan India (403)",
    "nepal": "Embassy of Nepal New Delhi (certificate error)",
    "taiwan": "Taipei Economic and Cultural Center in India (403)"}.items()})

// Syllabus, duration, fee and scores of each exam, by slug (lib/exams.ts). Collected on EXAM_DETAILS_CHECKED from the pages in
// `sources`: the exam body's own site, or a university / government page where that could not be read (then `note` says so).
// Prices in other currencies were converted at that day's rates and rounded to US$5.
// Any other missing field was NOT confirmed: the page shows "Not available" for it. Never fill one from memory. See DUMMY_DATA_LOG.md.
export type ExamPart = [name: string, tests: string, length: string];
export type ExamDetails = {
  full?: string; // full name
  by?: string; // who runs it
  about?: string;
  level?: string; // the level the syllabus and duration below describe, for exams with one paper per level
  parts?: ExamPart[];
  duration?: string; // short: shown on cards
  mode?: string;
  when?: string;
  usd: string; // fee in US dollars, always filled; short: shown on cards. "About" = converted, a range or a reported price (feeNote says which)
  fee?: string; // the official price, when it is in another currency
  feeNote?: string;
  score?: string;
  validity?: string;
  note?: string;
  sources?: string[]; // the first one is the "official website" link
};

export const EXAM_DETAILS_CHECKED = "27 December 2026";

const FOUR = (r: string, l: string, w: string, s: string): ExamPart[] => [
  ["Reading", "Understanding written texts", r],
  ["Listening", "Understanding spoken language", l],
  ["Writing", "Writing your own texts", w],
  ["Speaking", "Speaking and taking part in a conversation", s],
];

export const EXAM_DETAILS: Record<string, ExamDetails> = {
  // ---- bachelor's admission
  sat: {
    by: "College Board",
    about: "A digital test of reading, writing and maths. Each section has two modules, and how you do in the first decides how hard the second is.",
    parts: [["Reading and Writing", "Reading short texts, grammar and expression", "54 questions, 64 minutes"], ["Math", "Mostly multiple choice, with some answers you type in", "44 questions, 70 minutes"]],
    duration: "2 h 14 min", mode: "Digital", usd: "US$111 outside the USA", feeNote: "US$68 registration plus a US$43 international fee, through June 2027. Late registration and changes cost extra.",
    score: "400 to 1600", sources: ["https://satsuite.collegeboard.org/sat/whats-on-the-test/structure", "https://satsuite.collegeboard.org/sat/registration/international-testing/fees"],
  },
  act: {
    by: "ACT",
    about: "A test of English, maths and reading. Science and writing are optional and do not change your Composite score.",
    parts: [["English", "Grammar, usage and style", "50 questions, 35 minutes"], ["Math", "Maths up to the beginning of grade 12", "45 questions, 50 minutes"], ["Reading", "Understanding passages", "36 questions, 40 minutes"], ["Science (optional)", "Reading and interpreting scientific information", "40 questions"], ["Writing (optional)", "One essay", "1 prompt"]],
    duration: "2 h 5 min, without the options", when: "Seven international test dates in 2026-27", score: "1 to 36",
    usd: "About US$190 outside the USA", feeNote: "US$70 in the USA. Science and writing cost extra. Confirm the price when you register.", sources: ["https://www.act.org/content/act/en/products-and-services/the-act.html", "https://www.act.org/content/act/en/products-and-services/the-act/registration/fees.html", "https://test-ninjas.com/act-guide-international-students"],
  },
  ap: {
    full: "Advanced Placement exams", by: "College Board",
    about: "College-level exams taken in high school, one per subject. Many universities in the USA give credit for good scores.",
    parts: [["Multiple choice", "The subject you chose", "Depends on the subject"], ["Free response", "Written answers in the subject you chose", "Depends on the subject"]],
    when: "Every May", usd: "US$129 per exam outside the USA", feeNote: "US$99 in the USA and Canada. Schools and test centres can charge more.", score: "1 to 5",
    sources: ["https://apstudents.collegeboard.org/what-is-ap", "https://apstudents.collegeboard.org/exam-policies-guidelines/exam-fees", "https://apstudents.collegeboard.org/about-ap-scores"],
  },
  esat: {
    full: "Engineering and Science Admissions Test", by: "UAT-UK",
    about: "You take Mathematics 1 and, for most courses, two more modules chosen by the course.",
    parts: [["Mathematics 1", "Taken by everyone", "27 questions, 40 minutes"], ["Two more modules", "From Mathematics 2, Biology, Chemistry and Physics, as your course asks", "27 questions, 40 minutes each"]],
    duration: "2 hours for most students", mode: "On a computer at a Pearson test centre", when: "October and January", usd: "About US$170 outside the UK and Ireland", fee: "£133 outside the UK and Ireland", feeNote: "£78 at test centres in the UK and Ireland. It depends on the test centre, not your nationality.",
    score: "1 to 9 for each module; no pass mark", sources: ["https://esat-tmua.ac.uk/about-the-tests/esat-test/", "https://esat-tmua.ac.uk/register/"],
  },
  tmua: {
    full: "Test of Mathematics for University Admission", by: "UAT-UK",
    about: "Tests mathematical thinking and reasoning for maths, computing and economics courses.",
    parts: [["Paper 1", "Applications of mathematical knowledge", "20 questions, 75 minutes"], ["Paper 2", "Mathematical reasoning", "20 questions, 75 minutes"]],
    duration: "2 h 30 min", mode: "On a computer at a Pearson test centre", when: "October and January", usd: "About US$170 outside the UK and Ireland", fee: "£133 outside the UK and Ireland", feeNote: "£78 at test centres in the UK and Ireland. It depends on the test centre, not your nationality.",
    score: "1 to 9 overall; no pass mark", sources: ["https://esat-tmua.ac.uk/about-the-tests/tmua-test/", "https://esat-tmua.ac.uk/register/"],
  },
  tara: {
    by: "UAT-UK",
    about: "Tests general thinking and writing skills. You do not need knowledge of any subject.",
    parts: [["Critical Thinking", "Understanding and judging arguments", "22 questions, 40 minutes"], ["Problem Solving", "Reasoning with information and numbers", "22 questions, 40 minutes"], ["Writing Task", "One essay from three questions, up to 750 words; not scored, sent to your universities", "40 minutes"]],
    duration: "2 hours", mode: "On a computer at a Pearson test centre", when: "October and January", usd: "About US$170 outside the UK and Ireland", fee: "£133 outside the UK and Ireland", feeNote: "£78 at test centres in the UK and Ireland. It depends on the test centre, not your nationality.",
    score: "1 to 9 for each multiple-choice part", sources: ["https://esat-tmua.ac.uk/about-the-tests/tara/", "https://esat-tmua.ac.uk/register/"],
  },
  testas: {
    full: "Test for Academic Studies", by: "g.a.s.t.",
    about: "Shows how well prepared you are for a first degree at a German university. You can take it in German or English.",
    parts: [["Core Module", "Figure sequences, mathematical equations and Latin squares", "90 minutes"], ["Subject Module", "Humanities, engineering, maths and sciences, economics, medicine or life sciences", "90 minutes"]],
    duration: "3 hours, plus a 30-minute break", mode: "Digital or on paper", usd: "About US$160", feeNote: "Based on the €150 fee listed for 2026.", sources: ["https://www.testas.de/en/", "https://www.testas.de/en/teilnehmende/the-digital-testas/structure-of-the-digital-testas", "https://www.gradding.com/blog/study-abroad/testas-exam"],
  },
  eju: {
    full: "Examination for Japanese University Admission for International Students", by: "JASSO",
    about: "You take the subjects your university asks for.",
    parts: [["Japanese as a Foreign Language", "Reading, listening and writing", "125 minutes"], ["Science", "Physics, chemistry and biology", "80 minutes"], ["Japan and the World", "Social studies and logical thinking", "80 minutes"], ["Mathematics", "Basic academic maths", "80 minutes"]],
    duration: "80 to 125 min per subject", usd: "About US$75 for one subject", fee: "JPY 12,000 for one subject", feeNote: "JPY 23,000 for two or three subjects. These are the 2026 fees in Japan; other countries set their own.",
    score: "0 to 200 per subject; Japanese 0 to 400, plus writing 0 to 50", validity: "2 years", sources: ["https://www.jasso.go.jp/en/ryugaku/eju/about/eju_guide/2026.html", "https://www.jasso.go.jp/en/ryugaku/eju/examinee/procedure/subject.html"],
  },
  "tolc-cent-s": {
    full: "CISIA admission tests", by: "CISIA",
    about: "TOLC is taken in Italian. For courses in English, the CEnT-S replaced the English TOLC tests from November 2025. The details here are for the CEnT-S.",
    level: "CEnT-S, November 2026 to October 2027",
    parts: [["Reading and comprehension", "Understanding texts", "10 questions, 30 minutes"], ["Mathematics", "Maths", "15 questions, 30 minutes"], ["Reasoning on texts and data", "Logic and data", "15 questions, 30 minutes"], ["Biology", "Biology", "10 questions, 20 minutes"], ["Chemistry", "Chemistry", "10 questions, 20 minutes"], ["Physics", "Physics", "5 questions, 10 minutes"]],
    duration: "2 h 20 min (CEnT-S)", usd: "About US$60", fee: "€55 (CEnT-S)", sources: ["https://www.cisiaonline.it/en/cent/all-about-CEnT/all-about-CEnT", "https://www.cisiaonline.it/en/cent/cent-s/structure-and-syllabus"],
  },
  "tr-yos": {
    full: "Türkiye Exam for Foreign Students", by: "ÖSYM",
    about: "Turkey's central exam for international applicants to bachelor's degrees.",
    parts: [["Quantitative reasoning", "Reasoning with numbers and shapes", "Part of the 80 questions"], ["Basic mathematics", "School maths", "Part of the 80 questions"]],
    duration: "1 h 40 min", validity: "2 years", note: "The format and validity come from a Turkish university's page. Check the current ÖSYM guide.",
    usd: "About US$20 to 75", feeNote: "Three price groups, by the country where you take it. In 2026 they were reported as 1,150, 1,650 and 3,700 Turkish lira.", sources: ["https://www.osym.gov.tr/", "https://iso.tarsus.edu.tr/en/page/tr-yos-exam/11628", "https://www.uni2study.com/articles/turkiye-tr-yos-exam-guide"],
  },
  "pce-unedasiss": {
    full: "Pruebas de Competencias Específicas", by: "UNED",
    about: "Subject exams for students with a foreign school qualification who apply to Spanish universities. You choose subjects that fit your degree.",
    validity: "3 academic years", duration: "90 min for maths", usd: "About US$40 to 150", feeNote: "Reported as €35 for one subject, up to €140 for six. UNEDasiss charges a separate fee to accredit your school qualification, and exam centres outside Spain can add their own.", sources: ["https://unedasiss.uned.es/", "https://practicapce.com/en/unedasiss/"],
  },
  csca: {
    full: "China Scholastic Competency Assessment",
    about: "A new exam for international applicants to bachelor's degrees in China. Your university says which subjects you need: Chinese, maths, physics or chemistry.",
    parts: [["Mathematics", "Multiple choice, in Chinese or English", "48 questions, 60 minutes"], ["Other subjects", "Professional Chinese, physics and chemistry, as your course asks", "Depends on the subject"]],
    duration: "60 to 90 min per subject", validity: "2 years", by: "China Scholarship Council", usd: "About US$65 for one subject", fee: "RMB 450 for one subject", feeNote: "RMB 700 for two or more subjects.", score: "0 to 100 for maths",
    note: "These details come from Shanghai government and Chinese university pages, because the official site could not be read. Confirm them on csca.cn.",
    sources: ["https://www.csca.cn/", "https://english.shanghai.gov.cn/en-FAQs-StudyinShanghai/20251218/134bb78943f640519e2185ff83051f5d.html"],
  },
  // ---- master's, MBA, PhD
  gre: {
    full: "GRE General Test", by: "ETS",
    about: "Tests reasoning and writing for graduate, business and law schools. Your first section decides how hard the second one is.",
    parts: [["Analytical Writing", "One essay", "30 minutes"], ["Verbal Reasoning", "Reading and vocabulary, in two sections", "27 questions, 41 minutes"], ["Quantitative Reasoning", "Maths and data, in two sections", "27 questions, 47 minutes"]],
    duration: "1 h 58 min", usd: "US$249", feeNote: "US$237.86 in China. ETS India lists its own price for India.", score: "130 to 170 for Verbal and Quantitative; 0 to 6 for Writing", validity: "5 years",
    sources: ["https://www.ets.org/gre/test-takers/general-test/prepare/test-structure.html", "https://www.ets.org/gre/test-takers/general-test/register/fees.html"],
  },
  "gre-subject": {
    full: "GRE Subject Tests", by: "ETS",
    about: "Tests your knowledge of one subject at bachelor's level.",
    parts: [["Mathematics", "Calculus 50%, algebra 25%, other topics 25%", "About 66 questions, 2 h 50 min"], ["Physics", "Undergraduate physics", "2 hours"], ["Psychology", "Undergraduate psychology", "2 hours"]],
    duration: "2 h to 2 h 50 min", mode: "On a computer", usd: "US$199", feeNote: "ETS India lists its own price for India.",
    sources: ["https://www.ets.org/gre/test-takers/subject-tests/about/content-structure.html", "https://www.ets.org/gre/test-takers/subject-tests/register/fees.html"],
  },
  gmat: {
    full: "Graduate Management Admission Test", by: "GMAC",
    about: "Tests the reasoning skills business schools look for.",
    parts: [["Quantitative Reasoning", "Maths problem solving", "21 questions, 45 minutes"], ["Verbal Reasoning", "Reading and critical reasoning", "23 questions, 45 minutes"], ["Data Insights", "Working with data from several sources", "20 questions, 45 minutes"]],
    duration: "2 h 15 min", mode: "At a test centre or online", usd: "US$275", feeNote: "US$300 online. The price can differ by country.", score: "205 to 805", validity: "5 years",
    sources: ["https://www.mba.com/exams/gmat-exam/about/exam-structure", "https://www.mba.com/exams/gmat-exam/scores"],
  },
  "executive-assessment": {
    by: "GMAC",
    about: "A shorter test for experienced professionals applying to an executive MBA.",
    parts: [["Integrated Reasoning", "Information from several sources and formats", "12 questions, 30 minutes"], ["Verbal Reasoning", "Reading and critical reasoning", "14 questions, 30 minutes"], ["Quantitative Reasoning", "Maths and data", "14 questions, 30 minutes"]],
    duration: "1 h 30 min", mode: "At a test centre or online", usd: "US$350", feeNote: "Plus any taxes.", validity: "5 years", sources: ["https://www.mba.com/exams/executive-assessment/about"],
  },
  // ---- English
  ielts: {
    full: "International English Language Testing System, Academic", by: "British Council, IDP and Cambridge",
    about: "IELTS shows universities how well you use English. It tests listening, reading, writing and speaking, and gives you a score from 0 to 9.",
    parts: [["Listening", "Two conversations and two monologues", "40 questions, about 30 minutes"], ["Reading", "Academic texts", "40 questions, 60 minutes"], ["Writing", "Academic writing", "60 minutes"], ["Speaking", "A spoken interview", "11 to 14 minutes"]],
    duration: "2 h 45 min", mode: "On a computer, at a test centre or online", score: "Bands 0 to 9", validity: "2 years",
    usd: "About US$180 to 455", feeNote: "Each country sets its own price.", sources: ["https://ielts.org/take-a-test/test-types/ielts-academic-test", "https://takeielts.britishcouncil.org/results", "https://www.reading.ac.uk/global-academy/english-language-tests/ielts/ielts-fees-and-forms", "https://www.ucae.manchester.ac.uk/ielts/test-dates-and-fees/"],
  },
  "ielts-ukvi": {
    full: "IELTS for UK Visas and Immigration", by: "British Council, IDP and Cambridge",
    about: "The same test as IELTS, with the same content and scoring, taken at a centre approved by the UK Home Office with extra security. Check whether your visa needs this version before you book.",
    parts: [["Listening", "Two conversations and two monologues", "40 questions, about 30 minutes"], ["Reading", "Academic texts", "40 questions, 60 minutes"], ["Writing", "Academic writing", "60 minutes"], ["Speaking", "A spoken interview", "11 to 14 minutes"]],
    duration: "2 h 45 min", mode: "At an approved test centre", score: "Bands 0 to 9",
    validity: "2 years", usd: "About US$255 to 295", feeNote: "Based on prices at a few test centres. It usually costs more than the standard IELTS.", sources: ["https://takeielts.britishcouncil.org/what-is-ielts/how-it-works/test-types/ielts-ukvi-selt", "https://ielts.org/test-centres/british-council-international-house-quito-ih-quito"],
  },
  toefl: {
    full: "Test of English as a Foreign Language, internet-based test", by: "ETS",
    about: "Tests academic English. The test changed in January 2026: it now adapts to your level and uses a 1 to 6 scale.",
    parts: [["Reading", "Completing words, daily-life texts and an academic passage", "About 50 items, 30 minutes"], ["Listening", "Responses, a conversation, an announcement and a talk", "About 47 items, 29 minutes"], ["Writing", "Building sentences, an email and an academic discussion", "12 items, 23 minutes"], ["Speaking", "Listen and repeat, and an interview", "11 items, 8 minutes"]],
    duration: "About 2 hours", mode: "On a computer, at a test centre or at home", score: "1 to 6, with a comparable 0 to 120 score until early 2028", validity: "2 years",
    usd: "About US$255", feeNote: "Reported prices run from about US$165 to US$475, by country. ETS shows yours when you register. Registering within 7 days of the test adds US$49.", sources: ["https://www.ets.org/toefl/test-takers/ibt/about/content.html", "https://www.ets.org/toefl/test-takers/ibt/register/fees.html", "https://lingoleap.ai/toefl/fees"],
  },
  pte: {
    full: "Pearson Test of English Academic", by: "Pearson",
    about: "Tests all four skills in one sitting on a computer. Results usually come in two days. The UKVI version is for UK visas that need it.",
    parts: [["Speaking and Writing", "9 question types", "76 to 84 minutes"], ["Reading", "5 question types", "23 to 30 minutes"], ["Listening", "8 question types", "31 to 39 minutes"]],
    duration: "About 2 hours", mode: "On a computer at a test centre", score: "10 to 90", validity: "2 years", usd: "About US$200 to 320", feeNote: "Based on reported prices in India, the USA and Australia. Pearson shows the exact price for your country.", sources: ["https://www.pearsonpte.com/pte-academic", "https://lumetest.com/pt/blog/pte-academic/quanto-custa-a-prova-pte"],
  },
  "duolingo-english-test": {
    by: "Duolingo",
    about: "An online English test you can take at home. Results usually come within two days. Check visa rules first: it is often not accepted for visas.",
    duration: "About 1 hour", mode: "Online, at home", usd: "US$70", feeNote: "The price changes often. Duolingo shows the current one when you buy the test.", sources: ["https://englishtest.duolingo.com/"],
  },
  "c1-advanced": {
    by: "Cambridge English", about: "A certificate of advanced English at level C1.",
    parts: [["Reading and Use of English", "Texts, grammar and vocabulary", "56 questions, 1 h 30 min"], ["Writing", "Two texts", "1 h 30 min"], ["Listening", "Understanding spoken English", "30 questions, about 40 minutes"], ["Speaking", "With one or two other candidates", "15 minutes per pair"]],
    duration: "About 4 hours", mode: "Digital or on paper", score: "180 to 199 on the Cambridge English Scale is level C1", validity: "No end date; some universities want a recent one", usd: "About US$205 to 280", feeNote: "Your exam centre sets the price. Centres we checked in Greece, Cyprus, Spain and the UK charge €190 to €238, or £220.", sources: ["https://www.cambridgeenglish.org/exams-and-tests/advanced/exam-format/", "https://www.ihlondon.com/new-price-list/exams/", "https://exams-catalunya.com/en/how-to-register/registration-fees-for-exams-and-tests/"],
  },
  "c2-proficiency": {
    by: "Cambridge English", about: "Cambridge's highest certificate, at level C2.",
    parts: [["Reading and Use of English", "Texts, grammar and vocabulary", "53 questions, 1 h 30 min"], ["Writing", "Two texts", "1 h 30 min"], ["Listening", "Understanding spoken English", "30 questions, about 40 minutes"], ["Speaking", "With one or two other candidates", "16 minutes per pair"]],
    duration: "About 4 hours", mode: "Digital or on paper", validity: "No end date; some universities want a recent one", usd: "About US$225 to 290", feeNote: "Your exam centre sets the price. Centres we checked in Greece, Cyprus, Spain and the UK charge €210 to €248, or £226.", sources: ["https://www.cambridgeenglish.org/exams-and-tests/proficiency/exam-format/", "https://www.ihlondon.com/new-price-list/exams/", "https://exams-catalunya.com/en/how-to-register/registration-fees-for-exams-and-tests/"],
  },
  languagecert: {
    full: "LanguageCert Academic", by: "LanguageCert", about: "Tests academic English from level B1 to C2.",
    parts: [["Listening", "Dialogues, a lecture and a debate", "30 questions, about 40 minutes"], ["Reading", "Vocabulary and academic texts", "50 minutes"], ["Writing", "A report or article, and a discursive text", "50 minutes"], ["Speaking", "Questions, role play, reading aloud and a presentation", "About 14 minutes"]],
    duration: "2 h 34 min", mode: "At a test centre or online", score: "Levels B1 to C2", usd: "About US$140 to 270", feeNote: "The price depends on the country, and on whether you take it online or at a test centre.", sources: ["https://www.languagecert.org/en/language-exams/english/languagecert-academic"],
  },
  cael: {
    full: "Canadian Academic English Language Test", by: "Prometric", about: "Tests the English used in Canadian universities. Some tasks combine reading, listening and writing on one topic.",
    parts: [["Speaking", "Two short questions and one on a graph or chart", "7 to 10 minutes"], ["Integrated Reading", "Short and long passages", "35 to 50 minutes"], ["Integrated Listening", "Short and long passages", "25 to 35 minutes"], ["Academic Unit A", "Reading, listening and one long written answer", "60 to 70 minutes"], ["Academic Unit B", "Reading, listening and one short written answer", "40 to 45 minutes"]],
    duration: "About 3 h 30 min", mode: "On a computer, at a test centre or at home", usd: "About US$205 in Canada", fee: "CAD 295 plus tax in Canada", feeNote: "Prices in other countries are different.", sources: ["https://www.cael.ca/take-cael/test-format/"],
  },
  oet: {
    full: "Occupational English Test", by: "OET", about: "English for 12 healthcare professions, such as nursing and medicine. Speaking and writing use tasks from your own profession.",
    parts: [["Listening", "Healthcare topics; the same for all professions", "About 40 minutes"], ["Reading", "Healthcare topics; the same for all professions", ""], ["Writing", "A letter from your profession, such as a referral", ""], ["Speaking", "Role plays from your profession", ""]],
    mode: "On paper, on a computer or at home", usd: "About US$385 to 455", fee: "AU$587", feeNote: "US$455 in the USA. Confirm the price when you book.", sources: ["https://oet.com/test/test-overview", "https://support.oet.com/articles/Knowledge/How-much-does-OET-cost"],
  },
  "oxford-ellt": {
    full: "Oxford English Language Level Test", by: "Oxford International", about: "Tests listening, reading, writing and speaking from level B1 to C1. Digital results come within 48 hours.",
    parts: FOUR("", "", "", ""), mode: "Online at home or at a test centre", usd: "About US$155", fee: "£120", sources: ["https://www.oxfordinternationalenglish.com/ellt/"],
  },
  password: {
    full: "Password Skills", by: "English Language Testing", about: "Four modules from level A2 to C1, usually arranged through the university you apply to.",
    parts: FOUR("1 h 15 min", "", "", ""), duration: "3 h 5 min", usd: "About US$50 to 115", feeNote: "Each university sets its own fee. UK universities we checked charge £40 to £90.", sources: ["https://www.englishlanguagetesting.co.uk/tests/password-skills/", "https://www.brunel.ac.uk/international/language-centre/brunelt-by-password-plus"],
  },
  "kaplan-kite": {
    full: "Kaplan International Tools for English", by: "Kaplan", about: "An online test that adapts to your level. Speaking and writing are marked by a person.",
    parts: [["Listening, Reading and Grammar", "Each part ends when the test knows your level", "No fixed time"], ["Writing", "Written tasks", ""], ["Speaking", "Recorded answers", ""]],
    mode: "Online", validity: "2 years", usd: "About US$150", feeNote: "Based on a reported price of £118. Check it with Kaplan or your university.", sources: ["https://www.kaplaninternational.com/", "https://www.findaphd.com/advice/blog/11770/what-you-need-to-know-about-kaplan-test-of-english"],
  },
  // ---- other languages
  testdaf: {
    full: "Test Deutsch als Fremdsprache", by: "g.a.s.t.", about: "A German test for university, recognised by all German universities.",
    parts: FOUR("About 55 minutes", "About 40 minutes", "About 60 minutes", "About 35 minutes"), duration: "About 3 h 10 min", mode: "On a computer at a test centre", usd: "About US$165 to 225", feeNote: "€210 in Germany. Some centres in other countries charge €155.", sources: ["https://www.testdaf.de/", "https://www.testdaf.de/de/teilnehmende/der-digitale-testdaf/aufbau-des-digitalen-testdaf/", "https://www.uni-wuerzburg.de/en/language-centre/languages/german-as-a-foreign-language/testdaf/", "https://www.tlu.ee/en/testdaf-0"],
  },
  dsh: {
    full: "Deutsche Sprachprüfung für den Hochschulzugang", by: "German universities", about: "A German test run by universities themselves. The written part comes first; if you pass it, you take the oral part. Times and fees depend on the university.",
    parts: [["Reading and academic language", "Understanding a text and its grammar", "Depends on the university"], ["Listening", "Understanding a talk", "Depends on the university"], ["Writing", "Writing a text", "Depends on the university"], ["Oral exam", "A short talk and a conversation", "Up to 20 minutes"]],
    score: "DSH-1 (57%), DSH-2 (67%) or DSH-3 (82%)", note: "These details come from German university pages. Check the page of the university where you will take it.",
    duration: "About 4 h written, plus the oral part", usd: "About US$85 to 215", feeNote: "Each university sets its own fee, usually €80 to €200.", sources: ["https://www.uni-due.de/dsh-info/pruefungsverlaufdsh.php", "https://www.uni-regensburg.de/zentrum-sprache-kommunikation/angebote/sprachpruefungen/dsh"],
  },
  "goethe-zertifikat": {
    by: "Goethe-Institut", about: "German certificates, one for each level. You can take the four modules together or one by one.", level: "level C1",
    parts: FOUR("65 minutes", "About 40 minutes", "75 minutes", "About 20 minutes per pair"), duration: "About 3 h 20 min (C1)", validity: "No end date; some universities want a recent one", usd: "About US$375 for C1", feeNote: "€349 for level C1 in Germany, or €114 for one module. Lower levels and other countries have other prices.", sources: ["https://www.goethe.de/en/spr/prf.html", "https://www.goethe.de/ins/be/en/spr/prf/gzc1/w24.html", "https://www.goethe.de/ins/de/en/m/prf/pre.html"],
  },
  telc: {
    by: "telc", about: "Language certificates. telc Deutsch C1 Hochschule is the version for university.", level: "telc Deutsch C1 Hochschule",
    parts: FOUR("90 minutes, with language elements", "About 40 minutes", "70 minutes", "About 16 minutes per pair"), duration: "3 h 40 min written (C1)", validity: "No end date; some universities want a recent one", usd: "About US$205 to 260", feeNote: "Your exam centre sets the price. Centres we checked in Germany charge €190 to €242 for telc Deutsch C1 Hochschule.", sources: ["https://www.telc.net/en/language-examinations/certificate-exams/german/telc-german-c1-university/", "https://www.uni-regensburg.de/zentrum-sprache-kommunikation/angebote/sprachpruefungen/telc-deutsch"],
  },
  osd: {
    full: "Österreichisches Sprachdiplom Deutsch", by: "ÖSD", about: "Austrian German certificates, one for each level. The written and oral parts can be taken separately.", level: "level C1",
    parts: FOUR("90 minutes", "About 40 minutes", "90 minutes", "15 to 20 minutes"), duration: "About 4 hours (C1)", mode: "On paper or digital", validity: "No end date; some universities want a recent one", usd: "About US$235 to 280", feeNote: "Your exam centre sets the price. Centres we checked in Austria charge €220 to €260 for level C1.", sources: ["https://osd.at/en/portfolio-item/osd-zertifikat-c1-zc1/", "https://sprachenzentrum.univie.ac.at/osd", "https://www.cib.or.at/oesd-c1-pruefung/zertifikat-c1/"],
  },
  delf: {
    full: "Diplôme d'études en langue française", by: "France Éducation international", about: "French diplomas for levels A1 to B2, one exam per level.", level: "level B2",
    parts: FOUR("1 hour", "30 minutes", "1 hour", "20 minutes"), duration: "2 h 30 min, plus speaking (B2)", score: "50 out of 100 to pass, with at least 5 out of 25 in each part", validity: "No end date", usd: "About US$190 for B2", feeNote: "The 2026 price at one centre in the USA (Seattle). Your exam centre sets the price, and lower levels cost less.", sources: ["https://www.france-education-international.fr/en/diplome/delf-tout-public/niveau-b2", "https://www.afseattle.org/exam-center/diplomas/"],
  },
  dalf: {
    full: "Diplôme approfondi de langue française", by: "France Éducation international", about: "French diplomas for levels C1 and C2, one exam per level.", level: "level C1",
    parts: FOUR("50 minutes", "40 minutes", "2 h 30 min", "30 minutes"), duration: "4 hours, plus speaking (C1)", score: "50 out of 100 to pass, with at least 5 out of 25 in each part", validity: "No end date", usd: "About US$245 for C1", feeNote: "The 2026 price at one centre in the USA (Seattle). Your exam centre sets the price.", sources: ["https://www.france-education-international.fr/en/article/dalf-c1", "https://www.afseattle.org/exam-center/diplomas/"],
  },
  tcf: {
    full: "Test de connaissance du français", by: "France Éducation international", about: "One test that shows your level of French. Speaking and writing are optional.",
    parts: [["Listening", "Understanding spoken French", "29 questions, 25 minutes"], ["Language structures", "Grammar", "18 questions, 15 minutes"], ["Reading", "Understanding written French", "29 questions, 45 minutes"], ["Speaking and writing (optional)", "Taken if your university asks", ""]],
    duration: "1 h 25 min, up to 2 h 37 min", validity: "2 years", usd: "About US$95 to 185", feeNote: "For the compulsory parts: €90 at a centre in France and £145 in London. Speaking and writing cost extra.", sources: ["https://www.france-education-international.fr/en/test/tcf-tout-public?langue=en", "https://cla.univ-fcomte.fr/?p=35341", "https://www.institut-francais.org.uk/certificates/general-tcf/"],
  },
  tef: {
    full: "Test d'évaluation de français", by: "CCI Paris Ile-de-France", about: "Shows your level of French. You take one to five parts, depending on why you need it.",
    parts: [["Reading", "Understanding written French", ""], ["Listening", "Understanding spoken French", ""], ["Vocabulary and syntax", "Words and grammar", ""], ["Written expression", "Writing", ""], ["Oral expression", "Speaking", ""]],
    validity: "2 years", usd: "About US$270 to 450", feeNote: "For the full exam at centres in Canada and the USA. Your exam centre sets the price, and taking fewer parts costs less.", sources: ["https://www.lefrancaisdesaffaires.fr/en/tests-diplomas/test-for-evaluating-french-tef/", "https://www.afcalgary.ca/examinations/tef-and-tef-canada", "https://frenchlibrary.org/?p=3737"],
  },
  dele: {
    full: "Diplomas de Español como Lengua Extranjera", by: "Instituto Cervantes", about: "Spanish diplomas for levels A1 to C2, one exam per level.", level: "level B2",
    parts: FOUR("36 items, 70 minutes", "30 items, 40 minutes", "2 tasks, 80 minutes", "3 tasks, 20 minutes"), duration: "3 h 30 min (B2)", when: "Several dates a year", validity: "No end date", usd: "About US$220 for B2", feeNote: "€204 for level B2 in Spain. The price depends on the level and country.", sources: ["https://examenes.cervantes.es/en/dele/what", "https://londres.cervantes.es/en/courses_spanish/students_spanish/dele_diplomas_info/exam_format.htm", "https://uc3m.es/languages/official-certificates-spanish-language/diploma-espanol-lengua-extranjera-dele"],
  },
  siele: {
    full: "Servicio Internacional de Evaluación de la Lengua Española", about: "One online exam that covers all levels of Spanish. You can take all four tests (SIELE Global) or some of them.", level: "SIELE Global",
    parts: FOUR("38 questions, 60 minutes", "38 questions, 55 minutes", "2 tasks, 50 minutes", "5 tasks, 15 minutes"), duration: "3 hours (Global)", mode: "On a computer at a test centre", score: "0 to 1000", validity: "5 years", usd: "About US$145 to 185", feeNote: "€135 to €175 for SIELE Global, by country. Taking only some of the tests costs less.", sources: ["https://siele.org/en/examen", "https://kololingo.com/research/exam-fees-by-country"],
  },
  cils: {
    full: "Certificazione di Italiano come Lingua Straniera", by: "University for Foreigners of Siena", about: "Italian certificates, one exam per level. B2 is often the level for university.", level: "level B2",
    parts: [["Listening", "Understanding spoken Italian", "About 30 minutes"], ["Reading", "Three tasks", "50 minutes"], ["Writing and language structures", "Written tasks and grammar", ""], ["Speaking", "A dialogue and a monologue", "10 to 15 minutes"]],
    when: "Usually June and December", validity: "No end date; some universities want a recent one", duration: "About 3 h 30 min, plus speaking (B2)", usd: "About US$110 for B2", feeNote: "€105 at one centre in Italy (Ca' Foscari, Venice). Your exam centre sets the price.", sources: ["https://cils.unistrasi.it/", "https://www.unive.it/web/en/15359/international-certification-cils"],
  },
  celi: {
    full: "Certificazione della Lingua Italiana", by: "University for Foreigners of Perugia", about: "Italian certificates, one exam per level. CELI 3 is level B2.", level: "CELI 3 (B2)",
    parts: [["Written part", "Reading, writing, language and listening", ""], ["Oral part", "Speaking", ""]],
    score: "At least 84 points in the written part and 33 in the oral part (B2)",
    usd: "About US$90 to 160 for B2", feeNote: "Your exam centre sets the price. The Italian Cultural Institutes in Athens and Barcelona listed €85 and €150.", sources: ["https://www.unistrapg.it/", "https://www.unistrapg.it/sites/default/files/docs/certificazioni/celi-3-valutazione.pdf", "https://iicbarcellona.esteri.it/wp-content/uploads/2026/05/INFO-CELI-2026-ita.pdf"],
  },
  plida: { by: "Società Dante Alighieri", about: "Italian certificates for levels A1 to C2, one exam per level, held at more than 300 centres.", usd: "About US$75 to 250 for B2", feeNote: "Your exam centre sets the price. Centres we checked in Europe charge €70 to €100; one in the USA charges US$250.", sources: ["https://plida.dante.global/en", "https://www.dantegraz.at/plida", "https://theitalianculturalcenter.org/event-6461467"] },
  jlpt: {
    full: "Japanese-Language Proficiency Test", about: "Five levels, from N5 (easiest) to N1. There is no speaking or writing part.", level: "levels N1 and N2",
    parts: [["Vocabulary, grammar and reading", "Language knowledge and reading", "N1: 110 minutes. N2: 105 minutes"], ["Listening", "Understanding spoken Japanese", "N1: 55 minutes. N2: 50 minutes"]],
    duration: "About 2 h 45 min (N1)", score: "0 to 180. Pass mark: 100 for N1, 90 for N2, with a minimum in each part", validity: "No end date; some universities want a recent one", by: "Japan Foundation and JEES", usd: "About US$45 to 135", feeNote: "US$135 for N1 to N3 in the USA and JPY 7,500 in Japan (December 2025). Each country sets its own price.", sources: ["https://www.jlpt.jp/e/", "https://www.jlpt.jp/e/guideline/results.html", "https://aatj.org/jlpt-us", "https://www.lingobright.com/statistics/jlpt-fees-compared-across-countries/"],
  },
  topik: {
    full: "Test of Proficiency in Korean", by: "NIIED", about: "TOPIK I is for beginners. TOPIK II, for higher levels, is the one universities usually look at.", level: "TOPIK II on a computer (IBT)",
    parts: [["Listening", "Understanding spoken Korean", "35 minutes"], ["Reading", "Understanding written Korean", "40 minutes"], ["Writing", "Written answers", "50 minutes"]],
    duration: "2 h 5 min (TOPIK II, computer)", mode: "On paper or on a computer", note: "The times are from the Hong Kong exam authority's guide to the computer test. The paper test is longer.",
    validity: "2 years", usd: "About US$40 to 110", feeNote: "For TOPIK II: KRW 55,000 on paper or KRW 95,000 on a computer in Korea, and HK$850 on a computer in Hong Kong. Each country sets its own price.", sources: ["https://www.topik.go.kr/", "https://www.hkeaa.edu.hk/en/IPE/TOPIK/TOPIK.html", "https://seoulstart.com/guides/topik-registration-guide"],
  },
  hsk: {
    full: "Hanyu Shuiping Kaoshi", by: "Chinese Testing International", about: "China's Chinese test. A new version with nine levels, HSK 3.0, began in December 2026, so check which version your university wants.",
    validity: "2 years", duration: "About 80 to 105 min, plus speaking (levels 4 and 5)", usd: "About US$50 to 90, plus speaking", feeNote: "For levels 4 and 5 at centres in the UK and Hong Kong. The speaking test can cost extra.", sources: ["https://www.chinesetest.cn/HSK", "https://english.beijing.gov.cn/studyinginbeijing/news/202512/t20251222_4355931.html", "https://confucius.leeds.ac.uk/what-we-offer/exams/hsk/", "https://www.yccla.cuhk.edu.hk/hsk"],
  },
  torfl: {
    full: "Test of Russian as a Foreign Language (TRKI)", about: "Russian certificates, one exam per level, each with five parts.",
    parts: [["Vocabulary and grammar", "Words and grammar", ""], ["Reading", "Understanding written Russian", ""], ["Listening", "Understanding spoken Russian", ""], ["Writing", "Writing in Russian", ""], ["Speaking", "Speaking in Russian", ""]],
    score: "66% in each part to pass", note: "These details come from a university test centre. Times and fees depend on the level and centre.", duration: "3 h 50 min (B1), 4 h 40 min (B2)", usd: "About US$85 to 130", feeNote: "CAD 120 to 185, by level, at one centre in Canada. Each centre sets its own price.", sources: ["https://hcmc.uvic.ca/torfl/whatIsTested.php", "https://hcmc.uvic.ca/torfl/howMuch.php"],
  },
  caple: { full: "Centro de Avaliação e Certificação de Português Língua Estrangeira", by: "University of Lisbon", about: "European Portuguese certificates, one exam per level. DIPLE is level B2.", validity: "No end date; some universities want a recent one", duration: "About 3 h 10 min, plus speaking (B2)", usd: "About US$145 for B2", feeNote: "€135 for DIPLE (B2), €115 for B1 and €95 for A2 at a centre in Portugal.", sources: ["https://caple.letras.ulisboa.pt/", "https://esght.ualg.pt/en/caple-exams"] },
  "celpe-bras": {
    by: "Inep", about: "Brazil's official Portuguese test. One exam covers all levels.",
    parts: [["Written part", "Four writing tasks, based on a video, an audio and two texts", "3 hours"], ["Oral part", "A face-to-face conversation", "20 minutes"]],
    duration: "3 h 20 min", when: "Twice a year", usd: "About US$45 to 190", feeNote: "Each test centre sets the fee. For the second 2026 edition Inep suggested R$ 259 in Brazil, and US$190 at centres abroad.", sources: ["https://www.gov.br/inep/pt-br/areas-de-atuacao/avaliacao-e-exames-educacionais/celpe-bras", "https://agenciabrasil.ebc.com.br/educacao/noticia/2026-08/inscricoes-para-exame-de-proficiencia-em-portugues-terminam-quinta"],
  },
  // ---- medicine and health
  mcat: {
    full: "Medical College Admission Test", by: "AAMC", about: "Asked for by all US medical schools and many in Canada.",
    parts: [["Biological and Biochemical Foundations", "Biology and biochemistry", "59 questions, 95 minutes"], ["Chemical and Physical Foundations", "Chemistry and physics", "59 questions, 95 minutes"], ["Psychological, Social and Biological Foundations", "Psychology and sociology", "59 questions, 95 minutes"], ["Critical Analysis and Reasoning", "Reading and reasoning", "53 questions, 90 minutes"]],
    duration: "6 h 15 min, 7 h 30 min with breaks", usd: "US$490 outside the USA and Canada", feeNote: "US$360 registration plus a US$130 international fee, for 2027 test dates.", score: "472 to 528", validity: "Many schools do not accept scores older than 3 years",
    sources: ["https://students-residents.aamc.org/about-mcat-exam/about-mcat-exam", "https://students-residents.aamc.org/register-mcat-exam/mcat-scheduling-fees"],
  },
  ucat: {
    full: "University Clinical Aptitude Test", by: "UCAT Consortium", about: "Tests thinking skills and judgement, not science knowledge. There is no negative marking.",
    parts: [["Verbal Reasoning", "Reading and judging information", "44 questions, 22 minutes"], ["Decision Making", "Logic and decisions", "35 questions, 37 minutes"], ["Quantitative Reasoning", "Working with numbers", "36 questions, 26 minutes"], ["Situational Judgement", "Choosing the right behaviour", "69 questions, 26 minutes"]],
    duration: "Just under 2 hours", mode: "On a computer", score: "900 to 2700, plus a Situational Judgement band 1 to 4", validity: "That year's applications only", usd: "About US$145 outside the UK", feeNote: "2026 prices: £115 outside the UK and £70 in the UK. For Australia and New Zealand it is AU$335 there, or AU$405 overseas. The 2027 fees are expected around March 2027.", sources: ["https://www.ucat.ac.uk/about-ucat/test-format/", "https://www.ucat.ac.uk/faqs/", "https://ucat.edu.au/about-ucat/ucat-anz-test-cycle"],
  },
  gamsat: {
    full: "Graduate Medical School Admissions Test", by: "ACER", about: "For graduates applying to medicine and other health courses. You take it over two sittings.",
    parts: [["Written Communication", "Two essays, taken online", "2 essays"], ["Humanities and Social Sciences", "Reasoning with texts", "62 questions"], ["Biological and Physical Sciences", "Reasoning in science", "75 questions"]],
    duration: "5 h 15 min", mode: "On a computer: online and at a test centre", when: "March and September", usd: "About US$380 to 415", fee: "AU$582, £303 or €387", feeNote: "Australia AU$582, UK £303, Ireland €387. Singapore adds an AU$213 levy.", validity: "Differs by country and university", sources: ["https://gamsat.acer.org/about-gamsat", "https://gamsat.acer.org/register/fees"],
  },
  imat: {
    full: "International Medical Admissions Test", by: "Italian Ministry of Universities (MUR)", about: "One exam a year for medicine taught in English at Italian public universities. It covers reasoning, biology, chemistry, physics and maths.",
    duration: "1 h 40 min", when: "Once a year", note: "We only confirmed the duration on preparation websites. The rules change each year, so read the ministry's decree on Universitaly.", validity: "That year's applications only", usd: "About US$140", feeNote: "Based on the €130 fee reported for 2025. The exact fee appears on Universitaly when you register.", sources: ["https://www.universitaly.it/", "https://leapscholar.com/blog/imat-exam-fees/"],
  },
  dat: {
    full: "Dental Admission Test", by: "American Dental Association", about: "Accepted by all US dental schools and some in Canada.",
    parts: [["Survey of the Natural Sciences", "Biology and chemistry", "100 questions"], ["Perceptual Ability", "Shapes and space", "90 questions"], ["Reading Comprehension", "Understanding scientific texts", "50 questions"], ["Quantitative Reasoning", "Maths", "40 questions"]],
    duration: "5 h 15 min in total", mode: "At a Prometric test centre", when: "All year", usd: "US$600 (2027, reported)", feeNote: "The 2027 fee is in the 2027 candidate guide.", score: "200 to 600", sources: ["https://www.ada.org/education/testing/exams/dental-admission-test-dat"],
  },
  oat: {
    full: "Optometry Admission Test", by: "American Dental Association", about: "For applicants to optometry schools in the USA and Canada.",
    parts: [["Survey of the Natural Sciences", "Biology, general and organic chemistry", "90 minutes"], ["Reading Comprehension", "Understanding scientific texts", "60 minutes"], ["Physics", "Physics", "50 minutes"], ["Quantitative Reasoning", "Maths", "45 minutes"]],
    duration: "5 h 5 min with breaks", mode: "At a Prometric test centre", when: "All year", usd: "US$535", feeNote: "July 2026 to June 2027.", score: "200 to 400", sources: ["https://oat.ada.org/"],
  },
  // ---- law
  lsat: {
    full: "Law School Admission Test", by: "LSAC", about: "Tests reading and reasoning for law school. The format changes a little from August 2027.",
    parts: [["Multiple choice", "Reading Comprehension and Logical Reasoning: three scored sections and one unscored", "4 sections, 35 minutes each"], ["Argumentative Writing", "One essay taken online; not scored", "Taken separately"]],
    duration: "2 h 20 min, plus the essay", usd: "US$253", feeNote: "August 2026 to June 2027. Most applicants also pay for LSAC's document service (US$219) and US$45 per school report.", score: "120 to 180", validity: "Up to 5 testing years",
    sources: ["https://www.lsac.org/lsat/about", "https://www.lsac.org/lsat/register-lsat/lsat-cas-fees", "https://www.lsac.org/lsat/lsat-scoring"],
  },
  lnat: {
    full: "National Admissions Test for Law", by: "LNAT Consortium", about: "Tests reading and argument, not knowledge of law. Universities also see your essay.",
    parts: [["Section A", "Multiple choice on 12 passages", "42 questions, 95 minutes"], ["Section B", "One essay from three topics; not scored", "40 minutes"]],
    duration: "2 h 15 min", mode: "On a computer at a Pearson VUE centre", when: "From 1 September each year; universities set deadlines", validity: "That year's applications only", usd: "About US$155 outside the UK and EU", fee: "£120 outside the UK and EU", feeNote: "£75 at UK and EU test centres. It depends on the test centre, not your nationality.", score: "Out of 42", sources: ["https://lnat.ac.uk/what-is-lnat/test-format/", "https://lnat.ac.uk/registration/paying-for-your-test/"],
  },
};

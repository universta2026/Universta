// Study-abroad exams (/exams and /exams/<slug>).
// The list comes from data/study-abroad-exams.pdf (December 2026), the places from data/Study abroad tests by country.xlsx
// (lib/exam-places.ts) and the syllabus, duration and fees from the exam bodies (lib/exam-details.ts).
// TEMPORARY: it lives here until the backend serves it. Pages only use getExams / getExam / EXAM_PLACES, so only those change then.
import { EXAM_DETAILS, type ExamDetails } from "./exam-details";
import { EXAM_PLACES } from "./exam-places";

export type ExamGoal = "bachelors" | "masters" | "mba" | "health" | "law";
export type ExamCategory = "undergraduate" | "postgraduate" | "english" | "language" | "health" | "law";

type Row = {
  slug: string;
  name: string;
  use: string; // "Mainly used for"
  category: ExamCategory;
  goals: ExamGoal[];
  countries: string[]; // named in the PDF
  more?: boolean; // also used in places the PDF does not name
  match?: RegExp; // how the country sheet names it
  language?: string;
};
// What cards and the finder need. `places` = the PDF's countries plus the ones the country sheet names it for.
export type Exam = Omit<Row, "match" | "countries"> & { places: string[]; duration?: string; fee: string }; // fee in US dollars

export const EXAMS_UPDATED = "December 2026";

export const EXAM_GOALS: { value: ExamGoal; label: string; typical: string }[] = [
  { value: "bachelors", label: "Bachelor's", typical: "English test, plus the SAT or ACT for some universities" },
  { value: "masters", label: "Master's or PhD", typical: "English test, plus the GRE if the program asks for it" },
  { value: "mba", label: "MBA", typical: "English test, plus the GMAT or GRE" },
  { value: "health", label: "Medicine and health", typical: "English test, plus the subject exam for that country" },
  { value: "law", label: "Law", typical: "English test, plus the subject exam for that country" },
];

const US = "United States", UK = "United Kingdom", CA = "Canada", AU = "Australia", NZ = "New Zealand", IE = "Ireland";
const EUROPE = [UK, IE, "Germany", "France", "Italy", "Spain", "Portugal"]; // the PDF only says "Europe"
const ANY: ExamGoal[] = EXAM_GOALS.map((g) => g.value);

const rows = (category: ExamCategory, goals: ExamGoal[], list: (Omit<Row, "category" | "goals"> & Partial<Row>)[]): Row[] => list.map((e) => ({ category, goals, ...e }));
const tests = (language: string, list: [slug: string, name: string][]) => list.map(([slug, name]) => ({ slug, name, language, use: `Proof of ${language} for courses taught in ${language}`, countries: [] }));

const ROWS: Row[] = [
  ...rows("undergraduate", ["bachelors"], [
    { slug: "sat", name: "SAT", use: "USA, plus some universities elsewhere", countries: [US], more: true, match: /\bSAT\b/ },
    { slug: "act", name: "ACT", use: "USA (alternative to the SAT)", countries: [US], match: /\bACT\b/ },
    { slug: "ap", name: "AP", use: "USA and Canada; college credit or a stronger application", countries: [US, CA] },
    { slug: "esat", name: "ESAT", use: "Engineering and science at selected UK universities", countries: [UK] },
    { slug: "tmua", name: "TMUA", use: "Maths, computing and economics at selected UK universities", countries: [UK] },
    { slug: "tara", name: "TARA", use: "Selected courses at some UK universities", countries: [UK] },
    { slug: "testas", name: "TestAS", use: "Germany (international applicants)", countries: ["Germany"] },
    { slug: "eju", name: "EJU", use: "Japan", countries: ["Japan"] },
    { slug: "tolc-cent-s", name: "TOLC / CEnT-S", use: "Italy", countries: ["Italy"] },
    { slug: "tr-yos", name: "TR-YÖS", use: "Turkey", countries: ["Turkey"] },
    { slug: "pce-unedasiss", name: "PCE (UNEDasiss)", use: "Spain", countries: ["Spain"] },
    { slug: "csca", name: "CSCA", use: "China (new; check whether your university needs it)", countries: ["China"] },
  ]),
  ...rows("postgraduate", ["masters"], [
    { slug: "gre", name: "GRE General", use: "Master's and PhD, and many MBA programs", countries: [], more: true, goals: ["masters", "mba"], match: /\bGRE\b/ },
    { slug: "gre-subject", name: "GRE Subject", use: "Maths, physics and psychology", countries: [], more: true },
    { slug: "gmat", name: "GMAT", use: "MBA and business master's", countries: [], more: true, goals: ["masters", "mba"], match: /\bGMAT\b/ },
    { slug: "executive-assessment", name: "Executive Assessment (EA)", use: "Executive MBA", countries: [], more: true, goals: ["mba"] },
  ]),
  ...rows("english", ANY, [
    { slug: "ielts", name: "IELTS Academic", use: "Accepted almost everywhere", countries: [], more: true, match: /\bEnglish\b/ },
    { slug: "ielts-ukvi", name: "IELTS for UKVI", use: "UK visas that need a Secure English Language Test", countries: [UK] },
    { slug: "toefl", name: "TOEFL iBT", use: "USA, Canada, Europe, Australia and others", countries: [US, CA, AU, ...EUROPE], more: true },
    { slug: "pte", name: "PTE Academic / PTE Academic UKVI", use: "Australia, UK, New Zealand, Canada", countries: [AU, UK, NZ, CA], more: true },
    { slug: "duolingo-english-test", name: "Duolingo English Test (DET)", use: "Many universities, especially in the USA; often not accepted for visas", countries: [US], more: true },
    { slug: "c1-advanced", name: "Cambridge C1 Advanced", use: "UK, Europe, Australia", countries: [AU, ...EUROPE] },
    { slug: "c2-proficiency", name: "Cambridge C2 Proficiency", use: "UK, Europe, Australia", countries: [AU, ...EUROPE] },
    { slug: "languagecert", name: "LanguageCert", use: "UK and some other countries", countries: [UK], more: true },
    { slug: "cael", name: "CAEL", use: "Canada", countries: [CA] },
    { slug: "oet", name: "OET", use: "Healthcare courses and registration", countries: [], more: true, goals: ["health"] },
    { slug: "oxford-ellt", name: "Oxford ELLT", use: "Selected universities, mostly in the UK", countries: [UK] },
    { slug: "password", name: "Password", use: "Selected universities, mostly in the UK", countries: [UK] },
    { slug: "kaplan-kite", name: "Kaplan (KITE)", use: "Selected universities, mostly in the UK", countries: [UK] },
  ]),
  ...rows("language", ANY, [
    ...tests("German", [["testdaf", "TestDaF"], ["dsh", "DSH"], ["goethe-zertifikat", "Goethe-Zertifikat"], ["telc", "telc"], ["osd", "ÖSD"]]),
    ...tests("French", [["delf", "DELF"], ["dalf", "DALF"], ["tcf", "TCF"], ["tef", "TEF"]]),
    ...tests("Spanish", [["dele", "DELE"], ["siele", "SIELE"]]),
    ...tests("Italian", [["cils", "CILS"], ["celi", "CELI"], ["plida", "PLIDA"]]),
    ...tests("Japanese", [["jlpt", "JLPT"]]),
    ...tests("Korean", [["topik", "TOPIK"]]),
    ...tests("Chinese", [["hsk", "HSK"]]),
    ...tests("Russian", [["torfl", "TORFL"]]),
    ...tests("Portuguese", [["caple", "CAPLE"], ["celpe-bras", "CELPE-Bras"]]),
  ]),
  ...rows("health", ["health"], [
    { slug: "mcat", name: "MCAT", use: "Medicine in the USA and Canada", countries: [US, CA], match: /\bMCAT\b/ },
    { slug: "ucat", name: "UCAT", use: "Medicine and dentistry in the UK, Australia and New Zealand", countries: [UK, AU, NZ] },
    { slug: "gamsat", name: "GAMSAT", use: "Graduate-entry medicine in Australia, the UK and Ireland", countries: [AU, UK, IE] },
    { slug: "imat", name: "IMAT", use: "English-taught medicine in Italy", countries: ["Italy"] },
    { slug: "dat", name: "DAT", use: "Dentistry in the USA (Canada has its own version)", countries: [US] },
    { slug: "oat", name: "OAT", use: "Optometry in the USA and Canada", countries: [US, CA] },
  ]),
  ...rows("law", ["law"], [
    { slug: "lsat", name: "LSAT", use: "USA and Canada", countries: [US, CA] },
    { slug: "lnat", name: "LNAT", use: "Selected UK universities", countries: [UK] },
  ]),
];

export const EXAM_CATEGORIES: { id: ExamCategory; tab: string; title: string; intro: string }[] = [
  { id: "undergraduate", tab: "Bachelor's admission", title: "Admission exams for a bachelor's degree", intro: "Many are used in one country only, so start with where you want to study." },
  { id: "postgraduate", tab: "Master's, MBA, PhD", title: "Admission exams for a master's, MBA or PhD", intro: "Not every program asks for one. Check your program's page first." },
  { id: "english", tab: "English tests", title: "English language tests", intro: "Most students need one of these, whatever they study." },
  { id: "language", tab: "Other languages", title: "Tests for other languages", intro: "For courses that are not taught in English." },
  { id: "health", tab: "Medicine and health", title: "Exams for medicine, dentistry and other health courses", intro: "The exam depends on the country and the course." },
  { id: "law", tab: "Law", title: "Exams for law", intro: "The exam depends on the country." },
];

// Exams students ask about that are not used for degree admission. The finder's search shows these lines too.
export const EXAM_NOTES = {
  migration: "IELTS General Training, PTE Core and CELPIP are mainly for migration or work, not degree admission.",
  neet: "Indian students: NEET-UG is generally required if you want to study MBBS abroad and later practise in India.",
  licensing: "Licensing exams (to practise, not for admission): USMLE (USA), PLAB/UKMLA (UK), AMC (Australia), NCLEX (nursing), FMGE/NExT (India).",
  ended: "BMAT, PCAT and SAT Subject Tests have ended, though older lists may still show them.",
};

const EXAMS: Exam[] = ROWS.map(({ match, countries, ...e }) => {
  const named = EXAM_PLACES.filter((p) => (e.language ? p.languages.includes(e.language) : e.category === "english" ? match?.test(p.languages) : match?.test(p.entrance)));
  return { ...e, places: [...new Set([...countries, ...named.map((p) => p.name)])], duration: EXAM_DETAILS[e.slug].duration, fee: EXAM_DETAILS[e.slug].usd };
});

export const getExams = (): Exam[] => EXAMS;
export function getExam(slug: string): { exam: Exam; details: ExamDetails } | null {
  const exam = EXAMS.find((e) => e.slug === slug);
  return exam ? { exam, details: EXAM_DETAILS[slug] } : null;
}

// Study-abroad exams (/exams and /exams/<slug>): the shapes the API returns (backend/app/routers/exams.py).
// The data lives in the database (exams, exam_sections, exam_places, ...), loaded from data/exams_data.xlsx by
// backend/dev/scripts/loaders/load_exams.py. Fetch it with getExamList / getExamPage in lib/api.ts.
// null = not confirmed: the page shows "Not available", never a guess.

export type ExamCategory = "undergraduate" | "postgraduate" | "english" | "language" | "health" | "law";

// What cards and the finder need. `places` = where it is used, in page order.
export type Exam = {
  slug: string;
  name: string;
  use: string; // "Mainly used for"
  category: ExamCategory;
  language: string | null; // only for tests of a language other than English
  more: boolean; // also used in places not listed
  places: string[];
  duration: string | null;
  fee: string; // in US dollars, as text ("About ...", ranges)
};

export type ExamCategoryInfo = { id: ExamCategory; tab: string; title: string; intro: string };
export type ExamPlace = { name: string; languages: string; entrance: string };
export type ExamList = { categories: ExamCategoryInfo[]; exams: Exam[]; places: ExamPlace[] };

// The short facts at the top of an exam page.
export type ExamDetails = {
  full: string | null; // full name
  by: string | null; // who runs it
  about: string | null;
  duration: string | null;
  usd: string; // fee in US dollars, as on the cards
  validity: string | null;
  official: string | null; // official website
  checked: string; // date the short facts were checked
};

export type GuideSection = {
  id: string;
  name: string;
  time: string;
  questions: string;
  summary: string;
  parts: { part: string; what: string; amount: string }[];
  types: { type: string; task: string }[]; // question types, or what a task can ask
  criteria: { name: string; meaning: string }[]; // how an examiner marks it (empty = marked right or wrong)
  marking: string | null; // how the examiner's points become the section's score
  rules: string[]; // what costs you marks
  study: string[];
  practise: string[];
  example: { title: string; text: string[]; answer: string | null } | null; // our own text, not a real test question
};

export type ScoreTable = { title: string; text: string | null; head: string[]; rows: string[][]; note: string | null };

export type ExamGuide = {
  intro: string[];
  need: { situation: string; answer: string }[];
  versions: { name: string; who: string; differs: string }[];
  sections: GuideSection[];
  schedule: { order: string; section: string; time: string; work: string | null }[];
  scheduleNote: string;
  ways: { name: string; where: string; how: string; results: string }[];
  waysNote: string | null;
  testDay: string[];
  feesIntro: string;
  fees: { where: string; local: string; usd: string }[];
  feesNote: string;
  extraFees: { what: string; when: string | null; price: string }[];
  extraFeesNote: string | null;
  scoreSteps: { title: string; text: string }[];
  scoreTables: ScoreTable[];
  levels: { score: string; level: string; meaning: string }[];
  targets: { where: string; score: string; detail: string; source: string }[];
  after: { title: string; text: string }[];
  steps: { title: string; text: string }[];
  faq: { q: string; a: string }[];
};

export type ExamPage = { exam: Exam; details: ExamDetails; guide: ExamGuide };

export const EXAMS_UPDATED = "December 2026";

// Exams students ask about that are not used for degree admission. Page text: page_content "exams" / "notes"
// (editable in Directus); these are the fallbacks when there are no rows.
export const EXAM_NOTES = {
  migration: "IELTS General Training, PTE Core and CELPIP are mainly for migration or work, not degree admission.",
  neet: "Indian students: NEET-UG is generally required if you want to study MBBS abroad and later practise in India.",
  licensing: "Licensing exams (to practise, not for admission): USMLE (USA), PLAB/UKMLA (UK), AMC (Australia), NCLEX (nursing), FMGE/NExT (India).",
  ended: "BMAT, PCAT and SAT Subject Tests have ended, though older lists may still show them.",
};
export type ExamNotes = typeof EXAM_NOTES;

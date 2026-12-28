// The shape of a full student guide, and a short way to write one (used by the other files in this folder).
// Every list is flat rows of the same shape, so each one becomes one database table / one Excel sheet, keyed by exam slug.
export type GuideSection = {
  id: string;
  name: string;
  time: string;
  questions: string;
  summary: string;
  parts: { part: string; what: string; amount: string }[];
  types: { type: string; task: string }[]; // question types, or what a task can ask
  criteria: { name: string; meaning: string }[]; // how an examiner marks it (empty = marked right or wrong)
  marking?: string; // how the examiner's points become the section's score
  rules: string[]; // what costs you marks
  study: string[];
  practise: string[];
  example?: { title: string; text: string[]; answer: string };
};

export type ScoreTable = { title: string; text?: string; head: string[]; rows: string[][]; note?: string };

export type ExamGuide = {
  intro: string[];
  need: { situation: string; answer: string }[];
  versions: { name: string; who: string; differs: string }[];
  sections: GuideSection[];
  schedule: { order: string; section: string; time: string; work: string }[];
  scheduleNote: string;
  ways: { name: string; where: string; how: string; results: string }[];
  waysNote?: string;
  testDay: string[];
  feesIntro: string;
  fees: { where: string; local: string; usd: string }[];
  feesNote: string;
  extraFees: { what: string; when: string; price: string }[];
  extraFeesNote?: string;
  scoreSteps: { title: string; text: string }[];
  scoreTables: ScoreTable[];
  levels: { score: string; level: string; meaning: string }[];
  targets: { where: string; score: string; detail: string; source: string }[];
  after: { title: string; text: string }[];
  steps: { title: string; text: string }[];
  faq: { q: string; a: string }[];
  sources: string[];
};

type Two = [string, string][];
type Three = [string, string, string][];

type SectionInput = {
  parts: Three;
  types?: Two;
  criteria?: Two;
  marking?: string;
  rules?: string[];
  study: string[];
  practise: string[];
  example?: [title: string, text: string[], answer: string];
};

export function sec(name: string, time: string, questions: string, summary: string, s: SectionInput): GuideSection {
  return {
    id: name.toLowerCase().normalize("NFD").replace(/[^a-z0-9]+/g, " ").trim().replaceAll(" ", "-"),
    name, time, questions, summary,
    parts: s.parts.map(([part, what, amount]) => ({ part, what, amount })),
    types: (s.types ?? []).map(([type, task]) => ({ type, task })),
    criteria: (s.criteria ?? []).map(([name, meaning]) => ({ name, meaning })),
    marking: s.marking,
    rules: s.rules ?? [],
    study: s.study,
    practise: s.practise,
    example: s.example && { title: s.example[0], text: s.example[1], answer: s.example[2] },
  };
}

type GuideInput = {
  intro: string[];
  need: Two;
  versions?: Three;
  sections: GuideSection[];
  schedule?: Three; // left out = the sections in order
  scheduleNote: string;
  ways?: [string, string, string, string][];
  waysNote?: string;
  testDay: string[];
  feesIntro?: string;
  fees: Three;
  feesNote: string;
  extraFees?: Three;
  extraFeesNote?: string;
  scoreSteps: Two;
  scoreTables?: ScoreTable[];
  levels?: Three;
  targets?: [string, string, string, string][];
  after: Two;
  steps: Two;
  faq: Two;
  sources: string[];
};

const titled = (rows: Two) => rows.map(([title, text]) => ({ title, text }));

export function guide(g: GuideInput): ExamGuide {
  return {
    intro: g.intro,
    need: g.need.map(([situation, answer]) => ({ situation, answer })),
    versions: (g.versions ?? []).map(([name, who, differs]) => ({ name, who, differs })),
    sections: g.sections,
    schedule: (g.schedule ?? g.sections.map((s): [string, string, string] => [s.name, s.time, s.questions])).map(([section, time, work], i) => ({ order: String(i + 1), section, time, work })),
    scheduleNote: g.scheduleNote,
    ways: (g.ways ?? []).map(([name, where, how, results]) => ({ name, where, how, results })),
    waysNote: g.waysNote,
    testDay: g.testDay,
    feesIntro: g.feesIntro ?? "What it costs, and what can add to the price.",
    fees: g.fees.map(([where, local, usd]) => ({ where, local, usd })),
    feesNote: g.feesNote,
    extraFees: (g.extraFees ?? []).map(([what, when, price]) => ({ what, when, price })),
    extraFeesNote: g.extraFeesNote,
    scoreSteps: titled(g.scoreSteps),
    scoreTables: g.scoreTables ?? [],
    levels: (g.levels ?? []).map(([score, level, meaning]) => ({ score, level, meaning })),
    targets: (g.targets ?? []).map(([where, score, detail, source]) => ({ where, score, detail, source })),
    after: titled(g.after),
    steps: titled(g.steps),
    faq: g.faq.map(([q, a]) => ({ q, a })),
    sources: g.sources,
  };
}

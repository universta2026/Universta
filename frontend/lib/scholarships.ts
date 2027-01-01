// Types, labels and rules of the scholarship pages (/scholarships and /scholarships/<slug>). The list itself is in lib/scholarship-list.ts,
// kept apart so the finder does not send every scholarship's full text to the browser.

export type Level = "Bachelor's" | "Master's" | "PhD";
export type Funding = "full" | "partial" | "loan";

export type Base = {
  slug: string;
  name: string;
  by: string;
  type: (typeof TYPES)[number];
  where: string[]; // destination countries, named as in the countries table; empty = any country abroad
  whereLabel?: string; // when the countries are not a fixed list
  eu?: boolean; // also found under every EU country
  levels: Level[];
  funding?: Funding;
  amount: string; // one line for the card
  about: string;
  notCovered?: string[];
  open?: "any" | string[]; // nationalities: any foreign student, or these countries. Left out = we have not confirmed which countries
  except?: string[]; // with open "any": the countries that cannot apply
  confirmed?: string[]; // with open left out: countries we did confirm, although not the full list
  who: string[];
  steps: { title: string; text: string }[];
  dates: string; // the application round in words
  opens?: string; // ISO dates of the current round, only when published
  closes?: string;
  note?: string;
  sources: string[];
};

/** Types of cost, in the order the pages show them. */
export const COVERAGE = { tuition: "Tuition", living: "Living costs", travel: "Travel", visa: "Visa", housing: "Housing", health: "Health cover", other: "Other support" };
export type Cover = keyof typeof COVERAGE;

/** How the scholarship application relates to the university application. */
export const METHODS = {
  admission: { label: "University offer first", text: "You need an offer from the university before you apply for the scholarship." },
  scholarship: { label: "Scholarship first", text: "You apply for the scholarship itself. You do not need a university offer to start." },
  both: { label: "Two applications", text: "You apply for the scholarship and for the course separately. Each has its own deadline." },
  together: { label: "One application", text: "You ask for the scholarship as part of your application for the course." },
  automatic: { label: "Automatic", text: "There is no scholarship form. Everyone who applies for the course in time is considered." },
  nominated: { label: "Nomination needed", text: "You cannot win it with your own application alone. A school, university or national office must put you forward." },
  varies: { label: "Depends on the university or route", text: "There is more than one way in, and each university, office or route has its own form." },
  unknown: { label: "Not published yet", text: "The way to apply will be published with the next call." },
};

export type Details = {
  students: string; // who it is for, in one line
  covers: Partial<Record<Cover, string[]>>;
  method: keyof typeof METHODS;
  cycle: string;
  state?: "closed" | "unannounced"; // for rounds without a published closing date
  openUntil?: string; // applications are open but dates differ by course: shown as open up to this day, then as "dates vary"
  subjects?: string;
  documents?: string[];
  selection?: string[];
  duration?: string;
  renewal?: string;
  conditions: string[];
};
export type Scholarship = Base & Details;

export const SCHOLARSHIPS_CHECKED = "29 December 2026";

export const TYPES = ["Government", "University", "Foundation"] as const;
export const LEVELS: Level[] = ["Bachelor's", "Master's", "PhD"];
export const FUNDING: Record<Funding, { label: string; text: string }> = {
  full: { label: "Fully funded", text: "Pays the tuition fee and gives money for living costs. Some also pay for flights and health cover." },
  partial: { label: "Partially funded", text: "Pays part of the cost: a fixed amount, a fee discount, or living costs without the tuition fee." },
  loan: { label: "Loan scholarship", text: "Money you pay back later, usually at a low interest rate." },
};

/** The states of an application round, as the status filter and the tags show them. */
export const STATES = { open: "Open", soon: "Opening soon", closed: "Closed", unannounced: "Next round not announced", varies: "Dates vary" };
export type Round = { state: keyof typeof STATES; label: string; date?: string };

export const day = (iso: string) => new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

// Where the round stands today, worked out from the published dates, so a page never shows an old round as open.
export function roundOf({ opens, closes, openUntil, state }: Scholarship, now = new Date()): Round {
  const today = now.toISOString().slice(0, 10);
  if (closes && closes < today) return { state: "closed", label: "Applications closed" };
  if (opens && opens > today) return { state: "soon", label: `Opens ${day(opens)}`, date: opens };
  if (closes) return { state: "open", label: `Open until ${day(closes)}`, date: closes };
  if (state === "closed") return { state, label: "Applications closed" };
  if (state === "unannounced") return { state, label: "Next round not announced" };
  if (openUntil && openUntil >= today) return { state: "open", label: "Open, deadlines vary" };
  return { state: "varies", label: "Dates vary, see the official website" };
}

export const EU = [
  "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta",
  "Netherlands", "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden",
];
export const placeOf = (s: Pick<Scholarship, "where" | "whereLabel">) => s.whereLabel ?? s.where.join(", ");
export const coversOf = (s: Pick<Scholarship, "covers">) => (Object.keys(COVERAGE) as Cover[]).filter((c) => s.covers[c]);

// What a card and the finder need: small enough to send to the browser. `destinations` empty = every country.
export type ScholarshipItem = Pick<Scholarship, "slug" | "name" | "by" | "type" | "levels" | "funding" | "open" | "except" | "confirmed"> & { place: string; code: string | null; destinations: string[]; covers: Cover[]; round: Round };
export const toItem = (s: Scholarship, codeOf: (country: string) => string | null): ScholarshipItem => ({
  slug: s.slug, name: s.name, by: s.by, type: s.type, levels: s.levels, funding: s.funding, open: s.open, except: s.except, confirmed: s.confirmed,
  place: placeOf(s), code: !s.whereLabel && s.where.length === 1 ? codeOf(s.where[0]) : null,
  destinations: [...new Set([...s.where, ...(s.eu ? EU : [])])], covers: coversOf(s), round: roundOf(s),
});

export const studyIn = (s: ScholarshipItem, country: string) => s.destinations.length === 0 || s.destinations.includes(country);
/** Can a citizen of this country apply? "check" = we could not confirm the list of eligible countries. */
export function canApply(s: ScholarshipItem, home: string): "yes" | "no" | "check" {
  if (!s.open) return s.confirmed?.includes(home) ? "yes" : "check";
  if (s.open !== "any") return s.open.includes(home) ? "yes" : "no";
  const isDestination = s.destinations.length === 1 && s.destinations[0] === home;
  return isDestination || s.except?.includes(home) ? "no" : "yes";
}

// The lists with their own page: /scholarships/<slug>, and for funding and provider also /scholarships/<slug>/<home country>.
// A scholarship or a country must never get one of these slugs.
export type Group = { slug: string; kind: "level" | "funding" | "provider"; value: string; name: string; text: string };
export const GROUPS: Group[] = [
  { slug: "undergraduate", kind: "level", value: "Bachelor's", name: "Undergraduate", text: "Scholarships for a bachelor's degree in another country." },
  { slug: "masters", kind: "level", value: "Master's", name: "Master's", text: "Scholarships for a master's degree in another country." },
  { slug: "phd", kind: "level", value: "PhD", name: "PhD", text: "Scholarships for a PhD or other doctorate in another country." },
  { slug: "fully-funded", kind: "funding", value: "full", name: "Fully funded", text: "They pay the tuition fee and give money for living costs. Some also pay for flights and health cover." },
  { slug: "partially-funded", kind: "funding", value: "partial", name: "Partially funded", text: "They pay part of the cost: a fixed amount, a fee discount, or living costs without the tuition fee." },
  { slug: "loan", kind: "funding", value: "loan", name: "Loan", text: "Money for your studies that you pay back later, usually at a low interest rate." },
  { slug: "government", kind: "provider", value: "Government", name: "Government", text: "Scholarships paid by a government or a public body, often to bring in students from certain countries." },
  { slug: "university", kind: "provider", value: "University", name: "University", text: "Scholarships that a university gives to its own students. You can use them only at that university." },
  { slug: "foundation", kind: "provider", value: "Foundation", name: "Foundation", text: "Scholarships from private foundations and trusts. Each one sets its own rules on who can apply." },
];
export const inGroup = (s: Pick<Scholarship, "levels" | "funding" | "type">, g: Group) => (g.kind === "level" ? s.levels.some((l) => l === g.value) : (g.kind === "funding" ? s.funding : s.type) === g.value);
/** /scholarships/international-students/<home>: every scholarship open to students from one country. */
export const FROM_SLUG = "international-students";
/** Page heading; { } marks the words to highlight. */
export const groupTitle = (g?: Group, home?: string) => `${g ? `{${g.name}} {scholarships}` : "{Scholarships}"} to {study abroad}${home ? ` from {${home}}` : ""}`;

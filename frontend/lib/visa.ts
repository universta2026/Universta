// Data of the visa pages: /visa, /visa/<country>, /visa/<country>/<home>.
// THIS FILE IS THE CONTRACT: every field is one box on the page. A field that is missing shows a [PLACEHOLDER] in its box
// (components/visa/VisaView.tsx), so a country can be filled one field at a time. The same list, with examples, is in
// docs/visa-data-needed.md. The data comes from the backend (tables visa_guides / visa_pairs, API /api/visa/...): getVisaGuide and
// getVisaPair are in lib/api.ts and re-exported here, so the pages keep importing them from this file.
export { getVisaGuide, getVisaPair, getVisaHub } from "@/lib/api";

// Indian rupees written the way an Indian student knows them: "INR 500" / "Rs 500" -> "₹500".
export const inRupees = (x: string | undefined, on: boolean) => (x && on ? x.replace(/\b(?:INR|Rs)\.?\s*(?=\d)/gi, "₹") : x);

// EU + EEA + Switzerland: their citizens study in each other's countries without a student visa.
const FREE_MOVEMENT = new Set("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO CH".split(" "));
export const isFreeMovement = (a: string | null, b: string | null) => FREE_MOVEMENT.has((a ?? "").toUpperCase()) && FREE_MOVEMENT.has((b ?? "").toUpperCase());

export type VisaDoc = { type: string; document: string; note?: string }; // type: Identity, Academic, Language, Application, Financial, Health, Character...

// ---- One destination country (page /visa/<country>) -----------------------------------------------------------
export type VisaGuide = {
  // facts strip (page top) - one value each, short text as the authority prints it
  visa_name?: string; // "Student visa (subclass 500)"
  code?: string; // "Subclass 500"
  authority?: string; // "Department of Home Affairs"
  authority_url?: string; // official page of the visa
  portal?: string; // where the application is made, e.g. "ImmiAccount (online)"
  last_verified?: string; // ISO date the figures were checked against the official source
  validity?: string; // "Up to 5 years, matched to the course length"
  fee?: { amount: string; note?: string }; // "AUD 2,500"
  processing?: { range: string; note?: string }; // "4 to 8 weeks"
  funds?: { amount: string; note?: string }; // proof of funds, "AUD 29,710 a year"
  work?: { hours: string; note?: string }; // "Up to 48 hours a fortnight"
  interview?: string; // "Not usually required"
  biometrics?: string; // "Only if requested"
  health_cover?: string; // "Overseas Student Health Cover for the whole visa"
  english?: string; // accepted tests / exemptions
  post_study?: string; // name of the stay-back visa
  // "What you can do" - four short lines
  can_do?: { study: string; stay: string; work: string; family: string };
  updates?: { date: string; text: string }[]; // dated rule changes (newest first)
  types?: { name: string; code: string; for: string; validity: string }[]; // visa types a student may need
  eligibility?: string[]; // who can apply, one requirement per line
  documents?: VisaDoc[]; // the documents table: type, document, note
  steps?: { title: string; text: string; time?: string }[]; // application steps in order
  fees?: { item: string; amount: string; note?: string }[]; // visa fee and the costs around it
  processing_by_level?: { level: string; time: string }[]; // processing time by course level
  work_rules?: string[]; // work-rights bullets
  post_study_options?: { name: string; duration: string; note?: string }[]; // stay-back / graduate visas
  faq?: { q: string; a: string }[];
  links?: { label: string; url: string }[]; // official sources
};

// ---- One destination + one home country (page /visa/<country>/<home>) -----------------------------------------
// Only what differs for a student from <home>; everything else is read from the destination's VisaGuide.
export type VisaPair = {
  last_verified?: string;
  currency?: string; // home currency code, "INR"
  fee_home?: string; // fee in the home currency, "about Rs 1.4 lakh"
  funds_home?: string; // funds in the home currency
  apply_route?: string; // how a student from <home> applies (online, embassy, visa centre)
  apply_at?: { city: string; place: string; what: string }[]; // where to go in the home country
  extra_documents?: VisaDoc[]; // documents asked of applicants from <home> on top of the destination list
  money?: { item: string; destination_amount: string; home_amount: string; note?: string }[]; // amounts in both currencies
  checks?: { title: string; text: string }[]; // what officers check for applicants from <home>
  processing_home?: string; // processing time / advice for applicants from <home>
  refusal_reasons?: string[]; // common reasons applications from <home> are refused
  faq?: { q: string; a: string }[];
};


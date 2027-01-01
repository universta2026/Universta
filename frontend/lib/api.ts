// All calls to FastAPI live here. Pages and components never use fetch directly.
// The one place the backend address is read. Set API_URL (e.g. https://<host>/api) in .env.local and in Vercel;
// see frontend/.env.example. It is only used on the server (pages and API helpers run server-side), so it needs no NEXT_PUBLIC_ prefix.
import { draftMode } from "next/headers";
import { encodeMarker, type MarkedCollection, type MarkedField } from "@/lib/stega";
import type { Consultant, ConsultantQuery, ConsultantSearch, ConsultantStats, NameSearch, Nearby } from "@/lib/consultants";
import type { VisaGuide, VisaPair } from "@/lib/visa";
import { EXAM_NOTES, type ExamList, type ExamNotes, type ExamPage } from "@/lib/exams";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000/api";
// Server-to-server secret that lets FastAPI return draft / pending_review items (must equal PREVIEW_TOKEN of the backend).
// Only used while Next.js draft mode is on, i.e. for a logged-in editor (see app/api/draft/route.ts). Never prefix with NEXT_PUBLIC_.
const PREVIEW_TOKEN = process.env.API_PREVIEW_TOKEN;

// ngrok shows a browser warning page to unknown clients; this header makes it pass the request straight through.
const HEADERS: Record<string, string> = API_URL.includes("ngrok") ? { "ngrok-skip-browser-warning": "true" } : {};

export type Specialization = {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  is_featured: boolean;
};

export type Subject = {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  icon_key: string | null;
  specializations: Specialization[];
};

// { section_key: { content_key: value } }, built from the page_content table
export type PageSections = Record<string, Record<string, unknown>>;

// ---------- Preview only: mark editable texts so the Visual Editor can find their database field ----------
type Row = Record<string, unknown>;

function mark(row: unknown, collection: MarkedCollection, fields: MarkedField[]) {
  if (!row || typeof row !== "object") return;
  const r = row as Row;
  if (typeof r.id !== "string") return;
  for (const f of fields) if (typeof r[f] === "string" && r[f]) r[f] = `${r[f]}${encodeMarker(collection, r.id, f)}`;
}

function markSubject(s: unknown) {
  mark(s, "subjects", ["name", "description"]);
  const specs = (s as Row | null)?.specializations;
  if (Array.isArray(specs)) specs.forEach((sp) => mark(sp, "specializations", ["name", "description"]));
}

// Which collection an endpoint returns. Names of countries and study levels are NOT marked: the code compares them with
// literals (flags, globes), so only their descriptions are. Block rows (subject_sections, ...) are wired with itemEdit().
function markPayload(path: string, data: unknown): unknown {
  const p = path.split("?")[0];
  if (!data || typeof data !== "object") return data;
  if (p.startsWith("/pages/")) {
    const d = data as { sections?: Record<string, Record<string, unknown>>; ids?: Record<string, Record<string, string>> };
    for (const [section, keys] of Object.entries(d.sections ?? {}))
      for (const [key, value] of Object.entries(keys))
        if (typeof value === "string" && value && d.ids?.[section]?.[key]) keys[key] = value + encodeMarker("page_content", d.ids[section][key], "content_value");
  } else if (p === "/subjects") {
    (data as unknown[]).forEach(markSubject);
  } else if (/^\/subjects\/[^/]+$/.test(p)) {
    markSubject(data);
  } else if (/^\/subjects\/[^/]+\/specializations$/.test(p) || p === "/specializations") {
    (data as unknown[]).forEach((sp) => mark(sp, "specializations", ["name", "description"]));
  } else if (/^\/specializations\/[^/]+$/.test(p)) {
    mark(data, "specializations", ["name", "description"]);
  } else if (p === "/countries") {
    (data as unknown[]).forEach((c) => mark(c, "countries", ["description"]));
  } else if (/^\/countries\/[^/]+$/.test(p)) {
    mark(data, "countries", ["description"]);
  } else if (p === "/universities") {
    ((data as { items?: unknown[] }).items ?? []).forEach((u) => mark(u, "universities", ["name"]));
  } else if (/^\/universities\/[^/]+$/.test(p)) {
    mark(data, "universities", ["name"]);
  }
  return data;
}

async function previewing(): Promise<boolean> {
  if (!PREVIEW_TOKEN) return false;
  try {
    return (await draftMode()).isEnabled;
  } catch {
    return false; // called outside a request (build time)
  }
}

async function get(path: string) {
  if (await previewing()) {
    // preview: unpublished content, never cached, and every editable text carries an invisible marker (lib/stega.ts)
    const res = await fetch(`${API_URL}${path}`, { headers: { ...HEADERS, "X-Preview-Token": PREVIEW_TOKEN! }, cache: "no-store", signal: AbortSignal.timeout(8000) });
    if (!res.ok) return res;
    const body = markPayload(path, await res.json());
    return new Response(JSON.stringify(body), { status: res.status, headers: { "content-type": "application/json" } });
  }
  // revalidate: 30 -> changes published in Directus appear within ~30 seconds (at once when the Directus flow calls /api/revalidate)
  // timeout: if the API (or its tunnel) hangs, give up after 8s instead of leaving the page loading forever
  return fetch(`${API_URL}${path}`, { headers: HEADERS, next: { revalidate: 30, tags: ["content"] }, signal: AbortSignal.timeout(8000) });
}

// `country` (slug) limits the list to the subjects that country offers.
// `university` (slug) limits the list to the subjects that university offers (empty when none are linked yet).
export async function getSubjects(country?: string, university?: string): Promise<Subject[]> {
  const params = new URLSearchParams();
  if (country) params.set("country", country);
  if (university) params.set("university", university);
  const qs = params.toString();
  const res = await get(qs ? `/subjects?${qs}` : "/subjects");
  if (!res.ok) throw new Error(`GET /subjects failed with status ${res.status}`);
  return res.json();
}

export async function getPageContent(pageKey: string): Promise<PageSections> {
  const res = await get(`/pages/${pageKey}`);
  if (res.status === 404) return {}; // no rows yet: the page falls back to default text
  if (!res.ok) throw new Error(`GET /pages/${pageKey} failed with status ${res.status}`);
  const data = await res.json();
  const sections = data.sections as PageSections;
  // Row ids for the Directus Visual Editor, flat: { "section.key": id } under the reserved section "__ids".
  const ids: Record<string, string> = {};
  for (const [section, keys] of Object.entries((data.ids ?? {}) as Record<string, Record<string, string>>))
    for (const [key, id] of Object.entries(keys)) ids[`${section}.${key}`] = id;
  return { ...sections, __ids: ids };
}

// Text of the /study-abroad pages. Shared defaults live in page_key = "study-abroad"; a country or a
// continent can override any single value with rows under page_key = "study-abroad:{slug}"
// (e.g. "study-abroad:germany", "study-abroad:europe"). Both are editable in Directus.
export async function getStudyAbroadContent(itemSlug?: string): Promise<PageSections> {
  const [base, own] = await Promise.all([
    getPageContent("study-abroad"),
    itemSlug ? getPageContent(`study-abroad:${itemSlug}`) : Promise.resolve({} as PageSections),
  ]);
  const merged: PageSections = { ...base };
  for (const [section, values] of Object.entries(own)) merged[section] = { ...base[section], ...values };
  return merged;
}

// Read one text value from page content, or use the fallback if it is missing.
export function text(
  sections: PageSections,
  section: string,
  key: string,
  fallback: string,
): string {
  const value = sections[section]?.[key];
  return typeof value === "string" && value.trim() !== "" ? value : fallback;
}

// ---------- Detail pages ----------

export type StudyLevel = {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  duration: string | null;
  entry_label?: string | null;
  requirements?: string[] | null;
};

// One item of the extra content on the subject page (rows of subject_sections in Directus).
// `body` is rich text HTML: render it with <RichText>, never as plain text.
export type SectionItem = {
  id: string;
  title: string;
  subtitle: string | null;
  body: string | null;
  url: string | null;
  is_sponsored: boolean;
  // Preview only: blocks built from columns of a parent row (a subject's "about", a country's "visa") name their real row here.
  edit?: { collection: string; id: string; fields: string[] } | null;
};

export type SubjectDetail = Omit<Subject, "specializations"> & {
  specializations: Specialization[];
  study_levels: StudyLevel[];
  // Optional in the type so the page still works if the API is an older version.
  about?: SectionItem | null;
  why?: SectionItem | null;
  advertisement?: SectionItem | null;
  cta?: SectionItem | null;
  industries?: SectionItem[];
  companies?: SectionItem[];
  courses?: SectionItem[];
  destinations?: SectionItem[];
  universities?: SectionItem[];
  scholarships?: SectionItem[]; // not returned by the API yet: /subjects/<slug> then shows placeholder rows
};

// Extra content of one Subject + Study Level page (/subjects/engineering/bachelors).
export type LevelPageSections = {
  about?: SectionItem | null;
  why?: SectionItem | null;
  industries?: SectionItem[];
  companies?: SectionItem[];
  advertisement?: SectionItem | null;
  cta?: SectionItem | null;
  courses?: SectionItem[];
  destinations?: SectionItem[];
  universities?: SectionItem[];
};

export type SpecializationDetail = Specialization & {
  subject_name: string;
  subject_slug: string;
};

// Returns null when the API says 404 (unknown or unpublished), so the page can show "not found".
// `country` (a country slug) swaps in that country's own blocks (subject_sections.country_id) where they exist.
const countryQuery = (country?: string | null) => (country ? `?country=${encodeURIComponent(country)}` : "");

export async function getSubject(slug: string, country?: string | null): Promise<SubjectDetail | null> {
  const res = await get(`/subjects/${encodeURIComponent(slug)}${countryQuery(country)}`);
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`GET /subjects/${slug} failed with status ${res.status}`);
  return res.json();
}

export async function getSpecialization(slug: string): Promise<SpecializationDetail | null> {
  const res = await get(`/specializations/${encodeURIComponent(slug)}`);
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`GET /specializations/${slug} failed with status ${res.status}`);
  return res.json();
}

// Never throws: if the API is down or older, the level page still shows its default content.
export async function getLevelSections(subjectSlug: string, levelSlug: string, country?: string | null): Promise<LevelPageSections> {
  try {
    const res = await get(`/subjects/${encodeURIComponent(subjectSlug)}/levels/${encodeURIComponent(levelSlug)}${countryQuery(country)}`);
    if (!res.ok) return {};
    return await res.json();
  } catch {
    return {};
  }
}

// Extra content of one Specialization page (/subjects/engineering/civil-engineering). Never throws.
export async function getSpecializationSections(subjectSlug: string, specSlug: string, country?: string | null): Promise<LevelPageSections> {
  try {
    const res = await get(
      `/subjects/${encodeURIComponent(subjectSlug)}/specializations/${encodeURIComponent(specSlug)}/sections${countryQuery(country)}`,
    );
    if (!res.ok) return {};
    return await res.json();
  } catch {
    return {};
  }
}

// Extra content of one Specialization + Study Level page
// (/subjects/engineering/civil-engineering/bachelors). Never throws.
export async function getSpecializationLevelSections(
  subjectSlug: string,
  specSlug: string,
  levelSlug: string,
  country?: string | null,
): Promise<LevelPageSections> {
  try {
    const res = await get(
      `/subjects/${encodeURIComponent(subjectSlug)}/specializations/${encodeURIComponent(specSlug)}/levels/${encodeURIComponent(levelSlug)}/sections${countryQuery(country)}`,
    );
    if (!res.ok) return {};
    return await res.json();
  } catch {
    return {};
  }
}

// Study levels straight from the study_levels table (ordered). Never throws: [] if the API is down.
export async function getStudyLevels(): Promise<StudyLevel[]> {
  try {
    const res = await get("/study-levels");
    if (!res.ok) return [];
    return await res.json();
  } catch {
    return [];
  }
}

// ---------- Countries (home country + destinations on the international-student pages) ----------

export type Country = {
  id: string;
  name: string;
  slug: string;
  country_code: string | null;
  description: string | null;
  // Backend column on the countries table. Optional so the frontend works before it is merged:
  // missing or false = not popular. Rename here if the backend names it differently.
  is_popular?: boolean;
  universities_count?: number; // published universities in this country (live count from the backend)
};

// Content blocks of /study-abroad/<country> (rows of country_sections in Directus). Same item shape as the subject pages.
export type CountrySections = {
  why: SectionItem[];
  subjects: SectionItem[];
  courses: SectionItem[];
  universities: SectionItem[];
  exams: SectionItem[];
  scholarships: SectionItem[];
  visa: SectionItem[];
  applications: SectionItem[];
  intakes: SectionItem[];
  costs: SectionItem[];
  eligibility: SectionItem[];
};

// Never throws: if the API is down or older, the country page just shows the blocks it has.
export async function getCountrySections(slug: string): Promise<Partial<CountrySections>> {
  try {
    const res = await get(`/countries/${encodeURIComponent(slug)}/sections`);
    if (!res.ok) return {};
    return await res.json();
  } catch {
    return {};
  }
}

// Never throws: if the API is down the page shows its empty state.
export async function getCountries(): Promise<Country[]> {
  try {
    const res = await get("/countries");
    if (!res.ok) return [];
    return await res.json();
  } catch {
    return [];
  }
}

// ---------- Universities (the /universities directory) ----------

export type UniversityCard = {
  id: string;
  name: string;
  slug: string;
  acronym: string | null;
  city: string | null;
  region: string | null;
  country_code: string;
  country_name: string;
  country_slug: string | null; // null: no /study-abroad page for this country (territories)
  continent: string;
  institution_type: string | null;
  ownership: string | null;
  founded_year: number | null;
  total_students: number | null;
  international_students: number | null;
  qs_rank: string | null; // "4" or a band such as "801-850", "1401+"; null = not in the QS ranking
  qs_year: number | null;
  website: string | null;
  courses_total?: number; // published courses (list endpoint; absent on older API versions)
  has_scholarships?: boolean; // its official-page text describes scholarships (list endpoint)
};

export type University = UniversityCard & {
  name_local: string | null;
  other_campus_cities: string | null;
  official_category: string | null;
  international_students_status: string | null;
  data_confidence: string | null;
  needs_verification: boolean;
  sources: string | null;
  ror_id: string | null;
  wikidata_id: string | null;
  official_register_id: string | null;
  is_popular: boolean;
};

export type UniversityPage = { items: UniversityCard[]; total: number; page: number; page_size: number; pages: number };
export type FacetCount = { value: string; label: string; count: number; code: string | null };
export type UniversityFacets = {
  total: number;
  continents: FacetCount[];
  countries: FacetCount[];
  types: FacetCount[];
  ownerships: FacetCount[];
};

// Filters of the list, the same names as the query string of /universities and of the API.
export type UniversityQuery = {
  q?: string;
  continent?: string;
  country?: string; // country slug or code
  city?: string;
  type?: string;
  ownership?: string;
  exclude_country?: string; // a home country: only universities abroad
  international?: boolean; // only universities that list international students
  subject?: string; // a subject slug: only universities that offer that subject
  sort?: string;
  page?: number;
  page_size?: number;
};

const EMPTY_PAGE: UniversityPage = { items: [], total: 0, page: 1, page_size: 24, pages: 1 };

// Never throws: if the API is down the page shows its empty state.
export async function getUniversities(query: UniversityQuery = {}): Promise<UniversityPage> {
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries(query)) if (v !== undefined && v !== "") params.set(k, String(v));
  try {
    const res = await get(`/universities?${params}`);
    return res.ok ? await res.json() : EMPTY_PAGE;
  } catch {
    return EMPTY_PAGE;
  }
}

// ---------- Courses (the /courses directory): one card = one course of one university at one study level ----------

export type CourseCard = {
  id: string;
  slug?: string; // address of the course page
  name: string;
  duration: string | null;
  intake: string[]; // month names
  fee?: string | null; // short fee text; absent on older API versions
  course_url: string | null;
  study_level: string;
  study_level_slug: string;
  university_name: string;
  university_slug: string;
  country_name: string;
  country_code: string;
  city: string | null;
};
export type CoursePage = { items: CourseCard[]; total: number; page: number; page_size: number; pages: number };

// Filters of the list, the same names as the query string of /courses and of the API.
export type CourseQuery = {
  q?: string; // words of the course name
  country?: string; // country slug or code
  university?: string; // part of the name
  university_slug?: string; // exactly one university
  subject?: string; // subject slug
  city?: string;
  level?: string; // study level slug
  specialization?: string; // specialization slug
  intake?: string; // month name
  sort?: string;
  page?: number;
  page_size?: number;
};

// Courses of one university page: the table rows and, per matched subject, its courses (GET /universities/<slug>/courses).
export type UniversityCourse = {
  id: string;
  slug?: string;
  name: string;
  level: string | null;
  study_level_slug?: string; // absent on older API versions
  duration: string | null;
  intake: string[];
  fee: string | null;
  course_url: string | null;
};
export type UniversitySubjectCourses = { subject: Omit<Subject, "specializations">; total: number; courses: UniversityCourse[]; specializations?: Record<string, number> }; // specializations: slug -> course count (absent on older API versions)
export type UniversityCourses = { total: number; courses: UniversityCourse[]; subjects: UniversitySubjectCourses[] };

// Never throws: with no data or the API down the page keeps its empty state.
export async function getUniversityCourses(slug: string, limit = 10, perSubject = 5): Promise<UniversityCourses> {
  const empty: UniversityCourses = { total: 0, courses: [], subjects: [] };
  try {
    const res = await get(`/universities/${encodeURIComponent(slug)}/courses?limit=${limit}&per_subject=${perSubject}`);
    return res.ok ? await res.json() : empty;
  } catch {
    return empty;
  }
}

// Number of courses matching a filter, or null when the API did not answer (5 tries). Callers keep an item visible on null,
// so a network blip never hides a level or specialization that does have courses.
export async function getCourseTotal(query: CourseQuery): Promise<number | null> {
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries({ ...query, page_size: 1 })) if (v !== undefined && v !== "") params.set(k, String(v));
  for (let i = 0; i < 5; i++) {
    try {
      const res = await get(`/courses?${params}`);
      if (res.ok) return ((await res.json()) as CoursePage).total;
    } catch {
      /* try again */
    }
    await new Promise((r) => setTimeout(r, 300 * (i + 1)));
  }
  return null;
}

// getCourseTotal for many filters, a few at a time (a burst of dozens of requests overloads a tunnelled API).
export async function getCourseTotals(queries: CourseQuery[], batch = 6): Promise<(number | null)[]> {
  const out: (number | null)[] = [];
  for (let i = 0; i < queries.length; i += batch) out.push(...(await Promise.all(queries.slice(i, i + batch).map(getCourseTotal))));
  return out;
}

const EMPTY_COURSES: CoursePage = { items: [], total: 0, page: 1, page_size: 24, pages: 1 };

// Never throws: if the API is down the page shows its empty state.
export async function getCourses(query: CourseQuery = {}): Promise<CoursePage> {
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries(query)) if (v !== undefined && v !== "") params.set(k, String(v));
  try {
    const res = await get(`/courses?${params}`);
    return res.ok ? await res.json() : EMPTY_COURSES;
  } catch {
    return EMPTY_COURSES;
  }
}

// Page text of one course (the live course-content table): each field is scraped text, items joined with " | ", often "Label: text".
export type CourseContent = {
  study_level_label?: string | null;
  about?: string | null;
  eligibility?: string | null;
  intakes?: string | null;
  scholarships?: string | null;
  documents?: string | null;
  admission?: string | null;
  verification?: string | null;
};

export type CourseDetail = CourseCard & {
  content?: CourseContent | null; // optional: older API versions, and courses with no content row, do not send it
  name_en: string | null;
  study_mode: string | null;
  language_of_instruction: string | null;
  start_dates: string | null;
  credits: string | null;
  entry_requirements: string | null;
  application_deadline: string | null;
  source_page_url: string | null;
  fee_status: string | null;
  course_fee_text: string | null;
  course_fee_audience: string | null;
  course_fee_source_url: string | null;
  university_fee_text: string | null;
  university_fee_audience: string | null;
  university_fee_basis: string | null;
  university_fee_source_url: string | null;
  needs_verification: boolean;
  university_website: string | null;
  country_slug: string | null;
  specializations: { name: string; slug: string; subject_name: string; subject_slug: string }[];
  subjects?: { id: string; name: string; slug: string; icon_key: string | null }[]; // optional: older API versions do not send it
};

// One course for /courses/<id>. null = not found (or not published).
export async function getCourse(id: string): Promise<CourseDetail | null> {
  const res = await get(`/courses/${encodeURIComponent(id)}`);
  if (res.status === 404 || res.status === 422) return null;
  if (!res.ok) throw new Error(`GET /courses/${id} failed with status ${res.status}`);
  return res.json();
}

export async function getUniversityFilters(continent?: string): Promise<UniversityFacets | null> {
  try {
    const res = await get(`/universities/filters${continent ? `?continent=${encodeURIComponent(continent)}` : ""}`);
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

// Cities of the city filter, biggest first; narrowed by country slug / continent.
export async function getUniversityCities(country?: string, continent?: string): Promise<FacetCount[]> {
  const params = new URLSearchParams();
  if (country) params.set("country", country);
  if (continent) params.set("continent", continent);
  try {
    const res = await get(`/universities/cities?${params}`);
    return res.ok ? await res.json() : [];
  } catch {
    return [];
  }
}

// null = not found (the page then shows a 404).
export async function getUniversity(slug: string): Promise<University | null> {
  const res = await get(`/universities/${encodeURIComponent(slug)}`);
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`GET /universities/${slug} failed with status ${res.status}`);
  return res.json();
}

// Facts of a university page gathered from its courses, their stored official-page text and its country
// (GET /universities/<slug>/profile). Every field is null / [] when nothing was published. country_* fields are COUNTRY facts.
export type UniversityProfile = {
  courses_total: number;
  subjects_total: number;
  levels: string[];
  intakes: string[]; // month names
  english_tests: string[] | null; // "IELTS 6.5": lowest score asked on the university's pages
  entry_requirements: string | null;
  how_to_apply: string | null;
  scholarships: string | null;
  application_fee: string | null;
  email: string | null;
  phone: string | null;
  country_name: string | null;
  country_living_costs: string[];
  country_scholarships: { title: string; url: string | null }[];
  country_language_tests: string[];
};

// Never throws: with the API down the page shows "Not available" everywhere.
export async function getUniversityProfile(slug: string): Promise<UniversityProfile | null> {
  try {
    const res = await get(`/universities/${encodeURIComponent(slug)}/profile`);
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}


// Page content for "Study <subject> in <destination> for students from <home>" (table international_student).
// Built on request from the destination's content + templates, with reviewed overrides applied (any subject, specialization or level).
// Returns null only when the API is down or a country / subject is unknown: the caller then shows the general page.
export type InternationalStudentPage = {
  title: string;
  meta_title: string | null;
  intro: string | null;
  overview: string | null;
  eligibility_title: string | null;
  eligibility_body: string | null;
  specializations_intro: string | null;
  courses_intro: string | null;
  courses: Partial<SectionItem>[];
  universities_intro: string | null;
  universities: Partial<SectionItem>[];
  exams_intro: string | null;
  exams: Partial<SectionItem>[];
  scholarships_intro: string | null;
  scholarships: Partial<SectionItem>[];
  application_title: string | null;
  application_body: string | null;
  visa_title: string | null;
  visa_body: string | null;
  cost_title: string | null;
  cost_body: string | null;
  intakes_intro: string | null;
  intakes: Partial<SectionItem>[];
  faq: { q: string; a: string }[];
  is_reviewed: boolean;
  override_ids: Record<string, string>; // field -> international_student row that supplied it (only overridden blocks)
};

export async function getInternationalStudent(
  destination: string,
  subject: string,
  home: string,
  opts: { spec?: string; level?: string } = {},
): Promise<InternationalStudentPage | null> {
  try {
    const q = new URLSearchParams();
    if (opts.spec) q.set("spec", opts.spec);
    if (opts.level) q.set("level", opts.level);
    const res = await get(`/international-student/${encodeURIComponent(destination)}/${encodeURIComponent(subject)}/${encodeURIComponent(home)}${q.size ? `?${q}` : ""}`);
    return res.ok ? await res.json() : null;
  } catch {
    return null; // API down or older: the general page is shown
  }
}

// ---------- Student visa pages (/visa, backend app/routers/visa.py) ----------
// null = no published row yet: the page then shows its [PLACEHOLDER] boxes. An API that is down or older also gives null.
export async function getVisaGuide(country: string): Promise<VisaGuide | null> {
  try {
    const res = await get(`/visa/${encodeURIComponent(country)}`);
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

export async function getVisaPair(country: string, home: string): Promise<VisaPair | null> {
  try {
    const res = await get(`/visa/${encodeURIComponent(country)}/${encodeURIComponent(home)}`);
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

// Numbers of the hub: destinations with a guide and the latest check date.
export type VisaHub = { guides_ready: number; last_checked: string | null };
export async function getVisaHub(): Promise<VisaHub | null> {
  try {
    const res = await get("/visa");
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

// ---------- Study-abroad consultants (/consultants). Types and the query shape: lib/consultants.ts ----------
// Each returns null when the API has no answer, so the page says "Not available" instead of failing.
async function getJson<T>(path: string): Promise<T | null> {
  try {
    const res = await get(path);
    return res.ok ? await res.json() : null;
  } catch {
    return null;
  }
}

const consultantQuery = (q: Record<string, string | number | null | undefined>) => {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(q)) if (v != null && v !== "") p.set(k, String(v));
  const s = p.toString();
  return s ? `?${s}` : "";
};

// The finder: state -> city -> area, filtered by destination.
export const searchConsultants = (q: ConsultantQuery) => getJson<ConsultantSearch>(`/consultants${consultantQuery(q)}`);

// The search box: name, area, city, state or address.
export const searchByText = (text: string, page = 1) => getJson<NameSearch>(`/consultants/search${consultantQuery({ q: text, page })}`);

// Six consultants nearest to the visitor. The position is rounded to about 10 km: enough to pick the city, and it is all
// that reaches the API and its cache.
export const nearestConsultants = (lat: number, lon: number) =>
  getJson<Nearby>(`/consultants/nearby${consultantQuery({ lat: lat.toFixed(1), lon: lon.toFixed(1) })}`);

export const getConsultantStats = () => getJson<ConsultantStats>("/consultants/stats");

// One consultant by <name>-<id>; the returned slug is the current one (redirect when it differs).
export const getConsultant = (slug: string) => getJson<Consultant>(`/consultants/${encodeURIComponent(slug)}`);

// ---------- Study-abroad exams (/exams, /exams/<slug>). Types: lib/exams.ts ----------
// The API failing throws (error page, nothing cached); an unknown slug is null (404 page).
export async function getExamList(): Promise<ExamList> {
  const res = await get("/exams");
  if (!res.ok) throw new Error(`GET /exams failed with status ${res.status}`);
  return res.json();
}

export async function getExamPage(slug: string): Promise<ExamPage | null> {
  const res = await get(`/exams/${encodeURIComponent(slug)}`);
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`GET /exams/${slug} failed with status ${res.status}`);
  return res.json();
}

// The notes of /exams (page_content "exams" / "notes"), each with its code fallback.
export async function getExamNotes(): Promise<ExamNotes> {
  const sections = await getPageContent("exams").catch(() => ({}) as PageSections);
  const notes = { ...EXAM_NOTES };
  for (const key of Object.keys(notes) as (keyof ExamNotes)[]) notes[key] = text(sections, "notes", key, notes[key]);
  return notes;
}

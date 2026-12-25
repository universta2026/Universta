import { readFile, stat } from "node:fs/promises";
import path from "node:path";

// Study-abroad consultants (/consultants). Server only.
// PREVIEW SOURCE: the backend has no consultants endpoint yet, so the rows come from .preview/consultants.json, a git-ignored
// file made from the Excel directory. When the endpoint exists, change load() / searchConsultants() here; the types are the
// shape the page needs. Without the file (e.g. on a deployed site) everything returns null and the page says "Not available".

export type Office = {
  area: string;
  address: string;
  phones: string[];
  source: "both" | "maps" | "website" | "partial" | "directory"; // where the office was found
  map: string; // Google Maps listing, "" when there is none
};

// One row of the directory: every office is listed on its own.
export type Consultant = {
  id: number;
  slug: string; // /consultants/<slug>: the name plus the id, because many names repeat
  name: string;
  state: string;
  city: string;
  website: string;
  multi: boolean; // has branches elsewhere too
  focus: boolean; // study-abroad services confirmed in the directory
  destinations: string[];
  offices: Office[];
};

export type ConsultantQuery = { state?: string; city?: string; area?: string; destination?: string; page?: number };
export type Option = { value: string; label: string; count: number };
export type ConsultantSearch = {
  query: ConsultantQuery; // the filters that matched something; an unknown value from the address bar is dropped
  states: Option[];
  cities: Option[]; // empty when the state has a single city: its areas come straight after the state
  areas: Option[];
  destinations: Option[];
  items: Consultant[]; // empty until a state is chosen
  total: number;
  page: number;
  pages: number;
};

export const PAGE_SIZE = 12;

export const slug = (s: string) =>
  s
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");

type Directory = { researched: string; listings: Consultant[] };
let cache: { at: number; data: Directory } | undefined;

// Re-read only when the preview file changes, so a regenerated file shows without a restart.
async function load(): Promise<Directory | null> {
  const file = path.join(process.cwd(), ".preview", "consultants.json");
  try {
    const at = (await stat(file)).mtimeMs;
    if (cache?.at !== at) {
      const data = JSON.parse(await readFile(file, "utf8")) as Directory;
      for (const c of data.listings) c.slug = `${slug(c.name)}-${c.id}`;
      cache = { at, data };
    }
    return cache.data;
  } catch {
    return null;
  }
}

// Options with the number of consultants behind each, biggest first.
function count(list: Consultant[], labels: (c: Consultant) => string[]): Option[] {
  const out = new Map<string, Option>();
  for (const c of list)
    for (const label of new Set(labels(c).filter(Boolean))) {
      const value = slug(label);
      const o = out.get(value);
      if (o) o.count++;
      else out.set(value, { value, label, count: 1 });
    }
  return [...out.values()].sort((a, b) => b.count - a.count || a.label.localeCompare(b.label));
}

// Offices with no recorded area are still reachable, under one "Other areas" choice at the end.
const OTHER = "Other areas";
const lastOther = (options: Option[]) => [...options.filter((o) => o.label !== OTHER), ...options.filter((o) => o.label === OTHER)];

const completeness = (c: Consultant) => Number(c.destinations.length > 0) + Number(Boolean(c.website)) + Number(c.offices.some((o) => o.phones.length > 0));

// Cards show Universta's number, so a consultant's phones and map link are never sent to the browser.
const forCard = (c: Consultant): Consultant => ({ ...c, website: "", offices: c.offices.map((o) => ({ ...o, phones: [], map: "" })) });

const byCompleteness = (a: Consultant, b: Consultant) => completeness(b) - completeness(a) || a.name.localeCompare(b.name);

export type NameSearch = { items: Consultant[]; total: number; page: number; pages: number };

// Every word typed must appear in the name, area, city, state or address. Name matches come first.
export async function searchByText(text: string, page = 1): Promise<NameSearch | null> {
  const d = await load();
  if (!d) return null;
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  const has = (s: string) => words.every((w) => s.toLowerCase().includes(w));
  const found = d.listings
    .filter((c) => has([c.name, c.city, c.state, ...c.offices.flatMap((o) => [o.area, o.address])].join(" ")))
    .sort((a, b) => Number(has(b.name)) - Number(has(a.name)) || byCompleteness(a, b));
  const pages = Math.max(1, Math.ceil(found.length / PAGE_SIZE));
  const at = Math.min(Math.max(1, page), pages);
  return { items: found.slice((at - 1) * PAGE_SIZE, at * PAGE_SIZE).map(forCard), total: found.length, page: at, pages };
}

// City coordinates (GeoNames, CC BY 4.0), keyed "State|City". Part of the preview data until the backend has them.
async function cityPoints(): Promise<Record<string, [number, number]>> {
  return readFile(path.join(process.cwd(), ".preview", "cities.json"), "utf8")
    .then((t) => JSON.parse(t))
    .catch(() => ({}));
}

const NEARBY = 6;
const FAR_KM = 200; // further than this from any listed city: the visitor is not in our coverage

export type Nearby = { city: string; items: Consultant[] };

// Six consultants closest to the visitor: nearest city first, then the next ones if it has fewer than six.
// Only listings with confirmed study-abroad services; within a city the most complete come first (there are no ratings).
export async function nearestConsultants(lat: number, lon: number): Promise<Nearby | null> {
  const [d, points] = await Promise.all([load(), cityPoints()]);
  if (!d) return null;
  const km = ([a, b]: [number, number]) => 111 * Math.hypot(a - lat, (b - lon) * Math.cos((lat * Math.PI) / 180));
  const cities = Object.entries(points)
    .map(([key, at]) => ({ key, km: km(at) }))
    .filter((c) => c.km <= FAR_KM)
    .sort((a, b) => a.km - b.km);

  const items: Consultant[] = [];
  let city = "";
  for (const c of cities) {
    const here = d.listings.filter((x) => x.focus && `${x.state}|${x.city}` === c.key).sort(byCompleteness);
    if (here.length === 0) continue;
    city ||= here[0].city;
    items.push(...here.slice(0, NEARBY - items.length));
    if (items.length === NEARBY) break;
  }
  return { city, items: items.map(forCard) };
}

// One consultant for its own page, website and map included (its phones stay on the server: the page shows Universta's number).
export async function getConsultant(at: string): Promise<Consultant | null> {
  const c = (await load())?.listings.find((x) => x.slug === at);
  return c ? { ...c, offices: c.offices.map((o) => ({ ...o, phones: [] })) } : null;
}

export async function getConsultantStats() {
  const d = await load();
  if (!d) return null;
  return {
    researched: d.researched,
    consultants: d.listings.length,
    states: new Set(d.listings.map((c) => c.state)).size,
    cities: new Set(d.listings.map((c) => `${c.state}|${c.city}`)).size,
  };
}

export async function searchConsultants(q: ConsultantQuery): Promise<ConsultantSearch | null> {
  const d = await load();
  if (!d) return null;
  const known = (value: string | undefined, options: Option[]) => (options.some((o) => o.value === value) ? value : undefined);

  // A choice that has no match with the other filters stays in the options (count 0), so it keeps its name and can be undone.
  const keep = (options: Option[], all: Option[], value?: string) =>
    !value || options.some((o) => o.value === value) ? options : [...options, ...all.filter((o) => o.value === value).map((o) => ({ ...o, count: 0 }))];

  const allDestinations = count(d.listings, (c) => c.destinations);
  const destination = known(q.destination, allDestinations);
  const goesTo = (c: Consultant) => !destination || c.destinations.some((x) => slug(x) === destination);

  const allStates = count(d.listings, (c) => [c.state]);
  const state = known(q.state, allStates);
  const inState = state ? d.listings.filter((c) => slug(c.state) === state) : [];
  const allCities = count(inState, (c) => [c.city]);
  const city = allCities.length > 1 ? known(q.city, allCities) : undefined;
  const inCity = city ? inState.filter((c) => slug(c.city) === city) : inState;
  const areaStep = Boolean(state) && (Boolean(city) || allCities.length === 1);
  const areaNames = (c: Consultant) => c.offices.map((o) => o.area || OTHER);
  const allAreas = areaStep && inCity.some((c) => c.offices.some((o) => o.area)) ? lastOther(count(inCity, areaNames)) : [];
  const area = known(q.area, allAreas);
  const inArea = area ? inCity.filter((c) => areaNames(c).some((a) => slug(a) === area)) : inCity;

  const found = inArea.filter(goesTo).sort((a, b) => completeness(b) - completeness(a) || a.name.localeCompare(b.name));
  const pages = Math.max(1, Math.ceil(found.length / PAGE_SIZE));
  const page = Math.min(Math.max(1, q.page ?? 1), pages);

  return {
    query: { state, city, area, destination, page },
    states: keep(count(d.listings.filter(goesTo), (c) => [c.state]), allStates, state),
    cities: allCities.length > 1 ? keep(count(inState.filter(goesTo), (c) => [c.city]), allCities, city) : [],
    areas: allAreas.length > 0 ? keep(lastOther(count(inCity.filter(goesTo), areaNames)), allAreas, area) : [],
    destinations: keep(count(state ? inArea : d.listings, (c) => c.destinations), allDestinations, destination),
    items: found.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE).map(forCard),
    total: found.length,
    page,
    pages,
  };
}

// Study-abroad consultants (/consultants): the shapes the pages use. The data comes from the API
// (backend/app/routers/consultants.py, tables consultants + consultant_details) through lib/api.ts.

export type Office = {
  area: string;
  address: string;
  source: "both" | "maps" | "website" | "partial" | "directory"; // where the office was found
  map: string; // Google Maps listing, "" when there is none (and on cards)
};

// One row of the directory: every office is listed on its own.
export type Consultant = {
  id: number;
  slug: string; // /consultants/<slug>: the name plus the id, because many names repeat
  name: string;
  state: string;
  city: string;
  website: string; // "" on cards
  multi: boolean; // has branches elsewhere too
  focus: boolean; // study-abroad services confirmed in the directory
  destinations: string[];
  offices: Office[];
  // consultant_details, only on the consultant's own page. Empty = the section is hidden.
  about?: string | null;
  services?: string[];
  partners?: { name: string; country: string | null }[];
  coaching?: string[];
  gallery?: string[];
  source_url?: string | null;
  checked_on?: string | null; // YYYY-MM-DD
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
export type NameSearch = { items: Consultant[]; total: number; page: number; pages: number };
export type Nearby = { city: string; items: Consultant[] };
export type ConsultantStats = { researched: string | null; consultants: number; states: number; cities: number };

// Same as slug() in backend/app/routers/consultants.py.
export const slug = (s: string) =>
  s
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");

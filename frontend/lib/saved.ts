// Saved items ("wishlist"). Kept in the visitor's browser (localStorage) until accounts exist -
// swap read()/write() for API calls later; the types and grouping below stay the same.
import { useSyncExternalStore } from "react";
import { codeForName } from "@/lib/flags";

export type SavedKind =
  | "index"
  | "continent"
  | "country"
  | "country-intl"
  | "country-from"
  | "subject"
  | "specialization"
  | "level"
  | "subject-intl";

export type SavedItem = {
  href: string; // also the unique id
  title: string;
  kind: SavedKind;
  country?: { slug: string; name: string; code?: string | null }; // the country this save belongs to
  subject?: { slug: string; name: string };
  detail?: string; // e.g. "From India"
  savedAt: number;
};

// Order of a country's saves = the order of a journey: overview, who it is for, then fields.
export const KIND_LABEL: Record<SavedKind, string> = {
  index: "Overview",
  continent: "Region",
  country: "Country guide",
  "country-intl": "International students",
  "country-from": "Your route",
  subject: "Subject",
  specialization: "Specialization",
  level: "Study level",
  "subject-intl": "International students",
};
const KIND_ORDER = Object.keys(KIND_LABEL) as SavedKind[];

const KEY = "universta:saved:v1";
const EMPTY: SavedItem[] = [];
const listeners = new Set<() => void>();
let lastRaw: string | null = null;
let lastItems: SavedItem[] = EMPTY;

function read(): SavedItem[] {
  if (typeof window === "undefined") return EMPTY;
  let raw: string | null = null;
  try {
    raw = window.localStorage.getItem(KEY);
  } catch {
    return lastItems;
  }
  if (raw === lastRaw) return lastItems;
  lastRaw = raw;
  try {
    const parsed = raw ? JSON.parse(raw) : [];
    lastItems = Array.isArray(parsed) ? parsed.filter((i) => i && typeof i.href === "string") : EMPTY;
  } catch {
    lastItems = EMPTY;
  }
  return lastItems;
}

function write(items: SavedItem[]) {
  lastItems = items;
  lastRaw = JSON.stringify(items);
  try {
    window.localStorage.setItem(KEY, lastRaw);
  } catch {
    /* storage full or blocked: keep it in memory for this visit */
  }
  listeners.forEach((l) => l());
}

function subscribe(cb: () => void) {
  listeners.add(cb);
  const onStorage = (e: StorageEvent) => {
    if (e.key === KEY) cb(); // another tab changed it
  };
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(cb);
    window.removeEventListener("storage", onStorage);
  };
}

export const useSaved = () => useSyncExternalStore(subscribe, read, () => EMPTY);

export const toggleSaved = (item: Omit<SavedItem, "savedAt">) => {
  const items = read();
  write(items.some((i) => i.href === item.href) ? items.filter((i) => i.href !== item.href) : [{ ...item, savedAt: Date.now() }, ...items]);
};
export const removeSaved = (href: string) => write(read().filter((i) => i.href !== href));
export const removeMany = (hrefs: string[]) => write(read().filter((i) => !hrefs.includes(i.href)));

export type SavedGroup = {
  key: string;
  type: "country" | "subject" | "general";
  name: string;
  code: string | null;
  href: string | null; // where "keep exploring" goes
  items: SavedItem[];
  updated: number;
};

// A save belongs to its country when it has one (Germany's guide, its international-students page,
// "Germany from India", and subject pages opened from Germany all land in one Germany group).
// Otherwise it belongs to its subject; anything else goes to "General".
export function groupSaved(items: SavedItem[]): SavedGroup[] {
  const map = new Map<string, SavedGroup>();
  for (const item of items) {
    const c = item.country;
    const s = item.subject;
    const key = c ? `c:${c.slug}` : s ? `s:${s.slug}` : "general";
    let g = map.get(key);
    if (!g) {
      g = c
        ? { key, type: "country", name: c.name, code: c.code ?? codeForName(c.name), href: `/study-abroad/${c.slug}`, items: [], updated: 0 }
        : s
          ? { key, type: "subject", name: s.name, code: null, href: `/subjects/${s.slug}`, items: [], updated: 0 }
          : { key, type: "general", name: "General", code: null, href: null, items: [], updated: 0 };
      map.set(key, g);
    }
    g.items.push(item);
    g.updated = Math.max(g.updated, item.savedAt);
  }
  const groups = [...map.values()];
  for (const g of groups) g.items.sort((a, b) => KIND_ORDER.indexOf(a.kind) - KIND_ORDER.indexOf(b.kind) || b.savedAt - a.savedAt);
  return groups.sort((a, b) => b.updated - a.updated);
}

// Invisible markers that tell the Directus Visual Editor which database field a piece of text came from.
//
// Only used while an editor previews the site (Next.js draft mode, see app/api/draft/route.ts): lib/api.ts appends a marker to
// the strings that are editable (page_content texts, names and descriptions of subjects, specializations, universities,
// countries). components/layout/VisualEditingInit.tsx finds the markers in the page, puts data-directus on the element that shows
// the text and starts the overlay. Visitors never receive a marker.
//
// A marker is 74 zero-width characters: START, 72 base-4 digits (collection, field, 16 bytes of the row's uuid), END.
// It is appended at the END of a string so startsWith / includes checks on the visible text keep working.
// This file has no imports, so server and client code can both use it.

const DIGITS = ["​", "‌", "‍", "⁠"]; // 2 bits each
export const START = "⁣";
export const END = "⁤";

// Order matters: a code is the index in the list. Only append new entries.
export const COLLECTIONS = ["page_content", "subjects", "specializations", "universities", "countries"] as const;
export const FIELDS = ["content_value", "name", "description"] as const;
export type MarkedCollection = (typeof COLLECTIONS)[number];
export type MarkedField = (typeof FIELDS)[number];

export type Marker = { collection: MarkedCollection; field: MarkedField; id: string };

export function encodeMarker(collection: MarkedCollection, id: string, field: MarkedField): string {
  const hex = id.replace(/-/g, "");
  if (!/^[0-9a-f]{32}$/i.test(hex)) return ""; // not a uuid: leave the text unmarked
  const bytes = [COLLECTIONS.indexOf(collection), FIELDS.indexOf(field)];
  for (let i = 0; i < 32; i += 2) bytes.push(parseInt(hex.slice(i, i + 2), 16));
  let out = START;
  for (const b of bytes) out += DIGITS[(b >> 6) & 3] + DIGITS[(b >> 4) & 3] + DIGITS[(b >> 2) & 3] + DIGITS[b & 3];
  return out + END;
}

const PATTERN = new RegExp(`${START}([${DIGITS.join("")}]{72})${END}`, "g");

export function decodeMarkers(text: string): Marker[] {
  const found: Marker[] = [];
  for (const m of text.matchAll(PATTERN)) {
    const bytes: number[] = [];
    for (let i = 0; i < 72; i += 4) {
      const d = m[1].slice(i, i + 4).split("").map((c) => DIGITS.indexOf(c));
      bytes.push((d[0] << 6) | (d[1] << 4) | (d[2] << 2) | d[3]);
    }
    const [c, f, ...u] = bytes;
    const hex = u.map((b) => b.toString(16).padStart(2, "0")).join("");
    const collection = COLLECTIONS[c];
    const field = FIELDS[f];
    if (!collection || !field) continue;
    found.push({ collection, field, id: `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}` });
  }
  return found;
}

export const stripMarkers = (text: string) => text.replace(PATTERN, "");

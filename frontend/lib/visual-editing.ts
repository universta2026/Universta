// Helpers for the Directus Visual Editor (Directus -> Visual Editor module opens this site in an iframe;
// editors click an element and edit its field in a Directus drawer).
// The attribute value is the same string @directus/visual-editing's setAttr() produces. It is built here
// so server components can use it without importing a browser-only package.
// The attributes carry only collection / row id / field names (no content, no secrets), and the overlay only
// starts when the page runs inside Directus (see components/VisualEditingInit.tsx).
import type { PageSections } from "@/lib/api";

type Mode = "drawer" | "modal" | "popover";

export function editAttr(collection: string, item: string | undefined, fields: string | string[], mode: Mode = "popover") {
  if (!item) return {}; // no id (older API, or text comes from the code default): not editable
  const f = Array.isArray(fields) ? fields.join(",") : fields;
  return { "data-directus": `collection:${collection};item:${item};fields:${f};mode:${mode}` };
}

// One text value of page_content (a row per page_key / section / content_key). Spread it on the element:
//   <h1 {...pageEdit(content, "index", "title")}>
// `content_value` is the JSON field that holds the text.
export function pageEdit(sections: PageSections, section: string, key: string, mode: Mode = "popover") {
  const ids = sections.__ids as Record<string, string> | undefined;
  return editAttr("page_content", ids?.[`${section}.${key}`], "content_value", mode);
}

// A card of subject_sections or country_sections. Rich text bodies open in a modal.
export function itemEdit(collection: "subject_sections" | "country_sections" | "international_student", id: string, fields: string[], mode: Mode = "drawer") {
  return editAttr(collection, id, fields, mode);
}

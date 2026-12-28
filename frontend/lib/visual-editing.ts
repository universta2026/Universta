// Helpers for the Directus Visual Editor (Directus -> Visual Editor module opens this site in an iframe;
// editors click an element and edit its field in a Directus drawer).
// The attribute value is the same string @directus/visual-editing's setAttr() produces. It is built here
// so server components can use it without importing a browser-only package.
// The attributes carry only collection / row id / field names (no content, no secrets), and the overlay only
// starts when the page runs inside Directus (see components/layout/VisualEditingInit.tsx).
import type { PageSections } from "@/lib/api";

type Mode = "drawer" | "modal" | "popover";

export function editAttr(collection: string, item: string | undefined, fields: string | string[], mode: Mode = "popover") {
  if (!item) return {}; // no id (older API, or text comes from the code default): not editable
  const f = Array.isArray(fields) ? fields.join(",") : fields;
  return { "data-directus": `collection:${collection};item:${item};fields:${f};mode:${mode}` };
}

// One text value of page_content (a row per page_key / section / content_key). Spread it on the element:
//   <h1 {...pageEdit(content, "index", "title")}>
// `content_value` is the (plain text) field that holds the text.
export function pageEdit(sections: PageSections, section: string, key: string, mode: Mode = "popover") {
  const ids = sections.__ids as Record<string, string> | undefined;
  return editAttr("page_content", ids?.[`${section}.${key}`], "content_value", mode);
}

// A card of subject_sections or country_sections. Rich text bodies open in a modal.
export function itemEdit(collection: "subject_sections" | "country_sections" | "international_student", id: string, fields: string[], mode: Mode = "drawer") {
  return editAttr(collection, id, fields, mode);
}

// A block item from the API. Most items are rows of `collection`, so `item.id` is the row. A block built from columns of a
// parent row (a subject's "about", a country's "visa") has a made-up id; in preview the API then sends `item.edit` with the
// real row and its fields, which wins.
export function blockEdit(
  item: { id: string; edit?: { collection: string; id: string; fields: string[] } | null },
  collection: "subject_sections" | "country_sections",
  fields: string[],
  mode: Mode = "drawer",
) {
  return item.edit ? editAttr(item.edit.collection, item.edit.id, item.edit.fields, mode) : editAttr(collection, item.id, fields, mode);
}

// Browser side of lib/stega.ts: finds the invisible markers in the page and puts data-directus on the element that shows the
// text. Plain DOM code (no React) so it can be tested on its own; used by components/layout/VisualEditingInit.tsx.
import { decodeMarkers, START } from "@/lib/stega";
import { editAttr } from "@/lib/visual-editing";

// Marks the element around every marked text node. Returns true when it marked something new.
export function tagMarkedText(doc: Document = document): boolean {
  let added = false;
  const walker = doc.createTreeWalker(doc.body, 4 /* NodeFilter.SHOW_TEXT */);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const value = node.nodeValue;
    if (!value || !value.includes(START)) continue;
    const el = node.parentElement;
    if (!el || el.hasAttribute("data-directus")) continue;
    const markers = decodeMarkers(value);
    // a heading with a country name inside: the page text (the template) is what an editor wants to change
    const m = markers.find((x) => x.collection === "page_content") ?? markers[0];
    if (!m) continue;
    const attr = editAttr(m.collection, m.id, m.field, m.field === "description" ? "drawer" : "popover") as Record<string, string>;
    if (attr["data-directus"]) {
      el.setAttribute("data-directus", attr["data-directus"]);
      added = true;
    }
  }
  return added;
}

"use client";
// Turns the data-directus attributes into clickable edit overlays, but only when this site is opened
// inside the Directus Visual Editor (an iframe). Normal visitors load nothing and see no change.
//
// Two sources of attributes:
//  1. explicit ones, written in the components (lib/visual-editing.ts: itemEdit, pageEdit) for block rows;
//  2. invisible markers inside strings (lib/stega.ts). In preview mode lib/api.ts appends them to every editable text
//     (page_content texts, names / descriptions of subjects, specializations, universities, countries). This component finds
//     them and puts data-directus on the element that shows the text, so any text() call on any page is clickable.
import { useEffect } from "react";
import { usePathname } from "next/navigation";
import { tagMarkedText } from "@/lib/stega-dom";

const DIRECTUS_URL = process.env.NEXT_PUBLIC_DIRECTUS_URL ?? "http://localhost:8055";

export default function VisualEditingInit() {
  const pathname = usePathname();

  useEffect(() => {
    if (window.self === window.top) return; // not inside Directus
    let remove: (() => void) | undefined;
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout> | undefined;

    const run = async () => {
      const { apply } = await import("@directus/visual-editing");
      if (cancelled) return;
      tagMarkedText();
      remove?.();
      remove = undefined;
      const api = await apply({ directusUrl: DIRECTUS_URL });
      if (!api) return;
      if (cancelled) api.remove();
      else remove = api.remove;
    };

    // let React finish hydrating before the first scan; later changes (client components, filters) are picked up by the observer
    timer = setTimeout(run, 400);
    const observer = new MutationObserver(() => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        if (!cancelled && tagMarkedText()) run();
      }, 300);
    });
    observer.observe(document.body, { childList: true, subtree: true, characterData: true });

    return () => {
      cancelled = true;
      clearTimeout(timer);
      observer.disconnect();
      remove?.(); // client-side navigation: clean up, then re-apply for the new page
    };
  }, [pathname]);

  return null;
}

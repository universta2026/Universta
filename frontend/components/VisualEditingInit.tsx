"use client";
// Turns the data-directus attributes into clickable edit overlays, but only when this site is opened
// inside the Directus Visual Editor (an iframe). Normal visitors load nothing and see no change.
import { useEffect } from "react";
import { usePathname } from "next/navigation";

const DIRECTUS_URL = process.env.NEXT_PUBLIC_DIRECTUS_URL ?? "http://localhost:8055";

export default function VisualEditingInit() {
  const pathname = usePathname();

  useEffect(() => {
    if (window.self === window.top) return; // not inside Directus
    let remove: (() => void) | undefined;
    let cancelled = false;
    import("@directus/visual-editing").then(async ({ apply }) => {
      if (cancelled) return;
      const api = await apply({ directusUrl: DIRECTUS_URL });
      if (!api) return;
      if (cancelled) api.remove();
      else remove = api.remove;
    });
    return () => {
      cancelled = true;
      remove?.(); // client-side navigation: clean up, then re-apply for the new page
    };
  }, [pathname]);

  return null;
}

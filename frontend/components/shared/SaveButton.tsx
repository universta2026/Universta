"use client";

import { usePathname } from "next/navigation";
import { Bookmark } from "lucide-react";
import { toggleSaved, useSaved, type SavedItem } from "@/lib/saved";

// "Save" toggle in the page hero. Saves this page into the visitor's saved list (to be shown in the student dashboard), filed under its
// country (or subject). Pass what the page is about; the link is taken from the current URL.
export default function SaveButton({ item }: { item: Omit<SavedItem, "href" | "savedAt"> }) {
  const pathname = usePathname();
  // Subject pages opened from a country keep ?from=<country>, so the saved link returns to the same view.
  const fromCountry = item.country && !pathname.startsWith("/study-abroad") ? `?from=${encodeURIComponent(item.country.slug)}` : "";
  const href = pathname + fromCountry;
  const on = useSaved().some((i) => i.href === href);
  return (
    <button
      type="button"
      className={`btn btn-ghost${on ? " is-on" : ""}`}
      aria-pressed={on}
      onClick={() => toggleSaved({ ...item, href })}
    >
      <Bookmark className="ico ico-sm" aria-hidden fill={on ? "currentColor" : "none"} />
      {on ? "Saved" : "Save"}
    </button>
  );
}

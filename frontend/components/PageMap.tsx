"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Map, X } from "lucide-react";
import { PAGE_MAP } from "@/lib/page-map";

// Team shortcut: a button in the bottom-left corner that opens the list of every page template with a working example link
// (lib/page-map.ts). Shown only while developing, or when NEXT_PUBLIC_PAGE_MAP=1 is set (layout.tsx).
export default function PageMap() {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const here = usePathname();
  const q = query.trim().toLowerCase();

  return (
    <>
      <button className="pagemap-toggle" type="button" onClick={() => setOpen((o) => !o)} aria-expanded={open} aria-label={open ? "Close page map" : "Open page map"}>
        {open ? <X className="ico" aria-hidden /> : <Map className="ico" aria-hidden />}
      </button>
      {open && (
        <aside className="pagemap" aria-label="Page map">
          <div className="pagemap-head">
            <strong>Page map</strong>
            <input className="input" type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search a page or url" aria-label="Search the page map" />
          </div>
          <div className="pagemap-body">
            {PAGE_MAP.map(({ group, pages }) => {
              const shown = pages.filter((p) => !q || p.name.toLowerCase().includes(q) || p.path.toLowerCase().includes(q));
              return (
                shown.length > 0 && (
                  <section key={group}>
                    <h3>{group}</h3>
                    <ul>
                      {shown.map((p) => (
                        <li key={p.path}>
                          <Link href={p.path} aria-current={p.path === here ? "page" : undefined}>
                            <span>{p.name}</span>
                            <code>{p.path}</code>
                          </Link>
                        </li>
                      ))}
                    </ul>
                  </section>
                )
              );
            })}
          </div>
        </aside>
      )}
    </>
  );
}

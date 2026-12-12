"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { Search } from "lucide-react";
import type { Subject } from "@/lib/api";
import { plainText } from "@/lib/plain-text";
import { subjectHref, type Place } from "@/lib/place-links";
import { internationalHref } from "@/lib/eligibility";
import SubjectIcon from "./SubjectIcon";

// Search box + the subject cards, for use inside a section band (the page hero and headings come from the shared layout).
// Search matches the subject name, description or a specialization name, same as the /subjects page.
export default function SubjectsGrid({
  subjects,
  place,
  searchPlaceholder,
  emptyMessage,
  pair,
  hrefBase,
  hrefSuffix = "",
  limit,
}: {
  subjects: Subject[];
  place?: Place | null;
  searchPlaceholder: string;
  emptyMessage: string;
  pair?: { destination: string; from: string }; // "students from <from> studying in <destination>": links open that pair's subject pages
  limit?: number; // preview on another page: only the first <limit> subjects, no search box (the full list is the subjects page)
  hrefSuffix?: string; // appended to every hrefBase link, e.g. /international-students/<home>
  hrefBase?: string; // own link prefix, e.g. /universities/<slug>: links become <hrefBase>/<subject> and <hrefBase>/<subject>/<specialization> (a string, because this is a client component)
}) {
  const [query, setQuery] = useState("");

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return limit ? subjects.slice(0, limit) : subjects;
    return subjects.filter(
      (s) =>
        s.name.toLowerCase().includes(q) ||
        plainText(s.description).toLowerCase().includes(q) ||
        s.specializations.some((sp) => sp.name.toLowerCase().includes(q)),
    );
  }, [subjects, query]);

  return (
    <>
      {!limit && (
      <form className="searchbar mb-6" role="search" onSubmit={(e) => e.preventDefault()}>
        <div className="input-icon">
          <Search className="ico" aria-hidden />
          <input
            className="input"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={searchPlaceholder}
            aria-label="Search"
          />
        </div>
      </form>
      )}

      {visible.length === 0 ? (
        <div className="empty" style={{ display: "block" }}>
          {emptyMessage}
        </div>
      ) : (
        <div className="grid g-2">
          {visible.map((s) => {
            const shown = s.specializations.slice(0, 6);
            const rest = s.specializations.length - shown.length;
            return (
              <div className="card" key={s.id}>
                <div className="row" style={{ alignItems: "flex-start", gap: 16 }}>
                  <SubjectIcon name={s.icon_key} slug={s.slug} />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <h3 className="card-title">
                      <Link className="stretched" href={hrefBase ? `${hrefBase}/${s.slug}${hrefSuffix}` : pair ? internationalHref({ subject: s.slug, ...pair }) : subjectHref(s.slug, place)} style={{ color: "inherit" }}>
                        {s.name}
                      </Link>
                    </h3>
                    {s.description && <p className="muted small mt-2">{plainText(s.description)}</p>}
                    {shown.length > 0 && (
                      <div className="tags mt-4 above">
                        {shown.map((sp) => (
                          <Link key={sp.id} className="tag tag-link" href={hrefBase ? `${hrefBase}/${s.slug}/${sp.slug}${hrefSuffix}` : pair ? internationalHref({ subject: s.slug, spec: sp.slug, ...pair }) : subjectHref(`${s.slug}/${sp.slug}`, place)}>
                            {sp.name}
                          </Link>
                        ))}
                        {rest > 0 && <span className="tag tag-cloud">+{rest} more</span>}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </>
  );
}

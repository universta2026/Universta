"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { ArrowRight, Search } from "lucide-react";
import type { Subject } from "@/lib/api";
import { plainText } from "@/lib/plain-text";
import { subjectHref, type Place } from "@/lib/place-links";
import { internationalHref } from "@/lib/eligibility";
import SubjectIcon from "@/components/shared/SubjectIcon";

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
  counts,
}: {
  subjects: Subject[];
  place?: Place | null;
  searchPlaceholder: string;
  emptyMessage: string;
  pair?: { destination: string; from: string }; // "students from <from> studying in <destination>": links open that pair's subject pages
  limit?: number; // preview on another page: only the first <limit> subjects, no search box (the full list is the subjects page)
  hrefSuffix?: string; // appended to every hrefBase link, e.g. /international-students/<home>
  counts?: Record<string, number>; // subject slug -> number of courses, shown on the card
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
        <div className="subj-grid">
          {visible.map((s) => {
            const shown = s.specializations.slice(0, 5);
            const rest = s.specializations.length - shown.length;
            const href = hrefBase ? `${hrefBase}/${s.slug}${hrefSuffix}` : pair ? internationalHref({ subject: s.slug, ...pair }) : subjectHref(s.slug, place);
            const n = counts?.[s.slug];
            return (
              <article className="subj-card" key={s.id}>
                <div className="subj-card-head">
                  <SubjectIcon name={s.icon_key} slug={s.slug} />
                  <div className="subj-card-title">
                    <h3 className="card-title">
                      <Link className="stretched" href={href}>
                        {s.name}
                      </Link>
                    </h3>
                    {(n || s.specializations.length > 0) && (
                      <p className="subj-card-meta">
                        {n ? `${n.toLocaleString("en")} ${n === 1 ? "course" : "courses"}` : ""}
                        {n && s.specializations.length > 0 ? " · " : ""}
                        {s.specializations.length > 0 ? `${s.specializations.length} specializations` : ""}
                      </p>
                    )}
                  </div>
                </div>
                {s.description && <p className="subj-card-desc">{plainText(s.description)}</p>}
                {shown.length > 0 && (
                  <div className="tags above">
                    {shown.map((sp) => (
                      <Link key={sp.id} className="tag tag-link" href={hrefBase ? `${hrefBase}/${s.slug}/${sp.slug}${hrefSuffix}` : pair ? internationalHref({ subject: s.slug, spec: sp.slug, ...pair }) : subjectHref(`${s.slug}/${sp.slug}`, place)}>
                        {sp.name}
                      </Link>
                    ))}
                    {rest > 0 && <span className="tag tag-cloud">+{rest} more</span>}
                  </div>
                )}
                <span className="subj-card-go" aria-hidden>
                  Explore {s.name}
                  <ArrowRight className="ico" />
                </span>
              </article>
            );
          })}
        </div>
      )}
    </>
  );
}

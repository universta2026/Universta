"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { Search } from "lucide-react";
import type { Subject } from "@/lib/api";
import { plainText } from "@/lib/plain-text";
import { subjectHref, type Place } from "@/lib/place-links";
import SubjectIcon from "@/components/shared/SubjectIcon";
import { BandSection } from "@/components/shared/CountryBlocks";
import { LEVEL_OPTIONS } from "@/components/shared/site-config";

export type SubjectsCopy = {
  searchPlaceholder: string;
  searchButton: string;
  emptyMessage: string;
  allTitle: string; // {subjects} and {specializations} are replaced with the totals
  allIntro: string;
};

export type QuickLink = { name: string; slug: string; subjectSlug: string };

// Subjects page: search bar + the "All subjects" grid (the hero is a DetailHero rendered by the page).
// Search filtering is the same as before (subject name, description or specialization name).
export default function SubjectsExplorer({
  subjects,
  copy,
  quickLinks,
  place,
}: {
  subjects: Subject[];
  copy: SubjectsCopy;
  quickLinks: QuickLink[];
  place?: Place | null; // set on /study-abroad/<country>/subjects: links stay inside that country
}) {
  const [query, setQuery] = useState("");

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return subjects;
    return subjects.filter(
      (s) =>
        s.name.toLowerCase().includes(q) ||
        plainText(s.description).toLowerCase().includes(q) ||
        s.specializations.some((sp) => sp.name.toLowerCase().includes(q)),
    );
  }, [subjects, query]);

  const specCount = subjects.reduce((n, s) => n + s.specializations.length, 0);
  const allTitle = copy.allTitle
    .replace("{subjects}", String(subjects.length))
    .replace("{specializations}", String(specCount));

  return (
    <>
      {/* 01 All subjects */}
      <div className="band">
        <div className="shell">
          <div className="detail-main">
            <BandSection id="subjects" title={allTitle} intro={copy.allIntro} viewAll={false}>
          <form className="searchbar" role="search" onSubmit={(e) => e.preventDefault()} style={{ marginBottom: 20 }}>
            <div className="input-icon">
              <Search className="ico" aria-hidden />
              <input
                className="input"
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder={copy.searchPlaceholder}
                aria-label="Search"
              />
            </div>
            <span className="divider" />
            {/* Visual only for now: the subjects list API does not return study levels. */}
            <select className="select" aria-label="Level" defaultValue={LEVEL_OPTIONS[0]}>
              {LEVEL_OPTIONS.map((l) => (
                <option key={l}>{l}</option>
              ))}
            </select>
            <button className="btn btn-primary" type="submit">
              {copy.searchButton}
            </button>
          </form>

          {quickLinks.length > 0 && (
            <div className="quick-links" style={{ marginTop: 0, marginBottom: 28 }}>
              <span>Popular:</span>
              {quickLinks.map((q) => (
                <Link key={q.slug} href={subjectHref(`${q.subjectSlug}/${q.slug}`, place)}>
                  {q.name}
                </Link>
              ))}
            </div>
          )}

          {visible.length === 0 ? (
            <div className="empty" style={{ display: "block" }}>
              {copy.emptyMessage}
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
                          <Link className="stretched" href={subjectHref(s.slug, place)} style={{ color: "inherit" }}>
                            {s.name}
                          </Link>
                        </h3>
                        {s.description && <p className="muted small mt-2">{plainText(s.description)}</p>}
                        {shown.length > 0 && (
                          <div className="tags mt-4 above">
                            {shown.map((sp) => (
                              <Link key={sp.id} className="tag tag-link" href={subjectHref(`${s.slug}/${sp.slug}`, place)}>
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
            </BandSection>
          </div>
        </div>
      </div>
    </>
  );
}

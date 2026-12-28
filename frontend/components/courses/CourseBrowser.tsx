"use client";

import { useEffect, useRef, useState } from "react";
import { searchCourses, type CourseSearch } from "@/app/courses/actions";
import type { CourseQuery, FacetCount, StudyLevel, Subject } from "@/lib/api";
import { INTAKE_MONTHS } from "@/lib/intakes";
import { BandSection } from "@/components/shared/CountryBlocks";
import FlagSelect from "@/components/shared/FlagSelect";
import { CourseListCard } from "./CourseCards";
import { Pager } from "@/components/universities/UniversityBrowser";

const PAGE_SIZE = 24;
const FILTER_KEYS = ["q", "country", "university", "city", "level", "specialization", "intake"] as const;
const NO_FILTERS: CourseQuery = { q: undefined, country: undefined, university: undefined, city: undefined, level: undefined, specialization: undefined, intake: undefined };
const num = (n: number) => n.toLocaleString("en-US");

export type CourseCopy = { searchTitle: string; searchIntro: string; listTitle: string; filteredTitle: string; empty: string; emptyFiltered: string };

// /courses: filters on top, the course cards under them. The list changes without a reload: a server action fetches it
// while the visitor picks a filter, and the address bar is kept in step so a filtered list can be shared.
// Renders two <section> bands: the page puts it inside <div className="bands">.
export default function CourseBrowser({
  initial,
  levels,
  subjects,
  countries,
  copy,
}: {
  initial: { query: CourseQuery } & CourseSearch;
  levels: StudyLevel[];
  subjects: Subject[];
  countries: FacetCount[];
  copy: CourseCopy;
}) {
  const [query, setQuery] = useState<CourseQuery>(initial.query);
  const [data, setData] = useState<CourseSearch>({ result: initial.result, cities: initial.cities });
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const seq = useRef(0);
  const resultsRef = useRef<HTMLDivElement>(null);

  useEffect(() => () => void (timer.current && clearTimeout(timer.current)), []);

  function run(next: CourseQuery) {
    const mine = ++seq.current;
    setLoading(true);
    setFailed(false);
    searchCourses(next)
      .then((r) => {
        if (mine !== seq.current) return; // an older request: a newer one is on its way
        setData(r);
        setLoading(false);
      })
      .catch(() => {
        if (mine !== seq.current) return;
        setFailed(true);
        setLoading(false);
      });
  }

  function syncUrl(next: CourseQuery) {
    const params = new URLSearchParams();
    for (const [k, v] of Object.entries(next)) if (v !== undefined && v !== "" && !(k === "page" && v === 1)) params.set(k, String(v));
    const qs = params.toString();
    window.history.replaceState(window.history.state, "", qs ? `/courses?${qs}` : "/courses");
  }

  function update(patch: CourseQuery, opts: { wait?: boolean } = {}) {
    const resets: CourseQuery = "country" in patch ? { city: undefined } : {}; // the old city may not be in the new country
    const next: CourseQuery = { ...query, ...resets, ...patch };
    if (!("page" in patch)) next.page = 1; // a new filter starts again at page 1
    setQuery(next);
    syncUrl(next);
    if (timer.current) clearTimeout(timer.current);
    if (opts.wait) timer.current = setTimeout(() => run(next), 300);
    else run(next);
  }

  const scrollToResults = () => resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });

  const { result, cities } = data;
  const { items, total, page, pages } = result;
  const filtered = FILTER_KEYS.some((k) => Boolean(query[k]));
  const first = total === 0 ? 0 : (page - 1) * PAGE_SIZE + 1;

  return (
    <>
      {/* 1. Filters */}
      <div className="band">
        <div className="shell">
          <div className="detail-main">
            <BandSection id="search" title={copy.searchTitle} intro={copy.searchIntro} viewAll={false}>
              <form
                className="uni-filters course-filters"
                role="search"
                onSubmit={(e) => {
                  e.preventDefault();
                  if (timer.current) clearTimeout(timer.current);
                  run(query);
                  scrollToResults();
                }}
              >
                <div className="field" style={{ gridColumn: "1 / -1" }}>
                  <label htmlFor="cf-q">Course name</label>
                  <input
                    id="cf-q"
                    className="input"
                    type="search"
                    value={query.q ?? ""}
                    onChange={(e) => update({ q: e.target.value }, { wait: true })}
                    placeholder="Search a course, e.g. Bachelor of Business, Diploma of IT"
                    autoComplete="off"
                  />
                </div>
                <div className="field">
                  <label htmlFor="cf-country">Country</label>
                  <FlagSelect
                    id="cf-country"
                    value={query.country}
                    allLabel="All countries"
                    options={countries.map((c) => ({ value: c.value, label: c.label, code: c.code }))}
                    onChange={(v) => update({ country: v })}
                  />
                </div>
                <div className="field">
                  <label htmlFor="cf-university">University</label>
                  <input
                    id="cf-university"
                    className="input"
                    type="search"
                    value={query.university ?? ""}
                    onChange={(e) => update({ university: e.target.value }, { wait: true })}
                    placeholder="University name"
                  />
                </div>
                <Pick id="cf-city" label="City" value={query.city} all={query.country ? "All cities" : "Pick a country first"} disabled={!query.country} onChange={(v) => update({ city: v })}>
                  {cities.map((c) => (
                    <option key={c.value} value={c.value}>
                      {c.label}
                    </option>
                  ))}
                </Pick>
                <Pick id="cf-level" label="Study level" value={query.level} all="All study levels" onChange={(v) => update({ level: v })}>
                  {levels.map((l) => (
                    <option key={l.slug} value={l.slug}>
                      {l.name}
                    </option>
                  ))}
                </Pick>
                <Pick id="cf-spec" label="Specialization" value={query.specialization} all="All specializations" onChange={(v) => update({ specialization: v })}>
                  {subjects.map((s) => (
                    <optgroup key={s.slug} label={s.name}>
                      {s.specializations.map((sp) => (
                        <option key={sp.slug} value={sp.slug}>
                          {sp.name}
                        </option>
                      ))}
                    </optgroup>
                  ))}
                </Pick>
                <Pick id="cf-intake" label="Intake" value={query.intake} all="Any intake" onChange={(v) => update({ intake: v })}>
                  {INTAKE_MONTHS.map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </Pick>

                <div className="uni-filters-actions">
                  <button className="btn btn-primary" type="submit">
                    Search
                  </button>
                  {filtered && (
                    <button className="link" type="button" onClick={() => update(NO_FILTERS)}>
                      Clear
                    </button>
                  )}
                </div>
              </form>
            </BandSection>
          </div>
        </div>
      </div>

      {/* 2. Results */}
      <div className="band" id="all-courses">
        <div className="shell">
          <div className="detail-main">
            <BandSection id="results" title={filtered ? copy.filteredTitle : copy.listTitle} viewAll={false}>
              <div ref={resultsRef} style={{ scrollMarginTop: 96 }}>
                <p className="muted" aria-live="polite">
                  {failed
                    ? "Could not load courses. Please try again."
                    : total === 0
                      ? loading
                        ? "Searching..."
                        : "No courses found"
                      : `Showing ${num(first)}-${num(Math.min(page * PAGE_SIZE, total))} of ${filtered ? "" : "about "}${num(total)} courses`}
                </p>

                {items.length > 0 ? (
                  <div className="grid g-3" style={{ opacity: loading ? 0.55 : 1, transition: "opacity .15s" }} aria-busy={loading}>
                    {items.map((c) => (
                      <CourseListCard key={c.id} c={c} />
                    ))}
                  </div>
                ) : (
                  !loading && (
                    <div className="empty">
                      <p>{filtered ? copy.emptyFiltered : copy.empty}</p>
                      {filtered && (
                        <button className="btn btn-outline btn-sm" type="button" onClick={() => update(NO_FILTERS)}>
                          Clear filters
                        </button>
                      )}
                    </div>
                  )
                )}

                {pages > 1 && (
                  <Pager
                    page={page}
                    pages={pages}
                    onPage={(n) => {
                      update({ page: n });
                      scrollToResults();
                    }}
                  />
                )}
              </div>
            </BandSection>
          </div>
        </div>
      </div>
    </>
  );
}

function Pick({
  id,
  label,
  value,
  all,
  disabled,
  onChange,
  children,
}: {
  id: string;
  label: string;
  value?: string;
  all: string;
  disabled?: boolean;
  onChange: (v: string | undefined) => void;
  children: React.ReactNode;
}) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <select id={id} className="select" value={value ?? ""} disabled={disabled} onChange={(e) => onChange(e.target.value || undefined)}>
        <option value="">{all}</option>
        {children}
      </select>
    </div>
  );
}

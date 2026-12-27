"use client";

import { useEffect, useRef, useState } from "react";
import { Search } from "lucide-react";
import { searchUniversities, type UniversitySearch } from "@/app/universities/actions";
import type { UniversityCard, UniversityFacets, UniversityQuery } from "@/lib/api";
import { BandSection } from "@/components/shared/CountryBlocks";
import FlagSelect from "@/components/shared/FlagSelect";
import { UniversityListCard } from "./UniversityCards";

export type BrowserCopy = {
  searchTitle: string;
  searchIntro: string;
  popularTitle: string;
  popularIntro: string;
  listTitle: string;
  filteredTitle: string;
  empty: string;
  emptyFiltered: string;
};

const PAGE_SIZE = 24;
// A country page (/study-abroad/<country>/universities) uses this same browser, locked to its country: no continent / country
// filters, the address bar keeps the page's own path, and `international` keeps only universities that list international students.
export type Fixed = { country: string; international?: boolean; path: string };
const SORTS: [string, string][] = [
  ["popular", "Most popular"],
  ["name", "Name A-Z"],
  ["students", "Most students"],
  ["founded", "Oldest first"],
];
const FILTER_KEYS = ["q", "continent", "country", "city", "type", "ownership", "subject"] as const; // subject has no input: it comes from the link that opened the page
const NO_FILTERS = { q: undefined, continent: undefined, country: undefined, city: undefined, type: undefined, ownership: undefined, subject: undefined };
const TEXT_KEYS = ["q", "city"]; // typed in: wait for a pause before asking the server

// `fixed`: the country (and international-students) scope of a country page is not a filter the visitor chose
const isFiltered = (q: UniversityQuery, fixed?: Fixed) => FILTER_KEYS.some((k) => !(fixed && k === "country") && Boolean(q[k]));
const num = (n: number) => n.toLocaleString("en-US");

// /universities: search + filters on top, a "most popular" row under them, then the results.
// Everything changes on this page (no reload): the list is fetched by a server action while the visitor types
// or picks a filter, and the address bar is kept in step so a filtered list can still be shared.
// Renders three numbered <section> bands: the page puts it inside <div className="bands">.
export default function UniversityBrowser({
  initial,
  popular,
  copy,
  subjectName,
  fixed,
}: {
  initial: { query: UniversityQuery } & UniversitySearch;
  subjectName?: string | null; // name of the ?subject=<slug> filter, if there is one
  popular: UniversityCard[];
  copy: BrowserCopy;
  fixed?: Fixed;
}) {
  const [query, setQuery] = useState<UniversityQuery>(initial.query);
  const [data, setData] = useState<UniversitySearch>({ result: initial.result, facets: initial.facets, cities: initial.cities });
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const seq = useRef(0);
  const resultsRef = useRef<HTMLDivElement>(null);

  useEffect(() => () => void (timer.current && clearTimeout(timer.current)), []);

  function run(next: UniversityQuery) {
    const mine = ++seq.current;
    setLoading(true);
    setFailed(false);
    searchUniversities(next)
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

  // Keep the address bar in step without navigating.
  function syncUrl(next: UniversityQuery) {
    const params = new URLSearchParams();
    for (const [k, v] of Object.entries(next)) {
      if (v === undefined || v === "" || (k === "page" && v === 1) || (k === "sort" && v === "popular") || (fixed && (k === "country" || k === "international"))) continue;
      params.set(k, String(v));
    }
    const qs = params.toString();
    const path = fixed?.path ?? "/universities";
    window.history.replaceState(window.history.state, "", qs ? `${path}?${qs}` : path);
  }

  function update(patch: UniversityQuery, opts: { wait?: boolean } = {}) {
    const resets: UniversityQuery = {};
    if ("continent" in patch) Object.assign(resets, { country: undefined, city: undefined }); // the old country may not be on the new continent
    if ("country" in patch) Object.assign(resets, { city: undefined });
    const next: UniversityQuery = { page: 1, ...query, ...resets, ...patch };
    if (!("page" in patch)) next.page = 1; // a new filter or sort starts again at page 1
    if (fixed) Object.assign(next, { country: fixed.country, ...(fixed.international ? { international: true } : {}) }); // "Clear" never leaves the page's scope
    setQuery(next);
    syncUrl(next);
    if (timer.current) clearTimeout(timer.current);
    if (opts.wait) timer.current = setTimeout(() => run(next), 300);
    else run(next);
  }

  function scrollToResults() {
    resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  const { result, facets, cities } = data;
  const { items, total, page, pages } = result;
  const filtered = isFiltered(query, fixed);
  const first = total === 0 ? 0 : (page - 1) * PAGE_SIZE + 1;
  const showPopular = !filtered && popular.length > 0;

  return (
    <>
      {/* 1. Search and filters */}
      <div className="band">
        <div className="shell">
          <div className="detail-main">
            <BandSection id="search" title={copy.searchTitle} intro={copy.searchIntro} viewAll={false}>
              <form
                className="uni-filters"
                role="search"
                onSubmit={(e) => {
                  e.preventDefault();
                  if (timer.current) clearTimeout(timer.current);
                  run(query); // make sure the list is up to date, then show it
                  scrollToResults();
                }}
              >
                <div className="field">
                  <label htmlFor="uf-q">Search</label>
                  <div className="input-icon">
                    <Search className="ico" aria-hidden />
                    <input
                      id="uf-q"
                      className="input"
                      type="search"
                      value={query.q ?? ""}
                      onChange={(e) => update({ q: e.target.value }, { wait: true })}
                      placeholder="University, acronym or city"
                    />
                  </div>
                </div>

                {!fixed && (
                  <>
                    <Select id="uf-continent" label="Continent" value={query.continent} all="All continents" options={facets?.continents} onChange={(v) => update({ continent: v })} />
                    <div className="field">
                      <label htmlFor="uf-country">Country</label>
                      <FlagSelect
                        id="uf-country"
                        value={query.country}
                        allLabel="All countries"
                        options={(facets?.countries ?? []).map((o) => ({ value: o.value, label: o.label, code: o.code, count: o.count }))}
                        onChange={(v) => update({ country: v })}
                      />
                    </div>
                  </>
                )}
                <div className="field">
                  <label htmlFor="uf-ownership">Type of university</label>
                  <select
                    id="uf-ownership"
                    className="select"
                    value={query.ownership ?? ""}
                    onChange={(e) => update({ ownership: e.target.value || undefined })}
                  >
                    <option value="">Public and private</option>
                    <option value="Public">Public</option>
                    <option value="Private">Private</option>
                  </select>
                </div>

                <div className="uni-filters-actions">
                  <button className="btn btn-primary" type="submit">
                    Search
                  </button>
                  {filtered && (
                    <button
                      className="link"
                      type="button"
                      onClick={() => update(NO_FILTERS)}
                    >
                      Clear
                    </button>
                  )}
                </div>
              </form>
              {query.subject && (
                <p className="small" style={{ marginTop: 16 }}>
                  Showing universities that offer <strong>{subjectName ?? query.subject}</strong>.{" "}
                  <button className="link" type="button" onClick={() => update({ subject: undefined })}>
                    Show all universities
                  </button>
                </p>
              )}
            </BandSection>
          </div>
        </div>
      </div>

      {/* 2. Most popular: only for the plain list; a filtered list shows its results right under the filters */}
      {showPopular && (
        <div className="band">
          <div className="shell">
            <div className="detail-main">
              <BandSection id="popular" title={copy.popularTitle} intro={copy.popularIntro} viewAll={false}>
                <div className="grid g-3">
                  {popular.map((u) => (
                    <UniversityListCard key={u.id} u={u} />
                  ))}
                </div>
              </BandSection>
            </div>
          </div>
        </div>
      )}

      {/* 3. Results */}
      <div className="band" id="all-universities">
        <div className="shell">
          <div className="detail-main">
            <BandSection id="results" title={filtered ? copy.filteredTitle : copy.listTitle} viewAll={false}>
              <div ref={resultsRef} style={{ scrollMarginTop: 96 }}>
                <div className="uni-results-head">
                  <p className="muted" aria-live="polite">
                    {failed
                      ? "Could not load universities. Please try again."
                      : total === 0
                        ? loading
                          ? "Searching..."
                          : "No universities found"
                        : `Showing ${num(first)}-${num(Math.min(page * PAGE_SIZE, total))} of ${num(total)} universities`}
                  </p>
                  <p className="small">
                    Sort:{" "}
                    {SORTS.map(([key, label], i) => (
                      <span key={key}>
                        {i > 0 && " · "}
                        {(query.sort ?? "popular") === key ? (
                          <strong>{label}</strong>
                        ) : (
                          <button className="link" type="button" onClick={() => update({ sort: key })}>
                            {label}
                          </button>
                        )}
                      </span>
                    ))}
                  </p>
                </div>

                {items.length > 0 ? (
                  <div className="grid g-3" style={{ opacity: loading ? 0.55 : 1, transition: "opacity .15s" }} aria-busy={loading}>
                    {items.map((u) => (
                      <UniversityListCard key={u.id} u={u} />
                    ))}
                  </div>
                ) : (
                  !loading && (
                    <div className="empty">
                      <p>{filtered ? copy.emptyFiltered : copy.empty}</p>
                      {filtered && (
                        <button
                          className="btn btn-outline btn-sm"
                          type="button"
                          onClick={() => update(NO_FILTERS)}
                        >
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

function Select({
  id,
  label,
  value,
  all,
  options = [],
  onChange,
}: {
  id: string;
  label: string;
  value?: string;
  all: string;
  options?: UniversityFacets["types"];
  onChange: (v: string | undefined) => void;
}) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <select id={id} className="select" value={value ?? ""} onChange={(e) => onChange(e.target.value || undefined)}>
        <option value="">{all}</option>
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label} ({num(o.count)})
          </option>
        ))}
      </select>
    </div>
  );
}

export function Pager({ page, pages, onPage }: { page: number; pages: number; onPage: (n: number) => void }) {
  // 1 ... 4 5 [6] 7 8 ... 40
  const nums = new Set([1, pages, page - 2, page - 1, page, page + 1, page + 2].filter((n) => n >= 1 && n <= pages));
  const sorted = [...nums].sort((a, b) => a - b);
  const btn = (n: number, label: React.ReactNode) => (
    <button type="button" onClick={() => onPage(n)} style={{ cursor: "pointer" }}>
      {label}
    </button>
  );
  return (
    <nav className="pager" aria-label="Pages">
      {page > 1 && btn(page - 1, "Previous")}
      {sorted.map((n, i) => (
        <span key={n} style={{ display: "contents" }}>
          {i > 0 && n - sorted[i - 1] > 1 && <span className="is-gap">…</span>}
          {n === page ? <span aria-current="page">{n}</span> : btn(n, n)}
        </span>
      ))}
      {page < pages && btn(page + 1, "Next")}
    </nav>
  );
}

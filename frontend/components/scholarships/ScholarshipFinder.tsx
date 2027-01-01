"use client";

import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { Check, Search, X } from "lucide-react";
import FlagSelect from "@/components/shared/FlagSelect";
import { slug } from "@/lib/consultants";
import { FUNDING, LEVELS, canApply, STATES, studyIn, TYPES, type Group, type ScholarshipItem } from "@/lib/scholarships";
import ScholarshipCard from "./ScholarshipCard";

type Place = { name: string; code: string | null };
const KEYS = ["q", "country", "level", "home", "funding", "provider", "status", "deadline", "only", "sort"] as const;
type Filters = Partial<Record<(typeof KEYS)[number], string>>;

const ONLY: Record<string, { label: string; test: (s: ScholarshipItem) => boolean }> = {
  open: { label: "Open now", test: (s) => s.round.state === "open" },
  full: { label: "Fully funded", test: (s) => s.funding === "full" },
  tuition: { label: "Covers tuition", test: (s) => s.covers.includes("tuition") },
  living: { label: "Covers living costs", test: (s) => s.covers.includes("living") },
  travel: { label: "Covers travel", test: (s) => s.covers.includes("travel") },
};
const DEADLINES: Record<string, string> = { "30": "Within 30 days", "90": "Within 3 months", "180": "Within 6 months" };
const ORDER = ["open", "soon", "varies", "unannounced", "closed"];
const PAGE = 12;

// Every typed word must start a word of the text. Accents are ignored.
const matches = (text: string, query: string) => {
  const words = slug(text).split("-");
  return slug(query).split("-").every((q) => words.some((w) => w.startsWith(q)));
};

// Filters on top, cards below, 12 at a time. The address keeps the filters, so other pages can link straight to a result
// (/scholarships?country=germany&home=india#search). List pages leave out what their list already chose: `destinations`, `homes`, or the
// `fixed` filter (every item of /scholarships/fully-funded is fully funded).
export default function ScholarshipFinder({ items, destinations = [], homes = [], fixed, today, path = "/scholarships" }: { items: ScholarshipItem[]; destinations?: Place[]; homes?: Place[]; fixed?: Group["kind"]; today: string; path?: string }) {
  const params = useSearchParams();
  const [f, setF] = useState<Filters>(() => Object.fromEntries(KEYS.map((k) => [k, params.get(k) ?? undefined])));
  const [shown, setShown] = useState(PAGE);
  const country = destinations.find((p) => slug(p.name) === f.country)?.name;
  const home = homes.find((p) => slug(p.name) === f.home)?.name;
  const only = (f.only ?? "").split(",").filter((k) => k in ONLY);

  function update(patch: Filters) {
    const next = { ...f, ...patch };
    setF(next);
    setShown(PAGE);
    const query = new URLSearchParams();
    for (const k of KEYS) if (next[k]) query.set(k, next[k]);
    window.history.replaceState(window.history.state, "", query.size ? `${path}?${query}` : path);
  }
  const toggle = (k: string) => update({ only: (only.includes(k) ? only.filter((x) => x !== k) : [...only, k]).join(",") || undefined });

  const inDays = (s: ScholarshipItem) => (s.round.state === "open" && s.round.date ? (Date.parse(s.round.date) - Date.parse(today)) / 864e5 : Infinity);
  const found = items
    .filter(
      (s) =>
        (!f.q || !slug(f.q) || matches(`${s.name} ${s.by} ${s.type} ${s.place}`, f.q)) &&
        (!country || studyIn(s, country)) &&
        (!home || canApply(s, home) !== "no") &&
        (!f.level || s.levels.some((l) => slug(l) === f.level)) &&
        (!f.funding || s.funding === f.funding) &&
        (!f.provider || slug(s.type) === f.provider) &&
        (!f.status || s.round.state === f.status) &&
        (!f.deadline || inDays(s) <= Number(f.deadline)) &&
        only.every((k) => ONLY[k].test(s)),
    )
    .sort((a, b) =>
      f.sort === "name" ? a.name.localeCompare(b.name) : ORDER.indexOf(a.round.state) - ORDER.indexOf(b.round.state) || (a.round.date ?? "9").localeCompare(b.round.date ?? "9") || a.name.localeCompare(b.name),
    );
  const left = found.length - shown;

  const select = (key: "level" | "funding" | "provider" | "status" | "deadline", label: string, any: string, options: [string, string][]) => (
    <div className="field">
      <label htmlFor={`sf-${key}`}>{label}</label>
      <select id={`sf-${key}`} className="select" value={f[key] ?? ""} onChange={(e) => update({ [key]: e.target.value || undefined })}>
        <option value="">{any}</option>
        {options.map(([value, text]) => (
          <option key={value} value={value}>
            {text}
          </option>
        ))}
      </select>
    </div>
  );
  const places = (list: Place[]) => list.map((p) => ({ value: slug(p.name), label: p.name, code: p.code }));
  const levels: [string, string][] = LEVELS.map((l) => [slug(l), l]);
  const fundings: [string, string][] = Object.entries(FUNDING).map(([k, { label }]) => [k, label]);
  const types: [string, string][] = TYPES.map((t) => [slug(t), t]);
  const states = Object.entries(STATES);

  // The chosen filters as chips that can be removed one by one.
  const text = (options: [string, string][], v?: string) => options.find(([value]) => value === v)?.[1];
  const active = (
    [
      ["q", f.q && `"${f.q}"`],
      ["country", country && `Study in ${country}`],
      ["level", text(levels, f.level)],
      ["home", home && `From ${home}`],
      ["funding", text(fundings, f.funding)],
      ["provider", text(types, f.provider)],
      ["status", text(states, f.status)],
      ["deadline", f.deadline && DEADLINES[f.deadline]],
    ] as [keyof Filters, string | undefined][]
  ).filter(([, label]) => label);

  return (
    <>
      {/* a very short list needs no filters */}
      {items.length > 3 && (
        <div className="uni-filters course-filters" role="search">
          <div className="field" style={{ gridColumn: "1 / -1" }}>
            <label htmlFor="sf-q">Search scholarships</label>
            <div className="input-icon">
              <Search className="ico" aria-hidden />
              <input id="sf-q" className="input" type="search" value={f.q ?? ""} placeholder="Name, funder or country" onChange={(e) => update({ q: e.target.value || undefined })} />
            </div>
          </div>
          {destinations.length > 0 && (
            <div className="field">
              <label htmlFor="sf-country">Study destination</label>
              <FlagSelect id="sf-country" value={country && f.country} allLabel="Any destination" options={places(destinations)} onChange={(v) => update({ country: v })} />
            </div>
          )}
          {fixed !== "level" && select("level", "Education level", "Any level", levels)}
          {homes.length > 0 && (
            <div className="field">
              <label htmlFor="sf-home">Your nationality</label>
              <FlagSelect id="sf-home" value={home && f.home} allLabel="Any nationality" options={places(homes)} onChange={(v) => update({ home: v })} />
            </div>
          )}
          {fixed !== "funding" && select("funding", "Funding type", "Any funding", fundings)}
          {fixed !== "provider" && select("provider", "Provider type", "Any provider", types)}
          {select("status", "Status", "Any status", states)}
          {select("deadline", "Application deadline", "Any deadline", Object.entries(DEADLINES))}
          <div className="field">
            <label htmlFor="sf-sort">Sort by</label>
            <select id="sf-sort" className="select" value={f.sort ?? ""} onChange={(e) => update({ sort: e.target.value || undefined })}>
              <option value="">Deadline soonest</option>
              <option value="name">Alphabetical</option>
            </select>
          </div>
          <div className="cons-chips" style={{ gridColumn: "1 / -1", marginTop: 0 }} role="group" aria-label="Show only">
            <span className="small muted">Show only</span>
            {Object.entries(ONLY).filter(([k]) => k !== "full" || fixed !== "funding").map(([k, { label }]) => (
              <button key={k} type="button" className={`chip${only.includes(k) ? " is-on" : ""}`} aria-pressed={only.includes(k)} onClick={() => toggle(k)}>
                {only.includes(k) && <Check className="ico" aria-hidden />}
                {label}
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="uni-results-head">
        <p className="muted" aria-live="polite">
          {found.length} {found.length === 1 ? "scholarship" : "scholarships"}
        </p>
        {(active.length > 0 || only.length > 0) && (
          <div className="cons-chips" style={{ marginTop: 0 }}>
            {active.map(([key, label]) => (
              <button key={key} type="button" className="chip" aria-label={`Remove filter: ${label}`} onClick={() => update({ [key]: undefined })}>
                {label} <X className="ico" aria-hidden />
              </button>
            ))}
            <button className="link" type="button" onClick={() => update(Object.fromEntries(KEYS.map((k) => [k, undefined])))}>
              Clear all
            </button>
          </div>
        )}
      </div>

      {found.length > 0 ? (
        <div className="subj-grid">
          {found.slice(0, shown).map((s) => (
            <ScholarshipCard key={s.slug} item={s} check={home && canApply(s, home) === "check" ? `We have not confirmed the country list. Check if ${home} can apply.` : undefined} />
          ))}
        </div>
      ) : (
        <div className="empty">
          <p>No scholarship on our list matches. Remove a filter, or ask your university about its own awards.</p>
        </div>
      )}
      {left > 0 && (
        <div className="mt-6" style={{ textAlign: "center" }}>
          <button type="button" className="btn btn-outline" onClick={() => setShown((n) => n + PAGE)}>
            Load more ({left} more)
          </button>
        </div>
      )}
    </>
  );
}

"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowRight, ChevronDown, Flame, Globe } from "lucide-react";
import { fill } from "@/lib/eligibility";
import { Flag } from "./Flag";

export { Flag };

export type ContinentCard = {
  name: string;
  href?: string; // set = the open panel also shows a link to the continent page
  linkLabel?: string; // text of that link (editable in page_content), e.g. "View all in Europe"
  countries: { name: string; slug: string; code?: string | null; href?: string; popular?: boolean }[]; // href set = the row is a link; popular = trending badge
};

export const ROW_STYLE: React.CSSProperties = {
  display: "flex",
  alignItems: "center",
  justifyContent: "space-between",
  gap: 12,
  height: "100%",
  padding: "12px 16px",
  color: "inherit",
};

// "Trending" pill for a popular country, like the "hot" tags of a shop: flame icon, warm colours, a soft pulse.
export function HotBadge({ label = "Trending", iconOnly }: { label?: string; iconOnly?: boolean }) {
  if (iconOnly)
    return (
      <span className="hot-mark" title={label} aria-label={label} role="img">
        <Flame className="ico" aria-hidden />
      </span>
    );
  return (
    <span className="hot-badge">
      <Flame className="ico" aria-hidden />
      {label}
    </span>
  );
}

export function CountryRow({ name, code, arrow, hot }: { name: string; code?: string | null; arrow?: boolean; hot?: boolean }) {
  return (
    <>
      <span className="row" style={{ gap: 12, minWidth: 0, flexWrap: "wrap" }}>
        <Flag code={code} />
        <span style={{ fontWeight: 600, overflowWrap: "anywhere" }}>{name}</span>
        {hot && <HotBadge />}
      </span>
      {arrow && <ArrowRight className="ico" aria-hidden style={{ flexShrink: 0 }} />}
    </>
  );
}

// One card per continent (name, "N countries", arrow). Clicking a card opens a panel UNDER the
// cards with the heading and the countries as full-width rows. One continent is open at a time.
export default function ContinentCards({
  continents,
  panelTitle, // e.g. "Study abroad countries in {continent} you are eligible for"
}: {
  continents: ContinentCard[];
  panelTitle: string;
}) {
  // Europe is open by default; opening another continent closes it (one open at a time).
  const [open, setOpen] = useState<string | null>(
    () => continents.find((c) => c.name.trim().toLowerCase() === "europe")?.name ?? null,
  );
  const active = continents.find((c) => c.name === open);

  return (
    <div>
      <div className="grid g-4">
        {continents.map((c) => {
          const isOpen = open === c.name;
          return (
            <button
              type="button"
              key={c.name}
              className="card"
              style={{
                textAlign: "left",
                cursor: "pointer",
                width: "100%",
                borderColor: isOpen ? "var(--blue)" : undefined,
                boxShadow: isOpen ? "var(--shadow-md)" : undefined,
              }}
              aria-expanded={isOpen}
              aria-controls="continent-panel"
              onClick={() => setOpen(isOpen ? null : c.name)}
            >
              <span className="row between" style={{ gap: 16 }}>
                <span className="row" style={{ gap: 16 }}>
                  <span className="ico-tile">
                    <Globe className="ico" aria-hidden />
                  </span>
                  <span>
                    <span className="card-title" style={{ display: "block" }}>
                      {c.name}
                    </span>
                    <span className="caption">
                      {c.countries.length} {c.countries.length === 1 ? "country" : "countries"}
                    </span>
                  </span>
                </span>
                <ChevronDown
                  className="ico"
                  aria-hidden
                  style={{ transition: "transform .2s", transform: isOpen ? "rotate(180deg)" : undefined }}
                />
              </span>
            </button>
          );
        })}
      </div>

      {active && (
        <div className="panel mt-6" id="continent-panel" role="region" aria-label={active.name}>
          <h3 className="t-h3">{fill(panelTitle, { continent: active.name })}</h3>
          {/* 4 countries per row (1 on phones). Each row is [flag slot][name]...[arrow]; the flag goes in the
              first <span> of CountryRow once it is added. */}
          <ul className="grid g-4 mt-4" style={{ gap: 10 }}>
            {[...active.countries].sort((a, b) => Number(!!b.popular) - Number(!!a.popular)).map((k) => (
              <li key={k.slug} style={{ minWidth: 0 }}>
                {k.href ? (
                  <Link className={`card card-flat${k.popular ? " is-hot" : ""}`} href={k.href} style={ROW_STYLE}>
                    <CountryRow name={k.name} code={k.code} arrow hot={k.popular} />
                  </Link>
                ) : (
                  <div className={`card card-flat${k.popular ? " is-hot" : ""}`} style={ROW_STYLE}>
                    <CountryRow name={k.name} code={k.code} hot={k.popular} />
                  </div>
                )}
              </li>
            ))}
          </ul>
          {active.href && (
            <Link className="btn-flow mt-6" href={active.href}>
              {fill(active.linkLabel ?? "View all in {continent}", { continent: active.name })}
              <ArrowRight className="ico" aria-hidden />
            </Link>
          )}
        </div>
      )}
    </div>
  );
}

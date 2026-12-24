"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowRight, ChevronDown, Globe, TrendingUp } from "lucide-react";
import { fill } from "@/lib/eligibility";
import { studentNumbers } from "@/lib/student-numbers";
import { Flag } from "./Flag";

export { Flag };

export type ContinentCard = {
  name: string;
  href?: string; // set = the open panel also shows a link to the continent page
  linkLabel?: string; // text of that link (editable in page_content), e.g. "View all in Europe"
  countries: { name: string; slug: string; code?: string | null; href?: string; popular?: boolean }[]; // href set = the row is a link; popular = listed first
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

// destination = the row is a place to study in: shows its international student count, and a small arrow if that grew.
// Leave it off where the visitor picks the country they come from.
export function CountryRow({ name, code, arrow, destination }: { name: string; code?: string | null; arrow?: boolean; destination?: boolean }) {
  const n = destination ? studentNumbers(code) : undefined;
  return (
    <>
      <span className="row" style={{ gap: 12, minWidth: 0 }}>
        <Flag code={code} />
        <span style={{ minWidth: 0 }}>
          <span style={{ display: "block", fontWeight: 600, overflowWrap: "anywhere" }}>{name}</span>
          {n && (
            <span className="country-stat">
              {n.count}
              {n.growth && (
                <span className="country-growth">
                  <TrendingUp className="ico" aria-hidden />
                  <span className="sr-only">up </span>
                  {n.growth}%
                </span>
              )}
            </span>
          )}
        </span>
      </span>
      {arrow && <ArrowRight className="ico" aria-hidden style={{ flexShrink: 0 }} />}
    </>
  );
}

// What the counts on the cards above mean and where they come from. Nothing when no card has a count.
export function StudentNumbersNote({ codes }: { codes: (string | null | undefined)[] }) {
  const shown = codes.map(studentNumbers).filter((n) => n !== undefined);
  if (shown.length === 0) return null;
  return (
    <p className="caption mt-4">
      International students in each country, latest official figures.
      {shown.some((n) => n.growth) && " The green arrow marks growth on the year before."} Sources: {shown.map((n) => `${n.source} (${n.period})`).join(", ")}.
    </p>
  );
}

// One card per continent (name, "N countries", arrow). Clicking a card opens a panel UNDER the
// cards with the heading and the countries as full-width rows. One continent is open at a time.
export default function ContinentCards({
  continents,
  panelTitle, // e.g. "Study abroad countries in {continent} you are eligible for"
  destinations, // the countries are places to study in (not home countries): show student numbers
}: {
  continents: ContinentCard[];
  panelTitle: string;
  destinations?: boolean;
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
                  <Link className="card card-flat" href={k.href} style={ROW_STYLE}>
                    <CountryRow name={k.name} code={k.code} arrow destination={destinations} />
                  </Link>
                ) : (
                  <div className="card card-flat" style={ROW_STYLE}>
                    <CountryRow name={k.name} code={k.code} destination={destinations} />
                  </div>
                )}
              </li>
            ))}
          </ul>
          {destinations && <StudentNumbersNote codes={active.countries.map((k) => k.code)} />}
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

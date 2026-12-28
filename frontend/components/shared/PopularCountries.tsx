"use client";

import Link from "next/link";
import { CountryRow, ROW_STYLE, StudentNumbersNote } from "@/components/shared/ContinentCards";

// Countries marked popular in the countries table. Same compact rows as the continent panel:
// 4 per row (1 on phones). destinations = these are places to study in: show student numbers.
export default function PopularCountries({ countries, destinations }: { countries: { name: string; slug: string; code?: string | null; href: string }[]; destinations?: boolean }) {
  return (
    <>
      <ul className="grid g-4" style={{ gap: 10 }}>
        {countries.map((c) => (
          <li key={c.slug} style={{ minWidth: 0 }}>
            <Link className="card card-flat" href={c.href} style={ROW_STYLE}>
              <CountryRow name={c.name} code={c.code} arrow destination={destinations} />
            </Link>
          </li>
        ))}
      </ul>
      {destinations && <StudentNumbersNote codes={countries.map((c) => c.code)} />}
    </>
  );
}

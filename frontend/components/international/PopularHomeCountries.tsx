"use client";

import { useEffect, useState } from "react";
import PopularCountries from "@/components/shared/PopularCountries";
import { detectCountry } from "@/components/leads/phone-codes";

type Item = { name: string; slug: string; code?: string | null; href: string; popular?: boolean };

// "Popular countries" under the home-country picker. The visitor's own country (from their time zone /
// browser language, same hint the enquiry forms use) is moved to the front, even if it is not flagged popular.
// Until that runs (and when nothing is detected) the server order is kept: default country first, then the popular ones.
export default function PopularHomeCountries({ countries, defaultSlug, max = 8 }: { countries: Item[]; defaultSlug: string; max?: number }) {
  const base = [...countries.filter((c) => c.slug === defaultSlug), ...countries.filter((c) => c.popular && c.slug !== defaultSlug)];
  const [iso, setIso] = useState<string | undefined>();
  useEffect(() => setIso(detectCountry()), []);

  const mine = iso ? countries.find((c) => c.code?.toUpperCase() === iso) : undefined;
  const list = (mine ? [mine, ...base.filter((c) => c.slug !== mine.slug)] : base).slice(0, max);
  if (list.length === 0) return null;
  return <PopularCountries countries={list} />;
}

import { getCountries } from "@/lib/api";

import type { Place, SearchParams } from "@/lib/place-links";

// Re-exported so server code keeps importing everything from "@/lib/place".
export { subjectHref, withFrom } from "@/lib/place-links";
export type { Place, SearchParams } from "@/lib/place-links";

// Only a slug that matches a real country is accepted; anything else gives null (text stays "abroad").
export async function getPlace(searchParams: SearchParams): Promise<Place | null> {
  const raw = (await searchParams).from;
  const slug = Array.isArray(raw) ? raw[0] : raw;
  if (!slug) return null;
  const country = (await getCountries()).find((c) => c.slug === slug);
  return country ? { slug: country.slug, name: country.name } : null;
}

// A country (by slug) as a scoped Place, for the /study-abroad/<country>/<subject>... pages. null if unknown.
export async function getScopedPlace(slug: string): Promise<Place | null> {
  const country = (await getCountries()).find((c) => c.slug === slug);
  return country ? { slug: country.slug, name: country.name, scoped: true } : null;
}


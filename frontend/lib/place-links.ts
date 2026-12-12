// Pure link helpers of lib/place.ts. They import nothing from lib/api, so client components may use them
// (lib/api reads next/headers, which only server code can import).
// Links on a country page add ?from=<country-slug>. Subject, specialization and level pages read it so
// their text says "in <country>" instead of "abroad", and they pass it on to their own links.
export type SearchParams = Promise<{ from?: string | string[] }>;
// scoped: the page lives under /study-abroad/<country>/..., so links stay inside that country.
export type Place = { slug: string; name: string; scoped?: boolean };

// "/subjects/x" -> "/subjects/x?from=india" (unchanged when there is no country)
export const withFrom = (href: string, from?: string | null) =>
  from && !href.includes("?") ? `${href}?from=${encodeURIComponent(from)}` : href;

// Subject-tree link: "engineering/civil-engineering" ->
//   /study-abroad/uk/engineering/civil-engineering   (country-scoped pages)
//   /subjects/engineering/civil-engineering?from=uk  (generic pages reached from a country)
//   /subjects/engineering/civil-engineering          (no country)
export const subjectHref = (path: string, place?: Place | null) =>
  place?.scoped ? `/study-abroad/${place.slug}${path ? `/${path}` : "/subjects"}` : withFrom(`/subjects${path ? `/${path}` : ""}`, place?.slug);

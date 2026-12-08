"use server";

import {
  getUniversities,
  getUniversityCities,
  getUniversityFilters,
  type FacetCount,
  type UniversityFacets,
  type UniversityPage,
  type UniversityQuery,
} from "@/lib/api";

const PAGE_SIZE = 12;

// Universities abroad that list international students, for a student from `home` (a country slug).
// A server action, so the browser never needs the API address.
export async function loadInternationalUniversities(home: string, page = 1): Promise<UniversityPage> {
  if (typeof home !== "string" || !/^[a-z0-9-]{2,80}$/.test(home)) throw new Error("Invalid country");
  const p = Number.isInteger(page) && page >= 1 && page <= 1000 ? page : 1;
  return getUniversities({ exclude_country: home, international: true, sort: "international", page: p, page_size: PAGE_SIZE });
}

export type UniversitySearch = { result: UniversityPage; facets: UniversityFacets | null; cities: FacetCount[] };

const SORT_KEYS = ["popular", "name", "students", "founded"];
const clean = (v: unknown, max = 80) => (typeof v === "string" ? v.trim().slice(0, max) || undefined : undefined);

// The /universities list for the filters the visitor picked, plus the filter options that fit them
// (countries of the chosen continent, cities of the chosen country). Called while the visitor types or
// picks a filter, so the list changes on the same page without a reload.
export async function searchUniversities(input: UniversityQuery): Promise<UniversitySearch> {
  const q = {
    q: clean(input?.q, 120),
    continent: clean(input?.continent),
    country: clean(input?.country),
    city: clean(input?.city),
    type: clean(input?.type),
    ownership: clean(input?.ownership),
    subject: clean(input?.subject, 180), // a subject slug
    international: input?.international === true ? true : undefined, // the international-students pages of a country
    sort: SORT_KEYS.includes(input?.sort ?? "") ? input.sort : undefined,
  };
  const page = Number.isInteger(input?.page) && (input.page as number) >= 1 && (input.page as number) <= 5000 ? input.page : 1;
  const [result, facets, cities] = await Promise.all([
    getUniversities({ ...q, page, page_size: 24 }),
    getUniversityFilters(q.continent),
    getUniversityCities(q.country, q.continent),
  ]);
  return { result, facets, cities };
}

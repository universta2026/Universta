"use server";

import { getUniversities, type UniversityPage } from "@/lib/api";

const PAGE_SIZE = 12;

// Universities abroad that list international students, for a student from `home` (a country slug).
// A server action, so the browser never needs the API address.
export async function loadInternationalUniversities(home: string, page = 1): Promise<UniversityPage> {
  if (typeof home !== "string" || !/^[a-z0-9-]{2,80}$/.test(home)) throw new Error("Invalid country");
  const p = Number.isInteger(page) && page >= 1 && page <= 1000 ? page : 1;
  return getUniversities({ exclude_country: home, international: true, sort: "international", page: p, page_size: PAGE_SIZE });
}

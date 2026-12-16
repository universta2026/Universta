"use server";

import { getCourses, getUniversityCities, type CoursePage, type CourseQuery, type FacetCount } from "@/lib/api";
import { INTAKE_MONTHS } from "@/lib/intakes";

export type CourseSearch = { result: CoursePage; cities: FacetCount[] };

const clean = (v: unknown, max = 120) => (typeof v === "string" ? v.trim().slice(0, max) || undefined : undefined);

// The /courses list for the filters the visitor picked, plus the cities of the chosen country.
// A server action, so the browser never needs the API address.
export async function searchCourses(input: CourseQuery): Promise<CourseSearch> {
  const q: CourseQuery = {
    q: clean(input?.q, 200),
    country: clean(input?.country, 150),
    university: clean(input?.university),
    university_slug: clean(input?.university_slug, 200),
    city: clean(input?.city, 200),
    level: clean(input?.level, 180),
    specialization: clean(input?.specialization, 200),
    intake: INTAKE_MONTHS.includes(input?.intake ?? "") ? input.intake : undefined,
    sort: input?.sort === "newest" ? "newest" : undefined,
  };
  const page = Number.isInteger(input?.page) && (input.page as number) >= 1 && (input.page as number) <= 500 ? input.page : 1;
  const [result, cities] = await Promise.all([getCourses({ ...q, page, page_size: 24 }), q.country ? getUniversityCities(q.country) : Promise.resolve([])]);
  return { result, cities };
}

// Address of a course page, the same path as its breadcrumb (Home > university > level > course):
//   /universities/<university>/courses/<level>/<course>
//   /study-abroad/<country>/universities/<university>/courses/<level>/<course>     (inside its country)
// <level> is the study level slug ("not-classified" when the course has none). <course> is the course slug without the
// "-<university>" it ends with, as the university is already in the path (courseSlugFromPath in lib/course-route.ts puts it back).
// The API sends `slug`, `university_slug` and `study_level_slug`; an older API does not, so the id is the fallback
// (/courses/<id>, which opens the course and then moves to its own address).
export const NO_LEVEL = "not-classified";

type CourseRef = { id: string; slug?: string | null; university_slug?: string | null; study_level_slug?: string | null };

export const courseHref = (c: CourseRef, country?: string) => {
  const root = country ? `/study-abroad/${country}` : "";
  if (!c.slug || !c.university_slug) return `${root}/courses/${c.slug || c.id}`;
  const tail = `-${c.university_slug}`;
  const course = c.slug.endsWith(tail) ? c.slug.slice(0, -tail.length) : c.slug;
  return `${root}/universities/${c.university_slug}/courses/${c.study_level_slug || NO_LEVEL}/${course}`;
};

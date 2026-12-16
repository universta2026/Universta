// Address of a course page: /courses/<course name>-<university>. The API sends `slug`; an older API does not, so the id is the fallback
// (the course page still opens with it and then moves to the name address).
export const courseHref = (c: { id: string; slug?: string | null }, country?: string) =>
  `${country ? `/study-abroad/${country}` : ""}/courses/${c.slug || c.id}`;

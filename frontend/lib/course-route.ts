import { getCourse } from "@/lib/api";

// The API slug of the course in a page address /universities/<university>/courses/<level>/<course>: the address leaves out the
// "-<university>" the slug ends with (courseHref), so it is put back. A slug that did not end with it (or an id) is used as it is.
export async function courseSlugFromPath(university: string, course: string): Promise<string> {
  const full = `${course}-${university}`;
  return (await getCourse(full)) ? full : course;
}

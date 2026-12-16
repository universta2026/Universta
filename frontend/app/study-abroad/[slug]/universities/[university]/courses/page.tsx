import { notFound } from "next/navigation";
import UniversityCoursesPage, { generateMetadata as coursesMetadata } from "@/app/universities/[slug]/courses/page";
import { getUniversity } from "@/lib/api";

type Props = { params: Promise<{ slug: string; university: string }> };

// /study-abroad/<country>/universities/<university>/courses : the courses of a university inside its country.
const own = async ({ params }: Props) => {
  const { slug, university } = await params;
  const u = await getUniversity(university);
  if (!u || u.country_slug !== slug) notFound();
  return { params: Promise.resolve({ slug: university }) };
};
export const generateMetadata = async (p: Props) => coursesMetadata(await own(p));
export default async function Page(p: Props) {
  return UniversityCoursesPage(await own(p));
}

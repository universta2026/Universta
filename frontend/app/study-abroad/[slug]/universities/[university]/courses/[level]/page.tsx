import { notFound } from "next/navigation";
import UniversityLevelCoursesPage, { generateMetadata as levelMetadata } from "@/app/universities/[slug]/courses/[level]/page";
import { getUniversity } from "@/lib/api";

type Props = { params: Promise<{ slug: string; university: string; level: string }> };

// /study-abroad/<country>/universities/<university>/courses/<level> : the courses of one level of a university inside its country.
const own = async ({ params }: Props) => {
  const { slug, university, level } = await params;
  const u = await getUniversity(university);
  if (!u || u.country_slug !== slug) notFound();
  return { params: Promise.resolve({ slug: university, level }) };
};
export const generateMetadata = async (p: Props) => levelMetadata(await own(p));
export default async function Page(p: Props) {
  return UniversityLevelCoursesPage(await own(p));
}

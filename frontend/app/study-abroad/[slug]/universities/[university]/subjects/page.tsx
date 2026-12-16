import { notFound } from "next/navigation";
import UniversitySubjectsPage, { generateMetadata as subjectsMetadata } from "@/app/universities/[slug]/subjects/page";
import { getUniversity } from "@/lib/api";

type Props = { params: Promise<{ slug: string; university: string }> };

// /study-abroad/<country>/universities/<university>/subjects : the subjects of a university inside its country.
const own = async ({ params }: Props) => {
  const { slug, university } = await params;
  const u = await getUniversity(university);
  if (!u || u.country_slug !== slug) notFound();
  return { params: Promise.resolve({ slug: university }) };
};
export const generateMetadata = async (p: Props) => subjectsMetadata(await own(p));
export default async function Page(p: Props) {
  return UniversitySubjectsPage(await own(p));
}

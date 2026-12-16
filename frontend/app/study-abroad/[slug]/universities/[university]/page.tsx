import { notFound } from "next/navigation";
import UniversityPage, { generateMetadata as universityMetadata } from "@/app/universities/[slug]/page";
import { getUniversity } from "@/lib/api";

type Props = { params: Promise<{ slug: string; university: string }> };

// /study-abroad/<country>/universities/<university> : the university page inside its country. 404 when the university is in another country.
const own = async ({ params }: Props) => {
  const { slug, university } = await params;
  const u = await getUniversity(university);
  if (!u || u.country_slug !== slug) notFound();
  return { params: Promise.resolve({ slug: university }) };
};
export const generateMetadata = async (p: Props) => universityMetadata(await own(p));
export default async function Page(p: Props) {
  return UniversityPage(await own(p));
}

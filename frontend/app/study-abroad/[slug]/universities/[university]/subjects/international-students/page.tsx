import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string; university: string }> };

// /study-abroad/<country>/universities/<university>/subjects/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university } = await params;
  return universityIntlMetadata(university, undefined, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university } = await params;
  return <UniversityIntlView slug={university} country={slug} />;
}

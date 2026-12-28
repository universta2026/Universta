import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string; university: string; subject: string; segment: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/<specialization or level>/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject, segment } = await params;
  return universityIntlMetadata(university, { subject, segment }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject, segment } = await params;
  return <UniversityIntlView slug={university} focus={{ subject, segment }} country={slug} />;
}

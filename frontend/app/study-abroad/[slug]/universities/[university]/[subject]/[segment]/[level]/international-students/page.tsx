import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string; university: string; subject: string; segment: string; level: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/<specialization>/<level>/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject, segment, level } = await params;
  return universityIntlMetadata(university, { subject, segment, level }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject, segment, level } = await params;
  return <UniversityIntlView slug={university} focus={{ subject, segment, level }} country={slug} />;
}

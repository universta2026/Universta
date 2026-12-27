import UniversitySubjectView, { universitySubjectMetadata } from "@/components/universities/UniversitySubjectView";

type Props = { params: Promise<{ slug: string; university: string; subject: string; segment: string; level: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/<specialization>/<level> : the study-abroad version of the university + subject page.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject, segment, level } = await params;
  return universitySubjectMetadata(university, { subject, segment, level }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject, segment, level } = await params;
  return <UniversitySubjectView slug={university} focus={{ subject, segment, level }} country={slug} />;
}

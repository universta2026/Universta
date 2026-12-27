import UniversitySubjectView, { universitySubjectMetadata } from "@/components/universities/UniversitySubjectView";

type Props = { params: Promise<{ slug: string; university: string; subject: string; segment: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/<specialization or level> : the study-abroad version of the university + subject page.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject, segment } = await params;
  return universitySubjectMetadata(university, { subject, segment }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject, segment } = await params;
  return <UniversitySubjectView slug={university} focus={{ subject, segment }} country={slug} />;
}

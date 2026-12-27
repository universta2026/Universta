import UniversitySubjectView, { universitySubjectMetadata } from "@/components/universities/UniversitySubjectView";

type Props = { params: Promise<{ slug: string; university: string; subject: string }> };

// /study-abroad/<country>/universities/<university>/<subject> : the study-abroad version of the university + subject page.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject } = await params;
  return universitySubjectMetadata(university, { subject }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject } = await params;
  return <UniversitySubjectView slug={university} focus={{ subject }} country={slug} />;
}

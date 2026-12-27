import UniversitySubjectView, { universitySubjectMetadata } from "@/components/universities/UniversitySubjectView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string; level: string }> };

// /universities/<slug>/<subject>/<specialization>/<level> : a specialization at one level, at one university.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject, segment, level } = await params;
  return universitySubjectMetadata(slug, { subject, segment, level });
};
export default async function Page({ params }: Props) {
  const { slug, subject, segment, level } = await params;
  return <UniversitySubjectView slug={slug} focus={{ subject, segment, level }} />;
}

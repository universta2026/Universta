import UniversityFromView, { universityFromMetadata } from "@/components/universities/UniversityFromView";

type Props = { params: Promise<{ slug: string; university: string; subject: string; segment: string; level: string; home: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/<specialization>/<level>/international-students/<home> : what a student from <home> needs to study here.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject, segment, level, home } = await params;
  return universityFromMetadata(university, home, { subject, segment, level }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject, segment, level, home } = await params;
  return <UniversityFromView slug={university} home={home} focus={{ subject, segment, level }} country={slug} />;
}

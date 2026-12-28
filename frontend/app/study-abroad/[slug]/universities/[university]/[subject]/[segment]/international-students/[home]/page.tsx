import UniversityFromView, { universityFromMetadata } from "@/components/universities/UniversityFromView";

type Props = { params: Promise<{ slug: string; university: string; subject: string; segment: string; home: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/<specialization or level>/international-students/<home> : what a student from <home> needs to study here.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject, segment, home } = await params;
  return universityFromMetadata(university, home, { subject, segment }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject, segment, home } = await params;
  return <UniversityFromView slug={university} home={home} focus={{ subject, segment }} country={slug} />;
}

import UniversityFromView, { universityFromMetadata } from "@/components/universities/UniversityFromView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string; level: string; home: string }> };

// /universities/<slug>/<subject>/<specialization>/<level>/international-students/<home> : what a student from <home> needs to study here.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject, segment, level, home } = await params;
  return universityFromMetadata(slug, home, { subject, segment, level });
};
export default async function Page({ params }: Props) {
  const { slug, subject, segment, level, home } = await params;
  return <UniversityFromView slug={slug} home={home} focus={{ subject, segment, level }} />;
}

import UniversityFromView, { universityFromMetadata } from "@/components/universities/UniversityFromView";

type Props = { params: Promise<{ slug: string; home: string }> };

// /universities/<slug>/subjects/international-students/<home> : what a student from <home> needs to study here.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, home } = await params;
  return universityFromMetadata(slug, home, undefined);
};
export default async function Page({ params }: Props) {
  const { slug, home } = await params;
  return <UniversityFromView slug={slug} home={home} />;
}

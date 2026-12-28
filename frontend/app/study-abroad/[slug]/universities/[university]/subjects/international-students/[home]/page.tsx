import UniversityFromView, { universityFromMetadata } from "@/components/universities/UniversityFromView";

type Props = { params: Promise<{ slug: string; university: string; home: string }> };

// /study-abroad/<country>/universities/<university>/subjects/international-students/<home> : what a student from <home> needs to study here.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, home } = await params;
  return universityFromMetadata(university, home, undefined, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, home } = await params;
  return <UniversityFromView slug={university} home={home} country={slug} />;
}

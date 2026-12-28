import UniversityFromView, { universityFromMetadata } from "@/components/universities/UniversityFromView";

type Props = { params: Promise<{ slug: string; university: string; subject: string; home: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/international-students/<home> : what a student from <home> needs to study here.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject, home } = await params;
  return universityFromMetadata(university, home, { subject }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject, home } = await params;
  return <UniversityFromView slug={university} home={home} focus={{ subject }} country={slug} />;
}

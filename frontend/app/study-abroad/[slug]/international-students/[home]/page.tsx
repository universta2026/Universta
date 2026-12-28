import StudyAbroadFromView, { studyAbroadFromMetadata } from "@/components/study-abroad/StudyAbroadFromView";

type Props = { params: Promise<{ slug: string; home: string }> };

// /study-abroad/germany/international-students/india : what a student from India needs to study in Germany.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, home } = await params;
  return studyAbroadFromMetadata(slug, home);
};
export default async function Page({ params }: Props) {
  const { slug, home } = await params;
  return <StudyAbroadFromView slug={slug} home={home} />;
}

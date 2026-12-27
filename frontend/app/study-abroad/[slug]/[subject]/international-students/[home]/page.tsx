import StudyAbroadFromView, { studyAbroadFromMetadata } from "@/components/study-abroad/StudyAbroadFromView";

type Props = { params: Promise<{ slug: string; subject: string; home: string }> };

// /study-abroad/germany/engineering/international-students/<home> : what a student from <home> needs to study this subject in <country>.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, home, subject } = await params;
  return studyAbroadFromMetadata(slug, home, { subject });
};
export default async function Page({ params }: Props) {
  const { slug, home, subject } = await params;
  return <StudyAbroadFromView slug={slug} home={home} focus={{ subject }} />;
}

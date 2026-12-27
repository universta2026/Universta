import StudyAbroadFromView, { studyAbroadFromMetadata } from "@/components/study-abroad/StudyAbroadFromView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string; home: string }> };

// /study-abroad/germany/engineering/civil-engineering  (or .../law/bachelors)/international-students/<home> : what a student from <home> needs to study this subject in <country>.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, home, subject, segment } = await params;
  return studyAbroadFromMetadata(slug, home, { subject, segment });
};
export default async function Page({ params }: Props) {
  const { slug, home, subject, segment } = await params;
  return <StudyAbroadFromView slug={slug} home={home} focus={{ subject, segment }} />;
}

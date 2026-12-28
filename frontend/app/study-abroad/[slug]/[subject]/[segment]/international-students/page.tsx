import StudyAbroadInternationalView, { studyAbroadInternationalMetadata } from "@/components/study-abroad/StudyAbroadInternationalView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string }> };

// /study-abroad/germany/engineering/civil-engineering  (or .../law/bachelors)/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject, segment } = await params;
  return studyAbroadInternationalMetadata(slug, { subject, segment });
};
export default async function Page({ params }: Props) {
  const { slug, subject, segment } = await params;
  return <StudyAbroadInternationalView slug={slug} focus={{ subject, segment }} />;
}

import StudyAbroadInternationalView, { studyAbroadInternationalMetadata } from "@/components/study-abroad/StudyAbroadInternationalView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string; level: string }> };

// /study-abroad/germany/engineering/civil-engineering/bachelors/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject, segment, level } = await params;
  return studyAbroadInternationalMetadata(slug, { subject, segment, level });
};
export default async function Page({ params }: Props) {
  const { slug, subject, segment, level } = await params;
  return <StudyAbroadInternationalView slug={slug} focus={{ subject, segment, level }} />;
}

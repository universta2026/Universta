import StudyAbroadInternationalView, { studyAbroadInternationalMetadata } from "@/components/study-abroad/StudyAbroadInternationalView";

type Props = { params: Promise<{ slug: string; subject: string }> };

// /study-abroad/germany/engineering/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject } = await params;
  return studyAbroadInternationalMetadata(slug, { subject });
};
export default async function Page({ params }: Props) {
  const { slug, subject } = await params;
  return <StudyAbroadInternationalView slug={slug} focus={{ subject }} />;
}

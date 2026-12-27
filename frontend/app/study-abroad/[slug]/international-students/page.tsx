import StudyAbroadInternationalView, { studyAbroadInternationalMetadata } from "@/components/study-abroad/StudyAbroadInternationalView";

type Props = { params: Promise<{ slug: string }> };

// /study-abroad/germany/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => studyAbroadInternationalMetadata((await params).slug);
export default async function Page({ params }: Props) {
  return <StudyAbroadInternationalView slug={(await params).slug} />;
}

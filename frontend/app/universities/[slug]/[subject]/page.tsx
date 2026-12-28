import UniversitySubjectView, { universitySubjectMetadata } from "@/components/universities/UniversitySubjectView";

type Props = { params: Promise<{ slug: string; subject: string }> };

// /universities/harvard-university/engineering : one subject at one university ("University + Subject").
// Only subjects the university offers (university_subjects) open; anything else is a 404.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject } = await params;
  return universitySubjectMetadata(slug, { subject });
};
export default async function Page({ params }: Props) {
  const { slug, subject } = await params;
  return <UniversitySubjectView slug={slug} focus={{ subject }} />;
}

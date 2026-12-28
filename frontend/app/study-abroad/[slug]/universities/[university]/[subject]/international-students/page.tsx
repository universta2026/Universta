import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string; university: string; subject: string }> };

// /study-abroad/<country>/universities/<university>/<subject>/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, subject } = await params;
  return universityIntlMetadata(university, { subject }, slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, subject } = await params;
  return <UniversityIntlView slug={university} focus={{ subject }} country={slug} />;
}

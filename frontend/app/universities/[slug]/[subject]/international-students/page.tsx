import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string; subject: string }> };

// /universities/<slug>/<subject>/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject } = await params;
  return universityIntlMetadata(slug, { subject });
};
export default async function Page({ params }: Props) {
  const { slug, subject } = await params;
  return <UniversityIntlView slug={slug} focus={{ subject }} />;
}

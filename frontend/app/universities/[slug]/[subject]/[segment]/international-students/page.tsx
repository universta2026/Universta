import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string }> };

// /universities/<slug>/<subject>/<specialization or level>/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject, segment } = await params;
  return universityIntlMetadata(slug, { subject, segment });
};
export default async function Page({ params }: Props) {
  const { slug, subject, segment } = await params;
  return <UniversityIntlView slug={slug} focus={{ subject, segment }} />;
}

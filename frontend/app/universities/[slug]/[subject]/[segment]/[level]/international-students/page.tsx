import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string; level: string }> };

// /universities/<slug>/<subject>/<specialization>/<level>/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject, segment, level } = await params;
  return universityIntlMetadata(slug, { subject, segment, level });
};
export default async function Page({ params }: Props) {
  const { slug, subject, segment, level } = await params;
  return <UniversityIntlView slug={slug} focus={{ subject, segment, level }} />;
}

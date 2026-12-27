import UniversityIntlView, { universityIntlMetadata } from "@/components/universities/UniversityIntlView";

type Props = { params: Promise<{ slug: string }> };

// /universities/<slug>/subjects/international-students : the visitor picks their home country.
export const generateMetadata = async ({ params }: Props) => {
  const { slug } = await params;
  return universityIntlMetadata(slug, undefined);
};
export default async function Page({ params }: Props) {
  const { slug } = await params;
  return <UniversityIntlView slug={slug} />;
}

import UniversitySubjectView, { universitySubjectMetadata } from "@/components/universities/UniversitySubjectView";

type Props = { params: Promise<{ slug: string; subject: string; segment: string }> };

// /universities/<slug>/<subject>/<specialization>  or  /universities/<slug>/<subject>/<level>
// Same rule as everywhere else: a specialization wins if it shares a slug with a level.
export const generateMetadata = async ({ params }: Props) => {
  const { slug, subject, segment } = await params;
  return universitySubjectMetadata(slug, { subject, segment });
};
export default async function Page({ params }: Props) {
  const { slug, subject, segment } = await params;
  return <UniversitySubjectView slug={slug} focus={{ subject, segment }} />;
}

import CourseView, { courseMetadata } from "@/components/courses/CourseView";

type Props = { params: Promise<{ slug: string; id: string }> };

// /study-abroad/<country>/courses/<id> : the same course page inside its country (404 when the course is in another country).
export const generateMetadata = async ({ params }: Props) => {
  const { slug, id } = await params;
  return courseMetadata(id, slug);
};
export default async function Page({ params }: Props) {
  const { slug, id } = await params;
  return <CourseView id={id} country={slug} />;
}

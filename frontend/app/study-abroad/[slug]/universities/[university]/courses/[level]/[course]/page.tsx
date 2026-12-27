import CourseView, { courseMetadata } from "@/components/courses/CourseView";
import { courseSlugFromPath } from "@/lib/course-route";

type Props = { params: Promise<{ slug: string; university: string; level: string; course: string }> };

// /study-abroad/<country>/universities/<university>/courses/<level>/<course> : the same course page inside its country
// (404 when the course is in another country).
export const generateMetadata = async ({ params }: Props) => {
  const { slug, university, course } = await params;
  return courseMetadata(await courseSlugFromPath(university, course), slug);
};
export default async function Page({ params }: Props) {
  const { slug, university, level, course } = await params;
  return <CourseView id={await courseSlugFromPath(university, course)} country={slug} university={university} level={level} />;
}

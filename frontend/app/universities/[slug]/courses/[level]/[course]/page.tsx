import CourseView, { courseMetadata } from "@/components/courses/CourseView";
import { courseSlugFromPath } from "@/lib/course-route";

type Props = { params: Promise<{ slug: string; level: string; course: string }> };

// /universities/<university>/courses/<level>/<course> : one course at the address its breadcrumb shows (university > level > course).
// Any other address of the same course (/courses/<id>, a wrong level) moves here (see CourseView).
export const generateMetadata = async ({ params }: Props) => {
  const { slug, course } = await params;
  return courseMetadata(await courseSlugFromPath(slug, course));
};
export default async function Page({ params }: Props) {
  const { slug, level, course } = await params;
  return <CourseView id={await courseSlugFromPath(slug, course)} university={slug} level={level} />;
}

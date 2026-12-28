import CourseView, { courseMetadata } from "@/components/courses/CourseView";

type Props = { params: Promise<{ id: string }> };

// /courses/<id> : one course. Built from the database for any course id, so a newly added course has its page at once.
export const generateMetadata = async ({ params }: Props) => courseMetadata((await params).id);
export default async function Page({ params }: Props) {
  return <CourseView id={(await params).id} />;
}


import type { Metadata } from "next";
import { notFound } from "next/navigation";
import ExamView from "@/components/exams/ExamView";
import { getExam } from "@/lib/exams";

type Props = { params: Promise<{ slug: string }> };

// /exams/<slug> : one exam. noindex until the backend serves the list.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const found = getExam((await params).slug);
  if (!found) return {};
  const { name, slug } = found.exam;
  return {
    title: `${name} exam: syllabus, duration, fees and scores | Universta`,
    description: `${name} for studying abroad: what it tests, how long it takes, the fee, scores, validity and where it is used.`,
    alternates: { canonical: `/exams/${slug}` },
    robots: { index: false, follow: true },
  };
}

export default async function Page({ params }: Props) {
  const found = getExam((await params).slug);
  if (!found) notFound();
  return <ExamView {...found} />;
}

import type { Metadata } from "next";
import { notFound } from "next/navigation";
import ExamView from "@/components/exams/ExamView";
import { getExamPage } from "@/lib/api";

type Props = { params: Promise<{ slug: string }> };

// /exams/<slug> : one exam. noindex until the fees are re-checked (DUMMY_DATA_LOG.md).
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const found = await getExamPage((await params).slug);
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
  const found = await getExamPage((await params).slug);
  if (!found) notFound();
  return <ExamView {...found} />;
}

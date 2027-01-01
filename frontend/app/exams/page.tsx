import type { Metadata } from "next";
import ExamsView from "@/components/exams/ExamsView";

// /exams : exams for studying abroad (GET /api/exams). noindex until the fees are re-checked (DUMMY_DATA_LOG.md).
export const metadata: Metadata = {
  title: "Study abroad exams by course and country | Universta",
  description: "Find the exams you need to study abroad: English tests, SAT, GRE, GMAT, medicine and law exams, and other language tests, by course and country.",
  alternates: { canonical: "/exams" },
  robots: { index: false, follow: true },
};

export const dynamic = "force-dynamic"; // the finder reads ?goal= and ?country=, so its result is in the first HTML

export default function Page() {
  return <ExamsView />;
}

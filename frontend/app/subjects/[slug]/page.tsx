import type { Metadata } from "next";
import { notFound } from "next/navigation";
import SubjectView from "@/components/subjects/SubjectView";
import { getSubject } from "@/lib/api";
import { getPlace, type SearchParams } from "@/lib/place";

type Props = { params: Promise<{ slug: string }>; searchParams: SearchParams };

export async function generateMetadata({ params, searchParams }: Props): Promise<Metadata> {
  const { slug } = await params;
  const [subject, place] = await Promise.all([getSubject(slug), getPlace(searchParams)]);
  return { title: subject ? `Study ${subject.name} ${place ? `in ${place.name}` : "abroad"} | Universta` : "Subject not found | Universta" };
}

export default async function SubjectDetailPage({ params, searchParams }: Props) {
  const { slug } = await params;
  // ?from=<country-slug> is set by links on a country page; the text then says "in <country>" instead of "abroad".
  const from = await getPlace(searchParams);
  const subject = await getSubject(slug, from?.slug); // the country's own blocks replace the generic ones
  if (!subject) notFound();
  return <SubjectView subject={subject} from={from} />;
}

import type { Metadata } from "next";
import { notFound } from "next/navigation";
import SubjectView from "@/components/subjects/SubjectView";
import { getSubject } from "@/lib/api";
import { getScopedPlace } from "@/lib/place";

type Props = { params: Promise<{ slug: string; subject: string }> };

// /study-abroad/uk/engineering : "Study Engineering in the United Kingdom" - the subject page with the country filled in.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug, subject } = await params;
  const [s, place] = await Promise.all([getSubject(subject), getScopedPlace(slug)]);
  return { title: s && place ? `Study ${s.name} in ${place.name} | Universta` : "Page not found | Universta" };
}

export default async function CountrySubjectPage({ params }: Props) {
  const { slug, subject } = await params;
  // ?country= makes the API swap in this country's own about / why / universities for the subject
  const [s, place] = await Promise.all([getSubject(subject, slug), getScopedPlace(slug)]);
  if (!s || !place) notFound();
  return <SubjectView subject={s} from={place} />;
}

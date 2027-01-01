import type { Metadata } from "next";
import { notFound, permanentRedirect } from "next/navigation";
import ConsultantPlacePage, { placeMetadata, type Query } from "@/components/consultants/ConsultantPlacePage";
import ConsultantView from "@/components/consultants/ConsultantView";
import { getConsultant } from "@/lib/api";

type Props = { params: Promise<{ slug: string }>; searchParams: Query };

// /consultants/<name>-<id> : one consultant. /consultants/<state> : the consultants of a state. Only a consultant ends in a number.
const isConsultant = (slug: string) => /-\d+$/.test(slug);
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  if (!isConsultant(slug)) return placeMetadata(slug);
  const c = await getConsultant(slug);
  if (!c) return {};
  return {
    title: `${c.name}, study abroad consultant in ${c.city} | Universta`,
    description: `${c.name} in ${c.city}, ${c.state}: office address, map, website and the countries it covers.`,
    alternates: { canonical: `/consultants/${c.slug}` },
    robots: { index: false, follow: true },
  };
}

export default async function Page({ params, searchParams }: Props) {
  const { slug } = await params;
  if (!isConsultant(slug)) return <ConsultantPlacePage path={slug} query={searchParams} />;
  const c = await getConsultant(slug);
  if (!c) notFound();
  if (c.slug !== slug) permanentRedirect(`/consultants/${c.slug}`); // found by its id after a rename
  return <ConsultantView c={c} />;
}

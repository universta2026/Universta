import type { Metadata } from "next";
import { notFound, permanentRedirect } from "next/navigation";
import ConsultantView from "@/components/consultants/ConsultantView";
import { getConsultant } from "@/lib/api";

type Props = { params: Promise<{ slug: string }> };

// /consultants/<name>-<id> : one consultant. noindex until the backend serves the listings.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const c = await getConsultant(slug);
  if (!c) return {};
  return {
    title: `${c.name}, study abroad consultant in ${c.city} | Universta`,
    description: `${c.name} in ${c.city}, ${c.state}: office address, map, website and the countries it covers.`,
    alternates: { canonical: `/consultants/${c.slug}` },
    robots: { index: false, follow: true },
  };
}

export default async function Page({ params }: Props) {
  const { slug } = await params;
  const c = await getConsultant(slug);
  if (!c) notFound();
  if (c.slug !== slug) permanentRedirect(`/consultants/${c.slug}`); // found by its id after a rename
  return <ConsultantView c={c} />;
}

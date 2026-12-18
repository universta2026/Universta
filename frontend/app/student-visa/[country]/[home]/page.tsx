import type { Metadata } from "next";
import { notFound } from "next/navigation";
import VisaView from "@/components/VisaView";
import { getCountries } from "@/lib/api";
import { getVisaGuide, getVisaPair } from "@/lib/visa";

type Props = { params: Promise<{ country: string; home: string }> };

async function load(slug: string, homeSlug: string) {
  const countries = await getCountries();
  const country = countries.find((c) => c.slug === slug);
  const home = countries.find((c) => c.slug === homeSlug);
  return country && home && country.slug !== home.slug ? { countries, country, home } : null;
}

// /student-visa/<country>/<home> : the visa of one destination for a student from one home country ("Study in Australia visa for
// students from India"). Same frame as the country page, personalised in lib/visa.ts (VisaPair). noindex until the data is real;
// later a pair with no data of its own will point its canonical at the country page instead of being indexed.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { country: slug, home: homeSlug } = await params;
  const d = await load(slug, homeSlug);
  if (!d) return { title: "Student visa not found | Universta" };
  return {
    title: `${d.country.name} student visa for students from ${d.home.name} | Universta`,
    description: `What a student from ${d.home.name} needs for a ${d.country.name} student visa: where to apply, documents, costs in your currency and what officers check.`,
    alternates: { canonical: `/student-visa/${d.country.slug}/${d.home.slug}` },
    robots: { index: false, follow: true },
  };
}

export default async function Page({ params }: Props) {
  const { country: slug, home: homeSlug } = await params;
  const d = await load(slug, homeSlug);
  if (!d) notFound();
  const [guide, pair] = await Promise.all([getVisaGuide(d.country.slug), getVisaPair(d.country.slug, d.home.slug)]);
  return <VisaView country={d.country} home={d.home} guide={guide} pair={pair} countries={d.countries} />;
}

import type { Metadata } from "next";
import { notFound } from "next/navigation";
import VisaView from "@/components/VisaView";
import { getCountries } from "@/lib/api";
import { getVisaGuide } from "@/lib/visa";

type Props = { params: Promise<{ country: string }> };

// /student-visa/<country> : the student visa of one destination ("Study in Australia visa"). Built from the countries table, so every
// country has its page; the boxes fill as its visa data is added (lib/visa.ts). noindex until the data is real.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { country: slug } = await params;
  const country = (await getCountries()).find((c) => c.slug === slug);
  if (!country) return { title: "Student visa not found | Universta" };
  return {
    title: `${country.name} student visa: requirements, fees and steps | Universta`,
    description: `The ${country.name} student visa: visa types, who can apply, documents, fees, processing time and how to apply, step by step.`,
    alternates: { canonical: `/student-visa/${country.slug}` },
    robots: { index: false, follow: true },
  };
}

export default async function Page({ params }: Props) {
  const { country: slug } = await params;
  const countries = await getCountries();
  const country = countries.find((c) => c.slug === slug);
  if (!country) notFound();
  return <VisaView country={country} guide={await getVisaGuide(country.slug)} pair={null} countries={countries} />;
}

import type { Metadata } from "next";
import { notFound } from "next/navigation";
import ScholarshipListView from "@/components/scholarships/ScholarshipListView";
import { getCountries } from "@/lib/api";
import { FROM_SLUG, GROUPS, groupTitle } from "@/lib/scholarships";

type Props = { params: Promise<{ slug: string; home: string }> };

async function load({ params }: Props) {
  const { slug, home: homeSlug } = await params;
  const countries = await getCountries();
  const group = GROUPS.find((g) => g.slug === slug && g.kind !== "level");
  const country = countries.find((c) => c.slug === slug);
  const home = countries.find((c) => c.slug === homeSlug);
  return home && (group || slug === FROM_SLUG || (country && country.slug !== home.slug)) ? { countries, group, country, home } : null;
}

// The scholarships a student from <home> can apply for: in one country (/scholarships/<country>/<home>), of one funding or provider type
// (/scholarships/fully-funded/<home>), or all of them (/scholarships/international-students/<home>). noindex until the backend serves the list.
export async function generateMetadata(props: Props): Promise<Metadata> {
  const d = await load(props);
  if (!d) return {};
  const robots = { index: false, follow: true };
  if (!d.country)
    return {
      title: `${groupTitle(d.group, d.home.name).replace(/[{}]/g, "")} | Universta`,
      description: `${d.group ? `${d.group.text} ` : ""}Scholarships to study abroad that are open to students from ${d.home.name}: what they pay for, how to apply and the deadlines.`,
      alternates: { canonical: `/scholarships/${d.group?.slug ?? FROM_SLUG}/${d.home.slug}` },
      robots,
    };
  return {
    title: `Scholarships in ${d.country.name} for students from ${d.home.name} | Universta`,
    description: `Scholarships to study in ${d.country.name} that are open to students from ${d.home.name}: what they pay for, how to apply and the deadlines.`,
    alternates: { canonical: `/scholarships/${d.country.slug}/${d.home.slug}` },
    robots,
  };
}

export const dynamic = "force-dynamic"; // open / closed depends on today's date

export default async function Page(props: Props) {
  const d = await load(props);
  if (!d) notFound();
  return <ScholarshipListView {...d} />;
}

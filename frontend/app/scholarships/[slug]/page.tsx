import type { Metadata } from "next";
import { notFound, redirect } from "next/navigation";
import ScholarshipListView from "@/components/scholarships/ScholarshipListView";
import ScholarshipView from "@/components/scholarships/ScholarshipView";
import { getCountries } from "@/lib/api";
import { getScholarship } from "@/lib/scholarship-list";
import { FROM_SLUG, GROUPS, groupTitle, placeOf } from "@/lib/scholarships";

type Props = { params: Promise<{ slug: string }> };

// Three templates share this address: /scholarships/<scholarship> (one scholarship), /scholarships/<level | funding | provider> (GROUPS)
// and /scholarships/<country> (every scholarship to study in that country). Their slugs must never be the same. noindex until the backend serves the list.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const robots = { index: false, follow: true };
  const s = getScholarship(slug);
  if (s)
    return {
      title: `${s.name}: eligibility, funding and deadline | Universta`,
      description: `${s.name} (${placeOf(s)}): what it pays for, who can apply, how to apply and when.`,
      alternates: { canonical: `/scholarships/${s.slug}` },
      robots,
    };
  const group = GROUPS.find((g) => g.slug === slug);
  if (group)
    return {
      title: `${groupTitle(group).replace(/[{}]/g, "")} | Universta`,
      description: `${group.text} Who can apply, how to apply and the deadlines.`,
      alternates: { canonical: `/scholarships/${group.slug}` },
      robots,
    };
  const country = (await getCountries()).find((c) => c.slug === slug);
  if (!country) return {};
  return {
    title: `Scholarships in ${country.name} for international students | Universta`,
    description: `Scholarships to study in ${country.name}: who can apply, what they pay for, how to apply and the deadlines.`,
    alternates: { canonical: `/scholarships/${country.slug}` },
    robots,
  };
}

export const dynamic = "force-dynamic"; // open / closed depends on today's date

export default async function Page({ params }: Props) {
  const { slug } = await params;
  const scholarship = getScholarship(slug);
  if (scholarship) return <ScholarshipView scholarship={scholarship} />;
  if (slug === FROM_SLUG) redirect("/scholarships"); // only exists with a home country
  const countries = await getCountries();
  const group = GROUPS.find((g) => g.slug === slug);
  if (group) return <ScholarshipListView group={group} countries={countries} />;
  const country = countries.find((c) => c.slug === slug);
  if (!country) notFound();
  return <ScholarshipListView country={country} countries={countries} />;
}

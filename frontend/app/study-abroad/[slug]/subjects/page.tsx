import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { Award, BookOpen, FileCheck, GraduationCap, Landmark, MessageCircle, Plane } from "lucide-react";
import { CountryTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubjectsGrid from "@/components/subjects/SubjectsGrid";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, LeadBand, NextStepsBand, Ph, withHighlight } from "@/components/shared/ui";
import { getCountries, getPageContent, getSubjects, text } from "@/lib/api";
import { fill } from "@/lib/eligibility";
import { getScopedPlace, subjectHref } from "@/lib/place";

type Props = { params: Promise<{ slug: string }> };

// /study-abroad/uk/subjects : the subjects page, with the country filled in.
// Same layout as every other country page: hero + enquiry form, tab bar, numbered bands (SectionBands), next steps, enquiry banner.
// To add a section, add one entry to `items` (and `nav`); the colours, numbering and call-to-action strips follow automatically.
// Texts come from page_content "subjects" (shared with /subjects); {country} is replaced.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const place = await getScopedPlace((await params).slug);
  return { title: place ? `Subjects to Study in ${place.name} | Universta` : "Page not found | Universta" };
}

export default async function CountrySubjectsPage({ params }: Props) {
  const place = await getScopedPlace((await params).slug);
  if (!place) notFound();
  const [subjects, content, countries] = await Promise.all([getSubjects(), getPageContent("subjects"), getCountries().catch(() => [])]);
  const country = countries.find((c) => c.slug === place.slug);
  const v = { country: place.name };
  const t = (section: string, key: string, fallback: string) => fill(text(content, section, key, fallback), v);

  const specCount = subjects.reduce((n, s) => n + s.specializations.length, 0);

  const items: BandItem[] = [
    {
      id: "all-subjects",
      title: t("list", "title", "{subjects} subjects, {specializations} specializations")
        .replace("{subjects}", String(subjects.length))
        .replace("{specializations}", String(specCount)),
      intro: t("list", "intro", "Each subject page shows universities, scholarships, costs and careers in {country}."),
      children: (
        <SubjectsGrid
          subjects={subjects}
          place={place}
          searchPlaceholder={t("search", "placeholder", "Search a subject or specialization")}
          emptyMessage={t("list", "empty_message", "No subjects match your search. Try a different word.")}
        />
      ),
    },
  ];

  const nav = [
    { id: "all-subjects", label: t("nav", "all", "All subjects") },
  ];

  return (
    <main>
      <DetailHero
        destination={place.name}
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Study abroad", href: "/study-abroad" },
          { label: place.name, href: `/study-abroad/${place.slug}` },
          { label: "Subjects" },
        ]}
        tile={country ? <CountryTile code={country.country_code} /> : undefined}
        title={withHighlight(fill(text(content, "country_hero", "title", "Subjects to study in {country}"), { country: `{${place.name}}` }))}
        lead={t("country_hero", "intro", "Explore subject areas and specializations available for students planning to study in {country}.")}
        facts={[
          { icon: BookOpen, label: "Subjects", value: String(subjects.length) },
          { icon: GraduationCap, label: "Specializations", value: String(specCount) },
          { icon: Landmark, label: "Universities", value: <Ph>NUMBER</Ph> },
          { icon: Award, label: "Scholarships", value: <Ph>NUMBER</Ph> },
        ]}
      />
      <SubNav items={nav} />
      <SectionBands items={items} about={place.name} />

      <NextStepsBand
        eyebrow={false}
        title={t("next_steps", "title", "Your next step")}
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${place.name}`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${place.name} subjects`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

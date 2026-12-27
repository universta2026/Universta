import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Award, BookOpen, FileCheck, GraduationCap, Landmark, MessageCircle, Plane } from "lucide-react";
import { PairTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubjectsGrid from "@/components/subjects/SubjectsGrid";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, LeadBand, NextStepsBand, Ph, withHighlight } from "@/components/shared/ui";
import { getCountries, getPageContent, getSubjects, text } from "@/lib/api";
import { fill } from "@/lib/eligibility";

type Props = { params: Promise<{ slug: string; home: string }> };

// /study-abroad/france/international-students/india/subjects : the subjects to study in France for a student from India.
// Same layout as /study-abroad/<country>/subjects (hero + form, tab bar, numbered bands, next steps, enquiry banner).
// Each subject opens its own page for this pair: /study-abroad/france/<subject>/international-students/india
// Texts come from page_content "subjects" (keys pair_hero / pair_list); {country} and {home} are replaced.
async function load(slug: string, homeSlug: string) {
  const countries = await getCountries();
  const country = countries.find((c) => c.slug === slug);
  const home = countries.find((c) => c.slug === homeSlug);
  return country && home && country.slug !== home.slug ? { country, home } : null;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug, home } = await params;
  const d = await load(slug, home);
  return { title: d ? `Subjects to study in ${d.country.name} from ${d.home.name} | Universta` : "Page not found | Universta" };
}

export default async function CountryHomeSubjectsPage({ params }: Props) {
  const { slug, home: homeSlug } = await params;
  const d = await load(slug, homeSlug);
  if (!d) notFound();
  const { country, home } = d;
  const [subjects, content] = await Promise.all([getSubjects(), getPageContent("subjects")]);
  const v = { country: country.name, home: home.name };
  const t = (section: string, key: string, fallback: string) => fill(text(content, section, key, fallback), v);
  const specCount = subjects.reduce((n, s) => n + s.specializations.length, 0);
  const base = `/study-abroad/${country.slug}`;

  const items: BandItem[] = [
    {
      id: "all-subjects",
      title: t("pair_list", "title", "{subjects} subjects, {specializations} specializations")
        .replace("{subjects}", String(subjects.length))
        .replace("{specializations}", String(specCount)),
      intro: t("pair_list", "intro", "Each subject page shows what a student from {home} needs to study it in {country}: eligibility, exams, universities, scholarships and the student visa."),
      children: (
        <SubjectsGrid
          subjects={subjects}
          pair={{ destination: country.slug, from: home.slug }}
          searchPlaceholder={t("search", "placeholder", "Search a subject or specialization")}
          emptyMessage={t("list", "empty_message", "No subjects match your search. Try a different word.")}
        />
      ),
    },
  ];

  return (
    <main>
      <DetailHero
        destination={country.name}
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Study abroad", href: "/study-abroad" },
          { label: country.name, href: base },
          { label: "International students", href: `${base}/international-students` },
          { label: home.name, href: `${base}/international-students/${home.slug}` },
          { label: "Subjects" },
        ]}
        tile={<PairTile from={home.country_code} to={country.country_code} />}
        title={withHighlight(fill(text(content, "pair_hero", "title", "Subjects to study in {country} from {home}"), { country: `{${country.name}}`, home: `{${home.name}}` }))}
        lead={t("pair_hero", "intro", "Explore the subject areas and specializations open to a student from {home} who wants to study in {country}.")}
        facts={[
          { icon: BookOpen, label: "Subjects", value: String(subjects.length) },
          { icon: GraduationCap, label: "Specializations", value: String(specCount) },
          { icon: Landmark, label: "Universities", value: <Ph>NUMBER</Ph> },
          { icon: Award, label: "Scholarships", value: <Ph>NUMBER</Ph> },
        ]}
      />
      <SubNav items={[{ id: "all-subjects", label: t("nav", "all", "All subjects") }]} />
      <SectionBands items={items} about={`${country.name} subjects from ${home.name}`} />

      <NextStepsBand
        title={t("next_steps", "title", "Your next step")}
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${country.name}`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${country.name} subjects from ${home.name}`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

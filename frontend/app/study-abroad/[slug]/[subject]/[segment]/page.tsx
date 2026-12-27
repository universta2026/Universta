import type { Metadata } from "next";
import { notFound } from "next/navigation";
import LevelPageView from "@/components/subjects/LevelPageView";
import SpecializationView from "@/components/subjects/SpecializationView";
import { getLevelSections, getSpecializationSections, getSubject, getSubjects } from "@/lib/api";
import { getLevels } from "@/lib/levels";
import { getScopedPlace, subjectHref } from "@/lib/place";

type Props = { params: Promise<{ slug: string; subject: string; segment: string }> };

// /study-abroad/uk/engineering/civil-engineering  -> a specialization in that country
// /study-abroad/uk/law/undergraduate              -> a study level of a subject in that country
// Same rule as /subjects/[slug]/[segment]: a specialization wins if it shares a slug with a level.
async function load(slug: string, subjectSlug: string, segment: string) {
  const [subject, place] = await Promise.all([getSubject(subjectSlug), getScopedPlace(slug)]);
  if (!subject || !place) return null;
  const levels = getLevels(subject.study_levels);
  const spec = subject.specializations.find((s) => s.slug === segment);
  const level = spec ? undefined : levels.find((l) => l.slug === segment);
  if (!spec && !level) return null;
  return { subject, place, levels, spec, level };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug, subject, segment } = await params;
  const d = await load(slug, subject, segment);
  if (!d) return { title: "Page not found | Universta" };
  if (d.spec) return { title: `Study ${d.spec.name} in ${d.place.name} | Universta` };
  return { title: `Study ${d.level!.name} ${d.subject.name} in ${d.place.name} | Universta` };
}

export default async function CountrySegmentPage({ params }: Props) {
  const { slug, subject: subjectSlug, segment } = await params;
  const d = await load(slug, subjectSlug, segment);
  if (!d) notFound();
  const { subject, place, levels, spec, level } = d;
  const subjectNames = (await getSubjects().catch(() => [])).map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) }));

  if (spec) {
    const sections = await getSpecializationSections(subject.slug, spec.slug, place.slug);
    return (
      <SpecializationView
        sections={sections}
        subject={subject}
        spec={spec}
        place={place}
        levels={levels}
        lead={{ subjects: subjectNames, subject: subject.name, specialization: spec.name }}
      />
    );
  }

  const sections = await getLevelSections(subject.slug, level!.slug, place.slug);
  return (
    <LevelPageView
      sections={sections}
      specializations={subject.specializations}
      subjectSlug={subject.slug}
      crumbs={[
        { label: "Home", href: "/" },
        { label: place.name, href: `/study-abroad/${place.slug}` },
        { label: "Subjects", href: subjectHref("", place) },
        { label: subject.name, href: subjectHref(subject.slug, place) },
        { label: level!.name },
      ]}
      place={place}
      fieldName={subject.name}
      level={level!}
      iconKey={subject.icon_key}
      lead={{ subjects: subjectNames, subject: subject.name, level: level!.name }}
    />
  );
}

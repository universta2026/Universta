import type { Metadata } from "next";
import { notFound } from "next/navigation";
import LevelPageView from "@/components/subjects/LevelPageView";
import { getSpecializationLevelSections, getSubject, getSubjects } from "@/lib/api";
import { getLevels } from "@/lib/levels";
import { getScopedPlace, subjectHref } from "@/lib/place";

type Props = { params: Promise<{ slug: string; subject: string; segment: string; level: string }> };

// /study-abroad/uk/engineering/civil-engineering/masters -> a level of one specialization in that country.
async function load(slug: string, subjectSlug: string, segment: string, levelSlug: string) {
  const [subject, place] = await Promise.all([getSubject(subjectSlug), getScopedPlace(slug)]);
  if (!subject || !place) return null;
  const spec = subject.specializations.find((s) => s.slug === segment);
  const levels = getLevels(subject.study_levels);
  const level = levels.find((l) => l.slug === levelSlug);
  if (!spec || !level) return null;
  return { subject, place, spec, level, levels };
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug, subject, segment, level } = await params;
  const d = await load(slug, subject, segment, level);
  return { title: d ? `Study ${d.level.name} in ${d.spec.name} in ${d.place.name} | Universta` : "Page not found | Universta" };
}

export default async function CountrySpecializationLevelPage({ params }: Props) {
  const { slug, subject: subjectSlug, segment, level } = await params;
  const d = await load(slug, subjectSlug, segment, level);
  if (!d) notFound();
  const { subject, place, spec, level: lvl, levels } = d;
  const subjectNames = (await getSubjects().catch(() => [])).map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) }));
  const sections = await getSpecializationLevelSections(subject.slug, spec.slug, lvl.slug, place.slug);

  return (
    <LevelPageView
      sections={sections}
      subjectSlug={subject.slug}
      specSlug={spec.slug}
      allLevels={levels}
      crumbs={[
        { label: "Home", href: "/" },
        { label: place.name, href: `/study-abroad/${place.slug}` },
        { label: "Subjects", href: subjectHref("", place) },
        { label: subject.name, href: subjectHref(subject.slug, place) },
        { label: spec.name, href: subjectHref(`${subject.slug}/${spec.slug}`, place) },
        { label: lvl.name },
      ]}
      place={place}
      fieldName={spec.name}
      level={lvl}
      iconKey={subject.icon_key}
      lead={{ subjects: subjectNames, subject: subject.name, specialization: spec.name, level: lvl.name }}
    />
  );
}

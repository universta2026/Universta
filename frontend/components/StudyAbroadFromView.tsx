import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Award, FileCheck, Globe, GraduationCap, Landmark, MessageCircle, Plane, ShieldCheck } from "lucide-react";
import CountryItems from "@/components/CountryItems";
import { FlagName } from "@/components/Flag";
import HomeCountryPicker from "@/components/HomeCountryPicker";
import { PairTile } from "@/components/PlaceTile";
import SaveButton from "@/components/SaveButton";
import SectionBands, { type BandItem } from "@/components/SectionBands";
import SubNav from "@/components/SubNav";
import UniversityCards, { toUniversity } from "@/components/UniversityCards";
import { DetailHero, Faq, LeadBand, NextStepsBand, Note, withHighlight } from "@/components/ui";
import type { CountrySections } from "@/lib/api";
import type { LevelPageSections, SectionItem } from "@/lib/api";
import { getCountries, getCountrySections, getLevelSections, getSpecializationLevelSections, getSpecializationSections, getStudyAbroadContent, getSubject, getSubjects, text } from "@/lib/api";
import { getLevels } from "@/lib/levels";
import SubjectIcon from "@/components/SubjectIcon";
import { continentSlug, groupByContinent } from "@/lib/continents";
import { fill } from "@/lib/eligibility";

// Also used for the subject-specific versions (see `Focus` below):
//   /study-abroad/<country>/<subject>/international-students/<home>
//   /study-abroad/<country>/<subject>/<specialization>/international-students/<home>
//   /study-abroad/<country>/<subject>/<level>/international-students/<home>
//   /study-abroad/<country>/<subject>/<specialization>/<level>/international-students/<home>
// Same blocks and text; the titles add the subject, and the universities / courses come from that subject's own data.
//
// /study-abroad/<country>/international-students/<home-country>
// What a student needs to study in <country> when coming from <home country>, in the order a student asks it.
// The blocks are the destination country's own sections (country_sections); only the titles say "from <home>".
// Text is editable in page_content (page_key "study-abroad", section "from"); the last argument of t() is the fallback.
const BLOCKS: { id: keyof CountrySections; title: string; subjectTitle?: string; nav: string }[] = [
  { id: "eligibility", title: "Eligibility criteria for students from {home}", nav: "Eligibility" },
  { id: "universities", title: "Top universities in {country}", subjectTitle: "Top universities for {focus} in {country}", nav: "Universities" },
  { id: "exams", title: "Exams you need for {country}", nav: "Exams" },
  { id: "applications", title: "Application requirements for {country}", nav: "Application" },
  { id: "visa", title: "{country} student visa for students from {home}", nav: "Visa" },
  { id: "costs", title: "Cost of studying in {country}", nav: "Cost" },
  { id: "scholarships", title: "Scholarships in {country} for students from {home}", nav: "Scholarships" },
  { id: "intakes", title: "Intakes in {country}", nav: "Intakes" },
];

// Which subject / specialization / level the page is about. `segment` is a specialization OR a level
// (looked up in the subject's own data; a specialization wins on a shared slug); `level` is only set after a specialization.
export type Focus = { subject: string; segment?: string; level?: string };

export async function resolveFocus(f: Focus) {
  const subject = await getSubject(f.subject);
  if (!subject) return null;
  const levels = getLevels(subject.study_levels);
  let spec = undefined;
  let level = undefined;
  if (f.segment && f.level) {
    spec = subject.specializations.find((s) => s.slug === f.segment);
    level = levels.find((l) => l.slug === f.level);
    if (!spec || !level) return null;
  } else if (f.segment) {
    spec = subject.specializations.find((s) => s.slug === f.segment);
    if (!spec) level = levels.find((l) => l.slug === f.segment);
    if (!spec && !level) return null;
  }
  return { subject, spec, level };
}

async function load(slug: string, homeSlug: string, f?: Focus) {
  const countries = await getCountries();
  const country = countries.find((c) => c.slug === slug);
  const home = countries.find((c) => c.slug === homeSlug);
  if (!country || !home || country.slug === home.slug) return null;
  if (!f) return { country, home, countries, focus: null };
  const focus = await resolveFocus(f);
  return focus ? { country, home, countries, focus } : null;
}

export const focusName = (focus: { subject: { name: string }; spec?: { name: string }; level?: { name: string } }) => {
  const base = focus.spec?.name ?? focus.subject.name;
  return focus.level ? `${focus.level.name} ${base}` : base;
};

export async function studyAbroadFromMetadata(slug: string, homeSlug: string, f?: Focus): Promise<Metadata> {
  const d = await load(slug, homeSlug, f);
  if (!d) return { title: "Page not found | Universta" };
  if (d.focus) return { title: `Study ${focusName(d.focus)} in ${d.country.name} from ${d.home.name} | Universta` };
  return { title: `Study in ${d.country.name} from ${d.home.name} | Universta` };
}

export default async function StudyAbroadFromView({ slug, home: homeSlug, focus: f }: { slug: string; home: string; focus?: Focus }) {
  const d = await load(slug, homeSlug, f);
  if (!d) notFound();
  const { country, home, countries, focus } = d;
  const [content, sections, subjects] = await Promise.all([
    getStudyAbroadContent(slug),
    getCountrySections(country.slug),
    getSubjects().catch(() => []),
  ]);

  // Subject pages: the subject's own universities and courses (the country's blocks stay as they are).
  let own: LevelPageSections = {};
  if (focus) {
    own = focus.spec && focus.level
      ? await getSpecializationLevelSections(focus.subject.slug, focus.spec.slug, focus.level.slug)
      : focus.spec
        ? await getSpecializationSections(focus.subject.slug, focus.spec.slug)
        : focus.level
          ? await getLevelSections(focus.subject.slug, focus.level.slug)
          : { courses: focus.subject.courses, universities: focus.subject.universities };
  }
  const label = focus ? focusName(focus) : "";
  const subjectPath = focus ? [focus.subject.slug, focus.spec?.slug, focus.level?.slug].filter(Boolean).join("/") : "";
  const base = `/study-abroad/${country.slug}`;

  const continent = groupByContinent(countries).find((g) => g.countries.some((c) => c.slug === country.slug));
  const v = { country: country.name, home: home.name, focus: label };
  const t = (key: string, fallback: string) => fill(text(content, "from", key, fallback), v);

  // On a subject page the universities block shows the subject's universities when it has any, otherwise the country's.
  const unis: SectionItem[] = (own.universities?.length ?? 0) > 0 ? own.universities! : sections.universities ?? [];
  const blocks = BLOCKS.filter((b) => (b.id === "universities" ? unis.length : sections[b.id]?.length ?? 0) > 0);
  const courses = own.courses ?? [];
  const faq = [
    {
      q: t("q1", "Do I need a visa to study in {country} from {home}?"),
      a: t("a1", "Most international students need a student visa to study in {country}. The visa section on this page lists the current requirements. Always confirm with the official {country} immigration site or the {country} embassy in {home}."),
    },
    {
      q: t("q2", "Which documents will I need as a student from {home}?"),
      a: t("a2", "Usually your academic transcripts and certificates, a valid passport, proof of English proficiency and proof of funds. See the application and eligibility sections for the full list."),
    },
    {
      q: t("q3", "Can I get a scholarship to study in {country} from {home}?"),
      a: t("a3", "Yes, scholarships are offered by governments, universities and private bodies. Check the scholarships section and the deadline for your intake."),
    },
  ];

  const items: BandItem[] = [
    {
      id: "overview",
      title: focus ? t("subject_overview_title", "Studying {focus} in {country} as a student from {home}") : t("overview_title", "Studying in {country} as a student from {home}"),
      children: (
        <>
          <div className="rich-panel">
            <p>
              {focus
                ? t("subject_overview_text", "Planning to study {focus} in {country} from {home}? This page lists what you need, in the order you will need it: whether you are eligible, the exams to take, how to apply, the student visa, what it costs and the scholarships open to you.")
                : t("overview_text", "Planning to study in {country} from {home}? This page lists what you need, in the order you will need it: whether you are eligible, the exams to take, how to apply, the student visa, what it costs and the scholarships open to you.")}
            </p>
          </div>
          <div className="mt-6">
            <Note>{t("overview_note", "Requirements for students from {home} can differ from other countries. Always confirm the latest rules on the official {country} sites before you apply.")}</Note>
          </div>
        </>
      ),
    },
    ...blocks.map((b) => ({
      id: b.id as string,
      title: t(focus ? `${b.id}_subject_title` : `${b.id}_title`, focus ? b.subjectTitle ?? b.title : b.title),
      intro: t(`${b.id}_intro`, "") || undefined,
      children: b.id === "universities" ? (
        <UniversityCards items={unis.map(toUniversity)} country={country.name} countryCode={country.country_code} />
      ) : (
        <CountryItems
          items={sections[b.id] ?? []}
          sponsored={text(content, "labels", "sponsored", "Sponsored")}
          from={country.slug}
          asTable={b.id === "costs"}
        />
      ),
    })),
    ...(courses.length > 0
      ? [{
          id: "courses",
          title: t("courses_title", "Top {focus} courses in {country}"),
          intro: t("courses_intro", "") || undefined,
          children: <CountryItems items={courses} sponsored={text(content, "labels", "sponsored", "Sponsored")} from={country.slug} />,
        }]
      : []),
    { id: "faq", title: t("faq_title", "Studying in {country} from {home}"), children: <Faq items={faq} /> },
    {
      id: "home",
      title: t("change_title", "Studying from a different country?"),
      intro: t("change_intro", "Choose your home country to see the requirements for studying in {country}."),
      children: (
        <HomeCountryPicker
          destination={country.slug}
          {...(focus ? { scoped: true, subject: focus.subject.slug, spec: focus.spec?.slug, level: focus.level?.slug } : {})}
          current={home.slug}
          placeholder={t("change_placeholder", "Search your home country")}
          focus={label || country.name}
          countries={countries.filter((c) => c.slug !== country.slug).map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
        />
      ),
    },
  ];

  const nav = [
    { id: "overview", label: t("nav_overview", "Overview") },
    ...blocks.map((b) => ({ id: b.id as string, label: text(content, "nav", b.id, b.nav) })),
    ...(courses.length > 0 ? [{ id: "courses", label: text(content, "nav", "courses", "Courses") }] : []),
    { id: "faq", label: text(content, "nav", "faq", "FAQ") },
  ];

  return (
    <main>
      <DetailHero
        destination={country.name}
        crumbs={[
          { label: text(content, "crumbs", "home", "Home"), href: "/" },
          { label: text(content, "crumbs", "study_abroad", "Study abroad"), href: "/study-abroad" },
          { label: country.name, href: `/study-abroad/${country.slug}` },
          ...(focus
            ? [
                { label: "Subjects", href: `${base}/subjects` },
                { label: focus.subject.name, href: `${base}/${focus.subject.slug}` },
                ...(focus.spec ? [{ label: focus.spec.name, href: `${base}/${focus.subject.slug}/${focus.spec.slug}` }] : []),
                ...(focus.level ? [{ label: focus.level.name, href: `${base}/${subjectPath}` }] : []),
              ]
            : []),
          { label: text(content, "intl", "crumb", "International students"), href: `${base}${subjectPath ? `/${subjectPath}` : ""}/international-students` },
          { label: home.name },
        ]}
        tile={focus ? <SubjectIcon name={focus.subject.icon_key} slug={focus.subject.slug} size="lg" /> : <PairTile from={home.country_code} to={country.country_code} />}
        title={withHighlight(focus
          ? fill(text(content, "from", "subject_title", "Study {focus} in {country} from {home}"), { focus: label, country: `{${country.name}}`, home: home.name })
          : fill(text(content, "from", "title", "Study in {country} from {home}"), { country: `{${country.name}}`, home: home.name }))}
        lead={focus ? t("subject_intro", "Everything a student from {home} needs to know to study {focus} in {country}: eligibility, exams, applications, the student visa, costs and scholarships.") : t("intro", "Everything a student from {home} needs to know to study in {country}: eligibility, exams, applications, the student visa, costs and scholarships.")}
        actions={
          <>
            <SaveButton item={{ kind: "country-from", title: focus ? `${label} in ${country.name} from ${home.name}` : `${country.name} from ${home.name}`, detail: `From ${home.name}`, country: { slug: country.slug, name: country.name, code: country.country_code } }} />
            <a className="btn btn-dark" href="#advice">
              {text(content, "hero", "cta", "Talk to an expert")}
            </a>
          </>
        }
        facts={[
          { icon: ShieldCheck, label: t("home_label", "Home country"), value: <FlagName name={home.name} code={home.country_code} /> },
          {
            icon: Globe,
            label: t("destination_label", "Studying in"),
            value: (
              <Link className="fact-link" href={`/study-abroad/${country.slug}`}>
                <FlagName name={country.name} code={country.country_code} />
              </Link>
            ),
          },
          {
            icon: Landmark,
            label: t("continent_label", "Continent"),
            value: continent ? (
              <Link className="fact-link" href={`/study-abroad/${continentSlug(continent.name)}`}>
                {continent.name}
              </Link>
            ) : (
              "-"
            ),
          },
          { icon: GraduationCap, label: t("sections_label", "Sections"), value: String(blocks.length + 1) },
        ]}
      />
      <SubNav items={nav} />
      <SectionBands items={items} about={country.name} />

      <NextStepsBand
        title={text(content, "next_steps", "title", "Your next step")}
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${country.name}`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={focus ? `${label} in ${country.name} from ${home.name}` : `${country.name} from ${home.name}`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })), ...(focus ? { subject: focus.subject.name, ...(focus.spec ? { specialization: focus.spec.name } : {}), ...(focus.level ? { level: focus.level.name } : {}) } : {}) }} />
    </main>
  );
}

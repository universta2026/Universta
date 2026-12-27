import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowRight, Award, FileCheck, GraduationCap, Landmark, MessageCircle, Plane, ShieldCheck } from "lucide-react";
import Ph from "@/components/shared/Ph";
import CountryItems, { type EditTarget } from "@/components/shared/CountryItems";
import OverrideHint from "@/components/study-abroad/OverrideHint";
import { itemEdit } from "@/lib/visual-editing";
import { Flag, FlagName } from "@/components/shared/Flag";
import { PairTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import VisaSummary from "@/components/visa/VisaSummary";
import UniversityCards, { toUniversity } from "@/components/universities/UniversityCards";
import { DetailHero, Faq, LeadBand, NextStepsBand, Note, withHighlight } from "@/components/shared/ui";
import type { CountrySections } from "@/lib/api";
import type { LevelPageSections, SectionItem } from "@/lib/api";
import { getCountries, getCountrySections, getInternationalStudent, getLevelSections, getSpecializationLevelSections, getSpecializationSections, getStudyAbroadContent, getStudyLevels, getSubject, getSubjects, text } from "@/lib/api";
import { getLevels } from "@/lib/levels";
import SubjectIcon from "@/components/shared/SubjectIcon";
import { continentSlug, groupByContinent } from "@/lib/continents";
import { fill, internationalHref } from "@/lib/eligibility";
import { plainText } from "@/lib/plain-text";
import SpecializationGrid from "@/components/subjects/SpecializationGrid";
import RichText from "@/components/shared/RichText";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";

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
  { id: "subjects", title: "Top subjects in {country} from {home}", nav: "Subjects" },
  { id: "courses", title: "Top courses in {country}", subjectTitle: "Top {focus} courses in {country}", nav: "Courses" },
  { id: "universities", title: "Top universities in {country}", subjectTitle: "Top universities for {focus} in {country}", nav: "Universities" },
  { id: "exams", title: "Exams you need for {country}", nav: "Exams" },
  { id: "scholarships", title: "Scholarships in {country} for students from {home}", subjectTitle: "{focus} scholarships in {country} for students from {home}", nav: "Scholarships" },
  { id: "applications", title: "Application requirements for {country}", nav: "Application" },
  { id: "visa", title: "{country} student visa for students from {home}", nav: "Visa" },
  { id: "costs", title: "Cost of studying in {country}", nav: "Cost" },
  { id: "intakes", title: "Intakes in {country}", nav: "Intakes" },
];

// Which subject / specialization / level the page is about. `segment` is a specialization OR a level
// (looked up in the subject's own data; a specialization wins on a shared slug); `level` is only set after a specialization.
export type Focus = { subject: string; segment?: string; level?: string };

// `allLevels`: also accept every level of the study_levels table (university pages: a university can have courses at a level,
// such as Graduate Certificate / Diploma, that the subject itself does not list).
export async function resolveFocus(f: Focus, opts: { allLevels?: boolean } = {}) {
  const subject = await getSubject(f.subject);
  if (!subject) return null;
  const own = getLevels(subject.study_levels);
  const levels = opts.allLevels ? [...own, ...(await getStudyLevels()).filter((l) => !own.some((o) => o.slug === l.slug))] : own;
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
  if (d.focus) {
    const page = await getInternationalStudent(slug, d.focus.subject.slug, homeSlug, { spec: d.focus.spec?.slug, level: d.focus.level?.slug });
    if (page?.meta_title) return { title: page.meta_title };
  }
  if (d.focus) return { title: `Study ${focusName(d.focus)} in ${d.country.name} from ${d.home.name} | Universta` };
  return { title: `Study in ${d.country.name} from ${d.home.name} | Universta` };
}

export default async function StudyAbroadFromView({ slug, home: homeSlug, focus: f }: { slug: string; home: string; focus?: Focus }) {
  const d = await load(slug, homeSlug, f);
  if (!d) notFound();
  const { country, home, countries, focus } = d;
  // Subject, specialization and level pages get their text for this home country from the API: built on request from
  // the destination's content and wording templates, with reviewed overrides (international_student) applied.
  const page = focus ? await getInternationalStudent(slug, focus.subject.slug, homeSlug, { spec: focus.spec?.slug, level: focus.level?.slug }) : null;
  const [content, baseSections, subjects] = await Promise.all([
    getStudyAbroadContent(slug),
    getCountrySections(country.slug),
    getSubjects().catch(() => []),
  ]);
  const asItems = (list: Partial<SectionItem>[] | undefined, prefix: string): SectionItem[] =>
    (list ?? []).map((x, i) => ({ id: `${prefix}-${i}`, title: x.title ?? "", subtitle: x.subtitle ?? null, body: x.body ?? null, url: x.url ?? null, is_sponsored: false }));
  const textBlock = (title: string | null, body: string | null, id: string): SectionItem[] =>
    body ? [{ id, title: title ?? "", subtitle: null, body, url: null, is_sponsored: false }] : [];
  // The page's own blocks replace the general ones; a block it leaves empty keeps the general content.
  const sections: Partial<CountrySections> = page
    ? {
        ...baseSections,
        eligibility: textBlock(page.eligibility_title, page.eligibility_body, "e") .length ? textBlock(page.eligibility_title, page.eligibility_body, "e") : baseSections.eligibility,
        visa: textBlock(page.visa_title, page.visa_body, "v").length ? textBlock(page.visa_title, page.visa_body, "v") : baseSections.visa,
        applications: textBlock(page.application_title, page.application_body, "a").length ? textBlock(page.application_title, page.application_body, "a") : baseSections.applications,
        costs: textBlock(page.cost_title, page.cost_body, "c").length ? textBlock(page.cost_title, page.cost_body, "c") : baseSections.costs,
        exams: page.exams.length ? asItems(page.exams, "x") : baseSections.exams,
        scholarships: page.scholarships.length ? asItems(page.scholarships, "s") : baseSections.scholarships,
        intakes: page.intakes.length ? asItems(page.intakes, "i") : baseSections.intakes,
      }
    : baseSections;

  // Subject pages: the subject's own universities and courses (the country's blocks stay as they are).
  let own: LevelPageSections = {};
  if (focus) {
    own = focus.spec && focus.level
      ? await getSpecializationLevelSections(focus.subject.slug, focus.spec.slug, focus.level.slug, country.slug)
      : focus.spec
        ? await getSpecializationSections(focus.subject.slug, focus.spec.slug, country.slug)
        : focus.level
          ? await getLevelSections(focus.subject.slug, focus.level.slug, country.slug)
          : { courses: focus.subject.courses, universities: focus.subject.universities };
  }
  const label = focus ? focusName(focus) : "";
  const subjectPath = focus ? [focus.subject.slug, focus.spec?.slug, focus.level?.slug].filter(Boolean).join("/") : "";
  const base = `/study-abroad/${country.slug}`;

  const continent = groupByContinent(countries).find((g) => g.countries.some((c) => c.slug === country.slug));
  const v = { country: country.name, home: home.name, focus: label };
  const t0 = (key: string, fallback: string) => fill(text(content, "from", key, fallback), v);
  // The page's own intro text wins over the editable general intro of the same block.
  const pageIntro: Record<string, string | null | undefined> = page
    ? { exams_intro: page.exams_intro, scholarships_intro: page.scholarships_intro, intakes_intro: page.intakes_intro, courses_intro: page.courses_intro, universities_intro: page.universities_intro }
    : {};
  const t = (key: string, fallback: string) => pageIntro[key] || t0(key, fallback);

  // On a subject page the universities block shows the subject's universities when it has any, otherwise the country's.
  const unis: SectionItem[] = (own.universities?.length ?? 0) > 0 ? own.universities! : (page?.universities.length ? asItems(page.universities, "u") : sections.universities ?? []);
  // Every section is always shown (page and tab bar); one with no rows yet says so instead of disappearing.
  // Subjects are the way into a subject page, so a page that is already about one subject does not list them.
  const blocks = BLOCKS.filter((b) => !(focus && b.id === "subjects"));
  const itemsFor = (id: keyof CountrySections): SectionItem[] =>
    id === "universities" ? unis : id === "courses" ? ((own.courses?.length ?? 0) > 0 ? own.courses! : (page?.courses.length ? asItems(page.courses, "k") : sections.courses ?? [])) : sections[id] ?? [];
  const faq = page?.faq?.length ? page.faq : [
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

  // A page about a whole subject (or a subject + level) lists the subject's specializations, each opening its own page for this pair.
  const specs = focus && !focus.spec ? focus.subject.specializations : [];
  const specItem: BandItem | null =
    specs.length > 0 && focus
      ? {
          id: "specializations",
          title: t("specializations_title", "{subject} specializations in {country}").replace("{subject}", focus.subject.name),
          intro: t("specializations_intro", "Pick a specialization to see what a student from {home} needs to study it in {country}.") || undefined,
          children: (
            <SpecializationGrid
              items={specs.map((sp) => ({
                id: sp.id,
                name: sp.name,
                description: sp.description ? plainText(sp.description) : undefined,
                href: internationalHref({ subject: focus.subject.slug, spec: sp.slug, level: focus.level?.slug, destination: country.slug, from: home.slug }),
              }))}
            />
          ),
        }
      : null;

  // Visual Editor: a block is clickable only when an international_student override row supplied it.
  const EDIT_FIELDS: Partial<Record<keyof CountrySections, string[]>> = {
    eligibility: ["eligibility_title", "eligibility_body"], applications: ["application_title", "application_body"],
    visa: ["visa_title", "visa_body"], costs: ["cost_title", "cost_body"],
    exams: ["exams_intro", "exams"], scholarships: ["scholarships_intro", "scholarships"], intakes: ["intakes_intro", "intakes"],
    courses: ["courses_intro", "courses"], universities: ["universities_intro", "universities"],
  };
  const editFor = (id: keyof CountrySections): EditTarget | undefined => {
    if (!page) return undefined; // general page: items are country_sections rows
    const fields = EDIT_FIELDS[id] ?? [];
    return { collection: "international_student", fields, id: fields.map((f) => page.override_ids?.[f]).find(Boolean) };
  };
  // Section titles written for this home country (eligibility, application, visa, cost).
  const pageTitle: Record<string, string | null | undefined> = page
    ? { eligibility: page.eligibility_title, applications: page.application_title, visa: page.visa_title, costs: page.cost_title }
    : {};
  const items: BandItem[] = [
    {
      id: "overview",
      title: focus ? t("subject_overview_title", "Studying {focus} in {country} as a student from {home}") : t("overview_title", "Studying in {country} as a student from {home}"),
      children: (
        <>
          {/* Change the home country: opens this same page for that country. */}
          <div style={{ marginBottom: 24, maxWidth: 520 }}>
            <p className="muted small" style={{ marginBottom: 8 }}>{t0("change_home", "Showing details for students from {home}. Not from {home}? Pick your home country:")}</p>
            <HomeCountryPicker
              placeholder={t0("change_home_placeholder", "Search your home country")}
              focus={label}
              destination={country.slug}
              scoped={!!focus}
              subject={focus?.subject.slug}
              spec={focus?.spec?.slug}
              level={focus?.level?.slug}
              current={home.slug}
              countries={countries.filter((c) => c.slug !== country.slug).map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
            />
          </div>
          <div className="rich-panel" {...(page?.override_ids?.overview ? itemEdit("international_student", page.override_ids.overview, ["overview"]) : {})}>
            {page?.overview ? <RichText html={page.overview} /> : <p>
              {focus
                ? t("subject_overview_text", "Planning to study {focus} in {country} from {home}? This page lists what you need, in the order you will need it: whether you are eligible, the exams to take, how to apply, the student visa, what it costs and the scholarships open to you.")
                : t("overview_text", "Planning to study in {country} from {home}? This page lists what you need, in the order you will need it: whether you are eligible, the exams to take, how to apply, the student visa, what it costs and the scholarships open to you.")}
            </p>}
          </div>
          <div className="mt-6">
            <Note>{t("overview_note", "Requirements for students from {home} can differ from other countries. Always confirm the latest rules on the official {country} sites before you apply.")}</Note>
          </div>
        </>
      ),
    },
    ...blocks.flatMap((b) => {
      const list = itemsFor(b.id);
      const children =
        list.length === 0 ? (
          <Note>{t("empty", "Nothing listed here yet for {country}. Talk to an expert and we will find the latest details for you.")}</Note>
        ) : b.id === "universities" ? (
          <UniversityCards items={list.map(toUniversity)} country={country.name} countryCode={country.country_code} />
        ) : (
          <CountryItems items={list} sponsored={text(content, "labels", "sponsored", "Sponsored")} from={country.slug} asTable={b.id === "costs"} home={b.id === "subjects" ? home.slug : undefined} edit={editFor(b.id)} />
        );
      const item = {
        id: b.id as string,
        title: pageTitle[b.id as string] || t(focus ? `${b.id}_subject_title` : `${b.id}_title`, focus ? b.subjectTitle ?? b.title : b.title),
        intro: t(`${b.id}_intro`, "") || undefined,
        children: b.id === "visa" ? <VisaSummary country={country} home={home} fallback={children} /> : children,
        viewAll: b.id === "subjects" ? `${base}/international-students/${home.slug}/subjects` : undefined,
      };
      return b.id === "eligibility" && specItem ? [item, specItem] : [item];
    }),
    { id: "faq", title: t("faq_title", "Frequently asked questions"), children: <div {...(page?.override_ids?.faq ? itemEdit("international_student", page.override_ids.faq, ["faq"]) : {})}><Faq items={faq} /></div> },
  ];

  const count = (id: keyof CountrySections) => (itemsFor(id).length > 0 ? String(itemsFor(id).length) : <Ph>NUMBER</Ph>);

  const nav = [
    { id: "overview", label: t("nav_overview", "Overview") },
    ...blocks.flatMap((b) => [
      { id: b.id as string, label: text(content, "nav", b.id, b.nav) },
      ...(b.id === "eligibility" && specItem ? [{ id: "specializations", label: text(content, "nav", "specializations", "Specializations") }] : []),
    ]),
    { id: "faq", label: text(content, "nav", "faq", "FAQ") },
  ];

  return (
    <main>
      {page && <OverrideHint destination={country.name} home={home.name} subject={label} reviewed={page.is_reviewed} overridden={Object.keys(page.override_ids ?? {}).length > 0} />}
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
        title={withHighlight(page
          ? `Study {${label}} in {${country.name}} for students from {${home.name}}`
          : focus
          ? fill(text(content, "from", "subject_title", "Study {focus} in {country} from {home}"), { focus: `{${label}}`, country: `{${country.name}}`, home: `{${home.name}}` })
          : fill(text(content, "from", "title", "Study in {country} from {home}"), { country: `{${country.name}}`, home: `{${home.name}}` }))}
        lead={page?.intro ? page.intro : focus ? t("subject_intro", "Everything a student from {home} needs to know to study {focus} in {country}: eligibility, exams, applications, the student visa, costs and scholarships.") : t("intro", "Everything a student from {home} needs to know to study in {country}: eligibility, exams, applications, the student visa, costs and scholarships.")}
        facts={[
          {
            icon: ShieldCheck,
            label: t("route_label", "Student want to study from"),
            value: (
              <span className="row" style={{ gap: 12, flexWrap: "wrap", alignItems: "center" }}>
                <FlagOnly name={home.name} code={home.country_code} />
                <ArrowRight className="ico" aria-hidden />
                <Link className="fact-link" href={`/study-abroad/${country.slug}`}>
                  <FlagOnly name={country.name} code={country.country_code} />
                </Link>
              </span>
            ),
          },
          { icon: Landmark, label: t("universities_label", "Universities"), value: count("universities") },
          { icon: GraduationCap, label: t("courses_label", "Courses"), value: count("courses") },
          { icon: Award, label: t("scholarships_label", "Scholarships"), value: count("scholarships") },
        ]}
      />
      <SubNav items={nav} />
      <SectionBands items={items} about={country.name} from={country.slug} />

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

// Only the flag, larger than the usual flag + name (the names are in the title right above). The name stays
// available to screen readers and as a tooltip; a country without a flag file falls back to its name.
export function FlagOnly({ name, code }: { name: string; code?: string | null }) {
  const has = code?.trim().length === 2;
  return (
    <span title={name} role="img" aria-label={name} style={{ display: "inline-flex", alignItems: "center" }}>
      {has ? <Flag code={code} w={40} h={29} /> : name}
    </span>
  );
}

import Link from "next/link";
import { ArrowRight, BookOpen, Plane, FileCheck, Globe, Landmark, Layers, MessageCircle, GraduationCap, Award } from "lucide-react";
import CountryItems from "@/components/CountryItems";
import HomeCountryBlock from "@/components/HomeCountryBlock";
import SpecializationGrid from "@/components/SpecializationGrid";
import SubNav from "@/components/SubNav";
import SubjectIcon from "@/components/SubjectIcon";
import RichText from "@/components/RichText";
import { itemEdit } from "@/lib/visual-editing";
import { plainText } from "@/lib/plain-text";
import { FlagName } from "@/components/Flag";
import { codeForName } from "@/lib/flags";
import SectionBands, { type BandItem } from "@/components/SectionBands";
import { AdBlock, CtaBlock, SectionCards } from "@/components/SubjectBlocks";
import {
  LeadBand,
  CareersTable,
  CostTable,
  DataTable,
  DetailHero,
  Faq,
  fieldFaq,
  hrefFor,
  Note,
  NextStepsBand,
  Ph,
  StatCards,
} from "@/components/ui";
import { getCountrySections, getPageContent, getSubjects, getUniversities, text, type CountrySections, type SubjectDetail } from "@/lib/api";
import { UniversityListCard } from "@/components/UniversityCards";
import { subjectHref, type Place } from "@/lib/place";
import { getLevels } from "@/lib/levels";


// "Computer Science & IT" -> "Computer Science" in running text
const shortName = (name: string) => name.replace(" & IT", "").replace(" & Management", "");

// Subject page body, shared by /subjects/[slug] and /study-abroad/[country]/[subject].
// `from` is the country (if any); the text then says "in <country>" instead of "abroad".
export default async function SubjectView({ subject, from }: { subject: SubjectDetail; from: Place | null }) {
  const where = from ? `in ${from.name}` : "abroad";
  const scoped = !!from?.scoped; // /study-abroad/<country>/<subject>: the country's scholarships, and no "where to study" comparison
  const [content, allSubjects, countrySections, uniPage] = await Promise.all([
    getPageContent("subject-detail"), // editable headings, rows in Directus: page_key = "subject-detail"
    getSubjects().catch(() => []), // only used for the "Other subjects" links
    scoped && from ? getCountrySections(from.slug) : Promise.resolve<Partial<CountrySections>>({}),
    // Six universities that offer this subject (largest international community first), inside the country when there is one.
    getUniversities({ subject: subject.slug, country: scoped && from ? from.slug : undefined, sort: "international", page_size: 6 }),
  ]);
  const allUniversitiesHref = `/universities?${new URLSearchParams({ subject: subject.slug, ...(scoped && from ? { country: from.slug } : {}) })}`;
  const scholarships = countrySections.scholarships ?? [];

  const short = shortName(subject.name);
  const copy = {
    overviewTitle: text(content, "overview", "title", "Overview"),
    specsTitle: text(content, "specializations", "title", "Specializations"),
    specsIntro: text(
      content,
      "specializations",
      "intro",
      "Narrow your focus. Each specialization has its own modules, universities and career paths.",
    ),
    levelsTitle: text(content, "study_levels", "title", "Study levels"),
    levelsIntro: text(
      content,
      "study_levels",
      "intro",
      "Choose a level to see entry requirements, programmes and costs.",
    ),
    unisTitle: text(content, "universities", "title", "Universities and programmes"),
    unisIntro: text(
      content,
      "universities",
      "intro",
      "A sample of programmes listed on Universta. Use filters on the courses page to see them all.",
    ),
    destTitle: text(content, "destinations", "title", `Where to study ${short}`),
    destIntro: text(
      content,
      "destinations",
      "intro",
      "Costs are typical yearly ranges. Check each university for exact fees.",
    ),
    careersTitle: text(content, "careers", "title", "Careers and salaries"),
    careersIntro: text(
      content,
      "careers",
      "intro",
      "Roles graduates commonly move into. Salaries vary a lot by country and experience.",
    ),
    faqTitle: text(content, "faq", "title", "Frequently asked questions"),
    industriesTitle: text(content, "industries", "title", "Industries and sectors"),
    industriesIntro: text(content, "industries", "intro", `Where ${short} skills are used.`),
    companiesTitle: text(content, "companies", "title", "Companies and employers"),
    companiesIntro: text(content, "companies", "intro", `Organisations connected with ${short}.`),
    coursesTitle: text(content, "courses", "title", "Popular courses"),
    coursesIntro: text(content, "courses", "intro", `Courses you can explore in ${short}.`),
  };

  const levels = getLevels(subject.study_levels); // Undergraduate / Postgraduate naming + MBA and PGDM
  const hasSpecs = subject.specializations.length > 0;
  const hasLevels = levels.length > 0; // also inside a country: the level pages then show that country's own content
  const about = subject.about?.body ? subject.about : null;
  const why = subject.why?.body ? subject.why : null;
  const ad = subject.advertisement ?? null;
  const cta = subject.cta ?? null;
  const industries = subject.industries ?? [];
  const companies = subject.companies ?? [];
  const courses = subject.courses ?? [];
  const universities = subject.universities ?? [];
  const destinations = subject.destinations ?? [];
  const lead = { subjects: allSubjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })), subject: subject.name };

  const tabs = [
    { id: "overview", label: copy.overviewTitle, show: true },
    { id: "specializations", label: copy.specsTitle, show: hasSpecs },
    { id: "why", label: "Why study", show: !!why },
    { id: "industries", label: "Industries", show: industries.length > 0 },
    { id: "companies", label: "Companies", show: companies.length > 0 },
    { id: "study-levels", label: copy.levelsTitle, show: hasLevels },
    { id: "courses", label: "Courses", show: courses.length > 0 },
    { id: "universities", label: "Universities", show: true },
    { id: "scholarships", label: "Scholarships", show: true },
    { id: "destinations", label: "Where to study", show: !scoped },
    { id: "careers", label: "Careers", show: true },
    { id: "faq", label: "FAQ", show: true },
  ].filter((t) => t.show);

  const items: BandItem[] = [
    {
      id: "overview",
      title: about?.title ?? copy.overviewTitle,
      children: (
        <>
          <div className="body-copy" {...(about ? itemEdit("subject_sections", about.id, ["title", "subtitle", "body"]) : {})}>
            {about ? (
              <RichText html={about.body} />
            ) : (
              <>
                <p>{plainText(subject.description) || `Explore studying ${subject.name} ${where}.`}</p>
                <p className="muted">
                  Studying {short} {where} gives you access to specialist teaching, industry links and a global network. Below
                  you’ll find the {scoped ? "specializations and study levels you can choose, the universities that offer them, the scholarships available" : "levels you can study, the universities that offer it, what it costs in each country"}, and where
                  it can take your career.
                </p>
              </>
            )}
          </div>
          <StatCards inCountry={scoped} />
        </>
      ),
    },
    ...(hasSpecs
      ? [
          {
            id: "specializations",
            title: copy.specsTitle,
            intro: copy.specsIntro,
            children: (
              <SpecializationGrid
                items={subject.specializations.map((sp) => ({
                  id: sp.id,
                  name: sp.name,
                  description: sp.description ? plainText(sp.description) : undefined,
                  href: subjectHref(`${subject.slug}/${sp.slug}`, from),
                }))}
              />
            ),
          },
        ]
      : []),
    ...(why
      ? [
          {
            id: "why",
            title: why.title,
            children: (
              <div className="rich-panel" {...itemEdit("subject_sections", why.id, ["title", "subtitle", "body"])}>
                <RichText html={why.body} />
              </div>
            ),
          },
        ]
      : []),
    ...(industries.length > 0 ? [{ id: "industries", title: copy.industriesTitle, intro: copy.industriesIntro, children: <SectionCards items={industries} /> }] : []),
    ...(companies.length > 0 ? [{ id: "companies", title: copy.companiesTitle, intro: copy.companiesIntro, children: <SectionCards items={companies} /> }] : []),
    ...(hasLevels
      ? [
          {
            id: "study-levels",
            title: copy.levelsTitle,
            intro: copy.levelsIntro,
            children: (
              <div className="grid g-4">
                {levels.map((lvl) => (
                  <Link className="card" href={subjectHref(`${subject.slug}/${lvl.slug}`, from)} key={lvl.id}>
                    {lvl.duration && <span className="tag">{lvl.duration}</span>}
                    <h3 className="card-title mt-4">
                      {lvl.name} in {short}
                    </h3>
                    {lvl.description && <p className="muted small mt-2">{plainText(lvl.description)}</p>}
                    <span className="link-arrow mt-4">
                      See {lvl.name} options
                      <ArrowRight className="ico" aria-hidden />
                    </span>
                  </Link>
                ))}
              </div>
            ),
          },
        ]
      : []),
    ...(courses.length > 0 ? [{ id: "courses", title: copy.coursesTitle, intro: copy.coursesIntro, children: <SectionCards items={courses} linkLabel="View course" /> }] : []),
    {
      id: "universities",
      title: copy.unisTitle,
      intro: copy.unisIntro,
      children: (
        <>
          {uniPage.items.length > 0 ? (
            <div className="grid g-3">
              {uniPage.items.map((u) => (
                <UniversityListCard key={u.id} u={u} />
              ))}
            </div>
          ) : universities.length > 0 ? (
            <SectionCards items={universities} linkLabel="Visit university" />
          ) : (
            <Note>No programmes listed yet for this field.</Note>
          )}
        </>
      ),
      viewAll: allUniversitiesHref, // the section's own "View all" link opens /universities filtered to this subject
      extra: (ad || cta) && (
        <>
          {ad && <AdBlock item={ad} />}
          {cta && <CtaBlock item={cta} />}
        </>
      ),
    },
    ...(scoped && from
      ? [
          {
            id: "scholarships",
            title: text(content, "scholarships", "title", `${short} scholarships in ${from.name}`),
            intro: text(content, "scholarships", "intro", "Funding open to international students."),
            children: (
              <>
                {scholarships.length > 0 ? (
                  <CountryItems items={scholarships} sponsored="Sponsored" from={from.slug} />
                ) : (
                  <Note>No scholarships listed yet for {from.name}. Talk to an expert and we will find the latest options for you.</Note>
                )}
                <HomeCountryBlock variant="banner" field={short} subject={subject.slug} destination={from.slug} />
              </>
            ),
          },
        ]
      : []),
    // /subjects/<slug> (no country chosen): scholarships for this field. The API has no subject-level scholarships yet,
    // so until it returns `subject.scholarships` the rows are placeholders (see DUMMY_DATA_LOG.md).
    ...(scoped
      ? []
      : [
          {
            id: "scholarships",
            title: text(content, "scholarships", "title_general", `${short} scholarships`),
            intro: text(content, "scholarships", "intro_general", "Funding open to international students who study this field abroad."),
            children:
              (subject.scholarships ?? []).length > 0 ? (
                <SectionCards items={subject.scholarships ?? []} linkLabel="View scholarship" />
              ) : (
                <DataTable
                  head={["Scholarship", "Where", "Amount", "Who can apply", "Deadline"]}
                  rows={[1, 2, 3].map((n) => [
                    <Ph key="a">SCHOLARSHIP {n}</Ph>,
                    <Ph key="b">COUNTRY</Ph>,
                    <Ph key="c">AMOUNT</Ph>,
                    <Ph key="d">ELIGIBILITY</Ph>,
                    <Ph key="e">DEADLINE</Ph>,
                  ])}
                />
              ),
          },
        ]),
    // Inside one country the "where to study" comparison is meaningless: the visitor has already chosen.
    ...(scoped ? [] : [{
      id: "destinations",
      title: copy.destTitle,
      intro: copy.destIntro,
      children: (
        <>
          {destinations.length > 0 && (
            <div style={{ marginBottom: 24 }}>
              {/* Country name only; link to each country page once those pages exist. */}
              <div className="grid g-4">
                {destinations.map((d) => (
                  <div className="card" key={d.id}>
                    <div className="row between">
                      <h3 className="card-title"><FlagName name={d.title} code={codeForName(d.title)} w={28} h={20} /></h3>
                      <ArrowRight className="ico" aria-hidden />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
          <CostTable lastCol="post-study" />
          <HomeCountryBlock variant="banner" field={short} subject={subject.slug} />
        </>
      ),
    }]),
    { id: "careers", title: copy.careersTitle, intro: copy.careersIntro, children: <CareersTable /> },
    { id: "faq", title: copy.faqTitle, children: <Faq items={fieldFaq(short)} /> },
  ];

  return (
    <main>
      <DetailHero
        destination={from?.name}
        crumbs={[
          { label: "Home", href: "/" },
          ...(from?.scoped ? [{ label: from.name, href: `/study-abroad/${from.slug}` }] : []),
          { label: "Subjects", href: subjectHref("", from) },
          { label: subject.name },
        ]}
        tile={<SubjectIcon name={subject.icon_key} slug={subject.slug} size="lg" />}
        title={
          <>
            Study <span className="hl">{subject.name}</span> {from ? <>in <span className="hl">{from.name}</span></> : where}
          </>
        }
        lead={
          plainText(subject.description) ||
          `Explore ${subject.name} ${from ? `in ${from.name}` : "abroad"}: the specializations on offer, study levels, top universities and courses, costs and the careers it leads to. Compare your options and shortlist what fits you.`
        }
        facts={[
          scoped
            ? { icon: Award, label: "Scholarships", value: <Ph>NUMBER</Ph> }
            : { icon: Layers, label: "Levels", value: `${levels.length} levels` },
          { icon: BookOpen, label: "Specializations", value: subject.specializations.length },
          { icon: Landmark, label: "Universities", value: <Ph>NUMBER</Ph> },
          { icon: GraduationCap, label: "Courses", value: <Ph>NUMBER</Ph> },
        ]}
      />
      <SubNav items={tabs.map((t) => ({ id: t.id, label: t.label }))} />

      <SectionBands items={items} about={short} />

      <NextStepsBand
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${short} students`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          scoped
            ? { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" }
            : { icon: Globe, title: "Compare countries", desc: "Costs, intakes, work rights", key: "study-abroad" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={short} lead={lead} />
    </main>
  );
}

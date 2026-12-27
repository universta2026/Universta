// One study-level page (e.g. "Postgraduate in Data Science"), shared by
// /subjects/[slug]/[level] and /subjects/[slug]/[specialization]/[level].
import type { ReactNode } from "react";
import { ArrowRight, Briefcase, Calendar, Clock, FileCheck, GraduationCap, Landmark, Plane, Presentation, Wallet } from "lucide-react";
import Link from "next/link";
import RichText from "@/components/shared/RichText";
import { blockEdit } from "@/lib/visual-editing";
import { plainText } from "@/lib/plain-text";
import type { LevelPageSections, Specialization, StudyLevel } from "@/lib/api";
import { getCountrySections } from "@/lib/api";
import CountryItems from "@/components/shared/CountryItems";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import { AdBlock, CtaBlock, SectionCards } from "./SubjectBlocks";
import { inlineLevel, levelKindOf, type LevelKind } from "@/lib/levels";
import type { LeadContext } from "@/components/leads/LeadForm";
import { subjectHref, type Place } from "@/lib/place";
import HomeCountryBlock from "@/components/international/HomeCountryBlock";
import SubjectIcon from "@/components/shared/SubjectIcon";
import SubNav from "@/components/shared/SubNav";
import { LeadBand, CostTable, DetailHero, Faq, hrefFor, Note, NextStepsBand, Ph, Ticks } from "@/components/shared/ui";
import { coursesSecond } from "@/lib/section-order";

const entryLabel: Record<LevelKind, ReactNode> = {
  foundation: "School",
  diploma: "School",
  undergraduate: "School",
  postgraduate: "Undergraduate degree",
  mba: "Undergraduate degree",
  pgdm: "Undergraduate degree",
  phd: "Postgraduate degree",
  other: <Ph>ENTRY</Ph>,
};

function requirements(kind: LevelKind): ReactNode[] {
  const ielts = (
    <>
      English test - IELTS <Ph>SCORE</Ph> or equivalent
    </>
  );
  if (kind === "undergraduate" || kind === "foundation" || kind === "diploma")
    return ["Secondary school certificate with the required grades", ielts, "Personal statement", "Reference letter from a teacher", "SAT/ACT for some US universities"];
  if (kind === "postgraduate")
    return [
      "Undergraduate degree in a related subject (some programmes accept career changers)",
      <>
        Minimum grade - usually <Ph>GRADE</Ph> or equivalent
      </>,
      ielts,
      "Statement of purpose (SOP) and CV",
      "Two references; GRE/GMAT for some programmes",
    ];
  if (kind === "mba")
    return [
      "Undergraduate degree in any subject",
      "Work experience - most programmes expect a few years (some accept less)",
      "GMAT or GRE score for many programmes (some waive it)",
      ielts,
      "Essays, CV, references and often an interview",
    ];
  if (kind === "pgdm")
    return [
      "Undergraduate degree in any subject",
      "Entrance test such as CAT, XAT or GMAT - varies by institute",
      "Group discussion and personal interview at many institutes",
      ielts,
      "Statement of purpose and CV",
    ];
  if (kind === "phd")
    return [
      "Postgraduate degree (or an outstanding undergraduate degree in some countries)",
      "Research proposal",
      "A supervisor who agrees to take you on",
      ielts,
      "Academic references and writing sample",
    ];
  return ["Previous qualification at the right level", ielts, "Personal statement"];
}

export default async function LevelPageView({
  crumbs,
  fieldName,
  level,
  iconKey,
  lead,
  sections = {},
  specializations = [],
  subjectSlug,
  specSlug,
  allLevels = [],
  place,
}: {
  crumbs: { label: string; href?: string }[]; // full trail, ending with the level
  fieldName: string; // e.g. "Data Science"
  level: StudyLevel;
  iconKey: string | null; // the subject's icon, shown next to the title
  lead: LeadContext;
  sections?: LevelPageSections; // CMS blocks (subject_sections rows for this subject + level)
  specializations?: Specialization[]; // subject-level page only: linked as "<specialization> + this level"
  subjectSlug?: string;
  specSlug?: string; // specialization-level page only: enables the "levels to study" block
  allLevels?: StudyLevel[]; // the subject's levels, linked as "<this specialization> + that level"
  place?: Place | null; // country the visitor came from; text says "in <country>" instead of "abroad"
}) {
  const where = place ? `in ${place.name}` : "abroad";
  const scoped = !!place?.scoped; // inside one country: no cross-country comparison sections
  const scholarships = scoped && place ? ((await getCountrySections(place.slug).catch(() => null))?.scholarships ?? []) : [];
  const kind = levelKindOf(level);
  const duration = level.duration ?? undefined;
  const lvl = inlineLevel(level.name);

  const about = sections.about?.body ? sections.about : null;
  const why = sections.why?.body ? sections.why : null;
  const industries = sections.industries ?? [];
  const companies = sections.companies ?? [];
  const courses = sections.courses ?? [];
  const destinations = sections.destinations ?? [];
  const universities = sections.universities ?? [];
  const ad = sections.advertisement ?? null;
  const cta = sections.cta ?? null;
  const hasSpecs = !!subjectSlug && specializations.length > 0;
  const hasProgrammes = courses.length > 0 || universities.length > 0;

  const items: BandItem[] = [
    {
      id: "overview",
      title: `About study ${level.name} in ${fieldName}`,
      children: (
        <div className="body-copy" {...(about ? blockEdit(about, "subject_sections", ["title", "subtitle", "body"]) : {})}>
          {about ? (
            <RichText html={about.body} />
          ) : (
            <>
              <p>
                {level.name} study in {fieldName}
                {duration ? ` usually takes ${duration}.` : "."} {plainText(level.description)}
              </p>
              <p className="muted">
                Below are programmes listed on Universta, what you need to apply, what it costs in each country and the
                scholarships open to {lvl} students.
              </p>
            </>
          )}
        </div>
      ),
    },
    ...(hasSpecs
      ? [
          {
            id: "specializations",
            title: `${level.name} specializations`,
            intro: `Pick a specialization to see ${lvl} options for it.`,
            children: (
              <div className="grid g-3">
                {specializations.map((sp, i) => (
                  <Link className="card info-card is-link" href={subjectHref(`${subjectSlug}/${sp.slug}/${level.slug}`, place)} key={sp.id}>
                    <span className="info-no">{String(i + 1).padStart(2, "0")}</span>
                    <div className="row between">
                      <h3 className="card-title">{sp.name}</h3>
                      <ArrowRight className="ico" aria-hidden />
                    </div>
                    {sp.description && <p className="muted small mt-2">{plainText(sp.description)}</p>}
                  </Link>
                ))}
              </div>
            ),
          },
        ]
      : []),
    ...(why ? [{ id: "why", title: `Why study ${level.name} in ${fieldName}`, children: <div className="rich-panel" {...blockEdit(why, "subject_sections", ["title", "subtitle", "body"])}><RichText html={why.body} /></div> }] : []),
    ...(industries.length > 0 ? [{ id: "industries", title: `Popular industries for ${lvl} in ${fieldName}`, children: <SectionCards items={industries} /> }] : []),
    ...(companies.length > 0 ? [{ id: "companies", title: `Popular companies for ${lvl} in ${fieldName}`, children: <SectionCards items={companies} /> }] : []),
    ...(courses.length > 0 ? [{ id: "courses", title: `Recommended ${lvl} courses in ${fieldName}`, children: <SectionCards items={courses} linkLabel="View course" /> }] : []),
    ...(!scoped && destinations.length > 0 ? [{ id: "destinations", title: `Recommended destinations to study ${lvl} ${fieldName}`, children: <SectionCards items={destinations} linkLabel="Learn more" flags /> }] : []),
    ...(universities.length > 0 ? [{ id: "universities", title: `Recommended universities for ${lvl} in ${fieldName}`, children: <SectionCards items={universities} linkLabel="Visit university" /> }] : []),
    ...(!hasProgrammes
      ? [
          {
            id: "programmes",
            title: `${level.name} programmes`,
            intro: "Programmes listed on Universta appear here. Fees are per year unless stated.",
            children: (
              <>
                <Note>No programmes listed yet for this field.</Note>
                <div className="mt-6">
                  <a className="btn-flow" href={hrefFor("courses")}>
                    See all {fieldName} programmes
                  </a>
                </div>
              </>
            ),
          },
        ]
      : []),
    {
      id: "requirements",
      title: "Entry requirements",
      intro: "Typical requirements. Every university sets its own - always check the course page.",
      children: (
        <>
          <Ticks items={requirements(kind)} />
          <div className="mt-6">
            <Note>
              Explaining jargon: an <strong>SOP</strong> (statement of purpose) is a short essay on why you want this course.
              Your SOP is your story, not a CV.
            </Note>
          </div>
        </>
      ),
      extra: (ad || cta) && (
        <>
          {ad && <AdBlock item={ad} />}
          {cta && <CtaBlock item={cta} />}
        </>
      ),
    },
    ...(scoped
      ? []
      : [
          {
            id: "costs",
            title: "Costs by country",
            intro: `Yearly tuition and living costs for ${lvl} study in ${fieldName}.`,
            children: (
              <>
                <CostTable lastCol="duration" />
                {subjectSlug && <HomeCountryBlock variant="banner" field={fieldName} subject={subjectSlug} spec={specSlug} level={level.slug} />}
              </>
            ),
          },
        ]),
    {
      id: "scholarships",
      title: scoped && place ? `Scholarships for ${lvl} students in ${place.name}` : `Scholarships for ${lvl} students`,
      children: (
        <>
          {scoped && scholarships.length > 0 ? (
            <CountryItems items={scholarships} sponsored="Sponsored" from={place!.slug} />
          ) : (
            <Note>{scoped && place ? `No scholarships listed yet for ${place.name}. Talk to an expert and we will find the latest options for you.` : "Scholarships for this level will appear here."}</Note>
          )}
          {/* Inside a country there is no costs block to hold the international-student link, so it sits here. */}
          {scoped && subjectSlug && <HomeCountryBlock variant="banner" field={fieldName} subject={subjectSlug} spec={specSlug} level={level.slug} destination={place!.slug} />}
        </>
      ),
    },
    ...(scoped ? [] : [{
      id: "careers",
      title: "Where it can take you",
      children: (
        <div className="tags">
          {[1, 2, 3, 4].map((n) => (
            <span key={n} className="tag tag-cloud" style={{ height: 34, fontSize: 14 }}>
              <Briefcase className="ico ico-sm" aria-hidden />
              <Ph>ROLE</Ph>
            </span>
          ))}
        </div>
      ),
    }]),
    {
      id: "faq",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            {
              q: `How long does ${lvl} study in ${fieldName} take?`,
              a: duration
                ? scoped
                  ? `Usually ${duration}. Length can differ by university - check each programme page.`
                  : `Usually ${duration}. Length can differ by country - in the UK many postgraduate degrees take one year; in the US and Canada they often take two.`
                : "Length differs by country and university - check each programme page.",
            },
            {
              q: "When should I apply?",
              a: "Applications for the September intake usually open 9–12 months ahead. Start with a shortlist of five universities.",
            },
            {
              q: "Can I get a scholarship?",
              a: `Yes - government, university and private scholarships exist for ${lvl} students. Many close 6–12 months before the course starts.`,
            },
          ]}
        />
      ),
    },
  ];

  return (
    <main>
      <DetailHero
        destination={place?.name}
        crumbs={crumbs}
        tile={<SubjectIcon name={iconKey} slug={subjectSlug} size="lg" />}
        title={
          <>
            Study <span className="hl">{level.name}</span> in <span className="hl">{fieldName}</span> {place ? <>in <span className="hl">{place.name}</span></> : where}
          </>
        }
        lead={`Compare ${level.name} programmes in ${fieldName} ${place ? `in ${place.name}` : "across countries"} - entry requirements, costs, intakes and scholarships in one place.`}
        facts={[
          { icon: Clock, label: "Duration", value: duration ?? <Ph>DURATION</Ph> },
          { icon: GraduationCap, label: "Entry", value: entryLabel[kind] },
          {
            icon: FileCheck,
            label: "English test",
            value: (
              <>
                IELTS <Ph>SCORE</Ph>+
              </>
            ),
          },
          {
            icon: Wallet,
            label: "Universities",
            value: (
              <>
                <Ph>NUMBER</Ph>
              </>
            ),
          },
          { icon: Calendar, label: "Main intakes", value: "Sep · Jan" },
        ]}
      />
      <SubNav
        items={coursesSecond([
          { id: "overview", label: "Overview", show: true },
          { id: "specializations", label: "Specializations", show: hasSpecs },
          { id: "why", label: "Why this level", show: !!why },
          { id: "industries", label: "Industries", show: industries.length > 0 },
          { id: "companies", label: "Companies", show: companies.length > 0 },
          { id: "courses", label: "Courses", show: courses.length > 0 },
          { id: "destinations", label: "Where to study", show: !scoped && destinations.length > 0 },
          { id: "universities", label: "Universities", show: universities.length > 0 },
          { id: "programmes", label: "Programmes", show: !hasProgrammes },
          { id: "requirements", label: "Entry requirements", show: true },
          { id: "costs", label: "Costs", show: !scoped },
          { id: "scholarships", label: "Scholarships", show: true },
          { id: "careers", label: "Careers", show: !scoped },
          { id: "faq", label: "FAQ", show: true },
        ].filter((t) => t.show))}
      />
      <SectionBands items={coursesSecond(items)} about={fieldName} />

      <NextStepsBand
        items={[
          { icon: Landmark, title: "Compare universities", desc: "Fees, rankings, intakes", key: "universities" },
          { icon: FileCheck, title: "Book your test", desc: "Find the score you need", key: "exams" },
          { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
          { icon: Presentation, title: "Coaching", desc: "Prep for IELTS, GRE, GMAT", key: "coaching" },
        ]}
      />
      <LeadBand about={`${level.name} in ${fieldName}`} lead={lead} />
    </main>
  );
}

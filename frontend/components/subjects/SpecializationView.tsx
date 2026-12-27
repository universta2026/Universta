// Specialization page body. Used by /subjects/[slug]/[specialization] (see that route).
import Link from "next/link";
import { ArrowRight, Award, BookOpen, Plane, FileCheck, Globe, Landmark, Layers, MessageCircle, GraduationCap } from "lucide-react";
import RichText from "@/components/shared/RichText";
import { blockEdit } from "@/lib/visual-editing";
import { plainText } from "@/lib/plain-text";
import type { LevelPageSections, Specialization, StudyLevel, SubjectDetail } from "@/lib/api";
import type { LeadContext } from "@/components/leads/LeadForm";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import { AdBlock, CtaBlock, SectionCards } from "./SubjectBlocks";
import HomeCountryBlock from "@/components/international/HomeCountryBlock";
import SubNav from "@/components/shared/SubNav";
import SubjectIcon from "@/components/shared/SubjectIcon";
import { subjectHref, type Place } from "@/lib/place";
import { coursesSecond } from "@/lib/section-order";
import {
  LeadBand,
  CareersTable,
  CostTable,
  DetailHero,
  Faq,
  fieldFaq,
  hrefFor,
  Note,
  NextStepsBand,
  Ph,
  StatCards,
} from "@/components/shared/ui";

export default function SpecializationView({
  subject,
  spec,
  place,
  levels,
  lead,
  sections = {},
}: {
  subject: SubjectDetail;
  spec: Specialization;
  place?: Place | null; // country the visitor came from; text says "in <country>" instead of "abroad"
  levels: StudyLevel[];
  lead: LeadContext;
  sections?: LevelPageSections; // CMS blocks (subject_sections rows for this specialization)
}) {
  const where = place ? `in ${place.name}` : "abroad";
  const scoped = !!place?.scoped; // inside one country: no cross-country comparison sections
  const about = sections.about?.body ? sections.about : null;
  const why = sections.why?.body ? sections.why : null;
  const industries = sections.industries ?? [];
  const companies = sections.companies ?? [];
  const courses = sections.courses ?? [];
  const destinations = sections.destinations ?? [];
  const universities = sections.universities ?? [];
  const ad = sections.advertisement ?? null;
  const cta = sections.cta ?? null;

  const intro =
    plainText(spec.description) ||
    `A focused path within ${subject.name}. See what you’ll study, where to study it and the careers it leads to.`;

  const items: BandItem[] = [
    {
      id: "overview",
      title: about?.title ?? "Overview",
      children: (
        <>
          <div className="body-copy" {...(about ? blockEdit(about, "subject_sections", ["title", "subtitle", "body"]) : {})}>
            {about ? (
              <RichText html={about.body} />
            ) : (
              <>
                <p>{intro}</p>
                <p className="muted">
                  Studying {spec.name} {where} gives you access to specialist teaching, industry links and a global network.
                  Below you’ll find the levels you can study, the universities that offer it{scoped ? "" : ", what it costs in each country"},
                  and where it can take your career.
                </p>
              </>
            )}
          </div>
          <StatCards inCountry={scoped} />
        </>
      ),
    },
    ...(why ? [{ id: "why", title: why.title, children: <div className="rich-panel" {...blockEdit(why, "subject_sections", ["title", "subtitle", "body"])}><RichText html={why.body} /></div> }] : []),
    ...(industries.length > 0 ? [{ id: "industries", title: `Popular industries for ${spec.name}`, children: <SectionCards items={industries} /> }] : []),
    ...(companies.length > 0 ? [{ id: "companies", title: `Popular companies for ${spec.name}`, children: <SectionCards items={companies} /> }] : []),
    ...(levels.length > 0
      ? [
          {
            id: "levels",
            title: "Study levels",
            intro: "Choose a level to see entry requirements, programmes and costs.",
            children: (
              <div className="grid g-4">
                {levels.map((lvl) => (
                  <Link className="card" href={subjectHref(`${subject.slug}/${spec.slug}/${lvl.slug}`, place)} key={lvl.id}>
                    {lvl.duration && <span className="tag">{lvl.duration}</span>}
                    <h3 className="card-title mt-4">
                      {lvl.name} in {spec.name}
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
    ...(courses.length > 0 ? [{ id: "courses", title: `Recommended courses in ${spec.name}`, children: <SectionCards items={courses} linkLabel="View course" /> }] : []),
    ...(scoped ? [] : [{
      id: "destinations",
      title: `Recommended destinations to study ${spec.name}`,
      intro: "Costs are typical yearly ranges. Check each university for exact fees.",
      children: (
        <>
          {destinations.length > 0 && (
            <div style={{ marginBottom: 24 }}>
              <SectionCards items={destinations} linkLabel="Learn more" flags />
            </div>
          )}
          <CostTable lastCol="post-study" />
          <HomeCountryBlock variant="banner" field={spec.name} subject={subject.slug} spec={spec.slug} />
        </>
      ),
      extra: (ad || cta) && (
        <>
          {ad && <AdBlock item={ad} />}
          {cta && <CtaBlock item={cta} />}
        </>
      ),
    }]),
    {
      id: "universities",
      title: `Recommended universities for ${spec.name}`,
      intro: "A sample of programmes listed on Universta. Use filters on the courses page to see them all.",
      children: (
        <>
          {universities.length > 0 ? (
            <SectionCards items={universities} linkLabel="Visit university" />
          ) : (
            <Note>No programmes listed yet for this field.</Note>
          )}
          <div className="mt-6">
            <a className="btn btn-outline" href={hrefFor("universities")}>
              Browse all universities
            </a>
          </div>
          {/* Inside a country the international-student link has no destinations block to live in, so it sits here. */}
          {scoped && <HomeCountryBlock variant="banner" field={spec.name} subject={subject.slug} spec={spec.slug} destination={place!.slug} />}
        </>
      ),
      extra: scoped && (ad || cta) && (
        <>
          {ad && <AdBlock item={ad} />}
          {cta && <CtaBlock item={cta} />}
        </>
      ),
    },
    ...(scoped ? [] : [{
      id: "learn",
      title: "What you’ll study",
      intro: "Typical modules. Exact content varies by university - check each course page.",
      children: (
        <div className="grid g-4">
          {[1, 2, 3, 4].map((n) => (
            <div className="card card-flat row" style={{ padding: "16px 20px" }} key={n}>
              <span className="tag tag-blue">0{n}</span>
              <span style={{ fontWeight: 600 }}>
                <Ph>MODULE</Ph>
              </span>
            </div>
          ))}
        </div>
      ),
    }]),
    {
      id: "careers",
      title: "Careers and salaries",
      intro: "Roles graduates commonly move into. Salaries vary a lot by country and experience.",
      children: <CareersTable />,
    },
    { id: "faq", title: "Frequently asked questions", children: <Faq items={fieldFaq(spec.name)} /> },
  ];

  return (
    <main>
      <DetailHero
        destination={place?.name}
        crumbs={[
          { label: "Home", href: "/" },
          ...(place?.scoped ? [{ label: place.name, href: `/study-abroad/${place.slug}` }] : []),
          { label: "Subjects", href: subjectHref("", place) },
          { label: subject.name, href: subjectHref(subject.slug, place) },
          { label: spec.name },
        ]}
        tile={<SubjectIcon name={subject.icon_key} slug={subject.slug} size="lg" />}
        title={
          <>
            Study <span className="hl">{spec.name}</span> {place ? <>in <span className="hl">{place.name}</span></> : where}
          </>
        }
        lead={intro}
        facts={[
          { icon: Layers, label: "Levels", value: levels.length > 0 ? `${levels.length} levels` : <Ph>N</Ph> },
          { icon: BookOpen, label: "Subject", value: <Link className="fact-link" href={subjectHref(`${subject.slug}`, place)}>{subject.name}</Link> },
          { icon: Landmark, label: "Universities", value: <Ph>NUMBER</Ph> },
          { icon: GraduationCap, label: "Courses", value: <Ph>NUMBER</Ph> },
        ]}
      />
      <SubNav
        items={coursesSecond([
          { id: "overview", label: "Overview", show: true },
          { id: "why", label: "Why study", show: !!why },
          { id: "industries", label: "Industries", show: industries.length > 0 },
          { id: "companies", label: "Companies", show: companies.length > 0 },
          { id: "levels", label: "Study levels", show: levels.length > 0 },
          { id: "courses", label: "Courses", show: courses.length > 0 },
          { id: "destinations", label: "Where to study", show: !scoped },
          { id: "universities", label: "Universities", show: true },
          { id: "learn", label: "What you’ll study", show: !scoped },
          { id: "careers", label: "Careers", show: true },
          { id: "faq", label: "FAQ", show: true },
        ].filter((t) => t.show))}
      />

      <SectionBands items={coursesSecond(items)} about={spec.name} />

      <NextStepsBand
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${spec.name} students`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          scoped
            ? { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" }
            : { icon: Globe, title: "Compare countries", desc: "Costs, intakes, work rights", key: "study-abroad" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={spec.name} lead={lead} />
    </main>
  );
}

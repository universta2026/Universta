import type { Metadata } from "next";
import { courseHref } from "@/lib/course-link";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowRight, Award, BookOpen, Building2, Calendar, GraduationCap, Globe, Layers, MessageCircle } from "lucide-react";
import { CountryTile } from "@/components/PlaceTile";
import RichText from "@/components/RichText";
import SectionBands, { type BandItem } from "@/components/SectionBands";
import SpecializationGrid from "@/components/SpecializationGrid";
import SubjectIcon from "@/components/SubjectIcon";
import SubNav from "@/components/SubNav";
import { focusName, type Focus } from "@/components/StudyAbroadFromView";
import { DataTable, DetailHero, Faq, InfoTable, LeadBand, NextStepsBand, Note, Ph, withHighlight } from "@/components/ui";
import { getCourses, getCourseTotals, getStudyLevels, getSubjects } from "@/lib/api";
import { getLevels } from "@/lib/levels";
import { plainText } from "@/lib/plain-text";
import { focusPath, loadUniversityPage, universityCrumbs, uniBase } from "@/lib/university-page";
import { coursesSecond } from "@/lib/section-order";

const shortName = (name: string) => name.replace(" & IT", "").replace(" & Management", "");

export async function universitySubjectMetadata(slug: string, focus: Focus, country?: string): Promise<Metadata> {
  const d = await loadUniversityPage(slug, { country, focus });
  if (!d?.focus) return { title: "Page not found | Universta" };
  return {
    title: `Study ${focusName(d.focus)} at ${d.u.name} | Universta`,
    description: `${focusName(d.focus)} at ${d.u.name}: courses, fees, entry requirements and scholarships.`,
    alternates: { canonical: `${uniBase(d.u.slug, country)}/${focusPath(d.focus)}` },
  };
}

// Body of /universities/<slug>/<subject>[/<specialization>][/<level>] and, with `country`, of
// /study-abroad/<country>/universities/<slug>/<subject>/<specialization or level>[/<level>]:
// one subject (or specialization / level of it) at one university.
// What exists is real (university, subject, specializations, levels). Fees, entry requirements, courses and
// scholarships per university are not collected yet, so they are [BRACKET] placeholders (see DUMMY_DATA_LOG.md).
export default async function UniversitySubjectView({ slug, focus: f, country }: { slug: string; focus: Focus; country?: string }) {
  const d = await loadUniversityPage(slug, { country, focus: f });
  if (!d?.focus) notFound();
  const { u, focus: { subject, spec, level } } = d;
  const levels = getLevels(subject.study_levels);
  const allSubjects = await getSubjects().catch(() => []);
  // The university's real courses for this subject [/ specialization] [/ level], from the courses table.
  const courses = await getCourses({ university_slug: u.slug, subject: subject.slug, specialization: spec?.slug, level: level?.slug, page_size: 12 });
  const short = shortName(subject.name);
  const label = focusName(d.focus);
  const focus = level ? label : spec ? spec.name : short;
  const base = uniBase(u.slug, country);
  const subjectBase = `${base}/${subject.slug}`;
  const flag = u.country_code.length === 2 ? u.country_code : null;
  const about = !spec && !level && subject.about?.body ? subject.about : null;
  const description = plainText(spec?.description ?? level?.description ?? subject.description);
  const showSpecs = !spec && subject.specializations.length > 0;
  const showLevels = !level;

  // Only what this university really has courses in (courses + course_subjects / course_specializations + study level):
  // the subject's own specializations and the study levels (including ones the subject does not list, e.g. Graduate Certificate / Diploma).
  // When nothing is counted (university with no courses loaded) or the API did not answer, the full generic list stays.
  const scope = { university_slug: u.slug, subject: subject.slug };
  const candidateLevels = [...levels, ...(await getStudyLevels()).filter((l) => !levels.some((o) => o.slug === l.slug))];
  const levelTotals = showLevels ? await getCourseTotals(candidateLevels.map((l) => ({ ...scope, specialization: spec?.slug, level: l.slug }))) : [];
  const levelHits = candidateLevels.map((l, i) => ({ l, n: levelTotals[i] ?? null })).filter((x) => x.n === null || x.n > 0);
  const shownLevels = levelTotals.some((n) => n) ? levelHits : candidateLevels.map((l) => ({ l, n: null as number | null }));
  const specTotals = showSpecs ? await getCourseTotals(subject.specializations.map((sp) => ({ ...scope, specialization: sp.slug, level: level?.slug }))) : [];
  const specCount = new Map(subject.specializations.map((sp, i) => [sp.id, specTotals[i] ?? null]));
  const shownSpecs = specTotals.some((n) => n) ? subject.specializations.filter((_, i) => specTotals[i] === null || specTotals[i]! > 0) : subject.specializations;

  const items: BandItem[] = [
    {
      id: "overview",
      title: `${focus} at ${u.name}`,
      children: (
        <div className="body-copy">
          {about ? (
            <RichText html={about.body} />
          ) : (
            <p>{description || `Explore studying ${focus} at ${u.name}: what you can specialize in, the levels on offer, fees, entry requirements and scholarships.`}</p>
          )}
          <p className="muted">
            <Ph>{`DESCRIPTION: what ${focus} looks like at ${u.name}, department strengths, faculty and facilities`}</Ph>
          </p>
        </div>
      ),
    },
    ...(showSpecs
      ? [
          {
            id: "specializations",
            title: "Specializations",
            intro: `Narrow your focus. Each specialization has its own modules and career paths at ${u.name}.`,
            children: (
              <SpecializationGrid
                items={shownSpecs.map((sp) => ({
                  id: sp.id,
                  name: sp.name,
                  description: sp.description ? plainText(sp.description) : undefined,
                  href: `${subjectBase}/${sp.slug}${level ? `/${level.slug}` : ""}`,
                  courses: specCount.get(sp.id),
                }))}
              />
            ),
          },
        ]
      : []),
    ...(showLevels
      ? [
          {
            id: "study-levels",
            title: "Study levels",
            intro: `Choose a level to see the ${short} programmes at ${u.name}.`,
            children: (
              <div className="grid g-4">
                {shownLevels.map(({ l: lvl, n }) => (
                  <Link className="card" href={`${subjectBase}/${spec ? `${spec.slug}/` : ""}${lvl.slug}`} key={lvl.id}>
                    {lvl.duration && <span className="tag">{lvl.duration}</span>}
                    <h3 className="card-title mt-4">{lvl.name} in {short}</h3>
                    {n ? <p className="small mt-2"><strong>{n.toLocaleString("en")}</strong> course{n === 1 ? "" : "s"} at {u.name}</p> : null}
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
    {
      id: "courses",
      title: `${focus} courses`,
      intro: `Programmes at ${u.name}, with duration and fee.`,
      children:
        courses.items.length > 0 ? (
          <>
            <DataTable
              head={["Course", "Level", "Duration", "Intake"]}
              rows={courses.items.map((c) => [
                <Link key={c.id} href={courseHref(c)}>
                  {c.name}
                </Link>,
                c.study_level || "-",
                c.duration ?? "-",
                c.intake.length ? c.intake.join(", ") : "-",
              ])}
            />
            {courses.total > courses.items.length && (
              <div className="band-foot">
                <Link className="btn-flow" href={`/courses?university=${encodeURIComponent(u.name)}`}>
                  View all {courses.total.toLocaleString("en")} courses
                  <ArrowRight className="ico" aria-hidden />
                </Link>
              </div>
            )}
          </>
        ) : (
          <Note>We have not listed {focus} courses for {u.name} yet. Talk to our experts to find the right programme.</Note>
        ),
    },
    {
      id: "fees",
      title: "Fees and living costs",
      children: (
        <>
          <InfoTable
            head={["Fee", "Amount"]}
            rows={[
              [`${focus} tuition / year`, <Ph key="1">FEE</Ph>],
              ["Application fee", <Ph key="2">FEE</Ph>],
              [`Living costs / year${u.city ? ` (${u.city})` : ""}`, <Ph key="3">COST</Ph>],
            ]}
          />
          <p className="small muted mt-4">
            <strong>Disclaimer:</strong> These are average expenses. The actual cost depends on the course, the city, the accommodation and the lifestyle you choose.
          </p>
        </>
      ),
    },
    {
      id: "admission",
      title: "Entry requirements",
      children: (
        <InfoTable
          head={["Requirement", "Details"]}
          rows={[
            ["Academic requirements", <Ph key="1">GRADES / SUBJECTS REQUIRED FOR {focus.toUpperCase()}</Ph>],
            ["English tests accepted", <Ph key="2">IELTS / TOEFL / PTE SCORES</Ph>],
            ["Other tests", <Ph key="3">GRE / GMAT / SAT, IF ANY</Ph>],
            ["Intakes", <Ph key="4">INTAKE MONTHS</Ph>],
            ["Application deadline", <Ph key="5">DEADLINE</Ph>],
          ]}
        />
      ),
    },
    {
      id: "scholarships",
      title: `${short} scholarships at ${u.name}`,
      children: (
        <DataTable
          head={["Scholarship", "Amount", "Who can apply", "Deadline"]}
          rows={[1, 2].map((n) => [<Ph key="a">SCHOLARSHIP {n}</Ph>, <Ph key="b">AMOUNT</Ph>, <Ph key="c">ELIGIBILITY</Ph>, <Ph key="d">DEADLINE</Ph>])}
        />
      ),
    },
    {
      id: "faq",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            { q: `Can I study ${focus} at ${u.name}?`, a: `${u.name} lists ${subject.name} among the subjects it offers. Course availability, level and intake differ, so check the official course page or talk to our experts.` },
            { q: `Can international students apply for ${focus} at ${u.name}?`, a: "Most universities accept international applicants, but entry requirements, English-language scores, deadlines and fees differ by course." },
            { q: `What does ${focus} cost at ${u.name}?`, a: "Tuition depends on the course and your residency status. The fees table above will show the figure for this course once it is published; until then confirm it on the university website." },
            ...(subject.specializations.length > 0 && !spec ? [{ q: `Which ${short} specializations can I choose?`, a: subject.specializations.map((s) => s.name).join(", ") + "." }] : []),
          ]}
        />
      ),
    },
  ];

  const nav = [
    { id: "overview", label: "Overview" },
    ...(showSpecs ? [{ id: "specializations", label: "Specializations" }] : []),
    ...(showLevels ? [{ id: "study-levels", label: "Study levels" }] : []),
    { id: "courses", label: "Courses" },
    { id: "fees", label: "Fees" },
    { id: "admission", label: "Entry requirements" },
    { id: "scholarships", label: "Scholarships" },
    { id: "faq", label: "FAQ" },
  ];

  return (
    <main>
      <DetailHero
        destination={u.country_slug ? u.country_name : undefined}
        crumbs={universityCrumbs(d, !!country).map((c, i, all) => (i === all.length - 1 ? { label: c.label } : c))}
        tile={spec || level ? <CountryTile code={flag} /> : <SubjectIcon name={subject.icon_key} slug={subject.slug} size="lg" />}
        title={withHighlight(`Study {${focus.replace(/[{}]/g, "")}} at {${u.name.replace(/[{}]/g, "")}}`)}
        lead={description || `${focus} at ${u.name}${u.city ? `, ${u.city}` : ""}: courses, fees, entry requirements and scholarships.`}
        facts={[
          { icon: Building2, label: "University", value: u.name },
          { icon: BookOpen, label: "Specializations", value: showSpecs ? shownSpecs.length : subject.specializations.length },
          { icon: Layers, label: "Levels", value: showLevels ? shownLevels.length : levels.length },
          { icon: GraduationCap, label: "Courses", value: courses.total ? String(courses.total) : "-" },
          { icon: Award, label: "Scholarships", value: <Ph>NUMBER</Ph> },
          { icon: Calendar, label: "Next intake", value: <Ph>MONTH</Ph> },
        ]}
      />
      <SubNav items={coursesSecond(nav)} />
      <SectionBands items={coursesSecond(items)} about={`${focus} at ${u.name}`} />

      <NextStepsBand
        eyebrow={false}
        title="Your next step"
        items={[
          { icon: Building2, title: `About ${u.name}`, desc: "Fees, admission, rankings and campus", key: "university", href: `/universities/${u.slug}` },
          { icon: BookOpen, title: `All subjects at ${u.name}`, desc: "See everything you can study here", key: "subjects", href: `/universities/${u.slug}/subjects` },
          { icon: Globe, title: "International students", desc: `What you need to study ${focus} here`, key: "international", href: `${base}/${focusPath(d.focus)}/international-students` },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${focus} at ${u.name}`} lead={{ subjects: allSubjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })), subject: subject.name, ...(spec && { specialization: spec.name }), ...(level && { level: level.name }) }} />
    </main>
  );
}

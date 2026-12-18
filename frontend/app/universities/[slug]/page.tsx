import type { Metadata } from "next";
import { courseHref } from "@/lib/course-link";
import { notFound } from "next/navigation";
import Link from "next/link";
import { ArrowRight, Award, BookOpen, Building2, Calendar, Globe, GraduationCap, Landmark, Medal, Percent, Trophy } from "lucide-react";
import { CountryTile } from "@/components/PlaceTile";
import LocationRoadmap from "@/components/LocationRoadmap";
import SubjectsGrid from "@/components/SubjectsGrid";
import SubNav from "@/components/SubNav";
import { realType } from "@/lib/university-type";
import { onlyOfferedSpecializations } from "@/lib/university-page";
import UniversityLevels from "@/components/UniversityLevels";
import { CtaChip, EligibilityCard, ExpertCard, GuideCard, IntakeStrip } from "@/components/UniversityCtas";
import { UniversityListCard } from "@/components/UniversityCards";
import { Band, DataTable, DetailHero, Faq, InfoTable, LeadBand, NextStepsBand, Note, Ph, Section, Ticks, withHighlight } from "@/components/ui";
import { getCourse, getSubjects, getUniversities, getUniversity, getUniversityCourses, type Subject, type University, type UniversityCourse, getStudyLevels } from "@/lib/api";
import { upcomingIntakes } from "@/components/site-config";
import { withUtm } from "@/lib/utm";
import { coursesSecond } from "@/lib/section-order";

type Props = { params: Promise<{ slug: string }> };

const number = (n: number | null) => (n ? n.toLocaleString("en-US") : null);
const placeOf = (u: University) => [u.city, u.region && u.region !== u.city ? u.region : null, u.country_name].filter(Boolean).join(", ");

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const u = await getUniversity((await params).slug);
  if (!u) return { title: "University not found | Universta" };
  return {
    title: `${u.name}${u.city ? `, ${u.city}` : ""} - ${u.country_name} | Universta`,
    description: `${u.name} in ${placeOf(u)}.${realType(u.institution_type) ? ` ${realType(u.institution_type)}.` : ""} Location, type, students and official website.`,
    alternates: { canonical: `/universities/${u.slug}` },
  };
}

// /universities/<slug> : the page of one university.
// What the dataset has (name, place, type, students, website...) is real. Everything shown as [BRACKETS] is a placeholder for
// data that is not collected yet (description, ranking, fees, courses, admission, scholarships, campus, contact):
// replace each with the real field when it exists and remove its line from DUMMY_DATA_LOG.md.
export default async function UniversityPage({ params }: Props) {
  const u = await getUniversity((await params).slug);
  if (!u) notFound();

  // Other universities in the same city (real data), for the last band.
  const nearby = u.city
    ? (await getUniversities({ city: u.city, country: u.country_slug ?? u.country_code, sort: "students", page_size: 4 + 1 })).items.filter((x) => x.id !== u.id).slice(0, 3)
    : [];

  // Subjects this university offers (university_subjects); each opens /universities/<slug>/<subject>. [] if none or the API fails.
  const linkedSubjects = await getSubjects(undefined, u.slug).catch(() => []);

  // Courses table of this university and the courses matched to each subject (courses + course_subjects). Empty if none or the API fails.
  const uc = await getUniversityCourses(u.slug, 10, 5);
  const levels = await getStudyLevels().catch(() => []); // the course rows carry the level name only; its slug is part of the course address
  // Fee statements of the university (course_fee_text / university_fee_text on its courses, "||"-separated, one audience each).
  const feeSource = uc.courses.find((c) => c.fee);
  const feeDetail = feeSource ? await getCourse(feeSource.id).catch(() => null) : null;
  const feeLines = (() => {
    const texts = (feeDetail?.course_fee_text || feeDetail?.university_fee_text || "").split("||").map((t) => t.trim());
    const aud = (feeDetail?.university_fee_audience || feeDetail?.course_fee_audience || "").split("||").map((t) => t.trim());
    return texts
      .map((t, i) => ({ t: t.replace(/â€“|â€”|�/g, "–"), a: aud[i] || aud[0] || "" }))
      .filter((x) => x.t)
      .sort((x, y) => Number(/international/i.test(y.a)) - Number(/international/i.test(x.a)));
  })();
  // Each course opens its own page (/universities/<slug>/courses/<level>/<course>); the university's official page is linked from there.
  const courseName = (c: UniversityCourse) => (
    <Link key={c.id} href={courseHref({ ...c, university_slug: u.slug, study_level_slug: levels.find((l) => l.name === c.level)?.slug })}>
      {c.name}
    </Link>
  );
  // Subjects: the ones linked to the university; when none are linked yet, the subjects its own courses are matched to.
  const subjects: Subject[] = onlyOfferedSpecializations(
    linkedSubjects.length > 0 ? linkedSubjects : uc.subjects.map((x) => ({ ...x.subject, specializations: [] })),
    uc.subjects,
  );
  const courseCounts = Object.fromEntries(uc.subjects.map((x) => [x.subject.slug, x.total]));
  const allCoursesHref = `/universities/${u.slug}/courses`;

  const flag = u.country_code.length === 2 ? u.country_code : null;
  const real = (rows: [string, React.ReactNode][]) => rows.filter(([, v]) => v);

  const details = real([
    ["Full name", u.name],
    ["Name in local language", u.name_local],
    ["Also known as", u.acronym],
    ["Type", realType(u.institution_type)],
    ["Category / level", u.official_category],
    ["Public / private", realType(u.ownership)],
    ["Founded", u.founded_year],
  ]);

  const students = real([
    ["Total students", number(u.total_students)],
    ["International students", number(u.international_students)],
    ["International students note", u.international_students_status],
  ]);

  // FAQ answers use the real data of this university; a question with nothing to answer is left out.
  const faq: { q: string; a: React.ReactNode }[] = [
    {
      q: `Where is ${u.name}?`,
      a: `${u.name} is in ${placeOf(u)}.${u.other_campus_cities ? ` It also has campuses in ${u.other_campus_cities}.` : ""}`,
    },
    ...(realType(u.institution_type) || realType(u.ownership)
      ? [
          {
            q: `Is ${u.name} a public or private university?`,
            a: realType(u.ownership)
              ? `${u.name} is a ${realType(u.ownership)!.toLowerCase()} ${(realType(u.institution_type) ?? "institution").toLowerCase()}.`
              : `${u.name} is classed as: ${realType(u.institution_type)}.`,
          },
        ]
      : []),
    ...(u.founded_year ? [{ q: `When was ${u.name} founded?`, a: `${u.name} was founded in ${u.founded_year}.` }] : []),
    ...(u.total_students
      ? [
          {
            q: `How many students does ${u.name} have?`,
            a: `About ${number(u.total_students)} students${u.international_students ? `, of whom about ${number(u.international_students)} are international students` : ""}.`,
          },
        ]
      : []),
    {
      q: `Can international students apply to ${u.name}?`,
      a: "Most universities accept international applicants, but entry requirements, English-language scores, deadlines and fees differ by course. Check the course page on the official website, or talk to our experts for help with your application.",
    },
    ...(u.website
      ? [{ q: `Where can I find the official website of ${u.name}?`, a: <a key="w" href={withUtm(u.website)} target="_blank" rel="noopener noreferrer">{u.website}</a> }]
      : []),
  ];

  const tabs = [
    { id: "overview", label: "Overview" },
    { id: "subjects", label: "Subjects" },
    { id: "courses", label: "Courses" },
    { id: "fees", label: "Fees" },
    { id: "admission", label: "Admission" },
    { id: "rankings", label: "Rankings" },
    { id: "scholarships", label: "Scholarships" },
    { id: "campus", label: "Campus" },
    { id: "location", label: "Location" },
    { id: "contact", label: "Contact" },
    { id: "faq", label: "FAQ" },
  ];

  // Structured data for Google. "<" is escaped so the text can never close the script tag.
  const jsonLd = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "CollegeOrUniversity",
    name: u.name,
    ...(u.acronym && { alternateName: u.acronym }),
    ...(u.website && { url: u.website }),
    ...(u.founded_year && { foundingDate: String(u.founded_year) }),
    address: { "@type": "PostalAddress", ...(u.city && { addressLocality: u.city }), ...(u.region && { addressRegion: u.region }), addressCountry: u.country_name },
  }).replace(/</g, "\\u003c");

  return (
    <main>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd }} />
      <DetailHero
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Universities", href: "/universities" },
          { label: u.name },
        ]}
        tile={<CountryTile code={flag} />}
        title={withHighlight(`{${u.name.replace(/[{}]/g, "")}}`)}
        lead={placeOf(u)}
        destination={u.country_slug ? u.country_name : undefined}
        facts={[
          { icon: Building2, label: "Type", value: realType(u.ownership) ?? realType(u.institution_type) ?? "-" },
          { icon: Award, label: "Scholarships", value: <Ph>N</Ph> },
          { icon: Trophy, label: "World rank", value: <Ph>RANK</Ph> },
          { icon: Medal, label: "QS rank", value: u.qs_rank ? `#${u.qs_rank}${u.qs_year ? ` (${u.qs_year})` : ""}` : <Ph>RANK</Ph> },
          { icon: Calendar, label: "Established in", value: u.founded_year ?? "-" },
          { icon: GraduationCap, label: "International students", value: number(u.international_students) ?? "-" },
          { icon: Percent, label: "Acceptance rate", value: <Ph>RATE</Ph> },
        ]}
      />

      <SubNav items={coursesSecond(tabs)} />

      <div className="bands">
        <Band>
          <Section id="overview" title={`About ${u.name}`}>
            {u.needs_verification && <Note>Some details of this university are still being verified. Check the official website before you apply.</Note>}
            <p className="mt-4">
              <Ph>UNIVERSITY DESCRIPTION: 2-3 paragraphs on history, strengths and what the university is known for</Ph>
            </p>
            <div className="mt-6">
              <InfoTable rows={details} />
            </div>
            {students.length > 0 && (
              <div className="mt-6">
                <InfoTable rows={students} />
              </div>
            )}
          </Section>
        </Band>

        <Band>
          <Section id="courses" title={`Courses at ${u.name}`} intro="Programmes by level, with duration and fee.">
            {uc.courses.length > 0 ? (
              <>
                <DataTable
                  head={["Course", "Level", "Duration", "Intake", "Tuition / year"]}
                  rows={uc.courses.map((c) => [courseName(c), c.level ?? "-", c.duration ?? "-", c.intake.length ? c.intake.join(", ") : "-", c.fee ?? "-"])}
                />
                {uc.total > uc.courses.length && (
                  <div className="band-foot">
                    <Link className="btn-flow" href={allCoursesHref}>
                      View all {number(uc.total)} courses
                      <ArrowRight className="ico" aria-hidden />
                    </Link>
                  </div>
                )}
              </>
            ) : (
              <>
                <DataTable
                  head={["Course", "Level", "Duration", "Tuition / year"]}
                  rows={[1, 2, 3].map((n) => [
                    <Ph key="a">COURSE NAME {n}</Ph>,
                    <Ph key="b">BACHELOR / MASTER</Ph>,
                    <Ph key="c">DURATION</Ph>,
                    <Ph key="d">FEE</Ph>,
                  ])}
                />
                <p className="mt-4">
                  <Ph>LINK: view all courses of this university</Ph>
                </p>
              </>
            )}
            <GuideCard uni={u.name} />
          </Section>
        </Band>

        {/* The "we are still adding subjects" note shows only for a university with no subjects AND no courses. */}
        {(subjects.length > 0 || uc.total === 0) && (
        <Band>
          <Section id="subjects" title={`Subjects at ${u.name}`}>
            <SubjectsGrid
              subjects={subjects}
              counts={courseCounts}
              limit={6}
              hrefBase={`/universities/${u.slug}`}
              searchPlaceholder="Search a subject or specialization"
              emptyMessage="We are still adding the subjects of this university. Talk to our experts to find the right course."
            />
            {subjects.length > 6 && (
              <div className="band-foot">
                <Link className="btn-flow" href={`/universities/${u.slug}/subjects`}>
                  View all subjects
                  <ArrowRight className="ico" aria-hidden />
                </Link>
              </div>
            )}
          </Section>
        </Band>
        )}

        {uc.total > 0 && (
          <Band>
            <Section id="study-levels" title={`Study levels at ${u.name}`} intro="Choose a level to see all its courses.">
              <UniversityLevels slug={u.slug} name={u.name} />
            </Section>
          </Band>
        )}

        <Band>
          <Section id="fees" title="Fees and living costs">
            <CtaChip text="Get the exact fee for your course, free" />
            <InfoTable
              head={["Fee", "Amount"]}
              rows={[
                ...feeLines.slice(0, 6).map((f, i): [string, React.ReactNode] => [
                  /international/i.test(f.a) ? "International students" : /domestic/i.test(f.a) ? "Domestic students" : "Tuition",
                  <span key={i}>{f.t.length > 400 ? `${f.t.slice(0, 400)}…` : f.t}</span>,
                ]),
                ...(feeLines.length === 0
                  ? ([
                      ["Undergraduate tuition / year", <Ph key="1">FEE</Ph>],
                      ["Postgraduate tuition / year", <Ph key="2">FEE</Ph>],
                    ] as [string, React.ReactNode][])
                  : []),
                ["Application fee", <Ph key="3">FEE</Ph>],
                ["Living costs / year (city)", <Ph key="4">COST</Ph>],
                ["On-campus accommodation", <Ph key="5">YES / NO</Ph>],
              ]}
            />
            <p className="small muted mt-4">
              <strong>Disclaimer:</strong> These are average expenses. The actual cost depends on the course, the city, the accommodation and the lifestyle you choose.
            </p>
          </Section>
        </Band>

        <Band>
          <Section id="admission" title="Admission and requirements">
            <InfoTable
              head={["Requirement", "Details"]}
              rows={[
                ["Entry requirements", <Ph key="1">ACADEMIC REQUIREMENTS</Ph>],
                ["English tests accepted", <Ph key="2">IELTS / TOEFL / PTE SCORES</Ph>],
                ["Intakes", <Ph key="3">INTAKE MONTHS</Ph>],
                ["Acceptance rate", <Ph key="4">PERCENT</Ph>],
              ]}
            />
            <EligibilityCard uni={u.name} />
            <IntakeStrip uni={u.name} intakes={upcomingIntakes()} />
          </Section>
        </Band>

        <Band>
          <Section id="rankings" title="Rankings and recognition">
            <InfoTable
              head={["Ranking", "Position"]}
              rows={[
                ["QS World University Rankings", u.qs_rank ? `#${u.qs_rank}${u.qs_year ? ` (QS ${u.qs_year})` : ""}` : <Ph key="1">RANK</Ph>],
                ["Times Higher Education", <Ph key="2">RANK</Ph>],
                ["National ranking", <Ph key="3">RANK</Ph>],
                [
                  "Accreditation",
                  u.official_register_id || u.international_students_status ? (
                    [u.official_register_id && `Register ID ${u.official_register_id}`, u.international_students_status].filter(Boolean).join(". ")
                  ) : (
                    <Ph key="4">ACCREDITING BODY</Ph>
                  ),
                ],
              ]}
            />
          </Section>
        </Band>

        <Band>
          <Section id="scholarships" title="Scholarships and funding">
            <CtaChip text="See which scholarships you may qualify for" />
            <DataTable
              head={["Scholarship", "Amount", "Who can apply", "Deadline"]}
              rows={[1, 2].map((n) => [<Ph key="a">SCHOLARSHIP {n}</Ph>, <Ph key="b">AMOUNT</Ph>, <Ph key="c">ELIGIBILITY</Ph>, <Ph key="d">DEADLINE</Ph>])}
            />
          </Section>
        </Band>

        <Band>
          <Section id="campus" title="Campus and student life">
            <Ticks
              items={[
                <Ph key="1">CAMPUS FACILITY: library, labs, sports</Ph>,
                <Ph key="2">STUDENT SERVICES: international office, housing, career centre</Ph>,
                <Ph key="3">CLUBS AND SOCIETIES</Ph>,
              ]}
            />
            <p className="mt-6">
              <Ph>PHOTO GALLERY / VIRTUAL TOUR</Ph>
            </p>
          </Section>
        </Band>

        <Band>
          <Section id="location" title="Where it is">
            <LocationRoadmap u={u} />
          </Section>
        </Band>

        <Band>
          <Section id="contact" title="Contact">
            <InfoTable
              head={["Contact", "Details"]}
              rows={[
                ["Address", <Ph key="1">ADDRESS</Ph>],
                ["Admissions email", <Ph key="2">EMAIL</Ph>],
                ["Phone", <Ph key="3">PHONE</Ph>],
                ...(u.website ? ([["Website", <a key="w" href={withUtm(u.website)} target="_blank" rel="noopener noreferrer">Website link</a>]] as [string, React.ReactNode][]) : []),
              ]}
            />
            <ExpertCard uni={u.name} />
          </Section>
        </Band>

        {nearby.length > 0 && (
          <Band>
            <Section id="nearby" title={`Other universities in ${u.city}`}>
              <div className="grid g-3">
                {nearby.map((n) => (
                  <UniversityListCard key={n.id} u={n} />
                ))}
              </div>
            </Section>
          </Band>
        )}

        <Band>
          <Section id="faq" title="Frequently asked questions">
            <Faq items={faq} />
          </Section>
        </Band>
      </div>

      <NextStepsBand
        items={[
          { key: "universities", icon: Landmark, title: "All universities", desc: "Search and compare universities worldwide", href: "/universities" },
          u.country_slug
            ? { key: "country", icon: Globe, title: `Study in ${u.country_name}`, desc: "Costs, visas, scholarships and more", href: `/study-abroad/${u.country_slug}` }
            : { key: "study-abroad", icon: Globe, title: "Study abroad", desc: "Pick a country and see what it offers", href: "/study-abroad" },
          { key: "subjects", icon: BookOpen, title: `Subjects at ${u.name}`, desc: "See what you can study here", href: `/universities/${u.slug}/subjects` },
        ]}
      />

      <LeadBand about={u.name} />
    </main>
  );
}

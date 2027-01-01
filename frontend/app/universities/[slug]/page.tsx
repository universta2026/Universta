import type { Metadata } from "next";
import { courseHref } from "@/lib/course-link";
import { notFound } from "next/navigation";
import Link from "next/link";
import { ArrowRight, Award, BookOpen, Building2, Calendar, Globe, GraduationCap, Landmark, Medal, Percent, Trophy } from "lucide-react";
import { CountryTile } from "@/components/shared/PlaceTile";
import LocationRoadmap from "@/components/universities/LocationRoadmap";
import SubjectsGrid from "@/components/subjects/SubjectsGrid";
import SubNav from "@/components/shared/SubNav";
import { realType } from "@/lib/university-type";
import { onlyOfferedSpecializations } from "@/lib/university-page";
import UniversityLevels from "@/components/universities/UniversityLevels";
import { CtaChip, EligibilityCard, ExpertCard, GuideCard, IntakeStrip } from "@/components/universities/UniversityCtas";
import { UniversityListCard } from "@/components/universities/UniversityCards";
import { Band, DataTable, DetailHero, Faq, InfoTable, LeadBand, NextStepsBand, Note, NotAvailable, Section, withHighlight } from "@/components/shared/ui";
import { getCourse, getSubjects, getUniversities, getUniversity, getUniversityCourses, getUniversityProfile, type Subject, type University, type UniversityCourse, getStudyLevels } from "@/lib/api";
import { upcomingIntakes } from "@/components/shared/site-config";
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
// Every value is real: the university row, its courses, the official-page text stored with them (GET .../profile) and, clearly
// labelled as such, facts about its country. A field nobody has published shows "Not available - Contact a consultant";
// those fields are listed per university in the crawler worklist (backend/dev/Universities data/exports/university_missing_data_*.xlsx).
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
  // Admission, scholarships, intakes, English tests, contact ... from the stored official-page text; country facts for costs.
  const p = await getUniversityProfile(u.slug);
  const NA = <NotAvailable inline />;
  const country = p?.country_name ?? u.country_name;
  const levels = await getStudyLevels().catch(() => []); // for an older API, whose course rows carry only the level name
  // Fee statements of the university (course_fee_text / university_fee_text on its courses, "||"-separated, one audience each).
  const feeSource = uc.courses.find((c) => c.fee);
  const feeDetail = feeSource ? await getCourse(feeSource.id).catch(() => null) : null;
  const feeLines = (() => {
    const texts = (feeDetail?.course_fee_text || feeDetail?.university_fee_text || "").split("||").map((t) => t.trim());
    const aud = (feeDetail?.university_fee_audience || feeDetail?.course_fee_audience || "").split("||").map((t) => t.trim());
    const money = /(?:€|£|\$|EUR|AUD|NZD|USD|GBP|CHF)\s?\d|\d[\d.,\s]*\s?(?:€|EUR|euros?|AUD|NZD|USD|GBP)\b/i;
    return texts
      .map((t, i) => ({ t: t.replace(/â€“|â€”|�/g, "–"), a: aud[i] || aud[0] || "" }))
      .filter((x) => x.t && money.test(x.t)) // only statements that state an amount (not funding / policy text)
      .map((x) => ({ ...x, a: /\bCSP\b|commonwealth supported|domestic|home students|EU students/i.test(x.t) ? "domestic" : x.a }))
      .sort((x, y) => Number(/international/i.test(y.a)) - Number(/international/i.test(x.a)));
  })();
  // Each course opens its own page (/universities/<slug>/courses/<level>/<course>); the university's official page is linked from there.
  const courseName = (c: UniversityCourse) => (
    <Link key={c.id} href={courseHref({ ...c, university_slug: u.slug, study_level_slug: c.study_level_slug || levels.find((l) => l.name.replace("'s", "") === c.level)?.slug })}>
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

  // "About" text written only from facts we hold for this university (no invented history or claims).
  const kind = realType(u.ownership) ?? realType(u.institution_type);
  const about = [
    `${u.name}${u.acronym ? ` (${u.acronym})` : ""} is ${kind ? `a ${kind.toLowerCase()} ${realType(u.institution_type) && kind !== realType(u.institution_type) ? realType(u.institution_type)!.toLowerCase() : "institution"}` : "a higher-education institution"} in ${placeOf(u)}${u.founded_year ? `, founded in ${u.founded_year}` : ""}.`,
    u.total_students ? `It has about ${number(u.total_students)} students${u.international_students ? `, including about ${number(u.international_students)} international students` : ""}.` : "",
    u.other_campus_cities ? `Besides ${u.city ?? "its main campus"}, it also teaches in ${u.other_campus_cities}.` : "",
    u.qs_rank ? `It is ranked #${u.qs_rank} in the QS World University Rankings${u.qs_year ? ` ${u.qs_year}` : ""}.` : "",
    p && p.courses_total > 0
      ? `Universta lists ${number(p.courses_total)} of its courses${p.levels.length ? ` at ${p.levels.length === 1 ? "the" : ""} ${p.levels.slice(0, 5).join(", ").toLowerCase()} level${p.levels.length > 1 ? "s" : ""}` : ""}${p.subjects_total ? `, across ${p.subjects_total} subject areas` : ""}.`
      : "",
  ].filter(Boolean).join(" ");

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
          { icon: Building2, label: "Type", value: realType(u.ownership) ?? realType(u.institution_type) ?? <NotAvailable /> },
          {
            icon: Award,
            label: "Scholarships",
            value: p?.scholarships ? <a className="fact-link" href="#scholarships">Offered</a> : <NotAvailable />,
          },
          { icon: Trophy, label: "Courses", value: p?.courses_total ? number(p.courses_total) : <NotAvailable /> },
          { icon: Medal, label: "QS world rank", value: u.qs_rank ? `#${u.qs_rank}${u.qs_year ? ` (${u.qs_year})` : ""}` : <NotAvailable /> },
          { icon: Calendar, label: "Established in", value: u.founded_year ?? <NotAvailable /> },
          { icon: GraduationCap, label: "International students", value: number(u.international_students) ?? <NotAvailable /> },
          { icon: Percent, label: "Acceptance rate", value: <NotAvailable /> },
        ]}
      />

      <SubNav items={coursesSecond(tabs)} />

      <div className="bands">
        <Band>
          <Section id="overview" title={`About ${u.name}`}>
            {u.needs_verification && <Note>Some details of this university are still being verified. Check the official website before you apply.</Note>}
            <p className="mt-4">{about}</p>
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
                  rows={uc.courses.map((c) => [courseName(c), c.level ?? "Not available", c.duration ?? "Not available", c.intake.length ? c.intake.join(", ") : "Not available", c.fee ?? "Not available"])}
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
              <Note>
                The course list of {u.name} is not available yet. <a href="#advice">Contact a consultant</a> for the courses, fees and intakes
                {u.website ? (
                  <>
                    {" "}or check the{" "}
                    <a href={withUtm(u.website)} target="_blank" rel="noopener noreferrer">
                      official website
                    </a>
                  </>
                ) : null}
                .
              </Note>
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
                ...(feeLines.length === 0 ? ([["Tuition", NA]] as [string, React.ReactNode][]) : []),
                ["Application fee", p?.application_fee ?? NA],
                [
                  `Living costs in ${country}`,
                  p?.country_living_costs.length ? <span key="lc">{p.country_living_costs.join(" ")}</span> : NA,
                ],
                ["On-campus accommodation", NA],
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
                ["Entry requirements", p?.entry_requirements ?? NA],
                [
                  "English tests",
                  p?.english_tests?.length ? (
                    `Minimum scores asked on its pages: ${p.english_tests.join(", ")}`
                  ) : p?.country_language_tests.length ? (
                    <span key="lt">
                      Not published by the university. Tests commonly asked in {country}: {p.country_language_tests.join(", ")}.
                    </span>
                  ) : (
                    NA
                  ),
                ],
                ["Intakes", p?.intakes.length ? p.intakes.join(", ") : NA],
                ...(p?.how_to_apply ? ([["How to apply", p.how_to_apply]] as [string, React.ReactNode][]) : []),
                ["Acceptance rate", NA],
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
                ["QS World University Rankings", u.qs_rank ? `#${u.qs_rank}${u.qs_year ? ` (QS ${u.qs_year})` : ""}` : NA],
                ["Times Higher Education", NA],
                ["National ranking", NA],
                [
                  "Official registration",
                  u.official_register_id || u.official_category ? (
                    [u.official_category, u.official_register_id && `Register ID ${u.official_register_id}`].filter(Boolean).join(". ")
                  ) : (
                    NA
                  ),
                ],
              ]}
            />
          </Section>
        </Band>

        <Band>
          <Section id="scholarships" title="Scholarships and funding">
            <CtaChip text="See which scholarships you may qualify for" />
            <InfoTable
              head={["Scholarship", "Details"]}
              rows={[[`Scholarships at ${u.name}`, p?.scholarships ?? NA]]}
            />
            {p && p.country_scholarships.length > 0 && (
              <div className="mt-6">
                <DataTable
                  head={[`National scholarships for study in ${country}`, "Official page"]}
                  rows={p.country_scholarships.map((s) => [
                    <strong key="t">{s.title}</strong>,
                    s.url ? (
                      <a key="u" href={withUtm(s.url)} target="_blank" rel="noopener noreferrer">
                        Visit website
                      </a>
                    ) : (
                      "Not available"
                    ),
                  ])}
                />
              </div>
            )}
          </Section>
        </Band>

        <Band>
          <Section id="campus" title="Campus and student life">
            <InfoTable
              head={["Campus", "Details"]}
              rows={[
                ["Main campus", placeOf(u)],
                ...(u.other_campus_cities ? ([["Other campuses", u.other_campus_cities]] as [string, React.ReactNode][]) : []),
                ["Facilities (library, labs, sports)", NA],
                ["Student services and housing", NA],
              ]}
            />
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
                ["Location", placeOf(u)],
                ["Admissions email", p?.email ? <a key="e" href={`mailto:${p.email}`}>{p.email}</a> : NA],
                ["Phone", p?.phone ?? NA],
                [
                  "Website",
                  u.website ? (
                    <a key="w" href={withUtm(u.website)} target="_blank" rel="noopener noreferrer">
                      Website link
                    </a>
                  ) : (
                    NA
                  ),
                ],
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

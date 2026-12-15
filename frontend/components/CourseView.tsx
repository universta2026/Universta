import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Award, Building2, Calendar, Clock, FileText, GraduationCap, Layers, MessageCircle, Wallet } from "lucide-react";
import { CountryTile } from "@/components/PlaceTile";
import SectionBands, { type BandItem } from "@/components/SectionBands";
import SubNav from "@/components/SubNav";
import { SectionCards } from "@/components/SubjectBlocks";
import { DataTable, DetailHero, Faq, InfoTable, LeadBand, NextStepsBand, Note, withHighlight } from "@/components/ui";
import { getCourse, getCourses, getCountrySections, getStudyLevels, getSubjects, type CountrySections, type CourseDetail, type SectionItem } from "@/lib/api";
import { withUtm } from "@/lib/utm";

// The page of ONE course. Two addresses show it, both built from the same data, so every course in the database gets a page
// by itself (nothing is listed by hand) and a course added tomorrow for any country has its page the moment it is published:
//   /courses/<id>                                  the course
//   /study-abroad/<country>/courses/<id>           the same course inside its country (404 when the course is in another country)
// Sections: about, fees, eligibility, levels, intakes and deadlines, scholarships, required documents, admission, FAQ.
// Every value is read from the database: the course (courses), its subjects and specializations (course_subjects,
// course_specializations), the study level (study_levels), the university (universities) and the country's own content
// blocks (country_sections: costs, eligibility, exams, intakes, scholarships, applications, visa). A field with no value is
// not shown; a section with nothing to show says so instead of inventing text.

export async function courseMetadata(id: string, country?: string): Promise<Metadata> {
  const c = await getCourse(id);
  if (!c || (country && c.country_slug !== country)) return { title: "Course not found | Universta" };
  return {
    title: `${c.name} at ${c.university_name} | Universta`,
    description: `${c.name}${c.study_level ? ` (${c.study_level})` : ""} at ${c.university_name}, ${[c.city, c.country_name].filter(Boolean).join(", ")}. Fees, entry requirements, intakes, deadlines, scholarships and how to apply.`,
    alternates: { canonical: `/courses/${c.id}` },
  };
}

const link = (url: string | null, label: string) =>
  url ? (
    <a href={withUtm(url)} target="_blank" rel="noopener noreferrer">
      {label}
    </a>
  ) : null;

const rows = (list: [string, React.ReactNode][]) => list.filter(([, v]) => v);
const nothing = (what: string) => <Note>{what}</Note>;

// Country content blocks are written for the whole country; shown here as "good to know" cards under the course's own data.
function countryCards(items: SectionItem[] | undefined, label: string) {
  return items && items.length > 0 ? <SectionCards items={items.slice(0, 6)} linkLabel={label} /> : null;
}

export default async function CourseView({ id, country }: { id: string; country?: string }) {
  const c = await getCourse(id);
  if (!c || (country && c.country_slug !== country)) notFound();

  const [levels, sections, allSubjects] = await Promise.all([
    getStudyLevels().catch(() => []),
    c.country_slug ? getCountrySections(c.country_slug) : Promise.resolve({} as Partial<CountrySections>),
    getSubjects().catch(() => []),
  ]);
  const level = levels.find((l) => l.slug === c.study_level_slug);
  // Subjects of the course: the matched subjects, else the subjects of its specializations.
  const subjects = c.subjects?.length
    ? c.subjects.map((s) => ({ name: s.name, slug: s.slug }))
    : [...new Map(c.specializations.map((s) => [s.subject_slug, { name: s.subject_name, slug: s.subject_slug }])).values()];
  const main = subjects[0];
  const siblings = main ? await getCourses({ university_slug: c.university_slug, subject: main.slug, page_size: 12 }) : null;
  const others = (siblings?.items ?? []).filter((x) => x.id !== c.id);

  const place = [c.city, c.country_name].filter(Boolean).join(", ");
  const flag = c.country_code.length === 2 ? c.country_code : null;
  const intake = c.intake.length ? c.intake.join(", ") : c.start_dates;
  const uni = `/universities/${c.university_slug}`;
  const sub = (s: CourseDetail["specializations"][number]) => `${uni}/${s.subject_slug}/${s.slug}`;

  // ---------- 1. About ----------
  const about = rows([
    ["Course", c.name],
    ["English name", c.name_en && c.name_en !== c.name ? c.name_en : null],
    ["Study level", c.study_level],
    ["University", <Link key="u" href={uni}>{c.university_name}</Link>],
    ["Location", place],
    ["Duration", c.duration],
    ["Study mode", c.study_mode],
    ["Language of instruction", c.language_of_instruction],
    ["Credits", c.credits],
    [
      "Subjects",
      subjects.length ? (
        <span key="s">
          {subjects.map((s, i) => (
            <span key={s.slug}>
              {i > 0 && ", "}
              <Link href={`${uni}/${s.slug}`}>{s.name}</Link>
            </span>
          ))}
        </span>
      ) : null,
    ],
    [
      "Specializations",
      c.specializations.length ? (
        <span key="sp">
          {c.specializations.map((s, i) => (
            <span key={s.slug}>
              {i > 0 && ", "}
              <Link href={sub(s)}>{s.name}</Link>
            </span>
          ))}
        </span>
      ) : null,
    ],
  ]);

  // ---------- 2. Fees ----------
  const fees = rows([
    ["Course fee", c.course_fee_text],
    ["Who it applies to", c.course_fee_text ? c.course_fee_audience : null],
    ["Source", c.course_fee_text ? link(c.course_fee_source_url, "Course fee page") : null],
    [c.study_level ? `Fees at ${c.study_level} level (university)` : "University fees", c.university_fee_text],
    ["Who it applies to ", c.university_fee_text ? c.university_fee_audience : null],
    ["How this was found", c.university_fee_text ? c.university_fee_basis : null],
    ["Source ", c.university_fee_text ? link(c.university_fee_source_url, "University fee page") : null],
  ]);

  // ---------- 3. Eligibility ----------
  const req = level?.requirements?.filter(Boolean) ?? [];

  // ---------- 5. Intakes and deadlines ----------
  const dates = rows([
    ["Intakes", intake],
    ["Start dates", c.start_dates && c.start_dates !== intake ? c.start_dates : null],
    ["Application deadline", c.application_deadline],
  ]);

  // ---------- 7. Required documents ----------
  const docs = req.length
    ? req
    : ["Passport", "Academic transcripts and certificates", "English-language test result (if your first language is not English)", "Statement of purpose or personal statement", "CV or résumé", "Reference letters, if the course asks for them"];

  const items: BandItem[] = [
    {
      id: "about",
      title: `About ${c.name}`,
      intro: `${c.study_level && c.study_level !== "Not classified" ? `${c.study_level} programme` : "Programme"} at ${c.university_name}${place ? `, ${place}` : ""}.`,
      children: (
        <>
          {c.needs_verification && <Note>This course was collected automatically and is still being verified. Check the official course page before you apply.</Note>}
          <div className={c.needs_verification ? "mt-6" : undefined}>
            <InfoTable rows={about} />
          </div>
          {c.course_url && (
            <p className="mt-4">
              <a className="btn btn-outline btn-sm" href={withUtm(c.course_url)} target="_blank" rel="noopener noreferrer">
                View on the university website
              </a>
            </p>
          )}
        </>
      ),
    },
    {
      id: "fees",
      title: "Fees",
      intro: "Exactly as published by the university. Check the source for the current amount.",
      children: (
        <>
          {fees.length > 0 ? <InfoTable rows={fees} /> : nothing(`The university has not published a fee for this course yet. Ask our experts for the current ${c.country_name} figure.`)}
          {countryCards(sections.costs, "Read more") && (
            <div className="mt-8">
              <h3 className="card-title">Living costs in {c.country_name}</h3>
              <div className="mt-4">{countryCards(sections.costs, "Read more")}</div>
            </div>
          )}
          <p className="small muted mt-4">
            <strong>Disclaimer:</strong> Fees change every year and differ for home and international students. The living cost depends on the city and the lifestyle you choose.
          </p>
        </>
      ),
    },
    {
      id: "eligibility",
      title: "Eligibility",
      children: (
        <>
          {c.entry_requirements || level?.entry_label || req.length > 0 ? (
            <InfoTable
              rows={rows([
                ["Entry requirements", c.entry_requirements],
                [`Usual entry for ${level?.name ?? "this level"}`, level?.entry_label],
                ["What you need", req.length ? <ul key="r" className="ticks">{req.map((r) => <li key={r}>{r}</li>)}</ul> : null],
              ])}
            />
          ) : (
            nothing("The university has not published entry requirements for this course on the page we read. Check the official course page or ask our experts.")
          )}
          {countryCards(sections.eligibility, "Read more") && (
            <div className="mt-8">
              <h3 className="card-title">Studying in {c.country_name}: what to know</h3>
              <div className="mt-4">{countryCards(sections.eligibility, "Read more")}</div>
            </div>
          )}
          {countryCards(sections.exams, "Read more") && (
            <div className="mt-8">
              <h3 className="card-title">Exams for {c.country_name}</h3>
              <div className="mt-4">{countryCards(sections.exams, "Read more")}</div>
            </div>
          )}
        </>
      ),
    },
    {
      id: "levels",
      title: "Study levels",
      intro: main ? `${main.name} at ${c.university_name}: the level of this course and the other courses on offer.` : undefined,
      children: (
        <>
          {level ? (
            <div className="card">
              {level.duration && <span className="tag">{level.duration}</span>}
              <h3 className="card-title mt-4">{level.name}</h3>
              {level.description && <p className="muted small mt-2">{level.description.replace(/<[^>]+>/g, "")}</p>}
              {main && (
                <Link className="link-arrow mt-4" href={`${uni}/${main.slug}/${level.slug}`}>
                  All {level.name} options in {main.name}
                </Link>
              )}
            </div>
          ) : (
            nothing(`This course has no standard study level yet${c.study_level ? ` (the university calls it "${c.study_level}")` : ""}.`)
          )}
          {others.length > 0 && (
            <div className="mt-8">
              <h3 className="card-title">More {main?.name} courses at {c.university_name}</h3>
              <div className="mt-4">
                <DataTable
                  head={["Course", "Level", "Duration", "Intake"]}
                  rows={others.slice(0, 8).map((o) => [<Link key={o.id} href={`/courses/${o.id}`}>{o.name}</Link>, o.study_level || "-", o.duration ?? "-", o.intake.length ? o.intake.join(", ") : "-"])}
                />
              </div>
            </div>
          )}
        </>
      ),
    },
    {
      id: "intakes",
      title: "Intakes and deadlines",
      children: (
        <>
          {dates.length > 0 ? <InfoTable rows={dates} /> : nothing("The university has not published intake months or deadlines for this course on the page we read. Check the official course page.")}
          {countryCards(sections.intakes, "Read more") && (
            <div className="mt-8">
              <h3 className="card-title">Intakes in {c.country_name}</h3>
              <div className="mt-4">{countryCards(sections.intakes, "Read more")}</div>
            </div>
          )}
        </>
      ),
    },
    {
      id: "scholarships",
      title: "Scholarships",
      intro: `Funding you can look at for study in ${c.country_name}.`,
      children: countryCards(sections.scholarships, "View scholarship") ?? nothing(`We are adding scholarships for ${c.country_name}. Ask our experts which ones you may qualify for.`),
    },
    {
      id: "documents",
      title: "Required documents",
      intro: req.length ? undefined : "A typical checklist. The university confirms the exact list when you apply.",
      children: (
        <ul className="ticks">
          {docs.map((d) => (
            <li key={d}>{d}</li>
          ))}
        </ul>
      ),
    },
    {
      id: "admission",
      title: "Admission",
      intro: "How an application to this course works.",
      children: (
        <>
          <ol className="ticks">
            <li>Check the entry requirements and the intake you want.</li>
            <li>Prepare your documents and, if needed, an English-language test.</li>
            <li>Apply on the university&rsquo;s own application page{c.course_url ? " (link below)" : ""}.</li>
            <li>Accept your offer, pay the deposit and apply for your student visa.</li>
          </ol>
          {c.course_url && (
            <p className="mt-4">
              <a className="btn btn-primary btn-sm" href={withUtm(c.course_url)} target="_blank" rel="noopener noreferrer">
                Official course page
              </a>
            </p>
          )}
          {countryCards(sections.applications, "Read more") && (
            <div className="mt-8">
              <h3 className="card-title">Applying in {c.country_name}</h3>
              <div className="mt-4">{countryCards(sections.applications, "Read more")}</div>
            </div>
          )}
          {countryCards(sections.visa, "Read more") && (
            <div className="mt-8">
              <h3 className="card-title">Student visa for {c.country_name}</h3>
              <div className="mt-4">{countryCards(sections.visa, "Read more")}</div>
            </div>
          )}
        </>
      ),
    },
    {
      id: "faq",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            { q: `What is ${c.name}?`, a: `${c.name} is ${c.study_level && c.study_level !== "Not classified" ? `a ${c.study_level.toLowerCase()} programme` : "a programme"} at ${c.university_name}${place ? ` in ${place}` : ""}${c.duration ? `, taught over ${c.duration}` : ""}.` },
            ...(c.course_fee_text || c.university_fee_text ? [{ q: `How much does ${c.name} cost?`, a: `${c.course_fee_text ?? c.university_fee_text} Check the source for the current amount.` }] : []),
            ...(intake ? [{ q: `When can I start ${c.name}?`, a: `Intakes listed by the university: ${intake}.${c.application_deadline ? ` Application deadline: ${c.application_deadline}.` : ""}` }] : []),
            ...(c.entry_requirements ? [{ q: `What are the entry requirements?`, a: c.entry_requirements }] : []),
            { q: `Can international students apply?`, a: `Most universities accept international applicants, but entry requirements, English-language scores, deadlines and fees differ by course. Talk to our experts to check this course.` },
          ]}
        />
      ),
    },
  ];

  const nav = [
    { id: "about", label: "About" },
    { id: "fees", label: "Fees" },
    { id: "eligibility", label: "Eligibility" },
    { id: "levels", label: "Levels" },
    { id: "intakes", label: "Intakes" },
    { id: "scholarships", label: "Scholarships" },
    { id: "documents", label: "Documents" },
    { id: "admission", label: "Admission" },
    { id: "faq", label: "FAQ" },
  ];

  return (
    <main>
      <DetailHero
        crumbs={[
          { label: "Home", href: "/" },
          ...(country && c.country_slug
            ? [{ label: "Study abroad", href: "/study-abroad" }, { label: c.country_name, href: `/study-abroad/${c.country_slug}` }]
            : []),
          { label: "Courses", href: "/courses" },
          { label: c.name },
        ]}
        tile={<CountryTile code={flag} />}
        title={withHighlight(`{${c.name.replace(/[{}]/g, "")}}`)}
        lead={`${c.university_name}${place ? ` - ${place}` : ""}`}
        destination={c.country_slug ? c.country_name : undefined}
        facts={[
          { icon: GraduationCap, label: "Study level", value: c.study_level || "-" },
          { icon: Clock, label: "Duration", value: c.duration ?? "-" },
          { icon: Calendar, label: "Intake", value: intake ?? "-" },
          { icon: Building2, label: "University", value: c.university_name },
          { icon: Layers, label: "Subjects", value: subjects.length ? String(subjects.length) : "-" },
          { icon: Wallet, label: "Fee", value: c.course_fee_text ? "Published" : "-" },
        ]}
      />
      <SubNav items={nav} />
      <SectionBands items={items} about={c.name} />

      <NextStepsBand
        eyebrow={false}
        title="Your next step"
        items={[
          { icon: Building2, title: `About ${c.university_name}`, desc: "Fees, admission, rankings and campus", key: "university", href: uni },
          ...(main ? [{ icon: Award, title: `${main.name} at ${c.university_name}`, desc: "Every course and level in this subject", key: "subject", href: `${uni}/${main.slug}` }] : []),
          { icon: FileText, title: "All courses", desc: "Search and compare courses", key: "courses", href: "/courses" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={c.name} lead={{ subjects: allSubjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })), ...(main && { subject: main.name }), ...(c.specializations[0] && { specialization: c.specializations[0].name }), ...(level && { level: level.name }) }} />
    </main>
  );
}

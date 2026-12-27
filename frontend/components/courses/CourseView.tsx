import type { Metadata } from "next";
import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { Award, BookOpen, Building2, Calendar, CalendarClock, Clock, FileText, GraduationCap, Globe, Hash, Languages, Layers, MapPin, MessageCircle, Monitor, Wallet } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { CountryTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import CountryItems from "@/components/shared/CountryItems";
import { FactGrid, FeeCard, FeeCta, MonthCards, NumberedCards, Panel } from "@/components/shared/CoursePanels";
import { courseHref, NO_LEVEL } from "@/lib/course-link";
import { documentRows } from "@/lib/course-documents";
import { DataTable, DetailHero, Faq, LeadBand, NextStepsBand, Note, NotAvailable, withHighlight, withLeadOptions } from "@/components/shared/ui";
import UniversityWebsiteLink from "@/components/leads/UniversityWebsiteLink";
import { toPoints } from "@/lib/points";
import VisaSummary from "@/components/visa/VisaSummary";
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
    alternates: { canonical: courseHref(c) },
  };
}

const link = (url: string | null, label: string) =>
  url ? (
    <a href={withUtm(url)} target="_blank" rel="noopener noreferrer">
      {label}
    </a>
  ) : null;

const nothing = (what: string) => <Note>{what}</Note>;

// A long text as a tick list, one point per sentence (a single sentence stays a paragraph).
function Points({ text, spaced }: { text: string; spaced?: boolean }) {
  const points = toPoints(text);
  if (points.length <= 1) return <p className={spaced ? "mt-2" : undefined}>{points[0] ?? text}</p>;
  return (
    <ul className={spaced ? "mt-2" : undefined}>
      {points.map((x, i) => (
        <li key={i}>{x}</li>
      ))}
    </ul>
  );
}

// Page text of a course (course content table). Each field is scraped text with its items joined by " | ", mostly as "Label: text":
// split it, drop empty and repeated items, and show each as a full-width card with its text as points, in full (lib/points.ts).
// null when the field has nothing.
function contentBlock(text: string | null | undefined, max = 6) {
  const seen = new Set<string>();
  const items: { title?: string; text: string }[] = [];
  for (const raw of (text ?? "").split(" | ")) {
    const part = raw.trim();
    const m = part.match(/^([^:]{3,80}):\s+(\S[\s\S]*)$/);
    const key = (m ? m[2] : part).slice(0, 80).toLowerCase(); // same body under a different label ("Overview: ...") is a repeat
    if (!part || seen.has(key)) continue;
    seen.add(key);
    items.push(m ? { title: m[1].replace(/[.*\s]+$/, ""), text: m[2] } : { text: part });
  }
  return items.length > 0 ? (
    <div className="grid">
      {items.slice(0, max).map((it, i) => (
        <Panel key={i}>
          {it.title && <h3 className="card-title">{it.title}</h3>}
          <Points text={it.text} spaced={!!it.title} />
        </Panel>
      ))}
    </div>
  ) : null;
}

// Country content blocks are written for the whole country; shown as "good to know" cards under the course's own data.
// Same cards as the country pages (CountryItems): numbered boxes, a text panel for one block, a table for costs.
function countryBlock(title: string, items: SectionItem[] | undefined, from: string, asTable = false) {
  return items && items.length > 0 ? (
    <div className="course-block">
      <h3 className="card-title course-block-title">{title}</h3>
      <CountryItems items={items.slice(0, 6)} sponsored="Sponsored" from={from} asTable={asTable} />
    </div>
  ) : null;
}

// university + level: the parts of the address the page was opened on (/universities/<university>/courses/<level>/<course>);
// the old addresses (/courses/<id>) give none.
export default async function CourseView({ id, country, university, level: pathLevel }: { id: string; country?: string; university?: string; level?: string }) {
  const c = await getCourse(id);
  if (!c || (country && c.country_slug !== country)) notFound();
  // Any other address of the course (an old /courses/<id> link, an id, a wrong level or university) moves to its own address.
  const own = c.slug && c.university_slug ? university === c.university_slug && pathLevel === (c.study_level_slug || NO_LEVEL) && id === c.slug : !c.slug || id === c.slug;
  if (!own) redirect(courseHref(c, country));

  const [levels, sections, allSubjects] = await Promise.all([
    getStudyLevels().catch(() => []),
    c.country_slug ? getCountrySections(c.country_slug) : Promise.resolve({} as Partial<CountrySections>),
    getSubjects().catch(() => []),
  ]);
  const from = c.country_slug ?? "";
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
  const req = level?.requirements?.filter(Boolean) ?? [];
  const known = c.study_level && c.study_level !== "Not classified";
  const fact = (icon: LucideIcon, label: string, value: React.ReactNode) => (value ? [{ icon, label, value }] : []);
  // Text from the course content table (null when the course has none for that part).
  const ct = c.content;
  const aboutBlock = contentBlock(ct?.about, 4);
  const eligibilityBlock = contentBlock(ct?.eligibility);
  const intakesBlock = contentBlock(ct?.intakes, 4);
  const scholarshipsBlock = contentBlock(ct?.scholarships, 4);
  const documentsBlock = contentBlock(ct?.documents);
  const admissionBlock = contentBlock(ct?.admission, 4);
  const levelLabel = ct?.study_level_label && ct.study_level_label !== "Not classified" ? ct.study_level_label : null;

  // ---------- 1. About ----------
  const aboutText = `${c.name} is ${known ? `a ${c.study_level.toLowerCase()} programme` : "a programme"} at ${c.university_name}${place ? `, ${place}` : ""}${c.duration ? `. It is taught over ${c.duration}` : ""}${c.study_mode ? ` (${c.study_mode.toLowerCase()})` : ""}${c.language_of_instruction ? `, in ${c.language_of_instruction}` : ""}.`;
  const aboutFacts = [
    ...fact(GraduationCap, "Study level", known ? c.study_level : levelLabel),
    ...fact(Clock, "Duration", c.duration),
    ...fact(Monitor, "Study mode", c.study_mode),
    ...fact(Languages, "Language of instruction", c.language_of_instruction),
    ...fact(Hash, "Credits", c.credits),
    ...fact(Building2, "University", <Link key="u" href={uni}>{c.university_name}</Link>),
    ...fact(MapPin, "Location", place),
    ...fact(
      BookOpen,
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
    ),
    ...fact(
      Layers,
      "Specializations",
      c.specializations.length ? (
        <span key="sp">
          {c.specializations.map((s, i) => (
            <span key={s.slug}>
              {i > 0 && ", "}
              <Link href={`${uni}/${s.subject_slug}/${s.slug}`}>{s.name}</Link>
            </span>
          ))}
        </span>
      ) : null,
    ),
  ];

  // ---------- 5. Intakes and deadlines ----------
  const months = c.intake;
  const dateFacts = [
    ...(months.length === 0 ? fact(Calendar, "Intakes", intake) : []),
    ...fact(Calendar, "Start dates", c.start_dates && c.start_dates !== intake ? c.start_dates : null),
    ...fact(CalendarClock, "Application deadline", c.application_deadline),
  ];

  // ---------- 7. Required documents ----------
  const docs = req.length
    ? req
    : ["Passport", "Academic transcripts and certificates", "English-language test result (if your first language is not English)", "Statement of purpose or personal statement", "CV or résumé", "Reference letters, if the course asks for them"];

  // Required documents as a table (type, document, note). From the university text when it is a list, else the typical checklist.
  const docTable = documentRows(ct?.documents, docs);
  const hasDocNotes = docTable.rows.some((r) => r.note);

  const items: BandItem[] = [
    {
      id: "about",
      title: `About ${c.name}`,
      intro: `${known ? `${c.study_level} programme` : "Programme"} at ${c.university_name}${place ? `, ${place}` : ""}.`,
      children: (
        <>
          {c.needs_verification && <Note>This course was collected automatically and is still being verified. Check the official course page before you apply.</Note>}
          <div className={c.needs_verification ? "mt-6" : undefined}>
            <Panel>
              <p>{aboutText}</p>
              {c.name_en && c.name_en !== c.name && <p className="muted">In English: {c.name_en}</p>}
            </Panel>
          </div>
          {aboutBlock && <div className="mt-6">{aboutBlock}</div>}
          <div className="mt-6">
            <FactGrid items={aboutFacts} />
          </div>
          {c.course_url && (
            <p className="mt-6">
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
          {c.course_fee_text || c.university_fee_text ? (
            <div className="grid g-2">
              {c.course_fee_text && (
                <FeeCard title="Course fee" text={c.course_fee_text} meta={[c.course_fee_audience]} source={link(c.course_fee_source_url, "Course fee page")} />
              )}
              {c.university_fee_text && (
                <FeeCard
                  title={known ? `${c.study_level} fees at ${c.university_name}` : `Fees at ${c.university_name}`}
                  text={c.university_fee_text}
                  meta={[c.university_fee_audience, c.university_fee_basis]}
                  source={link(c.university_fee_source_url, "University fee page")}
                />
              )}
              {!(c.course_fee_text && c.university_fee_text) && <FeeCta course={c.name} university={c.university_name} />}
            </div>
          ) : (
            nothing(`The university has not published a fee for this course yet. Ask our experts for the current ${c.country_name} figure.`)
          )}
          <p className="small muted mt-6">
            <strong>Disclaimer:</strong> Fees change every year and differ for home and international students. The living cost depends on the city and the lifestyle you choose.
          </p>
          <div className="mt-4">{countryBlock(`Living costs in ${c.country_name}`, sections.costs, from, true)}</div>
        </>
      ),
    },
    {
      id: "eligibility",
      title: "Eligibility",
      children: (
        <>
          {c.entry_requirements || eligibilityBlock || level?.entry_label || req.length > 0 ? (
            <>
              {c.entry_requirements && (
                <Panel>
                  <h3 className="card-title">Entry requirements</h3>
                  <Points text={c.entry_requirements} spaced />
                </Panel>
              )}
              {eligibilityBlock && <div className={c.entry_requirements ? "mt-6" : undefined}>{eligibilityBlock}</div>}
              {(level?.entry_label || req.length > 0) && (
                <div className={c.entry_requirements || eligibilityBlock ? "mt-6" : undefined}>
                  <NumberedCards
                    items={[
                      ...(level?.entry_label ? [{ title: `Usual entry for ${level.name}`, text: level.entry_label }] : []),
                      ...req.map((r) => ({ title: r })),
                    ]}
                  />
                </div>
              )}
            </>
          ) : (
            nothing("The university has not published entry requirements for this course on the page we read. Check the official course page or ask our experts.")
          )}
          <div className="mt-8">{countryBlock(`Studying in ${c.country_name}: what to know`, sections.eligibility, from)}</div>
        </>
      ),
    },
    ...(sections.exams && sections.exams.length > 0
      ? [
          {
            id: "exams",
            title: `Exams for ${c.country_name}`,
            intro: "Tests you may need to take before you apply.",
            children: <CountryItems items={sections.exams.slice(0, 6)} sponsored="Sponsored" from={from} />,
          },
        ]
      : []),
    ...(others.length > 0
      ? [
          {
            id: "more-courses",
            title: `More ${main?.name ?? ""} courses at ${c.university_name}`.replace("  ", " "),
            intro: undefined,
            children: (
              <DataTable
                head={["Course", "Level", "Duration", "Intake"]}
                rows={others.slice(0, 8).map((o) => [<Link key={o.id} href={courseHref(o, country)}>{o.name}</Link>, o.study_level || "Not available", o.duration || "Not available", o.intake.length ? o.intake.join(", ") : "Not available"])}
              />
            ),
          },
        ]
      : []),
    {
      id: "intakes",
      title: "Intakes and deadlines",
      children: (
        <>
          {months.length > 0 || dateFacts.length > 0 || intakesBlock ? (
            <>
              {months.length > 0 && <MonthCards months={months} />}
              {dateFacts.length > 0 && (
                <div className={months.length > 0 ? "mt-6" : undefined}>
                  <FactGrid items={dateFacts} />
                </div>
              )}
              {intakesBlock && <div className={months.length > 0 || dateFacts.length > 0 ? "mt-6" : undefined}>{intakesBlock}</div>}
            </>
          ) : (
            nothing("The university has not published intake months or deadlines for this course on the page we read. Check the official course page.")
          )}
          <div className="mt-8">{countryBlock(`Intakes in ${c.country_name}`, sections.intakes, from)}</div>
        </>
      ),
    },
    {
      id: "scholarships",
      title: "Scholarships",
      intro: `Funding you can look at for study in ${c.country_name}.`,
      children:
        scholarshipsBlock || (sections.scholarships && sections.scholarships.length > 0) ? (
          <>
            {scholarshipsBlock}
            {sections.scholarships && sections.scholarships.length > 0 && (
              <div className={scholarshipsBlock ? "mt-8" : undefined}>
                <CountryItems items={sections.scholarships.slice(0, 6)} sponsored="Sponsored" from={from} />
              </div>
            )}
          </>
        ) : (
          nothing(`We are adding scholarships for ${c.country_name}. Ask our experts which ones you may qualify for.`)
        ),
    },
    {
      id: "documents",
      title: "Required documents",
      intro: docTable.fromList ? "Typically required for international applicants." : "A typical checklist. The university confirms the exact list when you apply.",
      children: (
        <>
          <DataTable
            head={hasDocNotes ? ["Type", "Document", "Notes"] : ["Type", "Document"]}
            rows={docTable.rows.map((r) => [<strong key="t">{r.type}</strong>, r.document, ...(hasDocNotes ? [r.note ?? ""] : [])])}
          />
          {docTable.footer && <p className="small muted mt-4">{docTable.footer}</p>}
          {!docTable.fromList && documentsBlock && (
            <div className="mt-8">
              <h3 className="card-title course-block-title">From the university&apos;s page</h3>
              {documentsBlock}
            </div>
          )}
        </>
      ),
    },
    {
      id: "admission",
      title: "Admission",
      intro: "How an application to this course works.",
      children: (
        <>
          <NumberedCards
            items={[
              { title: "Check the requirements", text: "Read the entry requirements and pick the intake you want." },
              { title: "Prepare your documents", text: "Gather your documents and, if needed, an English-language test." },
              { title: "Apply to the university", text: c.course_url ? "Use the application link on the official course page." : "Apply on the university's own application page." },
              { title: "Accept and get your visa", text: "Accept your offer, pay the deposit and apply for your student visa." },
            ]}
          />
          {admissionBlock && <div className="mt-6">{admissionBlock}</div>}
          {c.course_url && (
            <p className="mt-6">
              <a className="btn btn-primary btn-sm" href={withUtm(c.course_url)} target="_blank" rel="noopener noreferrer">
                Official course page
              </a>
            </p>
          )}
          <div className="mt-8">{countryBlock(`Applying in ${c.country_name}`, sections.applications, from)}</div>
          {c.country_slug && (
            <div className="mt-8">
              <VisaSummary
                country={{ slug: c.country_slug, name: c.country_name, country_code: c.country_code }}
                heading={`Student visa for ${c.country_name}`}
                fallback={countryBlock(`Student visa for ${c.country_name}`, sections.visa, from)}
              />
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
            { q: `What is ${c.name}?`, a: aboutText },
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
    ...(sections.exams && sections.exams.length > 0 ? [{ id: "exams", label: "Exams" }] : []),
    ...(others.length > 0 ? [{ id: "more-courses", label: "More courses" }] : []),
    { id: "intakes", label: "Intakes" },
    { id: "scholarships", label: "Scholarships" },
    { id: "documents", label: "Documents" },
    { id: "admission", label: "Admission" },
    { id: "faq", label: "FAQ" },
  ];

  const leadCtx = { subjects: allSubjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })), ...(main && { subject: main.name }), ...(c.specializations[0] && { specialization: c.specializations[0].name }), ...(level && { level: level.name }) };
  const siteLead = c.university_website ? await withLeadOptions(leadCtx) : undefined;

  return (
    <main>
      <DetailHero
        crumbs={[
          { label: "Home", href: "/" },
          { label: c.university_name, href: `/universities/${c.university_slug}` },
          ...(c.study_level
            ? [{ label: c.study_level, href: c.study_level_slug ? `/universities/${c.university_slug}/courses/${c.study_level_slug}` : undefined }]
            : []),
          { label: c.name },
        ]}
        tile={<CountryTile code={flag} />}
        title={withHighlight(`{${c.name.replace(/[{}]/g, "")}}`)}
        lead={`${c.university_name}${place ? ` - ${place}` : ""}`}
        destination={c.country_slug ? c.country_name : undefined}
        facts={[
          { icon: GraduationCap, label: "Study level", value: (known ? c.study_level : levelLabel) || <NotAvailable /> },
          { icon: Clock, label: "Duration", value: c.duration || <NotAvailable /> },
          { icon: Calendar, label: "Intake", value: intake || <NotAvailable /> },
          {
            icon: Building2,
            label: "University link",
            value: c.university_website ? <UniversityWebsiteLink name={c.university_name} url={c.university_website} lead={siteLead} /> : <NotAvailable />,
          },
          { icon: Layers, label: "Study mode", value: c.study_mode || <NotAvailable /> },
          {
            icon: Wallet,
            label: "Fee",
            // the API sends a number read from the published fee text ("€8,410 per year", "From 18.200 €", "Typical: ...", "Semester fee: ...");
            // no fee text, or text without any number -> Not available
            value: c.fee || <NotAvailable />,
          },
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
      <LeadBand about={c.name} lead={leadCtx} />
    </main>
  );
}

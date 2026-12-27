import { Fragment } from "react";
import Link from "next/link";
import { BadgeCheck, CalendarDays, Clock, Landmark, Monitor, Target, Wallet } from "lucide-react";
import { FactGrid, NumberedCards, Panel } from "@/components/shared/CoursePanels";
import ExamCard from "@/components/exams/ExamCard";
import { guideBodies } from "@/components/exams/ExamGuide";
import { examNextSteps } from "@/components/exams/ExamsView";
import { Flag } from "@/components/shared/Flag";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { DataTable, DetailHero, Faq, InfoTable, LeadBand, NextStepsBand, Note, NotAvailable, withHighlight } from "@/components/shared/ui";
import { getCountries, getSubjects } from "@/lib/api";
import { slug } from "@/lib/consultants";
import { EXAM_DETAILS_CHECKED, type ExamDetails } from "@/lib/exam-details";
import { EXAM_GUIDES } from "@/lib/exam-guides";
import { EXAM_PLACES } from "@/lib/exam-places";
import { EXAM_CATEGORIES, getExams, type Exam } from "@/lib/exams";
import { codeForName } from "@/lib/flags";
import { withUtm } from "@/lib/utm";

const PLACES_SHOWN = 24;

// /exams/<slug> : one exam. A field we could not confirm shows "Not available" (lib/exam-details.ts), never a guess.
export default async function ExamView({ exam: e, details: d }: { exam: Exam; details: ExamDetails }) {
  const [subjects, countries] = await Promise.all([getSubjects().catch(() => []), getCountries()]);
  const category = EXAM_CATEGORIES.find((c) => c.id === e.category)!;
  const similar = getExams().filter((x) => x.slug !== e.slug && x.category === e.category && x.language === e.language);
  const official = d.sources?.[0];
  const officialLink = official && (
    <p className="mt-6">
      <a className="btn btn-primary" href={withUtm(official)} target="_blank" rel="noopener noreferrer">
        Official website
      </a>
    </p>
  );
  const NA = <NotAvailable />;
  const forLevel = d.level ? ` These are for ${d.level}.` : "";
  // popular destinations first when an exam is used in very many places
  const popular = new Set(countries.filter((c) => c.is_popular).map((c) => c.name));
  const places = [...e.places].sort((a, b) => Number(popular.has(b)) - Number(popular.has(a)));

  const sections: (BandItem & { tab: string })[] = [
    {
      id: "overview",
      tab: "Overview",
      title: `${e.name} at a glance`,
      children: (
        <>
          <Panel>
            {d.about && <p>{d.about}</p>}
            <ul>
              {d.full && (
                <li>
                  <strong>Full name:</strong> {d.full}
                </li>
              )}
              <li>
                <strong>Mainly used for:</strong> {e.use}
              </li>
              {d.by && (
                <li>
                  <strong>Run by:</strong> {d.by}
                </li>
              )}
            </ul>
          </Panel>
          {d.note && (
            <div className="mt-6">
              <Note>{d.note}</Note>
            </div>
          )}
        </>
      ),
    },
    {
      id: "syllabus",
      tab: "Syllabus",
      title: `${e.name} syllabus and sections`,
      intro: d.parts ? `What each part tests.${forLevel}` : null,
      children: d.parts ? (
        <div className="exam-table">
          <DataTable
            head={["Section", "What it tests, questions and time"]}
            rows={d.parts.map(([name, tests, length]) => [
              <strong key="n">{name}</strong>,
              <Fragment key="t">
                {tests}
                {length && <div className="small muted">{length}</div>}
              </Fragment>,
            ])}
          />
        </div>
      ) : (
        NA
      ),
    },
    {
      id: "duration",
      tab: "Duration",
      title: `${e.name} duration and format`,
      children: (
        <FactGrid
          items={[
            { icon: Clock, label: "Total time", value: d.duration ?? NA },
            { icon: Monitor, label: "How you take it", value: d.mode ?? NA },
            { icon: CalendarDays, label: "When", value: d.when ?? "Check the dates on the official website" },
          ]}
        />
      ),
    },
    {
      id: "fees",
      tab: "Fees",
      title: `${e.name} fees`,
      children: (
        <>
          <div className="exam-table">
            <InfoTable
              rows={[
                ["Fee in US dollars", <strong key="u">{d.usd}</strong>],
                ...(d.fee ? ([["Official price", d.fee]] as [string, string][]) : []),
                ["Good to know", d.feeNote ?? "Check the price on the official website when you book."],
              ]}
            />
          </div>
          <p className="source mt-4">Checked on {EXAM_DETAILS_CHECKED}. "About" means an estimate. Fees and exchange rates change, so confirm on the official website before you pay.</p>
        </>
      ),
    },
    {
      id: "scores",
      tab: "Scores",
      title: `${e.name} scores and validity`,
      children: (
        <FactGrid
          items={[
            { icon: Target, label: "Score", value: d.score ?? NA },
            { icon: BadgeCheck, label: "How long it is valid", value: d.validity ?? NA },
          ]}
        />
      ),
    },
    {
      id: "countries",
      tab: "Where it is used",
      title: `Where ${e.name} is used`,
      intro: e.language ? `Places where universities may ask for ${e.language}. Each university decides which tests it accepts.` : "Each university decides which exams it accepts, so check its page.",
      viewAll: false,
      children:
        places.length > 0 ? (
          <>
            <div className="cons-tiles">
              {places.slice(0, PLACES_SHOWN).map((name) => {
                const c = countries.find((x) => x.name === name);
                const entrance = !e.language && e.category !== "english" && EXAM_PLACES.find((p) => p.name === name)?.entrance;
                return (
                  <Link className="card cons-tile" href={`/exams?country=${slug(name)}#search`} key={name}>
                    <Flag code={c?.country_code ?? codeForName(name)} w={28} h={20} />
                    <span>
                      <strong>{name}</strong>
                      {entrance && <span className="caption muted">{entrance}</span>}
                    </span>
                  </Link>
                );
              })}
            </div>
            {(places.length > PLACES_SHOWN || e.more) && (
              <p className="muted mt-4">
                {places.length > PLACES_SHOWN ? `And ${places.length - PLACES_SHOWN} more places. ` : "Some universities in other countries use it too. "}
                <Link className="link" href="/exams#search">
                  Search by country
                </Link>
              </p>
            )}
          </>
        ) : (
          <Panel>
            <p>{e.use}. It is not tied to one country, so ask your university whether it needs it.</p>
          </Panel>
        ),
    },
    {
      id: "register",
      tab: "How to book",
      title: `How to book ${e.name}`,
      children: (
        <>
          <NumberedCards
            items={[
              { title: "Check that you need it", text: "Read your course page and the visa rules. Note the score they ask for and the last date they accept." },
              { title: "Choose a date", text: "Leave time for your results to arrive before the application deadline, and for a second try if you need one." },
              { title: "Book on the official website", text: "Use the same name as in your passport, and check which ID you must bring." },
            ]}
          />
          {officialLink}
        </>
      ),
    },
    ...(similar.length > 0
      ? [
          {
            id: "similar",
            tab: "Similar exams",
            title: e.language ? `Other ${e.language} tests` : "Similar exams",
            intro: "Compare before you choose.",
            children: (
              <div className="subj-grid">
                {similar.slice(0, 6).map((x) => (
                  <ExamCard key={x.slug} exam={x} />
                ))}
              </div>
            ),
          },
        ]
      : []),
    {
      id: "faq",
      tab: "FAQ",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            { q: `What is ${e.name} used for?`, a: `${e.use}.` },
            ...(d.duration ? [{ q: `How long does ${e.name} take?`, a: `${d.duration}.` }] : []),
            { q: `How much does ${e.name} cost?`, a: [`${d.usd}.`, d.fee && `The official price is ${d.fee}.`, d.feeNote].filter(Boolean).join(" ") },
            ...(d.validity ? [{ q: `How long is a ${e.name} result valid?`, a: `${d.validity}.` }] : []),
            { q: `What ${e.name} score do I need?`, a: "It depends on the university and the course. Check the entry requirements on the course page." },
          ]}
        />
      ),
    },
  ];

  // an exam with a full guide shows it in the same sections; the official website button stays under "How to book"
  const guide = EXAM_GUIDES[e.slug] && guideBodies(e.name, EXAM_GUIDES[e.slug]);
  const items = sections.map((s) => {
    const full = guide?.[s.id];
    if (!full) return s;
    return { ...s, ...full, children: <div className="exam-guide">{full.children}{s.id === "register" && officialLink}</div> };
  });

  return (
    <main>
      <DetailHero
        crumbs={[{ label: "Home", href: "/" }, { label: "Exams", href: "/exams" }, { label: category.tab, href: `/exams#${category.id}` }, { label: e.name }]}
        title={withHighlight(`{${e.name}} {exam}: syllabus, duration and fees`)}
        lead={d.about ?? e.use}
        facts={[
          { icon: Clock, label: "Duration", value: d.duration ?? NA },
          { icon: Wallet, label: "Fee", value: d.usd },
          { icon: BadgeCheck, label: "Valid for", value: d.validity ?? NA },
          { icon: Landmark, label: "Run by", value: d.by ?? NA },
        ]}
      />
      <SubNav items={items.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={items} about="exam" />
      <NextStepsBand items={examNextSteps} />
      <LeadBand about="studying" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

import Link from "next/link";
import { BadgeCheck, Clock, Landmark, Wallet } from "lucide-react";
import { Panel } from "@/components/shared/CoursePanels";
import ExamCard from "@/components/exams/ExamCard";
import { guideBodies } from "@/components/exams/ExamGuide";
import { examNextSteps } from "@/components/exams/ExamsView";
import { Flag } from "@/components/shared/Flag";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, LeadBand, NextStepsBand, NotAvailable, withHighlight } from "@/components/shared/ui";
import { getCountries, getExamList, getSubjects } from "@/lib/api";
import { slug } from "@/lib/consultants";
import type { ExamPage } from "@/lib/exams";
import { codeForName } from "@/lib/flags";
import { safeHref } from "@/lib/url";
import { withUtm } from "@/lib/utm";

const PLACES_SHOWN = 24;

// /exams/<slug> : one exam (GET /api/exams/<slug>). A field we could not confirm is null and shows "Not available", never a guess.
export default async function ExamView({ exam: e, details: d, guide: g }: ExamPage) {
  const [subjects, countries, list] = await Promise.all([getSubjects().catch(() => []), getCountries(), getExamList()]);
  const category = list.categories.find((c) => c.id === e.category)!;
  const similar = list.exams.filter((x) => x.slug !== e.slug && x.category === e.category && x.language === e.language);
  const official = safeHref(d.official);
  const officialLink = official && (
    <p className="mt-6">
      <a className="btn btn-primary" href={withUtm(official)} target="_blank" rel="noopener noreferrer">
        Official website
      </a>
    </p>
  );
  const NA = <NotAvailable />;
  // popular destinations first when an exam is used in very many places
  const popular = new Set(countries.filter((c) => c.is_popular).map((c) => c.name));
  const places = [...e.places].sort((a, b) => Number(popular.has(b)) - Number(popular.has(a)));
  const guide = guideBodies(e.name, g);
  // a section whose body is the exam's guide; the official website button stays under "How to book"
  const fromGuide = (id: string, tab: string, title: string): BandItem & { tab: string } => ({
    id,
    tab,
    title,
    intro: guide[id].intro,
    children: (
      <div className="exam-guide">
        {guide[id].children}
        {id === "register" && officialLink}
      </div>
    ),
  });

  const sections: (BandItem & { tab: string })[] = [
    fromGuide("overview", "Overview", `${e.name} at a glance`),
    fromGuide("syllabus", "Syllabus", `${e.name} syllabus and sections`),
    fromGuide("duration", "Duration", `${e.name} duration and format`),
    fromGuide("fees", "Fees", `${e.name} fees`),
    fromGuide("scores", "Scores", `${e.name} scores and validity`),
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
                const entrance = !e.language && e.category !== "english" && list.places.find((p) => p.name === name)?.entrance;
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
    fromGuide("register", "How to book", `How to book ${e.name}`),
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
    fromGuide("faq", "FAQ", "Frequently asked questions"),
  ];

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
      <SubNav items={sections.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={sections} about="exam" />
      <NextStepsBand items={examNextSteps} />
      <LeadBand about="studying" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

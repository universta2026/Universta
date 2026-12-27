import { Award, CalendarClock, FileCheck, Globe, Languages, MessageCircle, Plane } from "lucide-react";
import { NumberedCards, Panel } from "@/components/shared/CoursePanels";
import ExamCard from "@/components/exams/ExamCard";
import ExamFinder, { GoalLink } from "@/components/exams/ExamFinder";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { DataTable, DetailHero, Faq, LeadBand, NextStepsBand, Note, withHighlight } from "@/components/shared/ui";
import { getCountries, getSubjects } from "@/lib/api";
import { EXAM_PLACES } from "@/lib/exam-places";
import { EXAM_CATEGORIES, EXAM_GOALS, EXAM_NOTES, EXAMS_UPDATED, getExams, type ExamCategory } from "@/lib/exams";
import { codeForName } from "@/lib/flags";

const NOTES: Partial<Record<ExamCategory, string[]>> = { english: [EXAM_NOTES.migration], health: [EXAM_NOTES.neet, EXAM_NOTES.licensing] };

// /exams : overview, search, then one section of exam cards per category. A card opens /exams/<slug> (ExamView).
export default async function ExamsView() {
  const [subjects, countries] = await Promise.all([getSubjects().catch(() => []), getCountries()]);
  const byName = new Map(countries.map((c) => [c.name, c]));
  const exams = getExams();
  const places = [...EXAM_PLACES]
    .sort((a, b) => a.name.localeCompare(b.name))
    .map((p) => {
      const c = byName.get(p.name);
      return { ...p, code: c?.country_code ?? codeForName(p.name), href: c ? `/study-abroad/${c.slug}` : null };
    });

  const items: (BandItem & { tab: string })[] = [
    {
      id: "overview",
      tab: "Overview",
      title: "Exams for studying abroad",
      children: (
        <>
          <Panel>
            <p>
              Most students need one language test, and some courses also ask for an admission exam. Which ones depends on your level, your subject and the country. Your university has the final word, so check its page before you book.
            </p>
          </Panel>
          <div className="mt-6">
            <DataTable head={["What you want to study", "Typical exams"]} rows={EXAM_GOALS.map((g) => [<GoalLink key="g" goal={g.value} label={g.label} />, g.typical])} />
          </div>
        </>
      ),
    },
    {
      id: "search",
      tab: "Search",
      title: "Find the exams you need",
      intro: "Search for an exam, or tell us what and where you want to study.",
      children: <ExamFinder exams={exams} goals={EXAM_GOALS} places={places} notes={EXAM_NOTES} />,
    },
    ...EXAM_CATEGORIES.map(({ id, tab, title, intro }) => ({
      id,
      tab,
      title,
      intro,
      children: (
        <>
          <div className="subj-grid">
            {exams
              .filter((e) => e.category === id)
              .map((e) => (
                <ExamCard key={e.slug} exam={e} />
              ))}
          </div>
          {NOTES[id]?.map((n) => (
            <div className="mt-4" key={n}>
              <Note>{n}</Note>
            </div>
          ))}
        </>
      ),
    })),
    {
      id: "before",
      tab: "Before you book",
      title: "Before you book an exam",
      children: (
        <NumberedCards
          items={[
            { title: "Check the official websites", text: "Requirements change often. Check the university and visa websites first." },
            { title: "Watch out for old lists", text: EXAM_NOTES.ended },
            { title: "Ask about the university's own test", text: "This list covers the major exams, not every university's own test." },
          ]}
        />
      ),
    },
    {
      id: "faq",
      tab: "FAQ",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            { q: "Which English test should I take?", a: "IELTS Academic is accepted almost everywhere. TOEFL iBT and PTE Academic are also widely used. Check which tests your university and your visa accept before you book." },
            { q: "Can I use the Duolingo English Test?", a: "Many universities accept it, especially in the USA, but it is often not accepted for visas. Check both before you book." },
            { q: "Do I need the SAT or ACT for a bachelor's degree?", a: "Only for some universities, mainly in the USA. Other countries can have their own exam, such as TestAS in Germany or the EJU in Japan." },
            { q: "GMAT or GRE for an MBA?", a: "MBA programs typically ask for the GMAT or the GRE. Check which one your program accepts." },
            { q: "Do I need NEET to study MBBS abroad?", a: "If you are an Indian student and want to practise in India later, NEET-UG is generally required." },
          ]}
        />
      ),
    },
  ];

  return (
    <main>
      <DetailHero
        crumbs={[{ label: "Home", href: "/" }, { label: "Exams" }]}
        title={withHighlight("Which {exams} do you need to {study abroad}?")}
        lead="English tests, admission exams and language tests, by what you want to study and where."
        facts={[
          { icon: FileCheck, label: "Exams listed", value: String(exams.length) },
          { icon: Globe, label: "Countries and territories", value: String(places.length) },
          { icon: Languages, label: "Languages tested", value: String(new Set(exams.flatMap((e) => e.language ?? [])).size + 1) }, // + English
          { icon: CalendarClock, label: "List updated", value: EXAMS_UPDATED },
        ]}
      />
      <SubNav items={items.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={items} about="exam" />
      <NextStepsBand items={examNextSteps} />
      <LeadBand about="studying" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

export const examNextSteps = [
  { icon: Globe, title: "Study abroad", desc: "Compare countries", key: "study-abroad" },
  { icon: Plane, title: "Student visa", desc: "Documents, fees and steps", key: "student-visa" },
  { icon: Award, title: "Scholarships", desc: "Funding for your studies", key: "scholarships" },
  { icon: MessageCircle, title: "Find a consultant", desc: "Advisers near you", key: "consultants" },
];

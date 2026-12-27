import type { ReactNode } from "react";
import ChipTabs from "@/components/exams/ChipTabs";
import { NumberedCards, Panel } from "@/components/shared/CoursePanels";
import { DataTable, Faq, Note, Ticks } from "@/components/shared/ui";
import type { ExamGuide } from "@/lib/exam-guides";
import { withUtm } from "@/lib/utm";

const Sub = ({ title, text, children }: { title: string; text?: string; children: ReactNode }) => (
  <div className="exam-sub">
    <h3 className="t-h3">{title}</h3>
    {text && <p className="muted mt-2">{text}</p>}
    <div className="mt-4">{children}</div>
  </div>
);

// Table that wraps on phones; the first column is the label.
const Table = ({ head, rows }: { head: string[]; rows: string[][] }) => (
  <div className="exam-table">
    <DataTable head={head} rows={rows.map(([first, ...rest]) => [<strong key="f">{first}</strong>, ...rest])} />
  </div>
);

// The bodies of the exam page's sections (by section id) for an exam that has a full guide (lib/exam-guides.ts).
export function guideBodies(name: string, g: ExamGuide): Record<string, { intro: string | null; children: ReactNode }> {
  return {
    overview: {
      intro: null,
      children: (
        <>
          <Panel>
            {g.intro.map((p) => (
              <p key={p}>{p}</p>
            ))}
          </Panel>
          <Sub title={`Do you need ${name}?`}>
            <Table head={["Your situation", "What to do"]} rows={g.need.map((n) => [n.situation, n.answer])} />
          </Sub>
          <Sub title="Which version is yours?" text="They have similar names, so check before you book.">
            <Table head={["Test", "Who it is for", "What is different"]} rows={g.versions.map((v) => [v.name, v.who, v.differs])} />
          </Sub>
        </>
      ),
    },
    syllabus: {
      intro: "Choose a section to see what is in it, what to study and how to practise.",
      children: (
        <>
          <ChipTabs
            tabs={g.sections.map((s) => ({
              id: s.id,
              label: s.name,
              body: (
                <div className="exam-section">
                  <h3 className="t-h3">{s.name}</h3>
                  <div className="tags mt-2">
                    <span className="tag tag-blue">{s.time}</span>
                    <span className="tag tag-blue">{s.questions}</span>
                  </div>
                  <p className="mt-4">{s.summary}</p>
                  <h4 className="card-title">What is in it</h4>
                  <Table head={["Part", "What happens", "How much"]} rows={s.parts.map((p) => [p.part, p.what, p.amount])} />
                  {s.types.length > 0 && (
                    <>
                      <h4 className="card-title">{s.criteria.length > 0 ? "What you may be asked to write" : "Types of question"}</h4>
                      <Table head={["Type", "What you do"]} rows={s.types.map((t) => [t.type, t.task])} />
                    </>
                  )}
                  {s.criteria.length > 0 && (
                    <>
                      <h4 className="card-title">How the examiner marks you</h4>
                      <Table head={["Marking point", "What it means"]} rows={s.criteria.map((c) => [c.name, c.meaning])} />
                    </>
                  )}
                  <div className="grid g-2 mt-6">
                    <div className="card">
                      <h4 className="card-title">What to study</h4>
                      <Ticks items={s.study} />
                    </div>
                    <div className="card">
                      <h4 className="card-title">How to practise</h4>
                      <Ticks items={s.practise} />
                    </div>
                  </div>
                  <h4 className="card-title">{s.example.title}</h4>
                  <Panel>
                    {s.example.text.map((t) => (
                      <p key={t}>{t}</p>
                    ))}
                    <p>
                      <strong>{s.criteria.length > 0 ? "How to answer: " : "Answer: "}</strong>
                      {s.example.answer}
                    </p>
                  </Panel>
                  <h4 className="card-title">Be careful</h4>
                  <ul className="exam-list">
                    {s.rules.map((r) => (
                      <li key={r}>{r}</li>
                    ))}
                  </ul>
                </div>
              ),
            }))}
          />
          <p className="source mt-6">The examples are written by us to show the style. They are not real test questions.</p>
        </>
      ),
    },
    duration: {
      intro: "How long each section takes, and the ways you can take the test.",
      children: (
        <>
          <Table head={["Section", "Time", "What you do"]} rows={g.schedule.map((s) => [`${s.order}. ${s.section}`, s.time, s.work])} />
          <p className="mt-4">{g.scheduleNote}</p>
          <Sub title={`Ways to take ${name}`}>
            <div className="grid g-3">
              {g.ways.map((w) => (
                <div className="card" key={w.name}>
                  <h4 className="card-title">{w.name}</h4>
                  <dl className="exam-dl">
                    {[["Where", w.where], ["Writing", w.writing], ["Speaking", w.speaking], ["Results", w.results]].map(([k, v]) => (
                      <div key={k}>
                        <dt>{k}</dt>
                        <dd>{v}</dd>
                      </div>
                    ))}
                  </dl>
                </div>
              ))}
            </div>
            <div className="mt-6">
              <Note>{g.waysNote}</Note>
            </div>
          </Sub>
          <Sub title="On the day of the test">
            <Ticks items={g.testDay} />
          </Sub>
        </>
      ),
    },
    fees: {
      intro: "There is no single world price. Each country sets its own.",
      children: (
        <>
          <Table head={["Where you take it", "Local price", "About"]} rows={g.fees.map((f) => [f.country, f.local, f.usd])} />
          <p className="source mt-4">{g.feesNote} Confirm the price when you book.</p>
          <Sub title="Other costs you may meet" text="You only pay these if you need them. Prices are for India; other countries set their own.">
            <Table head={["What", "When you need it", "Price in India"]} rows={g.extraFees.map((f) => [f.what, f.when, f.india])} />
          </Sub>
        </>
      ),
    },
    scores: {
      intro: "How your answers become a band, what each band means, and what to do with your result.",
      children: (
        <>
          <h3 className="t-h3">How your overall band is calculated</h3>
          <div className="mt-4">
            <NumberedCards items={g.scoreSteps} />
          </div>
          <div className="mt-6">
            <Table
              head={["Your four bands", "Average", "Overall band"]}
              rows={g.overall.map((o) => [[o.listening, o.reading, o.writing, o.speaking].join(" + "), o.average, o.band])}
            />
          </div>
          <Sub title="Listening and Reading: marks out of 40" text="One mark for each correct answer, and a wrong answer only means no mark. About how many you need:">
            <Table head={["Band", "Listening", "Reading (Academic)"]} rows={g.marks.map((m) => [`Band ${m.band}`, `${m.listening} of 40`, `${m.reading} of 40`])} />
            <p className="source mt-4">These are official averages. The exact number changes a little with each test.</p>
          </Sub>
          <Sub title="Writing and Speaking: marked by an examiner">
            <Table
              head={["Section", "How your band is worked out"]}
              rows={g.sections
                .filter((s) => s.criteria.length > 0)
                .map((s) => [s.name, `The examiner gives a band for four points: ${s.criteria.map((c) => c.name.replace(/ \(.*/, "").toLowerCase()).join(", ")}. All four count the same. ${s.id === "writing" ? "Task 2 counts twice as much as Task 1." : "Their average is your band."}`])}
            />
          </Sub>
          <Sub title="What each band means">
            <Table head={["Band", "What it says about your English"]} rows={g.bands.map((b) => [`${b.band} ${b.level}`, b.meaning])} />
          </Sub>
          <Sub title="What band do you need?" text="It depends on your university and course. These are real examples:">
            <Table head={["Where", "Overall", "Lowest in any section"]} rows={g.targets.map((t) => [t.where, t.overall, t.each])} />
          </Sub>
          <Sub title="After you get your result">
            <NumberedCards items={g.after} />
          </Sub>
        </>
      ),
    },
    register: {
      intro: "From choosing a band to sending your result, in order.",
      children: (
        <>
          <NumberedCards items={g.steps} />
          <Sub title="Helpful official pages">
            <ul className="exam-list">
              {g.links.map((l) => (
                <li key={l.url}>
                  <a className="link" href={withUtm(l.url)} target="_blank" rel="noopener noreferrer">
                    {l.label}
                  </a>
                </li>
              ))}
            </ul>
          </Sub>
        </>
      ),
    },
    faq: { intro: null, children: <Faq items={g.faq} /> },
  };
}

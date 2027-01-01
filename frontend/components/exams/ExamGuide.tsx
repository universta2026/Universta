import type { ReactNode } from "react";
import ChipTabs from "@/components/exams/ChipTabs";
import { NumberedCards, Panel } from "@/components/shared/CoursePanels";
import { DataTable, Faq, Note, Ticks } from "@/components/shared/ui";
import type { ExamGuide } from "@/lib/exams";

const Sub = ({ title, text, children }: { title: string; text?: string | null; children: ReactNode }) => (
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

// The bodies of the exam page's sections, by section id, from the exam's guide (GET /api/exams/<slug>).
export function guideBodies(name: string, g: ExamGuide): Record<string, { intro: string | null; children: ReactNode }> {
  const marked = g.sections.filter((s) => s.marking);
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
          {g.versions.length > 0 && (
            <Sub title="Which version is yours?" text="They have similar names, so check before you book.">
              <Table head={["Test", "Who it is for", "What is different"]} rows={g.versions.map((v) => [v.name, v.who, v.differs])} />
            </Sub>
          )}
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
                      <h4 className="card-title">{s.criteria.length > 0 ? "What you may be asked to do" : "Types of question"}</h4>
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
                  {s.example && (
                    <>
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
                    </>
                  )}
                  {s.rules.length > 0 && (
                    <>
                      <h4 className="card-title">Be careful</h4>
                      <ul className="exam-list">
                        {s.rules.map((r) => (
                          <li key={r}>{r}</li>
                        ))}
                      </ul>
                    </>
                  )}
                </div>
              ),
            }))}
          />
          {g.sections.some((s) => s.example) && <p className="source mt-6">The examples are written by us to show the style. They are not real test questions.</p>}
        </>
      ),
    },
    duration: {
      intro: "How long each part takes, and what happens on the day.",
      children: (
        <>
          <Table head={["Section", "Time", "What you do"]} rows={g.schedule.map((s) => [`${s.order}. ${s.section}`, s.time, s.work ?? ""])} />
          <p className="mt-4">{g.scheduleNote}</p>
          {g.ways.length > 0 && (
            <Sub title={`Ways to take ${name}`}>
              <div className="grid g-3">
                {g.ways.map((w) => (
                  <div className="card" key={w.name}>
                    <h4 className="card-title">{w.name}</h4>
                    <dl className="exam-dl">
                      {[["Where", w.where], ["How", w.how], ["Results", w.results]].map(([k, v]) => (
                        <div key={k}>
                          <dt>{k}</dt>
                          <dd>{v}</dd>
                        </div>
                      ))}
                    </dl>
                  </div>
                ))}
              </div>
              {g.waysNote && (
                <div className="mt-6">
                  <Note>{g.waysNote}</Note>
                </div>
              )}
            </Sub>
          )}
          <Sub title="On the day of the test">
            <Ticks items={g.testDay} />
          </Sub>
        </>
      ),
    },
    fees: {
      intro: g.feesIntro,
      children: (
        <>
          <Table head={["What you pay for", "Local price", "In US dollars"]} rows={g.fees.map((f) => [f.where, f.local, f.usd])} />
          <p className="source mt-4">{g.feesNote} Confirm the price when you book.</p>
          {g.extraFees.length > 0 && (
            <Sub title="Other costs you may meet" text={`You only pay these if you need them. ${g.extraFeesNote ?? ""}`}>
              <Table head={["What", "When you need it", "Price"]} rows={g.extraFees.map((f) => [f.what, f.when ?? "", f.price])} />
            </Sub>
          )}
        </>
      ),
    },
    scores: {
      intro: "How your answers become a score, what it means, and what to do with your result.",
      children: (
        <>
          <h3 className="t-h3">How your score is worked out</h3>
          <div className="mt-4">
            <NumberedCards items={g.scoreSteps} />
          </div>
          {g.scoreTables.map((t) => (
            <Sub key={t.title} title={t.title} text={t.text}>
              <Table head={t.head} rows={t.rows} />
              {t.note && <p className="source mt-4">{t.note}</p>}
            </Sub>
          ))}
          {marked.length > 0 && (
            <Sub title="Parts marked by an examiner">
              <Table head={["Section", "How it is marked"]} rows={marked.map((s) => [s.name, s.marking!])} />
            </Sub>
          )}
          {g.levels.length > 0 && (
            <Sub title="What the scores mean">
              <Table head={["Score", "Level", "What it says"]} rows={g.levels.map((l) => [l.score, l.level, l.meaning])} />
            </Sub>
          )}
          {g.targets.length > 0 && (
            <Sub title="What score do you need?" text="It depends on your university and course. These are real examples:">
              <Table head={["Where", "Score", "Details"]} rows={g.targets.map((t) => [t.where, t.score, t.detail])} />
            </Sub>
          )}
          <Sub title="After you get your result">
            <NumberedCards items={g.after} />
          </Sub>
        </>
      ),
    },
    register: {
      intro: "From choosing the test to sending your result, in order.",
      children: <NumberedCards items={g.steps} />,
    },
    faq: { intro: null, children: <Faq items={g.faq} /> },
  };
}

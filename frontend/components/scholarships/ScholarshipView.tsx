import type { ReactNode } from "react";
import { Banknote, CalendarClock, ClipboardList, ExternalLink, GraduationCap, Landmark, MapPin, Users, Wallet } from "lucide-react";
import { CheckCards, FactGrid, NumberedCards, Panel } from "@/components/shared/CoursePanels";
import { Flag } from "@/components/shared/Flag";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, InfoTable, LeadBand, Note, Ticks, withHighlight } from "@/components/shared/ui";
import { getCountries, getSubjects } from "@/lib/api";
import { slug } from "@/lib/consultants";
import { codeForName } from "@/lib/flags";
import { getScholarships } from "@/lib/scholarship-list";
import { COVERAGE, coversOf, day, FUNDING, METHODS, placeOf, roundOf, SCHOLARSHIPS_CHECKED, toItem, type Scholarship } from "@/lib/scholarships";
import { withUtm } from "@/lib/utm";
import ScholarshipCard, { StateTag } from "./ScholarshipCard";

// /scholarships/<slug> : one scholarship. What we could not confirm points to the official website, never a guess (lib/scholarship-list.ts).
export default async function ScholarshipView({ scholarship: s }: { scholarship: Scholarship }) {
  const [subjects, countries] = await Promise.all([getSubjects().catch(() => []), getCountries()]);
  const codeOf = (name: string) => countries.find((c) => c.name === name)?.country_code ?? codeForName(name);
  const place = placeOf(s);
  const round = roundOf(s);
  const method = METHODS[s.method];
  const levels = s.levels.join(", ");
  const funding = s.funding ? FUNDING[s.funding].label : "Varies";
  const covers = coversOf(s);
  const official = withUtm(s.sources[0]);

  const officialLink = (text: string) => (
    <a className="link" href={official} target="_blank" rel="noopener noreferrer">
      {text}
    </a>
  );
  const small = (text: string) => <p className="source mt-4">{text}</p>;
  const missing = (what: string) => (
    <Panel>
      <p>
        We could not confirm {what}. See the {officialLink("official website")}.
      </p>
    </Panel>
  );
  const lines = (items: string[]) => (
    <Panel>
      <ul style={{ marginTop: 0 }}>
        {items.map((t) => (
          <li key={t}>{t}</li>
        ))}
      </ul>
    </Panel>
  );
  const country = (name: string, href?: string) => {
    const inner = (
      <>
        <Flag code={codeOf(name)} w={20} h={14} /> {name}
      </>
    );
    return href ? (
      <a className="chip" key={name} href={href}>
        {inner}
      </a>
    ) : (
      <span className="tag tag-cloud" key={name}>
        {inner}
      </span>
    );
  };

  // Same destination first, then same level, then same funding.
  const score = (x: Scholarship) => (x.where.some((w) => s.where.includes(w)) ? 4 : 0) + (x.levels.some((l) => s.levels.includes(l)) ? 2 : 0) + (x.funding === s.funding ? 1 : 0);
  const related = getScholarships().filter((x) => x.slug !== s.slug).sort((a, b) => score(b) - score(a)).slice(0, 3);

  const items: (BandItem & { tab: string })[] = [
    {
      id: "overview",
      tab: "Overview",
      title: "Overview",
      children: (
        <>
          <Panel>
            <p>{s.about}</p>
          </Panel>
          <div className="mt-6">
            <FactGrid
              items={[
                { icon: Landmark, label: "Provider", value: s.by },
                { icon: Banknote, label: "Amount", value: s.amount },
                { icon: Users, label: "Eligible students", value: s.students },
                { icon: ClipboardList, label: "Application method", value: method.label },
              ]}
            />
          </div>
          {s.note && (
            <div className="mt-6">
              <Note>{s.note}</Note>
            </div>
          )}
        </>
      ),
    },
    {
      id: "who-can-apply",
      tab: "Who can apply",
      title: "Who can apply",
      children: (
        <>
          <div className="card">
            <h3 className="card-title mb-4">Am I eligible? A quick check</h3>
            <Ticks items={[s.students, s.whereLabel ? `Study in: ${place}` : `Study in ${place}`, `Level: ${levels}`, `${method.label}: ${method.text}`]} />
          </div>
          {small("This is a summary. The official rules decide who can apply.")}
        </>
      ),
    },
    {
      id: "destination",
      tab: "Destination",
      title: "Study destination",
      children: (
        <>
          <div className="cons-chips">
            {s.whereLabel && <span className="tag tag-cloud">{s.whereLabel}</span>}
            {s.where.map((name) => {
              const c = countries.find((x) => x.name === name);
              return country(name, c && `/study-abroad/${c.slug}`);
            })}
          </div>
          {s.type === "University" && (
            <p className="mt-4">
              <strong>University:</strong> {s.by}
            </p>
          )}
        </>
      ),
    },
    {
      id: "levels",
      tab: "Level",
      title: "Education level",
      children: (
        <div className="cons-chips">
          {s.levels.map((l) => (
            <a className="chip" key={l} href={`/scholarships?level=${slug(l)}#search`}>
              {l}
            </a>
          ))}
        </div>
      ),
    },
    {
      id: "nationalities",
      tab: "Nationalities",
      title: "Eligible nationalities",
      children: (
        <>
          <p>
            <strong>{!s.open ? "Check if your country can apply" : s.open === "any" && !s.except ? "Open to international students of any nationality" : s.students}</strong>
          </p>
          {!s.open && (
            <p className="mt-2">
              We have not confirmed the list of eligible countries. See the {officialLink("official website")}.
            </p>
          )}
          {Array.isArray(s.open) &&
            (s.open.length > 1 ? (
              <details className="mt-4">
                <summary className="link">Show all {s.open.length} eligible countries</summary>
                <div className="cons-chips">{s.open.map((name) => country(name))}</div>
              </details>
            ) : (
              <div className="cons-chips">{s.open.map((name) => country(name))}</div>
            ))}
          {small("The list can change every year. Confirm your country on the official website.")}
        </>
      ),
    },
    {
      id: "coverage",
      tab: "Coverage",
      title: "What does this scholarship cover?",
      children:
        covers.length === 0 ? (
          missing("what it covers")
        ) : (
          <>
            <div className="grid g-3">
              {covers.map((c) => (
                <div className="card" key={c}>
                  <h3 className="card-title mb-4">{COVERAGE[c]}</h3>
                  <Ticks items={s.covers[c]!} />
                </div>
              ))}
            </div>
            {s.notCovered && (
              <>
                <h3 className="card-title mt-8 mb-4">Not covered</h3>
                <CheckCards tone="warn" items={s.notCovered} />
              </>
            )}
          </>
        ),
    },
    {
      id: "funding",
      tab: "Funding",
      title: "Funding details",
      children: (
        <div className="exam-table">
          <InfoTable rows={[["Amount", s.amount], ["Funding type", s.funding ? `${funding}. ${FUNDING[s.funding].text}` : "Differs for each student"], ["Given by", s.by]]} />
        </div>
      ),
    },
    {
      id: "eligibility",
      tab: "Requirements",
      title: "Eligibility requirements",
      children: (
        <>
          {lines(s.who)}
          <h3 className="card-title mt-8">Subject or field</h3>
          <p className="mt-2">{s.subjects ?? <>Not confirmed. See the {officialLink("official website")}.</>}</p>
        </>
      ),
    },
    {
      id: "deadline",
      tab: "Deadline",
      title: "Application deadline",
      children: (
        <>
          <div className="exam-table">
            <InfoTable
              rows={[
                ["Status", <StateTag key="s" round={round} />],
                ...(s.opens ? ([["Opens", day(s.opens)]] as [string, ReactNode][]) : []),
                ["Deadline", s.closes ? day(s.closes) : round.label],
                ["Current cycle", s.cycle],
              ]}
            />
          </div>
          <p className="mt-4">{s.dates}</p>
          {small("Deadlines change every year. Always confirm the current dates on the official website.")}
        </>
      ),
    },
    {
      id: "how-to-apply",
      tab: "How to apply",
      title: "How to apply",
      children: (
        <>
          <p className="mb-4">
            <strong>{method.label}:</strong> {method.text}
          </p>
          <NumberedCards items={s.steps} />
          <div className="mt-6">
            <Note>The rules of the scholarship and of the university can be different. Check both before you apply.</Note>
          </div>
        </>
      ),
    },
    {
      id: "documents",
      tab: "Documents",
      title: "Required documents",
      children: s.documents ? (
        <>
          <CheckCards items={s.documents} />
          {small("The official application has the exact list for each year.")}
        </>
      ) : (
        missing("the list of documents")
      ),
    },
    { id: "selection", tab: "Selection", title: "Selection process", children: s.selection ? lines(s.selection) : missing("how applicants are selected") },
    {
      id: "duration",
      tab: "Duration",
      title: "Duration and renewal",
      children:
        s.duration || s.renewal ? (
          <div className="exam-table">
            <InfoTable rows={[["Duration", s.duration ?? "Not confirmed"], ["Renewal", s.renewal ?? "Not confirmed. Check the official website"]]} />
          </div>
        ) : (
          missing("how long it lasts")
        ),
    },
    { id: "conditions", tab: "Conditions", title: "Important conditions",
      children: (
        <div className="card">
          <ul style={{ paddingLeft: 18, listStyle: "disc", display: "grid", gap: 10 }}>
            {s.conditions.map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
        </div>
      ),
    },
    {
      id: "official-links",
      tab: "Official links",
      title: "Official links",
      children: (
        <>
          <div className="cons-chips">
            {s.sources.map((url, i) => (
              <a className="chip" key={url} href={withUtm(url)} target="_blank" rel="noopener noreferrer">
                {i === 0 ? "Official scholarship page" : `${new URL(url).hostname.replace(/^www\./, "")}${s.sources.length > 2 ? ` (${i})` : ""}`}
                <ExternalLink className="ico" aria-hidden />
              </a>
            ))}
          </div>
          <p className="mt-4">
            <strong>Last verified: {SCHOLARSHIPS_CHECKED}</strong>
          </p>
          {small("Universta does not give this scholarship and does not take applications for it. Apply through the official provider. Its website is the final source for rules, funding and deadlines.")}
        </>
      ),
    },
    {
      id: "related",
      tab: "Related",
      title: "You may also be interested in",
      intro: "Scholarships with the same destination, level or funding.",
      children: (
        <div className="subj-grid">
          {related.map((x) => (
            <ScholarshipCard key={x.slug} item={toItem(x, codeOf)} />
          ))}
        </div>
      ),
    },
  ];

  return (
    <main>
      <DetailHero
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Scholarships", href: "/scholarships" },
          ...(s.where.length === 1 ? [{ label: s.where[0], href: `/scholarships/${countries.find((c) => c.name === s.where[0])?.slug ?? slug(s.where[0])}` }] : []),
          { label: s.name },
        ]}
        title={withHighlight(`{${s.name}}`)}
        lead={`Offered by ${s.by}`}
        extra={
          <>
            <div className="row mt-4" style={{ gap: 10, flexWrap: "wrap", alignItems: "center" }}>
              <StateTag round={round} />
              <strong>{round.label}</strong>
            </div>
            <p className="mt-6">
              <a className="btn btn-primary" href={official} target="_blank" rel="noopener noreferrer">
                Visit official website <ExternalLink className="ico" aria-hidden />
              </a>
            </p>
            <p className="small muted mt-4">Last verified: {SCHOLARSHIPS_CHECKED}</p>
          </>
        }
        destination={s.where.length === 1 ? s.where[0] : undefined}
        facts={[
          { icon: MapPin, label: "Study destination", value: place },
          { icon: GraduationCap, label: "Level", value: levels },
          { icon: Wallet, label: "Funding", value: funding },
          { icon: CalendarClock, label: "Deadline", value: round.label },
        ]}
      />
      <SubNav items={items.map((x) => ({ id: x.id, label: x.tab }))} />
      <SectionBands items={items} about="scholarship" />
      <LeadBand about="your scholarship to study" lead={{ subjects: subjects.map((x) => ({ name: x.name, specializations: x.specializations.map((y) => y.name) })) }} />
    </main>
  );
}

// Shared page building blocks (server components) - the Universta design system as React.
import { Fragment, type ReactNode } from "react";
import Link from "next/link";
import { ArrowRight, Check, ChevronDown, ChevronRight, Info, Landmark, Globe, Wallet, type LucideIcon } from "lucide-react";
import { FlagName } from "./Flag";
import { getCountries, getStudyLevels } from "@/lib/api";
import { codeForName } from "@/lib/flags";
import LeadBanner from "@/components/leads/LeadBanner";
import LeadForm, { type LeadContext } from "@/components/leads/LeadForm";
import Ph from "./Ph";
import HeroQuiz from "@/components/leads/HeroQuiz";
import { NAV, navHref, TABLE_COUNTRIES, upcomingIntakes } from "./site-config";

export { Ph };

export { withHighlight } from "./highlight"; // lives in its own file so client components can use it without pulling in lib/api

export const hrefFor = (key: string) => {
  const item = NAV.find((n) => n.key === key);
  return item ? navHref(item) : "#";
};

export function Crumbs({ items }: { items: { label: string; href?: string }[] }) {
  return (
    <nav className="crumbs" aria-label="Breadcrumb">
      {items.map((c, i) => (
        <Fragment key={i}>
          {i > 0 && <ChevronRight className="ico" aria-hidden />}
          {i === items.length - 1 || !c.href ? (
            <span aria-current={i === items.length - 1 ? "page" : undefined}>{c.label}</span>
          ) : (
            <Link href={c.href}>{c.label}</Link>
          )}
        </Fragment>
      ))}
    </nav>
  );
}

export function SecHead({ eyebrow, title, intro }: { eyebrow: string; title: ReactNode; intro?: string }) {
  return (
    <div className="sec-head">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h2 className="t-h2">{title}</h2>
        {intro && <p className="muted">{intro}</p>}
      </div>
    </div>
  );
}

export function Section({ id, title, intro, children }: { id: string; title: string; intro?: string | null; children: ReactNode }) {
  return (
    <section id={id} data-section>
      <div className="sec-top">
        <div className="sec-top-main">
          <h2 className="t-h2">{title}</h2>
          {intro && <p className="sec-intro">{intro}</p>}
        </div>
        <span className="band-no" aria-hidden />
      </div>
      <div className="mt-6">{children}</div>
    </section>
  );
}

export type Fact = { icon: LucideIcon; label: string; value: ReactNode };

// The hero. Pages that pass a facts row get the "Talk to an expert" form on the right (HeroQuiz, 3 questions);
// the facts row always stays full width underneath. `aside` replaces the form, `destination` pre-selects its country.
// (The old Save / Talk-to-an-expert buttons are gone: the form replaces them, so `actions` is no longer shown.)
export async function DetailHero({
  crumbs,
  tile,
  title,
  lead,
  extra,
  facts,
  aside,
  destination,
}: {
  crumbs: { label: string; href?: string }[];
  tile?: ReactNode;
  title: ReactNode;
  lead?: string | null;
  extra?: ReactNode; // shown under the lead, e.g. a status and a button
  actions?: ReactNode; // ignored, kept so existing pages still compile
  facts?: Fact[];
  aside?: ReactNode;
  destination?: string; // country name to pre-select in the form
}) {
  let form = aside;
  if (!form && facts) {
    const countries = await getCountries().catch(() => []);
    form = (
      <HeroQuiz
        destination={destination}
        destinations={countries.map((c) => ({ name: c.name, code: c.country_code, popular: c.is_popular }))}
        intakes={upcomingIntakes()}
      />
    );
  }
  return (
    <section className="detail-hero">
      <div className="shell">
        <div className={form ? "hero-split" : undefined}>
          <div className="hero-left">
            <Crumbs items={crumbs} />
            <div className="head">
              {tile}
              <div className="head-main">
                <h1 className="t-h1 mt-0">{title}</h1>
                {lead && <p className="lead">{lead}</p>}
                {extra}
              </div>
            </div>
          </div>
          {form && <div className="hero-aside">{form}</div>}
          {facts && (
            <div className="facts">
              {facts.map((f) => (
                <div className="fact" key={f.label}>
                  <div className="k">
                    <f.icon className="ico" aria-hidden />
                    {f.label}
                  </div>
                  <div className="v">{f.value}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}

// A full-width coloured band holding one section. Put several inside <div className="bands"> and they
// alternate white / light blue automatically (see .bands in universta.css).
export function Band({ children }: { children: ReactNode }) {
  return (
    <div className="band">
      <div className="shell">
        <div className="detail-main">{children}</div>
      </div>
    </div>
  );
}

// Full-width content. `aside` is optional extra blocks (ads, banners...) shown under the content, also full width.
export function DetailLayout({ main, aside }: { main: ReactNode; aside?: ReactNode }) {
  return (
    <div className="shell">
      <div className="detail">
        <div className="detail-main">{main}</div>
        {aside && <div className="detail-extra">{aside}</div>}
      </div>
    </div>
  );
}

export function Ticks({ items }: { items: ReactNode[] }) {
  return (
    <ul className="ticks">
      {items.map((t, i) => (
        <li key={i}>
          <Check className="ico" aria-hidden />
          <span>{t}</span>
        </li>
      ))}
    </ul>
  );
}

export function Kv({ rows }: { rows: [string, ReactNode][] }) {
  return (
    <dl className="kv">
      {rows.map(([k, v]) => (
        <div key={k}>
          <dt>{k}</dt>
          <dd>{v}</dd>
        </div>
      ))}
    </dl>
  );
}

export function DataTable({ head, rows }: { head: string[]; rows: ReactNode[][] }) {
  return (
    <div className="table-wrap">
      <table className="tbl">
        <thead>
          <tr>
            {head.map((h) => (
              <th key={h}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((c, j) => (
                <td key={j}>{c}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// Label / value rows shown as a two-column table (same look as DataTable), e.g. fees, admission, contact.
export function InfoTable({ rows, head = ["Detail", "Information"] }: { rows: [string, ReactNode][]; head?: [string, string] }) {
  return <DataTable head={head} rows={rows.map(([k, v]) => [<strong key="k">{k}</strong>, v])} />;
}

export function Faq({ items }: { items: { q: string; a: ReactNode }[] }) {
  return (
    <div className="faq">
      {items.map((it, i) => (
        <details key={it.q} name="faq" open={i === 0}>
          <summary>
            {it.q}
            <ChevronDown className="ico" aria-hidden />
          </summary>
          <div className="ans">{it.a}</div>
        </details>
      ))}
    </div>
  );
}

// Value for a fact the university has not published (never a bare "-" or a [PLACEHOLDER]): always offers a way to get the answer.
export function NotAvailable({ inline = false }: { inline?: boolean }) {
  return (
    <span style={{ fontSize: inline ? undefined : 14, lineHeight: inline ? undefined : "20px", fontWeight: inline ? undefined : 600 }}>
      Not available{" "}
      <a className="fact-link" href="#advice" style={{ color: "var(--blue)", fontWeight: 500, display: inline ? "inline" : "block" }}>
        {inline ? "- contact a consultant" : "Contact a consultant"}
      </a>
    </span>
  );
}

export function Note({ children }: { children: ReactNode }) {
  return (
    <div className="note">
      <Info className="ico" aria-hidden />
      <div>{children}</div>
    </div>
  );
}

export function Source({ children }: { children: ReactNode }) {
  return <p className="source">{children}</p>;
}

// Three headline numbers under "Overview". DUMMY values until real data exists. See DUMMY_DATA_LOG.md.
export function StatCards({ inCountry = false }: { inCountry?: boolean }) {
  // On a page that is already inside one country there are no "countries to choose from".
  const items: [LucideIcon, string, string][] = [
    [Landmark, "100+", "Universities offering it"],
    ...(inCountry ? [] : [[Globe, "6", "Countries to choose from"] as [LucideIcon, string, string]]),
    [Wallet, "$12k–$40k", "Typical tuition / year"],
  ];
  return (
    <div className="grid g-4 mt-6">
      {items.map(([Icon, v, label]) => (
        <div className="card card-flat" key={label}>
          <span style={{ color: "var(--blue)" }}>
            <Icon className="ico" aria-hidden />
          </span>
          <div className="t-h3 mt-2">{v}</div>
          <div className="caption">{label}</div>
        </div>
      ))}
    </div>
  );
}

// "Where to study" / "Costs" table. DUMMY figures until real cost data exists in the backend. See DUMMY_DATA_LOG.md.
// Typical yearly ranges, for illustration only: [tuition / year, living / year, post-study work].
const DUMMY_COSTS: Record<string, [string, string, string]> = {
  "United Kingdom": ["£12,000–£30,000", "£12,000–£15,000", "2 years (18 months from 2027)"],
  "United States": ["$25,000–$55,000", "$12,000–$20,000", "1 year + 2 years STEM"],
  Canada: ["CAD 15,000–35,000", "CAD 15,000–22,000", "Up to 3 years"],
  Australia: ["AUD 22,000–45,000", "AUD 24,000–30,000", "2–4 years"],
  Germany: ["€0–€3,000", "€11,000–€13,000", "18 months"],
  Ireland: ["€12,000–€30,000", "€12,000–€15,000", "1–2 years"],
};
const DUMMY_FALLBACK: [string, string, string] = ["Varies", "Varies", "Varies"];

export function CostTable({ lastCol, duration }: { lastCol: "post-study" | "duration"; duration?: string }) {
  const head = ["Country", "Tuition / year", "Living / year", lastCol === "post-study" ? "Post-study work" : "Typical duration"];
  const rows = TABLE_COUNTRIES.map((c) => {
    const [fee, living, post] = DUMMY_COSTS[c] ?? DUMMY_FALLBACK;
    return [
      <strong key="c"><FlagName name={c} code={codeForName(c)} /></strong>,
      fee,
      living,
      lastCol === "post-study" ? post : (duration ?? "1–4 years"),
    ];
  });
  return (
    <>
      <DataTable head={head} rows={rows} />
      <Source>Illustrative figures only, to be updated with verified data. Check each university for exact fees.</Source>
    </>
  );
}

// DUMMY rows until real roles / salaries exist in the backend. Same for every subject. See DUMMY_DATA_LOG.md.
const DUMMY_CAREERS: [string, string, string][] = [
  ["Graduate specialist", "$35,000–$50,000", "High"],
  ["Analyst / associate", "$40,000–$55,000", "High"],
  ["Project coordinator", "$38,000–$52,000", "Medium"],
  ["Research / technical officer", "$36,000–$48,000", "Medium"],
];

export function CareersTable() {
  return (
    <>
      <DataTable
        head={["Role", "Typical starting salary", "Demand"]}
        rows={DUMMY_CAREERS.map(([role, salary, demand]) => [
          <strong key="r">{role}</strong>,
          salary,
          <span key="d" className="tag tag-cloud">
            {demand}
          </span>,
        ])}
      />
      <Source>Illustrative figures only, to be updated with verified labour-market data. Salaries vary a lot by country and experience.</Source>
    </>
  );
}

export function NextStepsBand({ title = "Your next step", eyebrow = "Keep exploring", items }: { title?: string; eyebrow?: string | false; items: { icon: LucideIcon; title: string; desc: string; key: string; href?: string }[] }) {
  return (
    <section className="section-sm bg-cloud">
      <div className="shell">
        {eyebrow && <span className="eyebrow">{eyebrow}</span>}
        <h2 className={`t-h3 ${eyebrow ? "mt-2" : ""}`} style={{ marginBottom: 24 }}>
          {title}
        </h2>
        {/* --cols: the cards share the full width, whether there are 3 or 4 of them */}
        <div className="next-steps" style={{ "--cols": Math.min(items.length, 4) } as React.CSSProperties}>
          {items.map((n) => (
            <a className="card" href={n.href ?? hrefFor(n.key)} key={n.key}>
              <span className="ico-tile">
                <n.icon className="ico" aria-hidden />
              </span>
              <span>
                <span className="t">{n.title}</span>
                <span className="d" style={{ display: "block" }}>
                  {n.desc}
                </span>
              </span>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
}

// Adds the study levels and countries from the database to the lead form, so its dropdowns are never hardcoded.
export async function withLeadOptions(lead?: LeadContext): Promise<LeadContext> {
  const [levels, countries] = await Promise.all([getStudyLevels(), getCountries()]);
  return {
    subjects: [],
    ...lead,
    levels: levels.map((l) => l.name),
    destinations: countries.map((c) => c.name),
  };
}

export async function CtaBand({ title, text, lead: leadIn }: { title: ReactNode; text: string; lead?: LeadContext }) {
  const lead = await withLeadOptions(leadIn);
  return (
    <section className="section bg-ink" id="advice">
      <div className="shell cta-band">
        <div>
          <h2 className="t-h1 mt-4">{title}</h2>
          <p className="lead mt-4">{text}</p>
          <div className="mt-8">
            <Ticks
              items={[
                <>
                  A personal shortlist in <Ph>TIME</Ph>
                </>,
                "For students from any country",
              ]}
            />
          </div>
        </div>
        <LeadForm context={lead} />
      </div>
    </section>
  );
}

// Call-to-action banner just above the footer; its button opens the enquiry form as a pop-up.
export async function LeadBand({ about, lead }: { about: string; lead?: LeadContext }) {
  return <LeadBanner about={about} lead={await withLeadOptions(lead)} />;
}

export async function AsideLead({ about, lead: leadIn }: { about: string; lead?: LeadContext }) {
  const lead = await withLeadOptions(leadIn);
  return (
    <div className="aside-cta" id="advice">
      <h3 className="t-h3 mt-2">Talk to an expert about {about} abroad</h3>
      <LeadForm context={lead} cta="Talk to an expert" />
    </div>
  );
}

export function AsideCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="card">
      <h3 className="t-h4">{title}</h3>
      <div className="mt-4">{children}</div>
    </div>
  );
}

export function AsideLinks({ title, links }: { title: string; links: { label: string; href: string }[] }) {
  return (
    <AsideCard title={title}>
      <ul>
        {links.map((l) => (
          <li key={l.href} style={{ padding: "6px 0" }}>
            <Link className="link-arrow" href={l.href} style={{ fontWeight: 500 }}>
              {l.label}
              <ArrowRight className="ico" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </AsideCard>
  );
}

// Shared FAQ copy used on subject / specialization pages.
export function fieldFaq(name: string): { q: string; a: ReactNode }[] {
  return [
    {
      q: `Do I need a background in ${name} to study it abroad?`,
      a: "For an undergraduate degree, usually not - you need the right school subjects. For a postgraduate degree, most universities expect a related undergraduate degree, but some programmes are designed for career changers.",
    },
    {
      q: `Which country is cheapest for ${name}?`,
      a: "Public universities in Germany charge low or no tuition for most programmes. Compare living costs too - they often matter more than fees.",
    },
    {
      q: "Which English test should I take?",
      a: "IELTS, TOEFL and PTE are widely accepted. Check the exact score each course asks for before you book.",
    },
    {
      q: "Can I work while I study?",
      a: "Most popular destinations allow part-time work during term. Limits differ by country - check each country’s student visa guide.",
    },
  ];
}

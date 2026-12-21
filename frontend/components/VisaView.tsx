import type { ReactNode } from "react";
import { ArrowRight, Award, Banknote, Briefcase, ClipboardCheck, Clock, FileCheck, Fingerprint, GraduationCap, Landmark, MessageCircle, Sparkles, Stamp, Users, Wallet } from "lucide-react";
import HomeCountryPicker from "@/components/HomeCountryPicker";
import PopularHomeCountries from "@/components/PopularHomeCountries";
import SectionBands, { type BandItem } from "@/components/SectionBands";
import SubNav from "@/components/SubNav";
import { CheckCards, FactGrid, NumberedCards, Panel } from "@/components/CoursePanels";
import { CountryTile, PairTile } from "@/components/PlaceTile";
import { CtaStrip } from "@/components/CountryBlocks";
import { HOME_COUNTRY_SLUG } from "@/components/site-config";
import { DataTable, DetailHero, Faq, LeadBand, NextStepsBand, Note, Ph, Source, withHighlight } from "@/components/ui";
import { getSubjects, type Country } from "@/lib/api";
import type { VisaDoc, VisaGuide, VisaPair } from "@/lib/visa";

// /student-visa/<country>  and  /student-visa/<country>/<home>: the same page frame, the second one personalised for a student
// from <home> (where to apply, extra documents, amounts in the home currency, what officers check, other destinations).
// Every box reads one field of lib/visa.ts. A country with a guide shows "Not available" for a field we have no official value for;
// a country with no guide shows [ITS NAME] placeholders, i.e. the whole finished layout. Field list and examples: docs/visa-data-needed.md.

const fmtDate = (iso?: string) => (iso ? new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) : null);

export default async function VisaView({ country, home, guide, pair, countries }: { country: Country; home?: Country; guide: VisaGuide | null; pair: VisaPair | null; countries: Country[] }) {
  const g: VisaGuide = guide ?? {};
  // A page with a guide shows "Not available" for a value we do not have (no official figure found); a country with no guide at all
  // shows the [PLACEHOLDER] layout preview.
  const na = !!guide;
  const NA = <span className="muted">Not available</span>;
  const ph = (label: string): ReactNode => (na ? NA : <Ph>{label}</Ph>);
  const val = (x: string | undefined | null, label: string): ReactNode => (x ? x : ph(label));
  // a value with a small line under it (the fact boxes)
  const withNote = (main: string | undefined, note: string | undefined, label: string): ReactNode =>
    main ? (
      <>
        {main}
        {note && <span className="muted small" style={{ display: "block", fontWeight: 400, marginTop: 4 }}>{note}</span>}
      </>
    ) : (
      ph(label)
    );
  // a table from a list; with no list: "Not available", or placeholder rows in the layout preview
  function table<T>(head: string[], list: T[] | undefined, row: (x: T) => ReactNode[], labels: string[], placeholderRows = 3) {
    if (!(list && list.length > 0) && na) return <p className="muted">Not available</p>;
    const rows = list && list.length > 0 ? list.map(row) : Array.from({ length: placeholderRows }, () => labels.map((l) => ph(l)));
    return <DataTable head={head} rows={rows} />;
  }
  const p: VisaPair = pair ?? {};
  const C = country.name;
  const H = home?.name;
  const base = `/student-visa/${country.slug}`;
  const subjects = await getSubjects().catch(() => []);
  const homes = countries.filter((c) => c.slug !== country.slug);
  const verified = fmtDate(p.last_verified ?? g.last_verified);

  const banner = !guide ? (
    <Note>Layout preview: the boxes marked [LIKE THIS] are filled from the visa data for {C} once it is added. The list of data each box needs is in docs/visa-data-needed.md.</Note>
  ) : !(p.last_verified ?? g.last_verified) ? (
    <Note>Indicative information: these figures were collected from public sources and have not yet been checked against the official immigration authority. Fees, funds and processing times change often and sources can disagree, so confirm on the official site before you apply.</Note>
  ) : null;

  // ---- boxes shared by both pages --------------------------------------------------------------------------------------
  const fee = home && p.fee_home ? withNote(p.fee_home, g.fee?.amount ? `${g.fee.amount} in ${C}'s currency` : undefined, "VISA FEE") : withNote(g.fee?.amount, g.fee?.note, "VISA FEE");
  const funds = home && p.funds_home ? withNote(p.funds_home, g.funds?.amount ? `${g.funds.amount} in ${C}'s currency` : undefined, "FUNDS TO SHOW") : withNote(g.funds?.amount, g.funds?.note, "FUNDS TO SHOW");

  const overview = (
    <>
      {banner && <div className="mb-6">{banner}</div>}
      <div className="course-block">
      <FactGrid
        items={[
          { icon: Stamp, label: "Visa", value: withNote(g.visa_name, g.code, "VISA NAME AND CODE") },
          { icon: Clock, label: "Validity", value: val(g.validity, "VALIDITY") },
          { icon: Banknote, label: "Visa fee", value: fee },
          { icon: Clock, label: "Processing time", value: withNote(g.processing?.range, g.processing?.note, "PROCESSING TIME") },
          { icon: Wallet, label: "Funds to show", value: funds },
          { icon: Briefcase, label: "Work while studying", value: withNote(g.work?.hours, g.work?.note, "WORK HOURS") },
          { icon: Fingerprint, label: "Biometrics", value: val(g.biometrics, "BIOMETRICS") },
          { icon: Users, label: "Interview", value: val(g.interview, "INTERVIEW") },
        ]}
      />
      </div>
      <div className="course-block">
      <h3 className="card-title course-block-title">What you can do on this visa</h3>
      <FactGrid
        items={[
          { icon: GraduationCap, label: "Study", value: val(g.can_do?.study, "STUDY RIGHTS") },
          { icon: Clock, label: "Stay", value: val(g.can_do?.stay, "STAY LENGTH") },
          { icon: Briefcase, label: "Work", value: val(g.can_do?.work, "WORK RIGHTS") },
          { icon: Users, label: "Family", value: val(g.can_do?.family, "FAMILY RIGHTS") },
        ]}
      />
      </div>
      <div className="course-block">
        <h3 className="card-title course-block-title">Recommended for you</h3>
        <div className="grid g-3">
          {[
            { icon: ClipboardCheck, title: "Your personalised checklist", text: home ? `Every document for a ${C} visa from ${H}, in order, with what to check twice.` : `Every document for a ${C} student visa, in order, with what to check twice.`, cta: "Get my checklist" },
            { icon: Wallet, title: "Recommended funding plan", text: "See how much to show and which proof, loan or sponsor letter fits your budget.", cta: "See my funding plan" },
            { icon: Sparkles, title: "Free profile review", text: `An adviser reads your profile and tells you how strong your ${C} application looks, and what to fix.`, cta: "Review my profile" },
          ].map((c) => (
            <Panel key={c.title}>
              <c.icon className="ico" aria-hidden />
              <h3 className="card-title mt-2">{c.title}</h3>
              <p className="muted small mt-2">{c.text}</p>
              <a className="btn-flow mt-4" href="#advice">
                {c.cta}
                <ArrowRight className="ico" aria-hidden />
              </a>
            </Panel>
          ))}
        </div>
      </div>
      <div className="course-block">
      <h3 className="card-title course-block-title">Latest rule changes</h3>
      <div className="grid g-2">
        {(g.updates && g.updates.length > 0 ? g.updates : [undefined, undefined]).map((u, i) => (
          <Note key={i}>
            {u ? (
              <>
                <strong>{fmtDate(u.date)}</strong>: {u.text}
              </>
            ) : (
              <>
                <strong>{ph("DATE")}</strong>: {ph("DATED RULE CHANGE")}
              </>
            )}
          </Note>
        ))}
      </div>
      </div>
    </>
  );

  const steps = na && !(g.steps && g.steps.length > 0) ? (
    <p className="muted">Not available</p>
  ) : (
    <NumberedCards
      items={
        g.steps && g.steps.length > 0
          ? g.steps.map((s) => ({
              title: s.title,
              text: (
                <>
                  {s.text}
                  {s.time && <span className="muted" style={{ display: "block", marginTop: 8 }}>Time: {s.time}</span>}
                </>
              ),
            }))
          : [1, 2, 3, 4, 5, 6].map((n) => ({ title: `[STEP ${n} TITLE]`, text: <>{ph("STEP TEXT")} {ph("STEP TIME")}</> }))
      }
    />
  );

  const processingByLevel = table(["Course level", "Typical processing time"], g.processing_by_level, (r) => [r.level, r.time], ["COURSE LEVEL", "PROCESSING TIME"], 4);

  const work = (
    <div className="grid g-2">
      <Panel>
        <h3 className="card-title">Work rules</h3>
        <ul className="mt-2">
          {(g.work_rules && g.work_rules.length > 0 ? g.work_rules : ["WORK RULE", "WORK RULE", "WORK RULE"]).map((r, i) => (
            <li key={i}>{g.work_rules && g.work_rules.length > 0 ? r : ph(r)}</li>
          ))}
        </ul>
      </Panel>
      <Panel>
        <h3 className="card-title">Staying after you graduate{g.post_study ? `: ${g.post_study}` : ""}</h3>
        <ul className="mt-2">
          {g.post_study_options && g.post_study_options.length > 0 ? (
            g.post_study_options.map((o) => (
              <li key={o.name}>
                <strong>{o.name}</strong>, {o.duration}
                {o.note ? `. ${o.note}` : ""}
              </li>
            ))
          ) : (
            [0, 1].map((i) => (
              <li key={i}>
                {ph("STAY-BACK VISA NAME")}, {ph("DURATION")}. {ph("WHO CAN APPLY")}
              </li>
            ))
          )}
        </ul>
      </Panel>
    </div>
  );

  const faqItems = [...(pair?.faq ?? []), ...(g.faq ?? [])];
  const faq = na && faqItems.length === 0 ? <p className="muted">Not available</p> : <Faq items={faqItems.length > 0 ? faqItems : [1, 2, 3].map((n) => ({ q: `[QUESTION ${n}]`, a: ph("ANSWER, 2 TO 3 SENTENCES") }))} />;

  const sources = (
    <>
      <ul className="mt-2">
        {g.links && g.links.length > 0 ? (
          g.links.map((l) => (
            <li key={l.url}>
              <a href={l.url} target="_blank" rel="noopener noreferrer">
                {l.label}
              </a>
            </li>
          ))
        ) : (
          <li>{ph("OFFICIAL SOURCE LINK: LABEL AND URL")}</li>
        )}
      </ul>
      <Source>
        {g.authority ? `Authority: ${g.authority}. ` : <>Authority: {ph("AUTHORITY NAME")}. </>}
        Last verified: {verified ?? ph("DATE")}.
      </Source>
      <div className="mt-4">
        <Note>Visa rules and fees change often and can differ by course and by applicant. Confirm the current rules on the official site before you apply.</Note>
      </div>
    </>
  );

  // Helpful call-to-action strips between sections: all open the enquiry pop-up, none block the content.
  const strip = (title: string, text: string, primary: string, secondary?: string) => <CtaStrip title={title} text={text} primary={primary} secondary={secondary} />;
  const forYou = home ? `${C} visa from ${H}` : `${C} student visa`;

  // ---- the two pages ---------------------------------------------------------------------------------------------------
  const sections: (BandItem & { tab: string })[] = [];
  const add = (id: string, tab: string, title: string, children: ReactNode, intro?: string, extra?: ReactNode) => sections.push({ id, tab, title, intro, children, extra });

  add("overview", "Overview", home ? `${C} student visa for students from ${H}: at a glance` : `${C} student visa at a glance`, overview, home ? `The key facts, with amounts in ${p.currency ?? "your currency"} where they differ.` : undefined);

  if (!home) {
    add("types", "Visa types", `Student visa types for ${C}`, table(["Visa", "Code", "Who it is for", "Validity"], g.types, (t) => [t.name, t.code, t.for, t.validity], ["VISA NAME", "CODE", "WHO IT IS FOR", "VALIDITY"], 3));
    add(
      "eligibility",
      "Eligibility",
      `Who can apply for a ${C} student visa`,
      na && !(g.eligibility && g.eligibility.length > 0) ? (
        <p className="muted">Not available</p>
      ) : (
        <CheckCards items={g.eligibility && g.eligibility.length > 0 ? g.eligibility : [1, 2, 3, 4].map((n) => `[ELIGIBILITY REQUIREMENT ${n}]`)} />
      ),
    );
  } else {
    add(
      "apply-from",
      "Where to apply",
      `How to apply from ${H}`,
      <>
        <Panel>
          <p>{val(p.apply_route, "HOW AN APPLICANT FROM THIS COUNTRY APPLIES: ONLINE, EMBASSY OR VISA CENTRE")}</p>
        </Panel>
        <div className="mt-6">{table(["City", "Where", "What you do there"], p.apply_at, (a) => [a.city, a.place, a.what], ["CITY", "OFFICE OR VISA CENTRE", "WHAT YOU DO THERE"], 3)}</div>
      </>,
    );
  }

  // documents: the destination list, plus (for a home country) the extra ones, told apart in a last column
  const docRows: { d: VisaDoc; who: string }[] = [
    ...(g.documents ?? []).map((d) => ({ d, who: "All applicants" })),
    ...(p.extra_documents ?? []).map((d) => ({ d, who: `Applicants from ${H}` })),
  ];
  add(
    "documents",
    "Documents",
    home ? `Documents for a ${C} student visa from ${H}` : `Documents for a ${C} student visa`,
    home
      ? table(["Type", "Document", "Notes", "Applies to"], docRows, (r) => [<strong key="t">{r.d.type}</strong>, r.d.document, r.d.note ?? "-", r.who], ["TYPE", "DOCUMENT", "NOTE", "WHO IT APPLIES TO"], 4)
      : table(["Type", "Document", "Notes"], g.documents, (d) => [<strong key="t">{d.type}</strong>, d.document, d.note ?? "-"], ["TYPE", "DOCUMENT", "NOTE"], 4),
    "Check each one against the official list before you apply.",
    strip(`Get your personalised ${forYou} checklist`, "Tell us your course and profile. We send a recommended document list for your case, free, so nothing is missed.", "Get my checklist", "Ask an expert"),
  );

  if (home) {
    add(
      "money",
      "Fees and funds",
      `Fees and funds in ${p.currency ?? "your currency"}`,
      table(["Item", `In ${C}'s currency`, `In ${p.currency ?? "your currency"}`, "Notes"], p.money, (m) => [m.item, m.destination_amount, m.home_amount, m.note ?? "-"], ["ITEM", "AMOUNT", "AMOUNT IN HOME CURRENCY", "NOTE"], 4),
      "Home-currency amounts are approximate and change with the exchange rate.",
      strip("Find the recommended way to fund your studies", `Education loans, scholarships and sponsor options matched to your budget for ${C}. Free guidance.`, "See my funding options", "Talk to an expert"),
    );
  } else {
    add("fees", "Fees", `${C} student visa fees and related costs`, table(["Cost", "Amount", "Notes"], g.fees, (f) => [f.item, f.amount, f.note ?? "-"], ["COST", "AMOUNT", "NOTE"], 4), undefined, strip("Find the recommended way to fund your studies", `Education loans, scholarships and sponsor options matched to your budget for ${C}. Free guidance.`, "See my funding options", "Talk to an expert"));
  }

  add(
    "apply",
    "How to apply",
    home ? `Step by step: apply for the ${C} student visa from ${H}` : `How to apply for the ${C} student visa`,
    steps,
    undefined,
    strip("Want a recommended timeline for your intake?", `Share your intake and we map each step to a date, so you apply at the right time for ${C}.`, "Plan my timeline", "Talk to an adviser"),
  );

  add(
    "processing",
    "Processing time",
    home ? `${C} student visa processing time for applicants from ${H}` : `${C} student visa processing time`,
    <>
      {home && (
        <div className="mb-6">
          <Panel>
            <p>{val(p.processing_home, `PROCESSING TIME AND ADVICE FOR APPLICANTS FROM ${H?.toUpperCase()}`)}</p>
          </Panel>
        </div>
      )}
      {processingByLevel}
    </>,
  );

  if (home) {
    add(
      "checks",
      "What officers check",
      `What a ${C} visa officer looks at for applicants from ${H}`,
      <>
        <div className="course-block">
          {na && !(p.checks && p.checks.length > 0) ? (
            <p className="muted">Not available</p>
          ) : (
          <NumberedCards
            items={
              p.checks && p.checks.length > 0
                ? p.checks.map((c) => ({ title: c.title, text: c.text }))
                : [1, 2, 3, 4].map((n) => ({ title: `[CHECK ${n} TITLE]`, text: ph("WHAT IS CHECKED AND HOW TO PREPARE") }))
            }
          />
          )}
        </div>
        <div className="course-block">
          <h3 className="card-title course-block-title">Common reasons for refusal</h3>
          {na && !(p.refusal_reasons && p.refusal_reasons.length > 0) ? (
            <p className="muted">Not available</p>
          ) : (
            <CheckCards items={p.refusal_reasons && p.refusal_reasons.length > 0 ? p.refusal_reasons : [1, 2, 3].map((n) => `[COMMON REFUSAL REASON ${n}]`)} />
          )}
        </div>
      </>,
    );
  }

  add(
    "work",
    "Work and staying on",
    `Working while you study and staying in ${C} after you graduate`,
    work,
    undefined,
    strip(`Is your ${C} application strong? Get a free review`, "A visa adviser checks your profile and funds and recommends what to improve before you apply.", "Review my profile", "Get personalised advice"),
  );

  if (!home) {
    const choices = homes.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code, href: `${base}/${c.slug}`, popular: c.is_popular }));
    add(
      "home",
      "From your country",
      `${C} student visa for students from your country`,
      <>
        <HomeCountryPicker pathBase={base} placeholder="Search your home country" focus="" countries={homes.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))} />
        <div className="mt-8">
          <h3 className="t-h3 mb-4">Popular countries</h3>
          <PopularHomeCountries countries={choices} defaultSlug={HOME_COUNTRY_SLUG} />
        </div>
      </>,
      `Open the guide for your passport: where you apply, extra documents and amounts in your currency.`,
    );
  }

  add("faq", "FAQ", "Frequently asked questions", faq, undefined, strip("Still have a question about your visa?", `Ask a ${C} visa adviser. We reply with personalised, plain-English answers, free.`, "Ask a question", "Get personalised advice"));

  add("sources", "Sources", "Official sources and last check", sources);

  const heroFacts = [
    { icon: Stamp, label: "Visa", value: val(g.visa_name, "VISA NAME") },
    { icon: Banknote, label: "Visa fee", value: home && p.fee_home ? p.fee_home : val(g.fee?.amount, "VISA FEE") },
    { icon: Clock, label: "Processing time", value: val(g.processing?.range, "PROCESSING TIME") },
    { icon: Briefcase, label: "Work while studying", value: val(g.work?.hours, "WORK HOURS") },
  ];

  return (
    <main>
      <DetailHero
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Student visa", href: "/student-visa" },
          ...(home ? [{ label: C, href: base }, { label: `From ${H}` }] : [{ label: C }]),
        ]}
        tile={home ? <PairTile from={home.country_code} to={country.country_code} /> : <CountryTile code={country.country_code} />}
        title={withHighlight(home ? `{${C}} {student visa} for students from {${H}}` : `{${C}} {student visa} guide`)}
        lead={
          home
            ? `What a student from ${H} needs to get a ${C} student visa: where to apply, the documents, the costs in your currency and what officers check.`
            : `Everything you need for a ${C} student visa: the visa types, who can apply, documents, fees, processing time and how to apply, step by step.`
        }
        destination={C}
        facts={heroFacts}
      />
      <SubNav items={sections.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={sections} about={`${C} student visa`} from={country.slug} />
      <NextStepsBand
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${C}`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Landmark, title: `Study in ${C}`, desc: "Universities, costs and intakes", key: "study-abroad", href: `/study-abroad/${country.slug}` },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={home ? `${C} student visa from ${H}` : `${C} student visa`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

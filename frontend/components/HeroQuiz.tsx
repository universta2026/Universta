"use client";

import { HotBadge } from "./ContinentCards";
import FlagSelect from "./FlagSelect";
import { useEffect, useMemo, useState, type FormEvent } from "react";
import { ArrowLeft, Search } from "lucide-react";
import { Flag } from "./Flag";
import { DIAL_CODES, detectCountry } from "./phone-codes";
import { EDUCATION_OPTIONS, LEAD_DESTINATIONS } from "./site-config";

// Lead form ("Talk to an expert") shown as a 4-step quiz in the hero, one friendly step at a time:
// dream country, preferred intake, highest education (completed / pursuing), then one last step for name, phone and email.
// DESIGN ONLY for now: like LeadForm, nothing is sent to the backend yet. Send `answers` and the contact
// fields from finish() when the enquiries endpoint exists.
const NOT_SURE = "Not sure yet";
const TOTAL = 4;

// The question of each step is the heading at the top of the card (next to the back button).
const HEADINGS = ["Choose your dream country", "Preferred intake", "Highest education completed / pursuing", "Great choices! How do we reach you?"];

type Dest = { name: string; code?: string | null; popular?: boolean };

export default function HeroQuiz({
  destination,
  destinations,
  intakes,
}: {
  destination?: string; // pre-selected destination (the country this page is about)
  destinations: Dest[]; // every country we cover
  intakes: string[]; // upcoming intakes, e.g. "September 2027"
}) {
  const [i, setI] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>(destination ? { destination } : {});
  const [iso, setIso] = useState("");
  const [query, setQuery] = useState("");
  const [done, setDone] = useState(false);
  useEffect(() => setIso(detectCountry() ?? ""), []);

  const q = query.trim().toLowerCase();
  const countries = useMemo(
    () => (q ? destinations.filter((c) => c.name.toLowerCase().includes(q)) : destinations),
    [destinations, q],
  );
  // Popular countries are flagged in the backend; until any are, fall back to the usual lead-form destinations.
  const popular = useMemo(() => {
    const flagged = destinations.filter((c) => c.popular);
    const base = flagged.length > 0 ? flagged : destinations.filter((c) => LEAD_DESTINATIONS.includes(c.name)).slice(0, 6);
    // The first popular country is the one the visitor wants to study in: the country the page is about
    // (also on the international-student pages: a student from India reading about France gets France first).
    const lead = destinations.find((c) => c.name === destination);
    return lead ? [lead, ...base.filter((c) => c !== lead)] : base;
  }, [destinations, destination]);
  const rest = q ? countries : destinations.filter((c) => !popular.includes(c));
  const row = (c: Dest) => (
    <button
      key={c.name}
      type="button"
      role="option"
      aria-selected={answers.destination === c.name}
      className={`hq-row${answers.destination === c.name ? " is-on" : ""}`}
      onClick={() => pick("destination", c.name)}
    >
      <Flag code={c.code} w={20} h={14} />
      {c.name}
      {c.popular && !q && <HotBadge iconOnly />}
    </button>
  );

  const next = () => setI((n) => Math.min(n + 1, TOTAL - 1));
  const pick = (key: string, v: string) => {
    setAnswers((a) => ({ ...a, [key]: v })); // choosing only selects; the visitor moves on with the Next button
  };
  const finish = (e: FormEvent) => {
    e.preventDefault();
    setDone(true);
  };

  return (
    <div className="hero-quiz" aria-live="polite">
      {done ? (
        <div className="hq-done">
          <span className="hq-tick" aria-hidden>
            ✓
          </span>
          <h3 className="hq-q">Thanks - we&apos;ve got it.</h3>
          <p className="hq-sub">An expert will be in touch very soon. No spam, ever.</p>
        </div>
      ) : (
        <>
          <div className="hq-top">
            {i > 0 && (
              <button type="button" className="hq-back" onClick={() => setI(i - 1)} aria-label="Previous step">
                <ArrowLeft className="ico" aria-hidden />
              </button>
            )}
            <h3 className="hq-q">{HEADINGS[i]}</h3>
          </div>
          <div className="hq-bar" aria-hidden>
            {Array.from({ length: TOTAL }, (_, n) => (
              <span key={n} className={n <= i ? "is-on" : ""} />
            ))}
          </div>

          {i === 0 && (
            <div key="dest" className="hq-step">
              <div className="hq-search">
                <Search className="ico" aria-hidden />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search study destination"
                  aria-label="Desired study destination"
                  autoComplete="off"
                />
              </div>
              <div className="hq-list" role="listbox" aria-label="Desired study destination">
                {!q && popular.length > 0 && <p className="hq-label">Popular countries</p>}
                {!q && popular.map(row)}
                {!q && popular.length > 0 && <p className="hq-label">All countries</p>}
                {rest.map(row)}
                {(!q || NOT_SURE.toLowerCase().includes(q)) && (
                  <button type="button" className={`hq-row${answers.destination === NOT_SURE ? " is-on" : ""}`} onClick={() => pick("destination", NOT_SURE)}>
                    {NOT_SURE}
                  </button>
                )}
                {countries.length === 0 && !NOT_SURE.toLowerCase().includes(q) && <p className="hq-empty">No matches found</p>}
              </div>
              <button className="btn btn-primary btn-block" type="button" disabled={!answers.destination} onClick={next}>
                Next
              </button>
            </div>
          )}

          {i === 1 && (
            <div key="intake" className="hq-step">
              <p className="hq-sub">When would you like to start?</p>
              <div className="hq-opts">
                {[...intakes, NOT_SURE].map((o) => (
                  <button key={o} type="button" className={`hq-opt${answers.intake === o ? " is-on" : ""}`} onClick={() => pick("intake", o)}>
                    {o}
                  </button>
                ))}
              </div>
              <button className="btn btn-primary btn-block" type="button" disabled={!answers.intake} onClick={next}>
                Next
              </button>
            </div>
          )}

          {i === 2 && (
            <div key="education" className="hq-step">
              <div className="hq-opts">
                {EDUCATION_OPTIONS.map((o) => (
                  <button key={o} type="button" className={`hq-opt${answers.education === o ? " is-on" : ""}`} onClick={() => pick("education", o)}>
                    {o}
                  </button>
                ))}
              </div>
              <button className="btn btn-primary btn-block" type="button" disabled={!answers.education} onClick={next}>
                Next
              </button>
            </div>
          )}

          {i === 3 && (
            <form key="contact" className="hq-step" onSubmit={finish}>
              <div className="hq-fields">
                <input
                  className="input"
                  required
                  autoComplete="name"
                  placeholder="Your name"
                  aria-label="Full name"
                  value={answers.name ?? ""}
                  onChange={(e) => setAnswers((a) => ({ ...a, name: e.target.value }))}
                />
                <div className="phone-row">
                  <FlagSelect
                    compact
                    ariaLabel="Country code"
                    value={iso}
                    placeholder="Code"
                    onChange={(v) => setIso(v ?? "")}
                    options={DIAL_CODES.map((d) => ({ value: d.iso, label: d.name, code: d.iso, hint: `+${d.code}` }))}
                  />
                  <input className="input" type="tel" inputMode="tel" required autoComplete="tel-national" placeholder="Phone number" aria-label="Phone number" />
                </div>
                <input className="input" type="email" required autoComplete="email" placeholder="you@example.com" aria-label="Email address" />
              </div>
              <button className="btn btn-primary btn-block" type="submit">
                Talk to an expert
              </button>
            </form>
          )}
        </>
      )}
    </div>
  );
}

"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { FileCheck, Info, Languages, Search } from "lucide-react";
import { slug } from "@/lib/consultants";
import type { ExamPlace } from "@/lib/exam-places";
import type { Exam, ExamGoal } from "@/lib/exams";
import { FactGrid } from "@/components/shared/CoursePanels";
import ExamCard from "./ExamCard";
import FlagSelect from "@/components/shared/FlagSelect";

// Every typed word must start a word of the text, so "act" does not find "practise". Accents are ignored.
const matches = (text: string, query: string) => {
  const words = slug(text).split("-");
  return slug(query).split("-").every((q) => words.some((w) => w.startsWith(q)));
};

const the = (place: string) => (/^(United|Netherlands|Philippines|Bahamas|Maldives|Gambia|.*Islands)/.test(place) ? `the ${place}` : place);

type Goal = { value: ExamGoal; label: string; typical: string };
type Place = ExamPlace & { code: string | null; href: string | null };

// Search box, then two choices (what to study, where) that list the exams for that student.
// The choices live in the address (/exams?goal=masters&country=germany), so other pages can link straight to a result.
export default function ExamFinder({ exams, goals, places, notes }: { exams: Exam[]; goals: Goal[]; places: Place[]; notes: Record<string, string> }) {
  const params = useSearchParams();
  const [text, setText] = useState("");
  const goal = goals.find((g) => g.value === params.get("goal"));
  const place = places.find((p) => slug(p.name) === params.get("country"));
  const options = useMemo(() => places.map((p) => ({ value: slug(p.name), label: p.name, code: p.code })), [places]);

  function choose(key: "goal" | "country", value: string | undefined) {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value);
    else next.delete(key);
    window.history.replaceState(null, "", next.size ? `/exams?${next}` : "/exams");
  }

  const used = (e: Exam) => !!place && e.places.includes(place.name);
  const inEnglish = !place || place.languages.includes("English");
  const fits = exams.filter((e) => (!goal || e.goals.includes(goal.value)) && (!place || used(e) || (e.more && (e.category !== "english" || inEnglish))));
  const pick = (test: (e: Exam) => boolean) => fits.filter(test).sort((a, b) => Number(used(b)) - Number(used(a)));
  const groups = [
    { title: "Admission exam", hint: "Only if your course asks for one.", list: pick((e) => e.category !== "english" && e.category !== "language") },
    { title: "English test", hint: "For courses in English. Check which ones your university accepts.", list: pick((e) => e.category === "english") },
    // every language at once would only be noise: shown once a place is chosen
    { title: "Other language test", hint: "For courses that are not taught in English.", list: place ? pick((e) => e.category === "language") : [] },
  ].filter((g) => g.list.length > 0);

  const typed = slug(text).length > 1;
  const found = typed ? exams.filter((e) => matches(`${e.name} ${e.use} ${e.language ?? ""} ${e.places.join(" ")}`, text)) : [];
  const foundNotes = typed ? Object.values(notes).filter((n) => matches(n, text)) : [];
  const studying = { bachelors: "a bachelor's degree", masters: "a master's or PhD", mba: "an MBA", health: "medicine and health", law: "law" };

  return (
    <div className="cons">
      <div>
        <div className="field">
          <label htmlFor="exam-q">Search exams</label>
          <div className="input-icon">
            <Search className="ico" aria-hidden />
            <input id="exam-q" className="input" type="search" value={text} placeholder="Exam, country or language" onChange={(e) => setText(e.target.value)} />
          </div>
        </div>
        <p className="small muted mt-4" aria-live="polite" hidden={!typed}>
          {found.length > 0 ? `${found.length} ${found.length === 1 ? "match" : "matches"}` : foundNotes.length > 0 ? "Not an admission exam on our list:" : "No exam on our list matches your search. It may be a university's own test."}
        </p>
        {found.length > 0 && (
          <div className="subj-grid mt-4">
            {found.map((e) => (
              <ExamCard key={e.slug} exam={e} />
            ))}
          </div>
        )}
        {foundNotes.map((n) => (
          <InfoNote key={n} text={n} />
        ))}
      </div>

      <div className="cons-panel">
        <div>
          <h3 className="card-title">What do you want to study?</h3>
          <div className="cons-chips">
            {goals.map((g) => (
              <button key={g.value} type="button" aria-pressed={g === goal} className={`chip${g === goal ? " is-on" : ""}`} onClick={() => choose("goal", g === goal ? undefined : g.value)}>
                {g.label}
              </button>
            ))}
          </div>
        </div>
        <div className="field">
          <label htmlFor="exam-place">Where do you want to study?</label>
          <FlagSelect id="exam-place" options={options} value={place ? slug(place.name) : ""} onChange={(v) => choose("country", v)} allLabel="Any country" />
        </div>
      </div>

      {goal || place ? (
        <div>
          <h3 className="t-h3" aria-live="polite">
            Exams for {goal ? studying[goal.value] : "studying"}
            {place ? ` in ${the(place.name)}` : " abroad"}
          </h3>
          {goal && <p className="muted mt-2">Most students need: {goal.typical}.</p>}
          {place && (
            <div className="mt-6">
              <FactGrid
                items={[
                  { icon: Languages, label: "Language you may need to prove", value: place.languages || "Ask your university" },
                  { icon: FileCheck, label: "Entrance exam", value: place.entrance || "No national exam. Universities may set their own." },
                ]}
              />
              <p className="small muted mt-4">
                This is general information, not checked country by country. Confirm it with your university.{" "}
                {place.href && (
                  <Link className="link" href={place.href}>
                    Read about studying in {the(place.name)}
                  </Link>
                )}
              </p>
            </div>
          )}
          {goal?.value === "health" && <InfoNote text={notes.neet} />}
          {groups.map((g) => (
            <div className="mt-8" key={g.title}>
              <h4 className="card-title">{g.title}</h4>
              <p className="small muted mt-2">{g.hint}</p>
              <div className="subj-grid mt-4">
                {g.list.map((e) => (
                  <ExamCard key={e.slug} exam={e} tag={place && (used(e) ? { text: `Used in ${the(place.name)}`, on: true } : { text: "Ask your university", on: false })} />
                ))}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <p className="muted">Choose what you want to study, where, or both, to see your exams.</p>
      )}
    </div>
  );
}

// A level in the overview table: sets that choice in the finder at once, without asking the server.
export function GoalLink({ goal, label }: { goal: string; label: string }) {
  const href = `/exams?goal=${goal}`;
  return (
    <a
      className="link"
      href={`${href}#search`}
      onClick={(e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return; // new tab or window
        e.preventDefault();
        window.history.replaceState(null, "", href);
        document.getElementById("search")?.scrollIntoView({ behavior: "smooth" });
      }}
    >
      {label}
    </a>
  );
}

function InfoNote({ text }: { text: string }) {
  return (
    <div className="note mt-4">
      <Info className="ico" aria-hidden />
      <div>{text}</div>
    </div>
  );
}

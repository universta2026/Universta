"use client";

import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { Info, Search } from "lucide-react";
import { slug } from "@/lib/consultants";
import type { Exam } from "@/lib/exams";
import ExamCard from "./ExamCard";

// Every typed word must start a word of the text, so "act" does not find "practise". Accents are ignored.
const matches = (text: string, query: string) => {
  const words = slug(text).split("-");
  return slug(query).split("-").every((q) => words.some((w) => w.startsWith(q)));
};

// Search box for exams by name, country or language.
// /exams?country=germany fills it in, so other pages can link straight to a result.
export default function ExamFinder({ exams, places, notes }: { exams: Exam[]; places: string[]; notes: Record<string, string> }) {
  const params = useSearchParams();
  const [text, setText] = useState(() => places.find((p) => slug(p) === params.get("country")) ?? "");

  const typed = slug(text).length > 1;
  const found = typed ? exams.filter((e) => matches(`${e.name} ${e.use} ${e.language ?? ""} ${e.places.join(" ")}`, text)) : [];
  const foundNotes = typed ? Object.values(notes).filter((n) => matches(n, text)) : [];

  return (
    <div className="cons">
      <div>
        <div className="field">
          <label htmlFor="exam-q">Search exams</label>
          <div className="input-icon">
            <Search className="ico" aria-hidden />
            <input id="exam-q" className="input" type="search" value={text} placeholder="Search your exam" onChange={(e) => setText(e.target.value)} />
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
    </div>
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

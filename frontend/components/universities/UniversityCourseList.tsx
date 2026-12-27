"use client";

import { useEffect, useRef, useState } from "react";
import { searchCourses } from "@/app/courses/actions";
import type { CoursePage, StudyLevel } from "@/lib/api";
import { CourseListCard } from "@/components/courses/CourseCards";
import { Pager } from "./UniversityBrowser";

const PAGE_SIZE = 24;
const num = (n: number) => n.toLocaleString("en-US");

// /universities/<slug>/courses: every course of ONE university as the same cards as /courses, with a name search, a study-level
// filter and paging. The list changes without a reload (server action); a card opens the course page.
export default function UniversityCourseList({ slug, levels, initial, fixedLevel }: { slug: string; levels: StudyLevel[]; initial: CoursePage; fixedLevel?: string }) {
  const [q, setQ] = useState("");
  const [level, setLevel] = useState<string | undefined>(fixedLevel); // fixedLevel: the page is about one study level, no level picker
  const [result, setResult] = useState<CoursePage>(initial);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const seq = useRef(0);
  const top = useRef<HTMLDivElement>(null);

  useEffect(() => () => void (timer.current && clearTimeout(timer.current)), []);

  function run(next: { q?: string; level?: string; page?: number }) {
    const mine = ++seq.current;
    setLoading(true);
    setFailed(false);
    searchCourses({ university_slug: slug, q: next.q, level: next.level, page: next.page ?? 1 })
      .then((r) => {
        if (mine !== seq.current) return;
        setResult(r.result);
        setLoading(false);
      })
      .catch(() => {
        if (mine !== seq.current) return;
        setFailed(true);
        setLoading(false);
      });
  }

  const { items, total, page, pages } = result;
  const filtered = Boolean(q.trim() || (level && !fixedLevel));
  const first = total === 0 ? 0 : (page - 1) * PAGE_SIZE + 1;

  return (
    <div ref={top} style={{ scrollMarginTop: 96 }}>
      <form
        className="uni-filters course-filters"
        role="search"
        onSubmit={(e) => {
          e.preventDefault();
          if (timer.current) clearTimeout(timer.current);
          run({ q, level });
        }}
      >
        <div className="field" style={{ gridColumn: "1 / -1" }}>
          <label htmlFor="ucl-q">Course name</label>
          <input
            id="ucl-q"
            className="input"
            type="search"
            value={q}
            autoComplete="off"
            placeholder="Search a course, e.g. Bachelor of Business"
            onChange={(e) => {
              setQ(e.target.value);
              if (timer.current) clearTimeout(timer.current);
              timer.current = setTimeout(() => run({ q: e.target.value, level }), 300);
            }}
          />
        </div>
        {!fixedLevel && (
        <div className="field">
          <label htmlFor="ucl-level">Study level</label>
          <select
            id="ucl-level"
            className="select"
            value={level ?? ""}
            onChange={(e) => {
              const v = e.target.value || undefined;
              setLevel(v);
              run({ q, level: v });
            }}
          >
            <option value="">All study levels</option>
            {levels.map((l) => (
              <option key={l.slug} value={l.slug}>
                {l.name}
              </option>
            ))}
          </select>
        </div>
        )}
        {filtered && (
          <div className="uni-filters-actions">
            <button
              className="link"
              type="button"
              onClick={() => {
                setQ("");
                setLevel(fixedLevel);
                run({ level: fixedLevel });
              }}
            >
              Clear
            </button>
          </div>
        )}
      </form>

      <p className="muted" aria-live="polite">
        {failed ? "Could not load courses. Please try again." : total === 0 ? (loading ? "Searching..." : "No courses found") : `Showing ${num(first)}-${num(Math.min(page * PAGE_SIZE, total))} of ${num(total)} courses`}
      </p>

      {items.length > 0 ? (
        <div className="grid g-3" style={{ opacity: loading ? 0.55 : 1, transition: "opacity .15s" }} aria-busy={loading}>
          {items.map((c) => (
            <CourseListCard key={c.id} c={c} />
          ))}
        </div>
      ) : (
        !loading && (
          <div className="empty">
            <p>{filtered ? "No courses match this search. Try different words or clear the filters." : "We are still adding the courses of this university."}</p>
          </div>
        )
      )}

      {pages > 1 && (
        <Pager
          page={page}
          pages={pages}
          onPage={(n) => {
            run({ q, level, page: n });
            top.current?.scrollIntoView({ behavior: "smooth", block: "start" });
          }}
        />
      )}
    </div>
  );
}

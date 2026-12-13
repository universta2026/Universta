import Link from "next/link";
import { ArrowUpRight, CalendarDays, Clock } from "lucide-react";
import { initials } from "./UniversityCards";
import type { CourseCard } from "@/lib/api";
import { withUtm } from "@/lib/utm";

// Card of the /courses directory: one course of one university at one study level.
export function CourseListCard({ c }: { c: CourseCard }) {
  return (
    <article className="card uni-card">
      <div className="uni-top">
        <span className="uni-logo" aria-hidden>
          {initials(c.university_name)}
        </span>
        <div className="uni-id">
          <h3 className="card-title">
            {c.course_url ? (
              <a href={withUtm(c.course_url)} target="_blank" rel="noopener noreferrer">
                {c.name}
              </a>
            ) : (
              c.name
            )}
          </h3>
          <p className="uni-country">
            <Link href={`/universities/${c.university_slug}`}>{c.university_name}</Link>
          </p>
        </div>
      </div>

      <div className="uni-tags">
        <span className="tag tag-blue">{c.study_level}</span>
      </div>

      <dl className="uni-stats">
        <div>
          <dt>
            <Clock className="ico" aria-hidden /> Duration
          </dt>
          <dd>{c.duration ?? "-"}</dd>
        </div>
        <div>
          <dt>
            <CalendarDays className="ico" aria-hidden /> Intake
          </dt>
          <dd>{c.intake.length ? c.intake.join(", ") : "-"}</dd>
        </div>
      </dl>

      <div className="uni-foot">
        <span />
        <Link className="btn btn-outline btn-sm" href={`/universities/${c.university_slug}`}>
          View university
          <ArrowUpRight className="ico" aria-hidden />
        </Link>
      </div>
    </article>
  );
}

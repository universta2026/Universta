import Link from "next/link";
import { courseHref } from "@/lib/course-link";
import { ArrowUpRight, Clock, Wallet } from "lucide-react";
import { initials } from "@/components/universities/UniversityCards";
import type { CourseCard } from "@/lib/api";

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
            <Link href={courseHref(c)}>{c.name}</Link>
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
            <Wallet className="ico" aria-hidden /> Fees
          </dt>
          <dd title={c.fee ?? undefined} style={{ display: "-webkit-box", WebkitLineClamp: 3, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
            {c.fee ?? "Not available"}
          </dd>
        </div>
      </dl>

      <div className="uni-foot course-actions">
        <Link className="btn btn-outline btn-sm" href={courseHref(c)}>
          View course
          <ArrowUpRight className="ico" aria-hidden />
        </Link>
        {/* Opens the enquiry pop-up (same as every call-to-action of the site) */}
        <a className="btn btn-primary btn-sm" href="#advice">
          Apply now
        </a>
      </div>
    </article>
  );
}

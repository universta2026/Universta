import Link from "next/link";
import { ArrowRight, Clock, Wallet } from "lucide-react";
import type { Exam } from "@/lib/exams";

// One exam as a short card; the whole card opens /exams/<slug>. `tag` replaces the default tag (the finder: used there or not).
export default function ExamCard({ exam: e, tag }: { exam: Exam; tag?: { text: string; on: boolean } }) {
  const label = tag ?? (e.language ? { text: e.language, on: false } : null);
  return (
    <article className="subj-card">
      <h3 className="card-title">
        <Link className="stretched" href={`/exams/${e.slug}`} style={{ color: "inherit" }}>
          {e.name}
        </Link>
      </h3>
      <p className="subj-card-desc">{e.use}</p>
      {label && (
        <div className="tags">
          <span className={`tag ${label.on ? "tag-blue" : "tag-cloud"}`}>{label.text}</span>
        </div>
      )}
      <div className="exam-meta">
        {e.duration && (
          <span>
            <Clock className="ico" aria-label="Duration" /> {e.duration}
          </span>
        )}
        <span>
          <Wallet className="ico" aria-label="Fee" /> {e.fee}
        </span>
      </div>
      <span className="subj-card-go">
        View exam <ArrowRight className="ico" aria-hidden />
      </span>
    </article>
  );
}

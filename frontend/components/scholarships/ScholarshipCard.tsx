import Link from "next/link";
import { ArrowRight, Check, GraduationCap, MapPin } from "lucide-react";
import { Flag } from "@/components/shared/Flag";
import { COVERAGE, FUNDING, STATES, type Round, type ScholarshipItem } from "@/lib/scholarships";

const TONE: Record<Round["state"], string> = { open: "tag-success", soon: "tag-warning", closed: "tag-cloud", unannounced: "tag-cloud", varies: "tag-cloud" };
export const StateTag = ({ round }: { round: Round }) => <span className={`tag ${TONE[round.state]}`}>{STATES[round.state]}</span>;

// One scholarship as a card; the whole card opens /scholarships/<slug>. `check`: we have not confirmed that the chosen home country can apply.
export default function ScholarshipCard({ item: s, check }: { item: ScholarshipItem; check?: string }) {
  return (
    <article className="subj-card">
      <div className="tags">
        <StateTag round={s.round} />
        {s.funding && <span className={`tag ${s.funding === "full" ? "tag-blue" : ""}`}>{FUNDING[s.funding].label}</span>}
      </div>
      <div>
        <h3 className="card-title">
          <Link className="stretched" href={`/scholarships/${s.slug}`} style={{ color: "inherit" }}>
            {s.name}
          </Link>
        </h3>
        <p className="subj-card-meta">{s.by}</p>
      </div>
      <div className="exam-meta">
        <span>
          {s.code ? <Flag code={s.code} w={18} h={13} /> : <MapPin className="ico" aria-label="Where" />} {s.place}
        </span>
        <span>
          <GraduationCap className="ico" aria-label="Level" /> {s.levels.join(", ")}
        </span>
        {s.covers.length > 0 && (
          <span>
            <Check className="ico" aria-label="Covers" /> {s.covers.map((c) => COVERAGE[c]).join(", ")}
          </span>
        )}
      </div>
      {check && <p className="small muted">{check}</p>}
      <span className="subj-card-go">
        View scholarship <ArrowRight className="ico" aria-hidden />
      </span>
    </article>
  );
}

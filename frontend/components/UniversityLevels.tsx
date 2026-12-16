import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { getCourseTotals, getStudyLevels } from "@/lib/api";
import { plainText } from "@/lib/plain-text";

// "Study levels" cards of one university: only the levels it has courses in, each with its course count, linking to
// /universities/<slug>/courses/<level> (all courses of that level). `except` leaves out the level the page is already about.
export default async function UniversityLevels({ slug, name, except }: { slug: string; name: string; except?: string }) {
  const levels = (await getStudyLevels()).filter((l) => l.slug !== except);
  const totals = await getCourseTotals(levels.map((l) => ({ university_slug: slug, level: l.slug })));
  const shown = levels.map((l, i) => ({ l, n: totals[i] })).filter((x) => x.n === null || x.n > 0);
  if (shown.length === 0) return null;
  return (
    <div className="grid g-4">
      {shown.map(({ l, n }) => (
        <Link className="card" href={`/universities/${slug}/courses/${l.slug}`} key={l.slug}>
          {l.duration && <span className="tag">{l.duration}</span>}
          <h3 className="card-title mt-4">{l.name} courses</h3>
          {n ? (
            <p className="small mt-2">
              <strong>{n.toLocaleString("en")}</strong> course{n === 1 ? "" : "s"} at {name}
            </p>
          ) : null}
          {l.description && <p className="muted small mt-2">{plainText(l.description)}</p>}
          <span className="link-arrow mt-4">
            See {l.name} courses
            <ArrowRight className="ico" aria-hidden />
          </span>
        </Link>
      ))}
    </div>
  );
}

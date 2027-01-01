import Link from "next/link";
import { Flag } from "@/components/shared/Flag";

export type Chip = { label: string; href: string; count?: number; code?: string | null };

// Titled rows of links to the scholarship list pages. A row without links is left out.
export default function ScholarshipChips({ rows }: { rows: { title?: string; chips: Chip[] }[] }) {
  return rows
    .filter(({ chips }) => chips.length > 0)
    .map(({ title, chips }, i) => (
      <div key={title ?? i} className={i > 0 ? "mt-8" : undefined}>
        {title && <h3 className="card-title">{title}</h3>}
        <div className="cons-chips">
          {chips.map((c) => (
            <Link key={c.href} className="chip" href={c.href}>
              <Flag code={c.code} w={20} h={14} />
              {c.label} {c.count !== undefined && <span className="muted">({c.count})</span>}
            </Link>
          ))}
        </div>
      </div>
    ));
}

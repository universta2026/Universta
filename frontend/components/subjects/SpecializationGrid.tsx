"use client";

import { useState } from "react";
import Link from "next/link";
import { ChevronRight } from "lucide-react";

export type SpecItem = { id: string | number; name: string; description?: string; href: string; courses?: number | null }; // courses: how many courses are listed in it (shown on the card)

// The specializations of a subject: the first few, then a "Load more" button that shows the next batch.
export default function SpecializationGrid({ items, pageSize = 9 }: { items: SpecItem[]; pageSize?: number }) {
  const [shown, setShown] = useState(pageSize);
  const visible = items.slice(0, shown);
  const left = items.length - visible.length;

  return (
    <>
      <div className="grid g-3">
        {visible.map((sp, i) => (
          <Link className="card info-card is-link" href={sp.href} key={sp.id}>
            <span className="info-no">{String(i + 1).padStart(2, "0")}</span>
            <div className="row between">
              <h3 className="card-title">{sp.name}</h3>
              <ChevronRight className="ico" aria-hidden />
            </div>
            {sp.courses ? <p className="subj-card-meta mt-2">{`${sp.courses.toLocaleString("en")} ${sp.courses === 1 ? "course" : "courses"}`}</p> : null}
            {sp.description && <p className="muted small mt-2">{sp.description}</p>}
          </Link>
        ))}
      </div>
      {left > 0 && (
        <div className="mt-6" style={{ textAlign: "center" }}>
          <button type="button" className="btn btn-outline" onClick={() => setShown((n) => n + pageSize)}>
            Load more ({left} more)
          </button>
        </div>
      )}
    </>
  );
}

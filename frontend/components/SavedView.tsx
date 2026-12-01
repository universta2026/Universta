"use client";

import Link from "next/link";
import { ArrowRight, BookOpen, Bookmark, Globe, Trash2, X } from "lucide-react";
import { Flag } from "@/components/Flag";
import { KIND_LABEL, groupSaved, removeMany, removeSaved, useSaved } from "@/lib/saved";

// /saved - everything the visitor saved, filed by country (then by subject), so a country's whole
// exploration sits in one place.
export default function SavedView() {
  const items = useSaved();
  const groups = groupSaved(items);

  if (items.length === 0) {
    return (
      <div className="saved-empty">
        <Bookmark className="ico" aria-hidden />
        <h2 className="t-h3">Nothing saved yet</h2>
        <p className="muted">Tap Save on any country, subject or level page and it will be kept here, filed under its country.</p>
        <div className="row" style={{ gap: 12, justifyContent: "center", flexWrap: "wrap" }}>
          <Link className="btn btn-primary" href="/study-abroad">
            <Globe className="ico ico-sm" aria-hidden /> Explore countries
          </Link>
          <Link className="btn btn-ghost" href="/subjects">
            <BookOpen className="ico ico-sm" aria-hidden /> Explore subjects
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="saved-groups">
      {groups.length > 1 && (
        <nav className="saved-jump" aria-label="Jump to a group">
          {groups.map((g) => (
            <a key={g.key} className="chip" href={`#${g.key.replace(":", "-")}`}>
              {g.type === "country" && <Flag code={g.code} w={20} h={14} />}
              {g.name} <span className="saved-count">{g.items.length}</span>
            </a>
          ))}
        </nav>
      )}

      {groups.map((g) => (
        <section key={g.key} id={g.key.replace(":", "-")} className="saved-group">
          <header className="saved-group-head">
            <div className="saved-group-title">
              {g.type === "country" && <Flag code={g.code} w={40} h={28} />}
              <div>
                <span className="eyebrow">{g.type === "country" ? "Country" : g.type === "subject" ? "Subject" : "Other"}</span>
                <h2 className="t-h3">{g.name}</h2>
              </div>
              <span className="tag">{g.items.length} saved</span>
            </div>
            <div className="row" style={{ gap: 8 }}>
              {g.href && (
                <Link className="btn btn-ghost btn-sm" href={g.href}>
                  Keep exploring <ArrowRight className="ico ico-sm" aria-hidden />
                </Link>
              )}
              <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeMany(g.items.map((i) => i.href))}>
                <Trash2 className="ico ico-sm" aria-hidden /> Clear
              </button>
            </div>
          </header>

          <ul className="saved-list">
            {g.items.map((i) => (
              <li key={i.href} className="card saved-item">
                <Link className="saved-link" href={i.href}>
                  <span className="saved-kind">{KIND_LABEL[i.kind]}</span>
                  <span className="card-title">{i.title}</span>
                  {(i.detail || (i.subject && g.type === "country")) && (
                    <span className="saved-detail">{[i.subject?.name !== i.title ? i.subject?.name : null, i.detail].filter(Boolean).join(" · ")}</span>
                  )}
                </Link>
                <button type="button" className="icon-btn" aria-label={`Remove ${i.title}`} onClick={() => removeSaved(i.href)}>
                  <X className="ico" aria-hidden />
                </button>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

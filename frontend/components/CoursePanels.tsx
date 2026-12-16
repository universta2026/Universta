import type { ReactNode } from "react";
import { Check } from "lucide-react";
import type { LucideIcon } from "lucide-react";

// Boxes of the single course page, in the same look as the rest of the site (.card, .ico-tile, .info-card, .rich-panel).

// Row of detail cards: icon tile, small label, value.
export function FactGrid({ items }: { items: { icon: LucideIcon; label: string; value: ReactNode }[] }) {
  return (
    <div className="fact-grid">
      {items.map(({ icon: Icon, label, value }) => (
        <div className="card fact-card" key={label}>
          <span className="ico-tile">
            <Icon className="ico" aria-hidden />
          </span>
          <div className="fact-card-body">
            <span className="caption">{label}</span>
            <strong>{value}</strong>
          </div>
        </div>
      ))}
    </div>
  );
}

// Numbered cards (steps of the admission, items of the eligibility): same box as the country pages' blocks.
export function NumberedCards({ items }: { items: { title: string; text?: ReactNode }[] }) {
  return (
    <div className="grid g-3">
      {items.map((it, i) => (
        <div className="card info-card" key={it.title}>
          <span className="info-no">{String(i + 1).padStart(2, "0")}</span>
          <h3 className="card-title">{it.title}</h3>
          {it.text && <div className="mt-4 small">{it.text}</div>}
        </div>
      ))}
    </div>
  );
}

// Checklist as cards, a tick tile in front of each line.
export function CheckCards({ items }: { items: string[] }) {
  return (
    <div className="grid g-3">
      {items.map((t) => (
        <div className="card check-card" key={t}>
          <span className="ico-tile ico-tile-ok">
            <Check className="ico" aria-hidden />
          </span>
          <span>{t}</span>
        </div>
      ))}
    </div>
  );
}

// Blue-edged panel for a paragraph (like the visa / eligibility text blocks of the country pages).
export function Panel({ children }: { children: ReactNode }) {
  return <div className="rich-panel">{children}</div>;
}

// A fee as a card: what it is, the text exactly as the university prints it, who it applies to, and where it comes from.
export function FeeCard({ title, text, meta, source }: { title: string; text: string; meta?: (string | null | undefined)[]; source?: ReactNode }) {
  return (
    <div className="card fee-card">
      <span className="tag tag-blue">{title}</span>
      <p className="fee-card-text">{text}</p>
      {meta && meta.filter(Boolean).length > 0 && <p className="caption">{meta.filter(Boolean).join(" · ")}</p>}
      {source && <div className="mt-4 small">{source}</div>}
    </div>
  );
}

// Intake months as chips-in-cards.
export function MonthCards({ months }: { months: string[] }) {
  return (
    <div className="month-grid">
      {months.map((m) => (
        <div className="card month-card" key={m}>
          <strong>{m}</strong>
          <span className="caption">Intake</span>
        </div>
      ))}
    </div>
  );
}

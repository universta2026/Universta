"use client";

import { useState, type ReactNode } from "react";

// Chips that show one block at a time, the first one open. Every block is in the page's HTML (hidden until its chip is
// clicked), so switching needs no request and search engines still read all of it.
export default function ChipTabs({ tabs }: { tabs: { id: string; label: string; body: ReactNode }[] }) {
  const [open, setOpen] = useState(tabs[0].id);
  return (
    <>
      <div className="cons-chips">
        {tabs.map((t) => (
          <button key={t.id} type="button" aria-pressed={t.id === open} aria-controls={`tab-${t.id}`} className={`chip${t.id === open ? " is-on" : ""}`} onClick={() => setOpen(t.id)}>
            {t.label}
          </button>
        ))}
      </div>
      {tabs.map((t) => (
        <div key={t.id} id={`tab-${t.id}`} hidden={t.id !== open}>
          {t.body}
        </div>
      ))}
    </>
  );
}

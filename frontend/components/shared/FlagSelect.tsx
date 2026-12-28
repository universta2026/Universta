"use client";

import { useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Check, ChevronDown, Search } from "lucide-react";
import { Flag } from "./Flag";

// Drop-down with a flag in front of every country. A native <select> cannot show pictures inside its options,
// so this is a small custom listbox (button + list, keyboard friendly, closes on outside click / Escape).
export type FlagOption = { value: string; label: string; code?: string | null; count?: number; hint?: string };

export default function FlagSelect({
  id,
  options,
  value,
  onChange,
  placeholder,
  allLabel,
  disabled,
  ariaLabel,
  compact,
  searchable,
}: {
  id?: string;
  options: FlagOption[];
  value?: string;
  onChange: (v: string | undefined) => void;
  placeholder?: string; // shown when nothing is picked and there is no "all" row
  allLabel?: string; // text of the empty choice ("All countries"); leave out when a value is required
  disabled?: boolean;
  ariaLabel?: string;
  compact?: boolean; // narrow button (phone code): shows the short label
  searchable?: boolean; // search box on top of the list (default: when there are more than 8 options)
}) {
  const uid = useId();
  const root = useRef<HTMLDivElement>(null);
  const pop = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState<{ left: number; width: number; top?: number; bottom?: number; maxH: number } | null>(null);
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [hi, setHi] = useState(0);
  const withSearch = searchable ?? options.length > 8;

  const rows = useMemo(() => {
    const all: FlagOption[] = allLabel ? [{ value: "", label: allLabel }] : [];
    const needle = q.trim().toLowerCase();
    const found = needle ? options.filter((o) => `${o.label} ${o.hint ?? ""}`.toLowerCase().includes(needle)) : options;
    return [...(needle ? [] : all), ...found];
  }, [options, allLabel, q]);

  const current = options.find((o) => o.value === value);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: MouseEvent) => {
      const t = e.target as Node;
      if (!root.current?.contains(t) && !pop.current?.contains(t)) setOpen(false);
    };
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, [open]);

  // The list is drawn on <body> (position: fixed) so no section around the field can cut it off or paint over it.
  // Inside a modal <dialog> (top layer) it is drawn in that dialog instead: <body> sits underneath a modal dialog and is inert.
  // It opens downwards, or upwards when there is more room above; its height is whatever space is left, then it scrolls.
  useLayoutEffect(() => {
    if (!open) return;
    const place = () => {
      const r = root.current?.getBoundingClientRect();
      if (!r) return;
      const gap = 6;
      const below = window.innerHeight - r.bottom - gap - 12;
      const above = r.top - gap - 12;
      const up = below < 220 && above > below;
      const room = Math.max(160, up ? above : below);
      const width = Math.max(r.width, compact ? 260 : 0);
      const left = Math.min(Math.max(8, r.left), Math.max(8, window.innerWidth - width - 8));
      setPos(up ? { left, width, bottom: window.innerHeight - r.top + gap, maxH: room } : { left, width, top: r.bottom + gap, maxH: room });
    };
    place();
    window.addEventListener("resize", place);
    window.addEventListener("scroll", place, true);
    return () => {
      window.removeEventListener("resize", place);
      window.removeEventListener("scroll", place, true);
    };
  }, [open, compact]);

  useEffect(() => {
    if (!open) return;
    document.getElementById(`${uid}-o${hi}`)?.scrollIntoView({ block: "nearest" });
  }, [hi, open, uid]);

  function openList() {
    if (disabled) return;
    setQ("");
    const i = rows.findIndex((r) => r.value === (value ?? ""));
    setHi(i < 0 ? 0 : i);
    setOpen(true);
  }

  function pick(o: FlagOption | undefined) {
    if (!o) return;
    onChange(o.value || undefined);
    setOpen(false);
  }

  function onKey(e: React.KeyboardEvent) {
    if (!open) {
      if (e.key === "ArrowDown" || e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openList();
      }
      return;
    }
    if (e.key === "Escape") setOpen(false);
    else if (e.key === "ArrowDown") (e.preventDefault(), setHi((h) => Math.min(h + 1, rows.length - 1)));
    else if (e.key === "ArrowUp") (e.preventDefault(), setHi((h) => Math.max(h - 1, 0)));
    else if (e.key === "Enter") (e.preventDefault(), pick(rows[hi]));
    else if (e.key === "Tab") setOpen(false);
  }

  return (
    <div ref={root} className={`fsel${compact ? " fsel-compact" : ""}${open ? " is-open" : ""}`} onKeyDown={onKey}>
      <button
        id={id}
        type="button"
        className="fsel-btn"
        disabled={disabled}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={ariaLabel}
        onClick={() => (open ? setOpen(false) : openList())}
      >
        {current ? (
          <>
            <Flag code={current.code} w={22} h={15} />
            <span className="fsel-text">{compact ? current.hint ?? current.label : current.label}</span>
          </>
        ) : (
          <span className="fsel-text fsel-ph">{allLabel ?? placeholder ?? "Select"}</span>
        )}
        <ChevronDown className="ico fsel-chev" aria-hidden />
      </button>

      {open && pos && createPortal(
        <div
          ref={pop}
          className="fsel-pop"
          style={{ position: "fixed", left: pos.left, width: pos.width, top: pos.top, bottom: pos.bottom, ["--fsel-max" as string]: `${pos.maxH}px` }}
        >
          {withSearch && (
            <div className="fsel-search">
              <Search className="ico" aria-hidden />
              <input
                autoFocus
                value={q}
                onChange={(e) => {
                  setQ(e.target.value);
                  setHi(0);
                }}
                placeholder="Search"
                aria-label="Search the list"
              />
            </div>
          )}
          <ul role="listbox" className="fsel-list" aria-label={ariaLabel}>
            {rows.length === 0 && <li className="fsel-empty">No match</li>}
            {rows.map((o, i) => {
              const on = o.value === (value ?? "");
              return (
                <li
                  key={o.value || "__all"}
                  id={`${uid}-o${i}`}
                  role="option"
                  aria-selected={on}
                  className={`fsel-opt${i === hi ? " is-hi" : ""}${on ? " is-on" : ""}`}
                  onMouseEnter={() => setHi(i)}
                  onMouseDown={(e) => e.preventDefault()}
                  onClick={() => pick(o)}
                >
                  <span className="fsel-flag">{o.value ? <Flag code={o.code} w={22} h={15} /> : null}</span>
                  <span className="fsel-label">{o.label}</span>
                  {o.hint && !compact && <span className="fsel-count">{o.hint}</span>}
                  {compact && o.hint && <span className="fsel-count">{o.hint}</span>}
                  {o.count != null && <span className="fsel-count">{o.count.toLocaleString("en")}</span>}
                  {on && <Check className="ico fsel-check" aria-hidden />}
                </li>
              );
            })}
          </ul>
        </div>,
        (root.current?.closest("dialog") as HTMLElement | null) ?? document.body,
      )}
    </div>
  );
}

"use client";

import { useEffect, useRef, useState } from "react";

// Sticky in-page tabs. Highlights the section that is currently in view.
export default function SubNav({ items }: { items: { id: string; label: string }[] }) {
  const [current, setCurrent] = useState(items[0]?.id);
  const strip = useRef<HTMLDivElement>(null);
  const bar = useRef<HTMLElement>(null);

  // Tell the page how tall this bar really is, so anchor jumps stop exactly below header + bar
  // (it can be taller on small screens). See scroll-padding-top in universta.css.
  useEffect(() => {
    const el = bar.current;
    if (!el) return;
    const root = document.documentElement;
    const set = () => root.style.setProperty("--subnav-h", `${el.offsetHeight}px`);
    set();
    root.style.setProperty("--section-gap", "20px");
    // Opened with #section in the address: the browser's first jump ran before the bar's height was known, so jump again.
    const hash = decodeURIComponent(window.location.hash.slice(1));
    if (hash) requestAnimationFrame(() => document.getElementById(hash)?.scrollIntoView({ behavior: "instant" as ScrollBehavior }));
    const ro = new ResizeObserver(set);
    ro.observe(el);
    return () => {
      ro.disconnect();
      root.style.removeProperty("--subnav-h");
      root.style.removeProperty("--section-gap");
    };
  }, []);

  useEffect(() => {
    const spy = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) setCurrent(e.target.id);
        });
      },
      { rootMargin: "-140px 0px -65% 0px" },
    );
    document.querySelectorAll("[data-section]").forEach((s) => spy.observe(s));
    return () => spy.disconnect();
  }, []);

  // Keep the active tab visible on small screens (scrolls the strip only, not the page).
  useEffect(() => {
    const el = strip.current;
    const a = el?.querySelector<HTMLAnchorElement>(`a[data-anchor="${current}"]`);
    if (el && a && el.scrollWidth > el.clientWidth) {
      el.scrollTo({ left: a.offsetLeft - (el.clientWidth - a.offsetWidth) / 2, behavior: "smooth" });
    }
  }, [current]);

  return (
    <nav className="subnav" aria-label="On this page" ref={bar}>
      <div className="shell" ref={strip}>
        {items.map((i) => (
          <a
            key={i.id}
            href={`#${i.id}`}
            data-anchor={i.id}
            className={i.id === current ? "is-active" : undefined}
          >
            {i.label}
          </a>
        ))}
      </div>
    </nav>
  );
}

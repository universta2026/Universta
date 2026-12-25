"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { Check, ExternalLink, X } from "lucide-react";
import LeadForm, { type LeadContext } from "./LeadForm";
import { withUtm } from "@/lib/utm";

// "Official website" link of a university: a click opens our enquiry form first; once the form is sent the visitor is taken to the
// university's site (new tab). Reuses the site's pop-up styles (lead-modal) and the same LeadForm as the other call-to-actions.
// After the form is sent the pop-up shows "Submitted successfully" and counts 3, 2, 1, then opens the site in a new tab.
// Only http(s) addresses are used, so a bad value in the data can never run a script.
const safeUrl = (u: string | null | undefined): string | null => {
  if (!u) return null;
  try {
    const url = new URL(/^https?:\/\//i.test(u) ? u : `https://${u}`);
    return url.protocol === "http:" || url.protocol === "https:" ? withUtm(url.href) : null; // every outbound link carries utm_source=universta (lib/utm.ts)
  } catch {
    return null;
  }
};

// The consultant cards use the same pop-up with their own button and sentence (`button`, `intro`).
export default function UniversityWebsiteLink({
  name,
  url,
  lead,
  button,
  intro,
}: {
  name: string;
  url: string | null;
  lead?: LeadContext;
  button?: { className: string; children: ReactNode };
  intro?: string;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  const [count, setCount] = useState<number | null>(null); // null = form not sent yet; 3, 2, 1, then 0 = opening
  const [blocked, setBlocked] = useState(false); // the browser refused the new tab: the visitor uses the link
  const opened = useRef(false);
  const href = safeUrl(url);

  // one tick a second; at 0 the site opens (once, even when React runs the effect twice in development)
  useEffect(() => {
    if (count === null || !href) return;
    if (count === 0) {
      if (!opened.current) {
        opened.current = true;
        // not the "noopener" feature: it makes window.open always return null, so a blocked tab could not be told from an opened one
        const w = window.open(href, "_blank");
        if (w) w.opener = null;
        else setBlocked(true);
      }
      return;
    }
    const t = setTimeout(() => setCount((c) => (c === null ? null : c - 1)), 1000);
    return () => clearTimeout(t);
  }, [count, href]);

  if (!href) return null;

  const reset = () => {
    setCount(null);
    setBlocked(false);
    opened.current = false;
  };
  const open = () => {
    reset();
    ref.current?.showModal();
    document.documentElement.classList.add("modal-open");
  };
  const close = () => {
    ref.current?.close();
    document.documentElement.classList.remove("modal-open");
    reset(); // closing during the countdown cancels the redirect
  };
  const go = () => setCount(3);
  const sent = count !== null;

  return (
    <>
      {button ? (
        <button type="button" className={button.className} onClick={open}>
          {button.children}
        </button>
      ) : (
      <button type="button" className="link" style={{ display: "flex", alignItems: "center", gap: 3, marginTop: 0, background: "none", border: 0, padding: 0, cursor: "pointer", color: "var(--blue)", fontSize: 12, fontWeight: 400, lineHeight: 1.4 }} onClick={open}>
        Official website <ExternalLink className="ico" aria-hidden style={{ width: 11, height: 11 }} />
      </button>
      )}
      <dialog
        ref={ref}
        className="lead-modal"
        aria-labelledby="uni-site-title"
        onClose={() => {
          document.documentElement.classList.remove("modal-open");
          reset();
        }}
        onClick={(e) => {
          if (e.target === ref.current) close();
        }}
      >
        <div className="lead-modal-card">
          <button type="button" className="lead-modal-x" aria-label="Close" onClick={close}>
            <X className="ico" aria-hidden />
          </button>
          {sent ? (
            <div className="redirect-box" role="status" aria-live="polite">
              <span className="ico-tile" style={{ background: "#E7F4EF", color: "var(--success)" }}>
                <Check className="ico" aria-hidden />
              </span>
              <h3 id="uni-site-title" className="t-h3 mt-4">
                Submitted successfully
              </h3>
              <p className="muted mt-2">
                {count === 0 ? `Opening the ${name} website...` : `Taking you to the ${name} website in`}
              </p>
              <div className="redirect-count" aria-hidden>
                {[3, 2, 1].map((n) => (
                  <span key={n} className={`redirect-num${count === n ? " is-now" : count !== null && count < n ? " is-past" : ""}`}>
                    {n}
                  </span>
                ))}
                <span className="redirect-arrow">&rarr;</span>
              </div>
              <div className="redirect-bar" aria-hidden>
                <span style={{ width: `${((3 - (count ?? 3)) / 3) * 100}%` }} />
              </div>
              {(count === 0 || blocked) && (
                <p className="muted small mt-4">
                  {blocked ? "Your browser blocked the new tab. " : "Not opened? "}
                  <a href={href} target="_blank" rel="noopener noreferrer">
                    Open the website now
                  </a>
                  .
                </p>
              )}
            </div>
          ) : (
            <>
              <span className="eyebrow">Personalised help</span>
              <h3 id="uni-site-title" className="t-h3 mt-2">
                Before you visit {name}
              </h3>
              <p className="muted small mt-2">{intro ?? "Tell us a little about you. We will recommend the right intake and scholarships for you, then take you to the university's website."}</p>
              <LeadForm context={lead} cta={`Continue to ${name}`} onSubmitted={go} />
            </>
          )}
        </div>
      </dialog>
    </>
  );
}

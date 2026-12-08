"use client";

import { useEffect, useState } from "react";
import { ArrowRight, BookOpen, CalendarClock, FileText, GraduationCap, MessageCircle, Sparkles, Target, UserRound, X } from "lucide-react";

// Call-to-action designs for the university page. Every one is a link to "#advice", which opens the enquiry pop-up
// (LeadBanner), so no new form is needed. Written as soft, helpful offers (check, get, ask), not as adverts.
// In development each design carries a small letter tag so the team can say "keep B and E, drop the rest".
const DEV = process.env.NODE_ENV === "development";
// "The University of Melbourne" -> "University of Melbourne", for sentences that already say "the"
const bare = (name: string) => name.replace(/^the /i, "");
const Tag = ({ id }: { id: string }) => (DEV ? <span className="ucta-dev">CTA {id}</span> : null);

// A. One-line chip at the top of a section (fees, scholarships ...): the question the reader has right there.
export function CtaChip({ text, id = "A" }: { text: string; id?: string }) {
  return (
    <a className="ucta-chip" href="#advice">
      <Sparkles className="ico" aria-hidden />
      <span>{text}</span>
      <ArrowRight className="ico" aria-hidden />
      <Tag id={id} />
    </a>
  );
}

// B. "Could you get in?" card: pick a level (each choice opens the form), or press the button.
export function EligibilityCard({ uni }: { uni: string }) {
  return (
    <div className="ucta-card ucta-elig">
      <Tag id="B" />
      <span className="ucta-ico">
        <Target className="ico" aria-hidden />
      </span>
      <div className="ucta-main">
        <h3>Could you get into {uni}?</h3>
        <p>Pick your level. We check your marks and English score against what they ask for. Free, takes a minute.</p>
        <div className="ucta-pills">
          {["Undergraduate", "Postgraduate", "MBA", "PhD"].map((l) => (
            <a key={l} className="ucta-pill" href="#advice">
              {l}
            </a>
          ))}
        </div>
      </div>
      <a className="btn btn-primary" href="#advice">
        Check my chances <ArrowRight className="ico" aria-hidden />
      </a>
    </div>
  );
}

// C. A resource instead of a "contact us": the university's guide, sent by email.
export function GuideCard({ uni }: { uni: string }) {
  return (
    <div className="ucta-card ucta-guide">
      <Tag id="C" />
      <div className="ucta-cover" aria-hidden>
        <FileText className="ico" />
        <b>{bare(uni).split(" ").slice(0, 3).map((w) => w[0]).join("").toUpperCase()}</b>
        <small>Guide</small>
      </div>
      <div className="ucta-main">
        <h3>Get the {bare(uni)} guide</h3>
        <ul>
          <li>Fees and living costs</li>
          <li>Intakes and deadlines</li>
          <li>Entry requirements</li>
        </ul>
      </div>
      <a className="btn btn-primary" href="#advice">
        Email me the guide <ArrowRight className="ico" aria-hidden />
      </a>
    </div>
  );
}

// D. Deadline reminder: ties the form to the thing that worries applicants, missing an intake.
export function IntakeStrip({ uni, intakes }: { uni: string; intakes: string[] }) {
  return (
    <div className="ucta-card ucta-intake">
      <Tag id="D" />
      <span className="ucta-ico">
        <CalendarClock className="ico" aria-hidden />
      </span>
      <div className="ucta-main">
        <h3>Don&rsquo;t miss an intake at {uni}</h3>
        <div className="ucta-pills">
          {intakes.slice(0, 3).map((i) => (
            <span key={i} className="ucta-pill ucta-pill-static">
              {i}
            </span>
          ))}
        </div>
      </div>
      <a className="btn btn-outline" href="#advice">
        Remind me of deadlines
      </a>
    </div>
  );
}

// E. A person to ask: friendly question card (no invented counsellor names, photos or numbers).
export function ExpertCard({ uni }: { uni: string }) {
  return (
    <div className="ucta-card ucta-expert">
      <Tag id="E" />
      <div className="ucta-avatars" aria-hidden>
        {[0, 1, 2].map((n) => (
          <span key={n}>
            <UserRound className="ico" />
          </span>
        ))}
      </div>
      <div className="ucta-main">
        <h3>Questions about {uni}?</h3>
        <p>A Universta counsellor can help with courses, fees and your application. Free, and no spam.</p>
      </div>
      <a className="btn btn-primary" href="#advice">
        <MessageCircle className="ico" aria-hidden /> Ask a counsellor
      </a>
    </div>
  );
}

// F. Bar that slides up after the reader has scrolled a while; can be closed (stays closed for the visit).
export function StickyAsk({ uni }: { uni: string }) {
  const [show, setShow] = useState(false);
  const [closed, setClosed] = useState(true); // true until sessionStorage has been read: no flash
  useEffect(() => {
    try {
      setClosed(sessionStorage.getItem("universta.ask-closed") === "1");
    } catch {
      setClosed(false);
    }
    const onScroll = () => setShow(window.scrollY > 700);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);
  if (closed) return null;
  return (
    <div className={`ucta-sticky${show ? " is-on" : ""}`} role="region" aria-label="Free advice">
      <Tag id="F" />
      <GraduationCap className="ico ucta-sticky-ico" aria-hidden />
      <p>
        <b>Shortlisting universities?</b> <span className="ucta-sticky-sub">Get a free plan for {bare(uni)}.</span>
      </p>
      <a className="btn btn-primary btn-sm" href="#advice">
        Talk to an expert
      </a>
      <button
        type="button"
        className="ucta-sticky-x"
        aria-label="Close"
        onClick={() => {
          setClosed(true);
          try {
            sessionStorage.setItem("universta.ask-closed", "1");
          } catch {
            /* storage blocked: it just closes for now */
          }
        }}
      >
        <X className="ico" aria-hidden />
      </button>
    </div>
  );
}

// G. Small tab on the right edge, always there, never covers content.
export function SideTab() {
  return (
    <>
      <a className="ucta-side" href="#advice">
        <span className="ucta-dot" aria-hidden />
        <BookOpen className="ico" aria-hidden />
        Free advice
      </a>
      {DEV && <span className="ucta-dev ucta-dev-side">CTA G</span>}
    </>
  );
}

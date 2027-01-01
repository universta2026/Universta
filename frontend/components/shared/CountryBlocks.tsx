import type { ReactNode } from "react";
import Link from "next/link";
import { NAV, navHref } from "./site-config";
import { withUtm } from "@/lib/utm";
import {
  ArrowRight,
  Award,
  BookOpen,
  Briefcase,
  Building2,
  Layers,
  Users,
  CalendarDays,
  CircleHelp,
  ClipboardList,
  FileCheck,
  Globe,
  GraduationCap,
  Landmark,
  Megaphone,
  Plane,
  Search,
  ShieldCheck,
  Sparkles,
  Wallet,
  type LucideIcon,
} from "lucide-react";

// Building blocks for the study-abroad country page: a section with an icon header,
// a call-to-action strip and an advertisement slot. They live inside a <Band> (see ui.tsx).

const ICONS: Record<string, LucideIcon> = {
  why: Sparkles,
  subjects: BookOpen,
  courses: GraduationCap,
  universities: Landmark,
  exams: FileCheck,
  scholarships: Award,
  visa: Plane,
  applications: ClipboardList,
  intakes: CalendarDays,
  costs: Wallet,
  eligibility: ShieldCheck,
  nearby: Globe,
  home: Globe,
  countries: Globe,
  faq: CircleHelp,
  overview: BookOpen,
  specializations: Layers,
  "study-levels": GraduationCap,
  levels: GraduationCap,
  industries: Building2,
  companies: Users,
  destinations: Globe,
  learn: BookOpen,
  careers: Briefcase,
  requirements: ClipboardList,
  programmes: Landmark,
  search: Search,
  popular: Sparkles,
  results: Landmark,
  syllabus: BookOpen,
  english: FileCheck,
  language: Globe,
  "who-can-apply": Users,
  destination: Globe,
  nationalities: Globe,
  coverage: Award,
  funding: Wallet,
  deadline: CalendarDays,
  "how-to-apply": ClipboardList,
  selection: Search,
  conditions: ShieldCheck,
  "official-links": Landmark,
  related: Award,
};

// Sections that list "top ..." items get a wide, centred "View all" button at the bottom of the section.
// Value = the NAV key of the page that lists everything (see site-config.ts; pages not live yet link to "#").
const VIEW_ALL: Record<string, string> = {
  subjects: "subjects",
  courses: "courses",
  universities: "universities",
  scholarships: "scholarships",
  exams: "exams",
  destinations: "study-abroad",
};

// What the "View all" button lists, so it reads "View all universities", "View all subjects" ...
const VIEW_ALL_NOUN: Record<string, string> = {
  subjects: "subjects",
  courses: "courses",
  universities: "universities",
  scholarships: "scholarships",
  exams: "exams",
  destinations: "destinations",
};

function viewAllHref(id: string): string | null {
  const key = VIEW_ALL[id];
  const item = key ? NAV.find((n) => n.key === key) : undefined;
  return item ? navHref(item) : null;
}

export function sectionIcon(id: string): LucideIcon {
  return ICONS[id] ?? Sparkles;
}

// Section with a coloured icon tile, a small label above the title and a big faded number (the number comes from CSS).
export function BandSection({
  id,
  title,
  intro,
  from,
  viewAll,
  children,
}: {
  id: string;
  title: string;
  intro?: string | null;
  from?: string; // country slug: "View all" subjects / scholarships then opens that country's own page
  viewAll?: string | false; // overrides where "View all" goes; false = no link
  children: ReactNode;
}) {
  const Icon = sectionIcon(id);
  const all = viewAll === false ? null : viewAll ?? (id === "subjects" && from ? `/study-abroad/${from}/subjects` : id === "scholarships" && from ? `/scholarships/${from}` : viewAllHref(id));
  return (
    <section id={id} data-section className="band-section">
      <div className="band-head">
        <span className="band-ico">
          <Icon className="ico" aria-hidden />
        </span>
        <div className="band-head-main">
          <h2 className="t-h2">{title}</h2>
          {intro && <p className="sec-intro">{intro}</p>}
        </div>
        <span className="band-no" aria-hidden />
      </div>
      <div className="band-body">{children}</div>
      {all && (
        <div className="band-foot">
          <Link className="btn-flow" href={all}>
            {`View all ${VIEW_ALL_NOUN[id] ?? title.toLowerCase()}`}
            <ArrowRight className="ico" aria-hidden />
          </Link>
        </div>
      )}
    </section>
  );
}

// Blue call-to-action strip. Both buttons open the enquiry pop-up (links to #advice).
export function CtaStrip({ title, text, primary, secondary }: { title: string; text: string; primary: string; secondary?: string }) {
  return (
    <div className="cta-strip">
      <span className="cta-strip-ico" aria-hidden>
        <Megaphone className="ico" />
      </span>
      <div className="cta-strip-copy">
        <h3>{title}</h3>
        <p>{text}</p>
      </div>
      <div className="cta-strip-actions">
        <a className="btn btn-white" href="#advice">
          {primary}
          <ArrowRight className="ico" aria-hidden />
        </a>
        {secondary && (
          <a className="btn cta-strip-ghost" href="#advice">
            {secondary}
          </a>
        )}
      </div>
    </div>
  );
}

// Advertisement slot. Pass `ad` to show a real advertiser (always labelled, link is rel="sponsored").
// Without it a neutral "ad space" placeholder is shown, so the layout is ready for when ads are sold.
export type AdContent = { title: string; text?: string; href?: string; cta?: string };

export function AdSlot({ ad, size = "banner" }: { ad?: AdContent; size?: "banner" | "wide" }) {
  return (
    <aside className={`ad-slot ad-${size}`} aria-label="Advertisement">
      <span className="ad-label">Advertisement</span>
      {ad ? (
        <div className="ad-body">
          <div>
            <strong>{ad.title}</strong>
            {ad.text && <p>{ad.text}</p>}
          </div>
          {ad.href && (
            <a className="btn btn-primary btn-sm" href={withUtm(ad.href)} target="_blank" rel="noopener noreferrer sponsored">
              {ad.cta ?? "Learn more"}
            </a>
          )}
        </div>
      ) : (
        <div className="ad-empty">
          <Megaphone className="ico" aria-hidden />
          <span>Ad space</span>
          <small>{size === "wide" ? "970 x 250" : "728 x 90"}</small>
        </div>
      )}
    </aside>
  );
}

import {
  Award,
  BookOpen,
  FileCheck,
  Globe,
  GraduationCap,
  Landmark,
  MessageCircle,
  Plane,
  Presentation,
  type LucideIcon,
} from "lucide-react";

// ---------------------------------------------------------------------------
// Site navigation. Only `subjects` has pages in this app so far.
// When another section is built, set `live: true` and its link starts working
// in the header, the mobile menu and the footer.
// ---------------------------------------------------------------------------
export type NavItem = {
  key: string;
  name: string; // short label in the header bar
  long: string; // label in the "More" menu and mobile menu
  href: string;
  icon: LucideIcon;
  desc: string;
  live: boolean;
};

export const NAV: NavItem[] = [
  { key: "subjects", name: "Subjects", long: "Subjects & specializations", href: "/subjects", icon: BookOpen, desc: "Find the field that fits you - from AI and nursing to architecture.", live: true },
  { key: "study-abroad", name: "Study abroad", long: "Study abroad", href: "/study-abroad", icon: Globe, desc: "Compare countries by cost, intakes, work rights and lifestyle.", live: true },
  { key: "universities", name: "Universities", long: "Universities", href: "/universities", icon: Landmark, desc: "Profiles, fees, entry requirements and student life.", live: true },
  { key: "courses", name: "Courses", long: "Courses", href: "/courses", icon: GraduationCap, desc: "Search programmes by level, intake, duration and budget.", live: true },
  { key: "scholarships", name: "Scholarships", long: "Scholarships", href: "/scholarships", icon: Award, desc: "Government, university and private funding - with real deadlines.", live: false },
  { key: "exams", name: "Exams", long: "Exams", href: "/exams", icon: FileCheck, desc: "IELTS, TOEFL, PTE, GRE, GMAT, SAT and more - by course and country.", live: true },
  { key: "student-visa", name: "Visa", long: "Student visa", href: "/visa", icon: Plane, desc: "Step-by-step visa guides, document checklists and timelines.", live: true },
  { key: "coaching", name: "Coaching", long: "Coaching", href: "/coaching", icon: Presentation, desc: "Test-prep centres near you or online, with real student reviews.", live: false },
  { key: "consultants", name: "Consultants", long: "Study abroad consultants", href: "/consultants", icon: MessageCircle, desc: "Find advisers near you, by state, city and area.", live: true },
];

// Universta's helpline, shown on the consultant cards.
export const HELPLINE = { display: "+91 89209 19090", tel: "+918920919090" };

export const navHref = (item: NavItem) => (item.live ? item.href : "#");

const byKey = (key: string) => NAV.find((n) => n.key === key)!;

export const FOOTER_COLUMNS: { title: string; links: { label: string; href: string }[] }[] = [
  {
    title: "Explore",
    links: ["subjects", "study-abroad", "universities", "courses", "scholarships"].map((k) => ({
      label: byKey(k).name,
      href: navHref(byKey(k)),
    })),
  },
  {
    title: "Prepare",
    links: [
      { label: "Exams", href: navHref(byKey("exams")) },
      { label: "Coaching", href: navHref(byKey("coaching")) },
      { label: "Student visa", href: navHref(byKey("student-visa")) },
      { label: "Consultants", href: navHref(byKey("consultants")) },
    ],
  },
  {
    title: "Partners",
    links: ["For universities", "For consultants", "For coaching centres", "List your institution"].map((label) => ({ label, href: "#" })),
  },
  {
    title: "Company",
    links: ["About us", "Contact", "Careers", "Press"].map((label) => ({ label, href: "#" })),
  },
];


// ---------------------------------------------------------------------------
// Static design content (not in the API yet - move to Directus when ready)
// ---------------------------------------------------------------------------

// "Not sure which level fits?" explainer on the Subjects page.
export const LEVEL_GUIDE = [
  { name: "Foundation", duration: "1 year", blurb: "Students who need an extra year to meet entry requirements for an undergraduate degree." },
  { name: "Diploma & certificate", duration: "1–2 years", blurb: "Practical, career-focused study - often a pathway into the second year of a degree." },
  { name: "Undergraduate", duration: "3–4 years", blurb: "Your first university degree, after finishing secondary school." },
  { name: "Postgraduate", duration: "1–2 years", blurb: "Specialist or career-change study after an undergraduate degree." },
  { name: "MBA", duration: "1–2 years", blurb: "A business-focused postgraduate degree, often for people with some work experience." },
  { name: "PGDM", duration: "2 years", blurb: "A postgraduate diploma in management - an industry-focused alternative to an MBA." },
  { name: "PhD / Doctorate", duration: "3–5 years", blurb: "Original research under a supervisor, usually after a postgraduate degree." },
];

// Study levels offered in the lead forms and the hero search select.
export const LEAD_LEVELS = ["Foundation", "Diploma & certificate", "Undergraduate", "Postgraduate", "MBA", "PGDM", "PhD / Doctorate"];
// The site's main audience: shown first in "Popular countries" on the international-student pages.
export const HOME_COUNTRY_SLUG = "india";

export const LEVEL_OPTIONS = ["Any level", ...LEAD_LEVELS];
// Study levels offered in the lead form; names match the study_levels rows so the page's level pre-selects exactly.
export const FORM_LEVELS = ["Foundation", "Pathway", "Diploma", "Bachelor's", "Master's", "MBA", "PGDM", "PhD"];
// Hero form: "highest education completed / pursuing" options.
export const EDUCATION_OPTIONS = ["+2 / High school", "Diploma", "Bachelor's degree", "Master's degree", "PhD / Doctorate", "Other"];
// Hero form: the next intakes (January, May, September), counted from today. Computed on the server.
export function upcomingIntakes(count = 5, from = new Date()): string[] {
  const months = [0, 4, 8]; // Jan, May, Sep
  const names = ["January", "May", "September"];
  const out: string[] = [];
  for (let y = from.getFullYear(); out.length < count; y++) {
    months.forEach((m, i) => {
      if (out.length < count && (y > from.getFullYear() || m > from.getMonth())) out.push(`${names[i]} ${y}`);
    });
  }
  return out;
}
export const LEAD_DESTINATIONS = ["Australia", "Canada", "France", "Germany", "Ireland", "Japan", "Netherlands", "New Zealand", "United Kingdom", "United States"];
// Country rows in the "Where to study" / "Costs" tables (fees are placeholders until the data exists).
export const TABLE_COUNTRIES = ["United Kingdom", "United States", "Canada", "Australia", "Germany", "Ireland"];

import CountryItems from "@/components/shared/CountryItems";
import type { BandItem } from "@/components/shared/SectionBands";
import { Note } from "@/components/shared/ui";
import VisaSummary from "@/components/visa/VisaSummary";
import type { Country, CountrySections } from "@/lib/api";

// What a student from <home> needs for the destination country, in the order a student asks it: the destination's own
// country_sections blocks. Used by the university pages and /study-abroad/<country>/universities/international-students/<home>.
// `t(key, fallback)` returns the editable text with {country} / {home} / {university} / {focus} already filled in.
const BLOCKS: { id: keyof CountrySections; title: string; nav: string }[] = [
  { id: "eligibility", title: "Eligibility criteria for students from {home}", nav: "Eligibility" },
  { id: "exams", title: "Exams you need for {country}", nav: "Exams" },
  { id: "scholarships", title: "Scholarships in {country} for students from {home}", nav: "Scholarships" },
  { id: "applications", title: "Application requirements for {country}", nav: "Application" },
  { id: "visa", title: "{country} student visa for students from {home}", nav: "Visa" },
  { id: "costs", title: "Cost of studying in {country}", nav: "Cost" },
  { id: "intakes", title: "Intakes in {country}", nav: "Intakes" },
];

export const homeFaq = (t: (key: string, fallback: string) => string) => [
  { q: t("q1", "Do I need a visa to study in {country} from {home}?"), a: t("a1", "Most international students need a student visa to study in {country}. The visa section on this page lists the current requirements. Always confirm with the official {country} immigration site or the {country} embassy in {home}.") },
  { q: t("q2", "Which documents will I need as a student from {home}?"), a: t("a2", "Usually your academic transcripts and certificates, a valid passport, proof of English proficiency and proof of funds. See the application and eligibility sections for the full list.") },
  { q: t("q3", "Can I get a scholarship to study in {country} from {home}?"), a: t("a3", "Yes, scholarships are offered by governments, universities and private bodies. Check the scholarships section and the deadline for your intake.") },
];

export const requirementNav = BLOCKS.map((b) => ({ id: b.id as string, label: b.nav }));

export function requirementBands(sections: Partial<CountrySections>, country: Country, home: Country, t: (key: string, fallback: string) => string): BandItem[] {
  return BLOCKS.map((b) => {
    const list = sections[b.id] ?? [];
    const children =
      list.length === 0 ? (
        <Note>{t("empty", "Nothing listed here yet for {country}. Talk to an expert and we will find the latest details for you.")}</Note>
      ) : (
        <CountryItems items={list} sponsored="Sponsored" from={country.slug} asTable={b.id === "costs"} />
      );
    return {
      id: b.id as string,
      title: t(`${b.id}_title`, b.title),
      intro: t(`${b.id}_intro`, "") || undefined,
      children: b.id === "visa" ? <VisaSummary country={country} home={home} fallback={children} /> : children,
    };
  });
}

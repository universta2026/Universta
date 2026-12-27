import type { ReactNode } from "react";
import Link from "next/link";
import { ArrowRight, Award, FileCheck, Globe, GraduationCap, Landmark, MessageCircle, Plane } from "lucide-react";
import { CountryTile } from "@/components/shared/PlaceTile";
import { AdSlot, BandSection, CtaStrip } from "@/components/shared/CountryBlocks";
import CountryItems from "@/components/shared/CountryItems";
import Ph from "@/components/shared/Ph";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";
import RichText from "@/components/shared/RichText";
import SubNav from "@/components/shared/SubNav";
import { Band, LeadBand, DetailHero, Faq, NextStepsBand, withHighlight } from "@/components/shared/ui";
import VisaSummary from "@/components/visa/VisaSummary";
import type { Country, CountrySections, PageSections, SectionItem, Subject, UniversityCard } from "@/lib/api";
import { UniversityListCard } from "@/components/universities/UniversityCards";
import { text } from "@/lib/api";
import { continentSlug, groupByContinent } from "@/lib/continents";
import { fill } from "@/lib/eligibility";
import { plainText } from "@/lib/plain-text";

// The page blocks requested by the owner, in page order. `id` is the anchor and the page_content
// section_key; `field` is the key in the /countries/{slug}/sections response (country_sections rows).
// Only the order and the keys are in code: titles, tab names and all items come from page_content / Directus.
const BLOCKS: { id: keyof CountrySections; title: string; nav: string }[] = [
  { id: "why", title: "Why study in {country}", nav: "Why study" },
  { id: "subjects", title: "Top subjects to study in {country}", nav: "Subjects" },
  { id: "courses", title: "Top courses to study in {country}", nav: "Courses" },
  { id: "universities", title: "Top universities to study in {country}", nav: "Universities" },
  { id: "exams", title: "Exam requirements to study in {country}", nav: "Exams" },
  { id: "scholarships", title: "Scholarships to study in {country}", nav: "Scholarships" },
  { id: "visa", title: "Student visa requirements for {country}", nav: "Visa" },
  { id: "applications", title: "Application requirements to study in {country}", nav: "Application" },
  { id: "intakes", title: "Intakes in {country}", nav: "Intakes" },
  { id: "costs", title: "Cost of studying in {country}", nav: "Cost" },
  { id: "eligibility", title: "Eligibility criteria to study in {country}", nav: "Eligibility" },
];

// /study-abroad/germany
// Everything shown comes from the API: the country row (name, code, description), its country_sections
// rows, and page_content rows (page_key "study-abroad" for defaults, "study-abroad:germany" for this country).
// A block with no rows is not rendered.
export default function StudyAbroadCountryView({
  country,
  countries,
  subjects,
  sections,
  universities = [],
  coursesCount,
  hasVisaGuide,
  content,
}: {
  country: Country;
  countries: Country[];
  subjects: Subject[];
  sections: Partial<CountrySections>;
  universities?: UniversityCard[]; // first 6 universities of this country from the universities table
  coursesCount: number | null; // published courses in this country; null = the API did not answer
  hasVisaGuide: boolean; // the country has a visa guide: show the visa block even without older visa text
  content: PageSections;
}) {
  const continent = groupByContinent(countries).find((g) => g.countries.some((c) => c.slug === country.slug));
  const v = { country: country.name, continent: continent?.name ?? "" };
  const t = (section: string, key: string, fallback: string) => fill(text(content, section, key, fallback), v);

  const lead = t("hero", "intro", "") || plainText(country.description);
  const blocks = BLOCKS.filter((b) => (sections[b.id]?.length ?? 0) > 0 || (b.id === "universities" && universities.length > 0) || (b.id === "visa" && hasVisaGuide));

  const faq = [1, 2, 3, 4, 5, 6]
    .map((n) => ({ q: t("faq", `q${n}`, ""), a: t("faq", `a${n}`, "") }))
    .filter((f) => f.q && f.a);

  const nav = [
    ...blocks.map((b) => ({ id: b.id, label: t("nav", b.id, b.nav) })),
    ...(countries.length > 1 ? [{ id: "home", label: t("nav", "home", "From your country") }] : []),
    ...(faq.length > 0 ? [{ id: "faq", label: t("nav", "faq", "FAQ") }] : []),
  ];

  // One entry per full-width band. Call-to-action strips and ads are slotted in between by position.
  const bands: { key: string; node: ReactNode }[] = [
    ...blocks.map((b) => ({
      key: b.id,
      node: (
        <BandSection
          id={b.id}
          title={t(b.id, "title", b.title)}
          intro={t(b.id, "intro", "")}
          from={country.slug}
          viewAll={b.id === "universities" ? `/study-abroad/${country.slug}/universities` : undefined}
        >
          {b.id === "universities" && universities.length > 0 ? (
            <div className="grid g-2">
              {universities.map((u) => (
                <UniversityListCard key={u.id} u={u} />
              ))}
            </div>
          ) : b.id === "visa" ? (
            <VisaSummary country={country} fallback={<CountryItems items={sections.visa ?? []} sponsored={t("labels", "sponsored", "Sponsored")} from={country.slug} />} />
          ) : (
            <CountryItems items={sections[b.id] ?? []} sponsored={t("labels", "sponsored", "Sponsored")} from={country.slug} asTable={b.id === "costs"} />
          )}
        </BandSection>
      ),
    })),
    ...(countries.length > 1
      ? [
          {
            key: "home",
            node: (
              <BandSection
                id="home"
                title={t("home", "title", "Requirements for students from your country")}
                intro={t("home", "intro", "Choose your home country to see what you need to study in {country}.")}
              >
                <HomeCountryPicker
                  destination={country.slug}
                  placeholder={t("home", "placeholder", "Search your home country")}
                  focus={country.name}
                  countries={countries.filter((c) => c.slug !== country.slug).map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
                />
                <Link className="btn-flow mt-6" href={`/study-abroad/${country.slug}/international-students`}>
                  {t("home", "link", "See all countries")}
                  <ArrowRight className="ico" aria-hidden />
                </Link>
              </BandSection>
            ),
          },
        ]
      : []),
    ...(faq.length > 0
      ? [
          {
            key: "faq",
            node: (
              <BandSection id="faq" title={t("faq", "title", "Frequently asked questions")}>
                <Faq items={faq} />
              </BandSection>
            ),
          },
        ]
      : []),
  ];

  const extras = (i: number): ReactNode => {
    if (i === 1)
      return (
        <CtaStrip
          title={t("cta", "shortlist_title", `Get your personal ${country.name} shortlist`)}
          text={t("cta", "shortlist_text", "Tell us your field and budget. We match you with universities, scholarships and intakes that fit.")}
          primary={t("cta", "shortlist_button", "Talk to an expert")}
          secondary={t("cta", "shortlist_secondary", "Get a free shortlist")}
        />
      );
    if (i === 2) return <AdSlot size="wide" />;
    if (i === 5) return <AdSlot />;
    return null;
  };

  return (
    <main>
      <DetailHero
        destination={country.name}
        crumbs={[
          { label: t("crumbs", "home", "Home"), href: "/" },
          { label: t("crumbs", "study_abroad", "Study abroad"), href: "/study-abroad" },
          { label: country.name },
        ]}
        tile={<CountryTile code={country.country_code} />}
        title={withHighlight(fill(text(content, "hero", "title", "Study in {country}"), { ...v, country: `{${country.name}}` }))}
        lead={lead || undefined}
        facts={[
          {
            icon: Globe,
            label: t("facts", "continent_label", "Continent"),
            value: continent ? (
              <Link className="fact-link" href={`/study-abroad/${continentSlug(continent.name)}`}>
                {continent.name}
              </Link>
            ) : (
              "-"
            ),
          },
          {
            icon: Landmark,
            label: t("facts", "universities_label", "Universities"),
            value: typeof country.universities_count === "number" ? country.universities_count.toLocaleString("en-US") : <Ph>NUMBER</Ph>,
          },
          { icon: GraduationCap, label: t("facts", "courses_label", "Courses"), value: coursesCount === null ? <Ph>NUMBER</Ph> : coursesCount > 0 ? coursesCount.toLocaleString("en-US") : "-" },
          { icon: Award, label: t("facts", "scholarships_label", "Scholarships"), value: <Ph>NUMBER</Ph> },
        ]}
      />
      {nav.length > 0 && <SubNav items={nav} />}

      <div className="bands">
        {bands.map((b, i) => (
          <Band key={b.key}>
            {b.node}
            {extras(i)}
          </Band>
        ))}
      </div>

      <NextStepsBand
        title={t("next_steps", "title", "Your next step")}
        items={[
          { icon: Award, title: t("next_steps", "scholarships_title", "Scholarships"), desc: t("next_steps", "scholarships_desc", "Funding for {country}"), key: "scholarships" },
          { icon: FileCheck, title: t("next_steps", "exams_title", "Pick your test"), desc: t("next_steps", "exams_desc", "IELTS, TOEFL, PTE, GRE"), key: "exams" },
          { icon: Plane, title: t("next_steps", "visa_title", "Student visa"), desc: t("next_steps", "visa_desc", "Step-by-step guides"), key: "student-visa" },
          { icon: MessageCircle, title: t("next_steps", "consultants_title", "Find a consultant"), desc: t("next_steps", "consultants_desc", "Verified, reviewed advisers"), key: "consultants" },
        ]}
      />
      <LeadBand about={country.name} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

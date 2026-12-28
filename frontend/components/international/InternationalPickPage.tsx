import type { ReactNode } from "react";
import { Award, FileCheck, MessageCircle, Plane } from "lucide-react";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";
import PopularHomeCountries from "@/components/international/PopularHomeCountries";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import { HOME_COUNTRY_SLUG } from "@/components/shared/site-config";
import { DetailHero, type Fact, Faq, LeadBand, NextStepsBand, Note } from "@/components/shared/ui";
import { getSubjects, type Country } from "@/lib/api";

// "Pick your home country" page for the university pages and /study-abroad/<country>/universities: the visitor searches
// (or picks a popular country) and lands on <pathBase>/<home>. Same bands as StudyAbroadInternationalView.
// `t(key, fallback)` returns the editable text with {country} / {home} / {university} / {focus} already filled in.
export default async function InternationalPickPage({
  crumbs,
  tile,
  title,
  lead,
  facts,
  destination,
  countries,
  pathBase,
  about,
  t,
}: {
  crumbs: { label: string; href?: string }[];
  tile: ReactNode;
  title: ReactNode;
  lead: string;
  facts: Fact[];
  destination: Country;
  countries: Country[];
  pathBase: string; // choosing a country opens <pathBase>/<home>
  about: string;
  t: (key: string, fallback: string) => string;
}) {
  const subjects = await getSubjects().catch(() => []);
  const homes = countries.filter((c) => c.slug !== destination.slug);
  const choices = homes.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code, href: `${pathBase}/${c.slug}`, popular: c.is_popular }));
  const faq = [
    { q: t("q1", "Can international students study in {country}?"), a: t("a1", "Yes. {country} welcomes international students. What you need depends on your home country, so pick yours above to see the requirements.") },
    { q: t("q2", "Do the requirements change with my home country?"), a: t("a2", "They can. Visa rules, accepted qualifications, English-test exemptions and scholarships often depend on where you are from. Choose your country to see them for {country}.") },
    { q: t("q3", "Where can I check the latest rules?"), a: t("a3", "Always confirm on the official {country} government and university websites before you apply. Rules and fees change often.") },
  ];

  const items: BandItem[] = [
    {
      id: "overview",
      title: t("overview_title", "Studying {focus} as an international student"),
      children: (
        <>
          <div className="rich-panel">
            <p>{t("overview_text", "Eligibility, exams, applications, the student visa, costs and scholarships can differ depending on where you come from. Tell us your home country and we will show exactly what you need.")}</p>
          </div>
          <div className="mt-6">
            <Note>{t("overview_note", "Requirements change often. Always confirm the latest rules on the official {country} sites before you apply.")}</Note>
          </div>
        </>
      ),
    },
    {
      id: "home",
      title: t("pick_title", "Pick your home country"),
      intro: t("pick_intro", "Search for your country to see what you need to study in {country}."),
      children: (
        <>
          <HomeCountryPicker
            pathBase={pathBase}
            placeholder={t("pick_placeholder", "Search your home country")}
            focus=""
            countries={homes.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
          />
          <div className="mt-8">
            <h3 className="t-h3 mb-4">{t("popular_title", "Popular countries")}</h3>
            <PopularHomeCountries countries={choices} defaultSlug={HOME_COUNTRY_SLUG} />
          </div>
        </>
      ),
    },
    { id: "faq", title: t("faq_title", "Frequently asked questions"), children: <Faq items={faq} /> },
  ];

  return (
    <main>
      <DetailHero crumbs={crumbs} tile={tile} title={title} lead={lead} destination={destination.name} facts={facts} />
      <SectionBands items={items} about={about} />
      <NextStepsBand
        title={t("next_steps_title", "Your next step")}
        items={[
          { icon: Award, title: "Scholarships", desc: `Funding for ${destination.name}`, key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${about} (international students)`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

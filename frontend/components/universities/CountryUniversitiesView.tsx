import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowRight, FileCheck, Globe, Landmark, MessageCircle, Plane, ShieldCheck, Users } from "lucide-react";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";
import { homeFaq, requirementBands, requirementNav } from "@/components/study-abroad/HomeRequirementBands";
import InternationalPickPage from "@/components/international/InternationalPickPage";
import { CountryTile, PairTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import { FlagOnly } from "@/components/study-abroad/StudyAbroadFromView";
import SubNav from "@/components/shared/SubNav";
import UniversityBrowser from "@/components/universities/UniversityBrowser";
import { DetailHero, Faq, LeadBand, NextStepsBand, Note, withHighlight } from "@/components/shared/ui";
import { getCountries, getCountrySections, getPageContent, getSubjects, getUniversities, text } from "@/lib/api";
import { fill } from "@/lib/eligibility";

// The universities of one country, from /study-abroad:
//   /study-abroad/<country>/universities                                   the universities of the country
//   /study-abroad/<country>/universities/international-students           the visitor picks their home country
//   /study-abroad/<country>/universities/international-students/<home>    the universities that welcome students from <home>, and what that student needs
// Text is editable in page_content (page_key "country-universities"); the last argument of t() is the fallback.
async function load(slug: string, homeSlug?: string) {
  const countries = await getCountries();
  const country = countries.find((c) => c.slug === slug);
  const home = homeSlug ? countries.find((c) => c.slug === homeSlug) : undefined;
  if (!country || (homeSlug && (!home || home.slug === country.slug))) return null;
  return { country, home, countries };
}

export async function countryUniversitiesMetadata(slug: string, mode: "list" | "pick" | "home", homeSlug?: string): Promise<Metadata> {
  const d = await load(slug, homeSlug);
  if (!d) return { title: "Page not found | Universta" };
  const title = {
    list: `Universities in ${d.country.name}`,
    pick: `Universities in ${d.country.name} for international students`,
    home: `Universities in ${d.country.name} for students from ${d.home?.name}`,
  }[mode];
  return { title: `${title} | Universta` };
}

export default async function CountryUniversitiesView({ slug, mode, home: homeSlug }: { slug: string; mode: "list" | "pick" | "home"; home?: string }) {
  const d = await load(slug, homeSlug);
  if (!d) notFound();
  const { country, home, countries } = d;
  const base = `/study-abroad/${country.slug}`;
  const content = await getPageContent("country-universities").catch(() => ({}));
  const v = { country: country.name, home: home?.name ?? "", focus: `universities in ${country.name}` };
  const t = (section: string) => (key: string, fallback: string) => fill(text(content, section, key, fallback), v);
  const crumbs = [
    { label: "Home", href: "/" },
    { label: "Study abroad", href: "/study-abroad" },
    { label: country.name, href: base },
    { label: "Universities", href: `${base}/universities` },
  ];

  if (mode === "pick") {
    const tp = t("intl");
    return (
      <InternationalPickPage
        crumbs={[...crumbs, { label: tp("crumb", "International students") }]}
        tile={<CountryTile code={country.country_code} />}
        title={withHighlight(fill(text(content, "intl", "title", "Universities in {country} for {international students}"), { country: `{${country.name}}` }))}
        lead={tp("intro", "Tell us where you are from. We will show the universities in {country} that welcome students from your country, and what you need to apply.")}
        facts={[{ icon: Globe, label: tp("home_label", "Home countries"), value: `${countries.length - 1} countries` }]}
        destination={country}
        countries={countries}
        pathBase={`${base}/universities/international-students`}
        about={`${country.name} universities`}
        t={tp}
      />
    );
  }

  // The country's own list (for a home country: only the universities that list international students).
  const scope = home ? { country: country.slug, international: true } : { country: country.slug };
  const [firstPage, subjects, sections, total, publicCount, privateCount] = await Promise.all([
    getUniversities({ ...scope, sort: "popular", page_size: 24 }),
    getSubjects().catch(() => []),
    home ? getCountrySections(country.slug) : Promise.resolve({}),
    ...[undefined, "Public", "Private"].map((ownership) => getUniversities({ ...scope, ownership, page_size: 1 }).then((r) => r.total)),
  ]);
  const tl = t(home ? "from" : "list");
  const facts = [
    { icon: Landmark, label: tl("universities_label", "Universities"), value: total.toLocaleString("en-US") },
    { icon: Users, label: tl("public_label", "Public"), value: publicCount.toLocaleString("en-US") },
    { icon: Users, label: tl("private_label", "Private"), value: privateCount.toLocaleString("en-US") },
  ];
  // The same search + filters + paged list as /universities, kept to this country (and, for a home country, to the universities that list international students).
  const browser = (
    <div className="bands">
      <UniversityBrowser
        initial={{ query: scope, result: firstPage, facets: null, cities: [] }}
        popular={[]}
        fixed={{ ...scope, path: `${base}/universities${home ? `/international-students/${home.slug}` : ""}` }}
        copy={{
          searchTitle: tl("search_title", "Search and filter"),
          searchIntro: tl("search_intro", "Search by name, then narrow the list by type. The results update as you go."),
          popularTitle: "",
          popularIntro: "",
          listTitle: tl("title", home ? "Universities in {country} for students from {home}" : "Universities in {country}"),
          filteredTitle: tl("filtered_title", "Search results"),
          empty: tl("empty", "We are still adding the universities of {country}. Talk to our experts to find the right course."),
          emptyFiltered: tl("empty_filtered", "No universities match these filters. Try a different word or clear the filters."),
        }}
      />
    </div>
  );

  const leadBand = <LeadBand about={home ? `${country.name} universities from ${home.name}` : `${country.name} universities`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />;

  if (!home) {
    return (
      <main>
        <DetailHero
          destination={country.name}
          crumbs={crumbs.map((c, i, all) => (i === all.length - 1 ? { label: c.label } : c))}
          tile={<CountryTile code={country.country_code} />}
          title={withHighlight(fill(text(content, "list", "hero_title", "{Universities} in {country}"), { country: `{${country.name}}` }))}
          lead={tl("hero_intro", "Browse the universities of {country}, then open a profile to see its subjects, fees and entry requirements.")}
          facts={facts}
        />
        {browser}
        <NextStepsBand
          title={tl("next_steps_title", "Your next step")}
          items={[
            { icon: Globe, title: "International students", desc: `Universities in ${country.name} for your home country`, key: "international", href: `${base}/universities/international-students` },
            { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
            { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
            { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
          ]}
        />
        {leadBand}
      </main>
    );
  }

  const [overview, ...rest]: BandItem[] = [
    {
      id: "overview",
      title: tl("overview_title", "Studying at a university in {country} as a student from {home}"),
      children: (
        <>
          <div style={{ marginBottom: 24, maxWidth: 520 }}>
            <p className="muted small" style={{ marginBottom: 8 }}>{tl("change_home", "Showing details for students from {home}. Not from {home}? Pick your home country:")}</p>
            <HomeCountryPicker
              pathBase={`${base}/universities/international-students`}
              placeholder={tl("change_home_placeholder", "Search your home country")}
              focus=""
              current={home.slug}
              countries={countries.filter((c) => c.slug !== country.slug).map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
            />
          </div>
          <div className="rich-panel">
            <p>{tl("overview_text", "Planning to study at a university in {country} from {home}? This page lists the universities that welcome students from your country, then what you need, in the order you will need it: eligibility, exams, how to apply, the student visa, what it costs and the scholarships open to you.")}</p>
          </div>
          <div className="mt-6">
            <Note>{tl("overview_note", "Requirements for students from {home} can differ from other countries. Always confirm the latest rules on the official {country} and university sites before you apply.")}</Note>
          </div>
        </>
      ),
    },
    ...requirementBands(sections, country, home, tl),
    { id: "faq", title: tl("faq_title", "Frequently asked questions"), children: <Faq items={homeFaq(tl)} /> },
  ];

  return (
    <main>
      <DetailHero
        destination={country.name}
        crumbs={[...crumbs, { label: tl("crumb", "International students"), href: `${base}/universities/international-students` }, { label: home.name }]}
        tile={<PairTile from={home.country_code} to={country.country_code} />}
        title={withHighlight(fill(text(content, "from", "hero_title", "Universities in {country} from {home}"), { country: `{${country.name}}`, home: `{${home.name}}` }))}
        lead={tl("hero_intro", "The universities in {country} that welcome students from {home}, and everything you need to apply: eligibility, exams, the student visa, costs and scholarships.")}
        facts={[
          {
            icon: ShieldCheck,
            label: tl("route_label", "Student want to study from"),
            value: (
              <span className="row" style={{ gap: 12, flexWrap: "wrap", alignItems: "center" }}>
                <FlagOnly name={home.name} code={home.country_code} />
                <ArrowRight className="ico" aria-hidden />
                <Link className="fact-link" href={base}>
                  <FlagOnly name={country.name} code={country.country_code} />
                </Link>
              </span>
            ),
          },
          ...facts,
        ]}
      />
      <SubNav items={[{ id: "overview", label: "Overview" }, { id: "results", label: "Universities" }, ...requirementNav, { id: "faq", label: "FAQ" }]} />
      <SectionBands items={[overview]} about={`${country.name} universities`} from={country.slug} />
      {browser}
      <SectionBands items={rest} about={`${country.name} universities`} from={country.slug} />
      <NextStepsBand
        title={tl("next_steps_title", "Your next step")}
        items={[
          { icon: Landmark, title: `Study in ${country.name} from ${home.name}`, desc: "Country-wide requirements", key: "country", href: `${base}/international-students/${home.slug}` },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Plane, title: "Student visa", desc: "Step-by-step guides", key: "student-visa" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      {leadBand}
    </main>
  );
}

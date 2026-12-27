import { Award, CalendarClock, FileCheck, Globe, Landmark, MessageCircle, Stamp } from "lucide-react";
import ContinentCards from "@/components/shared/ContinentCards";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";
import PopularCountries from "@/components/shared/PopularCountries";
import { CtaStrip } from "@/components/shared/CountryBlocks";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { NumberedCards } from "@/components/shared/CoursePanels";
import { DataTable, DetailHero, Faq, LeadBand, NextStepsBand, Note, Ph, withHighlight } from "@/components/shared/ui";
import { getSubjects, type Country, type VisaHub } from "@/lib/api";
import { groupByContinent } from "@/lib/continents";

// /visa : the hub. A student picks the destination (search, popular countries, or by continent) and lands on
// /visa/<country>. The "how it works" steps, the document types and the questions are general and true for every
// country; the counts come from /api/visa; "last checked" stays "Not yet verified" until a guide has a last_verified date (docs/visa-data-needed.md).
export default async function VisaHubView({ countries, hub }: { countries: Country[]; hub: VisaHub | null }) {
  const subjects = await getSubjects().catch(() => []);
  const href = (c: Country) => `/visa/${c.slug}`;
  const popular = countries.filter((c) => c.is_popular).slice(0, 8);
  const continents = groupByContinent(countries).map((g) => ({
    name: g.name,
    countries: g.countries.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code, href: href(c), popular: c.is_popular })),
  }));

  const items: (BandItem & { tab: string })[] = [
    {
      id: "pick",
      tab: "Pick a country",
      title: "Which country do you want to study in?",
      intro: "Choose your destination to see its student visa: the visa types, documents, fees and steps.",
      children: (
        <>
          <div className="mb-6">
            <Note>Layout preview: the guide pages show finished sections with [PLACEHOLDER] boxes until each country&apos;s visa data is added.</Note>
          </div>
          <HomeCountryPicker pathBase="/visa" placeholder="Search a study destination" focus="" countries={countries.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))} />
          {popular.length > 0 && (
            <div className="mt-8">
              <h3 className="t-h3 mb-4">Popular destinations</h3>
              <PopularCountries destinations countries={popular.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code, href: href(c) }))} />
            </div>
          )}
        </>
      ),
    },
    {
      id: "continents",
      tab: "By continent",
      title: "Student visa guides by continent",
      intro: "Open a continent to see its countries.",
      children: <ContinentCards destinations continents={continents} panelTitle="Student visa guides for countries in {continent}" />,
    },
    {
      id: "how",
      tab: "How it works",
      title: "How a student visa works",
      intro: "The names of the documents differ by country, but the path is almost always the same.",
      extra: <CtaStrip title="Not sure which country's visa suits you?" text="Get a personalised, recommended shortlist of destinations by budget, course and how hard the visa is. Free." primary="Get my recommendation" secondary="Talk to an expert" />,
      children: (
        <NumberedCards
          items={[
            { title: "Choose a course and apply", text: "Apply to a university or college that is allowed to enrol international students." },
            { title: "Get your offer", text: "Accept the offer. The university then issues the document your visa application is built on (for example a CoE, CAS or I-20)." },
            { title: "Show your funds", text: "Prepare proof that you can pay tuition and living costs for the first year, in the form the country asks for." },
            { title: "Apply to the immigration authority", text: "Most countries take the application online; some through an embassy or a visa application centre." },
            { title: "Biometrics, medical or interview", text: "If asked, complete them quickly. The decision waits for them." },
            { title: "Receive the decision and travel", text: "Check the visa conditions, such as work hours and the last date of entry, before you book your flight." },
          ]}
        />
      ),
    },
    {
      id: "documents",
      tab: "Typical documents",
      title: "Documents almost every country asks for",
      intro: "A starting checklist. Each country's page has its exact list.",
      children: (
        <DataTable
          head={["Type", "Document", "Why it is asked"]}
          rows={[
            [<strong key="a">Identity</strong>, "Valid passport", "Proves who you are and that you can travel"],
            [<strong key="b">Academic</strong>, "Offer letter and past transcripts", "Shows you have a place and the right background"],
            [<strong key="c">Language</strong>, "English test result (IELTS, TOEFL, PTE) or the local language test", "Shows you can follow the course"],
            [<strong key="d">Financial</strong>, "Bank statements, loan letter or scholarship letter", "Shows you can pay for the first year"],
            [<strong key="e">Health</strong>, "Health insurance or medical check", "Required by many countries"],
            [<strong key="f">Character</strong>, "Police clearance certificate", "Asked by many countries"],
          ]}
        />
      ),
    },
    {
      id: "faq",
      tab: "FAQ",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            { q: "Do I need a student visa to study abroad?", a: "Most international students do, for courses longer than a few months. Short courses may use a visitor visa. The country's page says which applies." },
            { q: "When should I apply for the visa?", a: "After you hold the offer document from your university, and early enough to cover processing time and any biometrics or medical check. Each country's page lists the usual time." },
            { q: "Do the rules change with my home country?", a: "Often. Where you apply, the extra documents and the checks can depend on your passport. Pick your home country on a destination's page for those details." },
            { q: "Where do I check the latest rules?", a: "Always on the official immigration site of the destination country. Each of our pages links to it and shows when we last checked." },
          ]}
        />
      ),
    },
  ];

  return (
    <main>
      <DetailHero
        crumbs={[{ label: "Home", href: "/" }, { label: "Student visa" }]}
        title={withHighlight("{Student visa} guides for every {study destination}")}
        lead="Pick the country you want to study in and see what the visa needs: types, documents, fees, processing time and the steps, and the version for students from your own country."
        facts={[
          { icon: Globe, label: "Destinations", value: String(countries.length) },
          { icon: Stamp, label: "Visa guides ready", value: hub ? String(hub.guides_ready) : <Ph>GUIDES READY</Ph> },
          { icon: CalendarClock, label: "Last checked", value: hub?.last_checked ? new Date(hub.last_checked).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) : "Not yet verified" },
        ]}
      />
      <SubNav items={items.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={items} about="student visa" />
      <NextStepsBand
        items={[
          { icon: Award, title: "Scholarships", desc: "Funding for your studies", key: "scholarships" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Landmark, title: "Study abroad", desc: "Compare countries", key: "study-abroad" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about="student visa" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

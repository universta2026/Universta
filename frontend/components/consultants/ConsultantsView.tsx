import { Award, CalendarClock, FileCheck, Globe, Landmark, MapPin, Plane, Users } from "lucide-react";
import ConsultantFinder from "@/components/consultants/ConsultantFinder";
import { CheckCards } from "@/components/shared/CoursePanels";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, Faq, LeadBand, NextStepsBand, NotAvailable, withHighlight } from "@/components/shared/ui";
import { getConsultantStats, getCountries, getSubjects } from "@/lib/api";
import { placeHref, placeNames, type ConsultantSearch } from "@/lib/consultants";
import { codeForName } from "@/lib/flags";

// /consultants, and the page of each state, city and area (when `search` has a state): the consultants there, then the warning
// signs to watch for.
// Listings are found, not vetted: never call them "verified" here, and show no ratings or scores (we have none).
export default async function ConsultantsView({ search }: { search: ConsultantSearch | null }) {
  const [subjects, countries, stats] = await Promise.all([getSubjects().catch(() => []), getCountries(), getConsultantStats()]);
  const bySlug = new Map(countries.map((c) => [c.name, c]));
  const countryNames = new Set([...countries.map((c) => c.name), ...(search?.destinations.map((d) => d.label) ?? [])]);
  const places = [...countryNames].map((name) => ({ name, slug: bySlug.get(name)?.slug ?? "", code: bySlug.get(name)?.country_code ?? codeForName(name) }));
  const month = stats?.researched && new Date(stats.researched).toLocaleDateString("en-GB", { month: "long", year: "numeric" });

  const names = search?.query.state ? placeNames(search) : null;

  const items: (BandItem & { tab: string })[] = [
    {
      id: "find",
      tab: "Find a consultant",
      title: names ? `Study abroad consultants in ${names.here}` : "Study abroad consultants near you",
      intro: names ? null : "Search by name or place, see who is near you, or choose your state and city.",
      children: search ? <ConsultantFinder search={search} places={places.filter((p) => p.slug || p.code)} /> : <NotAvailable />,
    },
    {
      id: "warning",
      tab: "Warning signs",
      title: "Warning signs to walk away from",
      children: (
        <CheckCards
          tone="warn"
          items={[
            "Promises a guaranteed visa or admission",
            "Offers to arrange fake marks, bank or work documents",
            "Asks for cash without a receipt",
            "Pushes you to pay or sign the same day",
            "Will not show you the application sent in your name",
            "Keeps your original passport or certificates without a clear reason",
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
            { q: "Do I need a consultant to study abroad?", a: "No. You can apply to most universities yourself. A consultant can save time with shortlisting, documents and the visa file, which helps if it is your first application." },
            { q: "How much does a consultant charge?", a: "It varies. Some are free for students because universities pay them; others charge for applications or visa help. Ask for the full cost in writing before you start." },
            { q: "Can a consultant guarantee my visa?", a: "No. Only the immigration authority of the country decides. Be careful with anyone who promises a result." },
            { q: "My area is not listed. What should I do?", a: "Choose your city without an area to see everyone there: some offices have no area recorded. Many consultants also advise by phone or video." },
            { q: "Why does a consultant have no destinations listed?", a: "We only show countries we found on its website. Check its website, or ask us whether it covers the country you want." },
          ]}
        />
      ),
    },
  ];

  return (
    <main>
      {names && search ? (
        <DetailHero
          crumbs={[
            { label: "Home", href: "/" },
            { label: "Study abroad consultants", href: "/consultants" },
            { label: names.state, href: placeHref({ state: search.query.state }) },
            ...(names.city ? [{ label: names.city, href: placeHref({ state: search.query.state, city: search.query.city }) }] : []),
            ...(names.area ? [{ label: names.area }] : []),
          ].map((c, i, all) => (i === all.length - 1 ? { label: c.label } : c))}
          title={withHighlight(`{Study abroad consultants} in ${names.parts.map((p) => `{${p}}`).join(", ")}`)}
          lead={
            names.area
              ? "See who is here, and filter by the country you want to study in."
              : `See who is here, or pick your ${search.cities.length > 0 && !names.city ? "city" : "area"} to find someone closer to home.`
          }
          facts={[
            { icon: Users, label: names.destination ? `Consultants for ${names.destination}` : "Consultants listed", value: search.total.toLocaleString("en-US") },
            search.cities.length > 0 && !names.city
              ? { icon: Landmark, label: "Cities and towns", value: String(search.cities.length) }
              : search.areas.length > 0 && !names.area
                ? { icon: MapPin, label: "Areas", value: String(search.areas.filter((a) => a.label !== "Other areas").length) }
                : { icon: MapPin, label: "Location", value: names.parts.slice(1).join(", ") || names.state },
            { icon: Globe, label: "Countries they help with", value: search.destinations.length > 0 ? String(search.destinations.length) : <NotAvailable /> },
            { icon: CalendarClock, label: "Last researched", value: month ?? <NotAvailable /> },
          ]}
        />
      ) : (
        <DetailHero
          crumbs={[{ label: "Home", href: "/" }, { label: "Study abroad consultants" }]}
          title={withHighlight("Find {study abroad consultants} near you in {India}")}
          lead="Start with your state, go down to your own area, and see who can help you study abroad close to home."
          facts={[
            { icon: Users, label: "Consultants listed", value: stats ? stats.consultants.toLocaleString("en-US") : <NotAvailable /> },
            { icon: MapPin, label: "States and territories", value: stats ? String(stats.states) : <NotAvailable /> },
            { icon: Landmark, label: "Cities and towns", value: stats ? String(stats.cities) : <NotAvailable /> },
            { icon: CalendarClock, label: "Last researched", value: month ?? <NotAvailable /> },
          ]}
        />
      )}
      <SubNav items={items.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={items} about="study abroad" />
      <NextStepsBand
        items={[
          { icon: Globe, title: "Study abroad", desc: "Compare countries", key: "study-abroad" },
          { icon: Plane, title: "Student visa", desc: "Documents, fees and steps", key: "student-visa" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Award, title: "Scholarships", desc: "Funding for your studies", key: "scholarships" },
        ]}
      />
      <LeadBand about="studying" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

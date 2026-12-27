import { Award, CalendarClock, FileCheck, Globe, Landmark, MapPin, Plane, Users } from "lucide-react";
import ConsultantFinder from "@/components/consultants/ConsultantFinder";
import { CheckCards, NumberedCards } from "@/components/shared/CoursePanels";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { DataTable, DetailHero, Faq, LeadBand, NextStepsBand, Note, NotAvailable, withHighlight } from "@/components/shared/ui";
import { getConsultantStats, getCountries, getSubjects } from "@/lib/api";
import type { ConsultantSearch } from "@/lib/consultants";
import { codeForName } from "@/lib/flags";

// /consultants : pick state -> city -> area and see the consultants there, then how to choose one.
// Listings are found, not vetted: never call them "verified" here, and show no ratings or scores (we have none).
export default async function ConsultantsView({ search }: { search: ConsultantSearch | null }) {
  const [subjects, countries, stats] = await Promise.all([getSubjects().catch(() => []), getCountries(), getConsultantStats()]);
  const bySlug = new Map(countries.map((c) => [c.name, c]));
  const names = new Set([...countries.map((c) => c.name), ...(search?.destinations.map((d) => d.label) ?? [])]);
  const places = [...names].map((name) => ({ name, slug: bySlug.get(name)?.slug ?? "", code: bySlug.get(name)?.country_code ?? codeForName(name) }));
  const month = stats?.researched && new Date(stats.researched).toLocaleDateString("en-GB", { month: "long", year: "numeric" });

  const items: (BandItem & { tab: string })[] = [
    {
      id: "find",
      tab: "Find a consultant",
      title: "Study abroad consultants near you",
      intro: "Search by name or place, see who is near you, or choose your state and city.",
      children: search ? <ConsultantFinder initial={search} places={places.filter((p) => p.slug || p.code)} /> : <NotAvailable />,
    },
    {
      id: "choose",
      tab: "How to choose",
      title: "How to choose a consultant",
      intro: "Meet two or three before you decide, and ask each one the same questions.",
      children: (
        <NumberedCards
          items={[
            { title: "Visit or video call first", text: "See the office or meet the adviser who will handle your file, not only a salesperson." },
            { title: "Ask who pays them", text: "Many consultants earn a commission from universities. Ask which ones, and whether they will also suggest others." },
            { title: "Get the fees in writing", text: "Ask what is free, what is charged, and what is refunded if you are refused a place or a visa." },
            { title: "Compare the shortlist", text: "A good shortlist fits your marks, budget and goals. Ask why each university is on it." },
            { title: "Check on official sites", text: "Confirm fees, deadlines and visa rules on the university and government websites yourself." },
            { title: "Keep your own logins", text: "Use your own email for applications, and keep copies of everything sent in your name." },
          ]}
        />
      ),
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
      id: "listings",
      tab: "About the listings",
      title: "Where these listings come from",
      intro: "So you know what we checked, and what we did not.",
      children: (
        <>
          <DataTable
            head={["Source", "What it means"]}
            rows={[
              [<strong key="a">Google Maps</strong>, "The office has a business listing on Google Maps."],
              [<strong key="b">Own website</strong>, "The consultant has its own website that we could match to the office."],
              [<strong key="c">Online directory</strong>, "Found only in a directory. It may have moved or closed, so check before you visit."],
              [<strong key="d">Destinations</strong>, "Countries named on the consultant's website. Many consultants do not list any."],
            ]}
          />
          <div className="mt-6">
            <Note>
              We have not vetted or rated these consultants, and a listing is not a recommendation. The list is not complete
              {month ? ` and was last researched in ${month}` : ""}.
            </Note>
          </div>
        </>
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

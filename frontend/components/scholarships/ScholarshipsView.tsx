import { Award, CalendarClock, Globe, Landmark } from "lucide-react";
import { Panel } from "@/components/shared/CoursePanels";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, Faq, LeadBand, withHighlight } from "@/components/shared/ui";
import { getCountries, getSubjects } from "@/lib/api";
import { slug } from "@/lib/consultants";
import { codeForName } from "@/lib/flags";
import { getScholarships } from "@/lib/scholarship-list";
import { canApply, FROM_SLUG, GROUPS, inGroup, METHODS, SCHOLARSHIPS_CHECKED, studyIn, toItem, type Group } from "@/lib/scholarships";
import ScholarshipChips from "./ScholarshipChips";
import ScholarshipFinder from "./ScholarshipFinder";

// /scholarships : finder with every scholarship, what to check before applying, ready-made searches, FAQ.
export default async function ScholarshipsView() {
  const [subjects, countries] = await Promise.all([getSubjects().catch(() => []), getCountries()]);
  const codeOf = (name: string) => countries.find((c) => c.name === name)?.country_code ?? codeForName(name);
  const all = getScholarships();
  const list = all.map((s) => toItem(s, codeOf));
  const places = (names: string[]) => [...new Set(names)].sort().map((name) => ({ name, code: codeOf(name) }));
  const destinations = places(list.flatMap((s) => s.destinations));
  const named = places(all.flatMap((s) => (Array.isArray(s.open) ? s.open : []))); // countries a scholarship names as eligible
  const homes = countries.length > 0 ? countries.map((c) => ({ name: c.name, code: c.country_code })) : named;

  const top = <T extends { count: number }>(chips: T[]) => chips.filter((c) => c.count > 0).sort((a, b) => b.count - a.count);
  const groups = (kind: Group["kind"]) => top(GROUPS.filter((g) => g.kind === kind).map((g) => ({ label: g.name, count: all.filter((s) => inGroup(s, g)).length, href: `/scholarships/${g.slug}` })));
  const explore = [
    { title: "Browse by study destination", chips: top(destinations.map((p) => ({ label: p.name, code: p.code, count: list.filter((s) => studyIn(s, p.name)).length, href: `/scholarships/${countries.find((c) => c.name === p.name)?.slug ?? slug(p.name)}` }))) },
    { title: "By education level", chips: groups("level") },
    { title: "For students from", chips: top(countries.filter((c) => named.some((p) => p.name === c.name)).map((c) => ({ label: c.name, code: c.country_code, count: list.filter((s) => canApply(s, c.name) === "yes").length, href: `/scholarships/${FROM_SLUG}/${c.slug}` }))).slice(0, 24) },
    { title: "By funding", chips: groups("funding") },
    { title: "By provider", chips: groups("provider") },
  ];
  const by = (method: keyof typeof METHODS) => all.filter((s) => s.method === method).length;

  const items: (BandItem & { tab: string })[] = [
    {
      id: "search",
      tab: "Find a scholarship",
      title: "Find a scholarship",
      intro: "Choose where you want to study, your level and your nationality.",
      children: <ScholarshipFinder items={list} destinations={destinations} homes={homes} today={new Date().toISOString().slice(0, 10)} />,
    },
    {
      id: "before",
      tab: "Before you apply",
      title: "Before you apply",
      children: (
        <Panel>
          <p>
            We list {all.length} scholarships from governments, universities and foundations. They are competitive: meeting the rules does not guarantee an award. Always confirm the details and dates on the official website.
          </p>
          <ul>
            <li>Check who can apply: nationality, where you live, and the level you will study.</li>
            <li>Check if you need a university offer first, or if you apply for the scholarship first.</li>
            <li>Compare what each one covers. Tuition, living costs, travel, housing and health cover are listed separately.</li>
            <li>Note the deadline and prepare early. Many ask for references and an essay.</li>
            <li>Never pay a fee to receive a scholarship. Apply only through the official website.</li>
          </ul>
        </Panel>
      ),
    },
    {
      id: "explore",
      tab: "Explore more",
      title: "Explore more scholarships",
      children: <ScholarshipChips rows={explore} />,
    },
    {
      id: "faq",
      tab: "FAQ",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            {
              q: "Can I apply for a scholarship before university admission?",
              a: `It depends on the scholarship. On our list, ${by("scholarship")} start with the scholarship application, ${by("both")} need two separate applications, ${by("together")} are part of the university application, ${by("nominated")} need a nomination, ${by("admission")} ${by("admission") === 1 ? "needs" : "need"} a university offer first and ${by("automatic")} ${by("automatic") === 1 ? "is" : "are"} automatic. For the rest it depends on the university or the route you choose. Each scholarship page explains it.`,
            },
            { q: "Can I apply for more than one scholarship?", a: "Usually yes. But some scholarships cannot be held together with other funding. Check the conditions on each scholarship page and on the official website." },
          ]}
        />
      ),
    },
  ];

  return (
    <main>
      <DetailHero
        crumbs={[{ label: "Home", href: "/" }, { label: "Scholarships" }]}
        title={withHighlight("{Scholarships} to {study abroad}")}
        lead="Find scholarships for international students by study destination, education level, nationality and funding."
        facts={[
          { icon: Award, label: "Scholarships", value: String(all.length) },
          { icon: Landmark, label: "Fully funded", value: String(all.filter((s) => s.funding === "full").length) },
          { icon: Globe, label: "Destinations", value: String(destinations.length) },
          { icon: CalendarClock, label: "Last verified", value: SCHOLARSHIPS_CHECKED },
        ]}
      />
      <SubNav items={items.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={items} about="scholarship" />
      <LeadBand about="scholarships" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

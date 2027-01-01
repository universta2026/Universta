import Link from "next/link";
import { ArrowRight, Award, CalendarClock, FileCheck, Landmark, MessageCircle, Plane, ShieldCheck, Wallet } from "lucide-react";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";
import PopularHomeCountries from "@/components/international/PopularHomeCountries";
import { Panel } from "@/components/shared/CoursePanels";
import { FlagOnly } from "@/components/study-abroad/StudyAbroadFromView";
import { CountryTile, PairTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import { HOME_COUNTRY_SLUG } from "@/components/shared/site-config";
import SubNav from "@/components/shared/SubNav";
import { DataTable, DetailHero, Faq, LeadBand, NextStepsBand, withHighlight } from "@/components/shared/ui";
import { getSubjects, type Country } from "@/lib/api";
import { codeForName } from "@/lib/flags";
import { getScholarships } from "@/lib/scholarship-list";
import { canApply, FROM_SLUG, GROUPS, groupTitle, inGroup, METHODS, SCHOLARSHIPS_CHECKED, studyIn, toItem, type Group } from "@/lib/scholarships";
import ScholarshipCard from "./ScholarshipCard";
import ScholarshipChips from "./ScholarshipChips";
import ScholarshipFinder from "./ScholarshipFinder";

// Every page that lists scholarships by one rule:
//   /scholarships/<country>[/<home>]             to study in one country
//   /scholarships/<level | funding | provider>   one group of scholarships (GROUPS); funding and provider also with /<home>
//   /scholarships/international-students/<home>  everything open to students from one country
// With `home`, only the scholarships a student from there can apply for. Scholarships whose country list we could not confirm are kept
// apart ("Check if you can apply").
export default async function ScholarshipListView({ country, group, home, countries }: { country?: Country; group?: Group; home?: Country; countries: Country[] }) {
  const subjects = await getSubjects().catch(() => []);
  const codeOf = (name: string) => countries.find((c) => c.name === name)?.country_code ?? codeForName(name);
  const C = country?.name;
  const H = home?.name;
  const base = `/scholarships/${country?.slug ?? group?.slug ?? FROM_SLUG}`;
  const path = home ? `${base}/${home.slug}` : base;
  const from = home ? (C ? ` for students from ${H}` : ` from ${H}`) : "";
  const to = C ? `to study in ${C}` : "to study abroad";
  const kind = group ? `${group.kind === "level" && group.name !== "Undergraduate" ? group.name : group.name.toLowerCase()} ` : ""; // inside a sentence
  const title = C ? `Scholarships in ${C}${from}` : groupTitle(group, H).replace(/[{}]/g, "");
  const where = C ? `scholarships in ${C}${from}` : `scholarships to study abroad${from}`;

  const all = getScholarships().map((s) => ({ s, item: toItem(s, codeOf) }));
  const here = all.filter(({ s, item }) => (!C || studyIn(item, C)) && (!group || inGroup(s, group)));
  const pick = (answer: "yes" | "no" | "check") => (home ? here.filter(({ item }) => canApply(item, home.name) === answer) : []);
  const list = home ? pick("yes") : here;
  const check = pick("check");
  const closedTo = pick("no");
  const join = (l: string[]) => (l.length > 8 ? `${l.slice(0, 8).join(", ")} and ${l.length - 8} more` : l.join(", "));
  const names = (l: typeof here) => join(l.map(({ s }) => s.name));
  const full = list.filter(({ s }) => s.funding === "full");
  const open = list.filter(({ item }) => item.round.state === "open");
  const count = (n: number) => `${n} ${kind}${n === 1 ? "scholarship" : "scholarships"}`;

  const homes = countries.filter((c) => c.slug !== country?.slug);
  const picker = (
    <HomeCountryPicker pathBase={base} placeholder="Search your home country" focus="" current={home?.slug} countries={homes.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))} />
  );
  // Not on country pages: links to the destinations in this list and to the other lists.
  const destinations = C ? [] : countries.filter((c) => c.slug !== home?.slug && list.some(({ item }) => item.destinations.includes(c.name)));
  const groups = (k: Group["kind"]) =>
    GROUPS.filter((g) => g.kind === k && g.slug !== group?.slug)
      .map((g) => ({ label: g.name, href: `/scholarships/${g.slug}${home ? `/${home.slug}` : ""}`, count: all.filter(({ s, item }) => inGroup(s, g) && (!home || canApply(item, home.name) === "yes")).length }))
      .filter((c) => c.count > 0);

  const items: (BandItem & { tab: string })[] = [];
  if (home)
    items.push({
      id: "overview",
      tab: "Overview",
      title: C ? `Scholarships in ${C} from ${H}: overview` : `${title}: overview`,
      children: (
        <>
          <Panel>
            <p>
              {list.length > 0 ? `We found ${count(list.length)} ${to} that students from ${H} can apply for.` : `We have not found a ${kind}scholarship ${to} that we can confirm is open to students from ${H}.`}
              {check.length > 0 && ` For ${check.length} more, we could not confirm if ${H} is on the list of eligible countries.`} Your nationality is only the first rule: each scholarship also has rules on level, grades, age or work experience.
            </p>
          </Panel>
          <div className="mt-6" style={{ maxWidth: 520 }}>
            <p className="muted small" style={{ marginBottom: 8 }}>Not from {H}? Pick your home country:</p>
            {picker}
          </div>
        </>
      ),
    });
  items.push({
    id: "results",
    tab: "Scholarships",
    title,
    intro: home ? "Based on nationality. Open a scholarship to see its other rules." : "Open a scholarship to see who can apply, what it covers and how to apply.",
    children:
      list.length > 0 ? (
        <ScholarshipFinder key={path} path={path} items={list.map(({ item }) => item)} destinations={destinations.map((c) => ({ name: c.name, code: c.country_code }))} homes={group?.kind === "level" ? homes.map((c) => ({ name: c.name, code: c.country_code })) : []} fixed={group?.kind} today={new Date().toISOString().slice(0, 10)} />
      ) : (
        <div className="empty">
          <p>
            No scholarship on our list yet. Many universities have their own awards, so ask the university you choose, or <Link className="link" href="/scholarships">see all scholarships</Link>.
          </p>
        </div>
      ),
  });
  if (home && check.length > 0)
    items.push({
      id: "nationalities",
      tab: "Check first",
      title: "Check if you can apply",
      intro: `We could not confirm if students from ${H} are eligible for these. Check on the official website first.`,
      children: (
        <div className="subj-grid">
          {check.map(({ item }) => (
            <ScholarshipCard key={item.slug} item={item} />
          ))}
        </div>
      ),
    });
  if (list.length > 0)
    items.push({
      id: "funding",
      tab: "Compare",
      title: "Compare amounts and deadlines",
      children: (
        <DataTable
          head={["Scholarship", "Level", "What you get", "How you apply", "Deadline"]}
          rows={list.map(({ s, item }) => [
            <Link key={s.slug} className="link" href={`/scholarships/${s.slug}`}>
              {s.name}
            </Link>,
            s.levels.join(", "),
            s.amount,
            METHODS[s.method].label,
            item.round.label,
          ])}
        />
      ),
    });
  if (destinations.length > 0)
    items.push({
      id: "where",
      tab: "Where to study",
      title: "Choose where to study",
      intro: `Open a country to see all its scholarships${home ? ` for students from ${H}` : ""}.`,
      children: <ScholarshipChips rows={[{ chips: destinations.map((c) => ({ label: c.name, code: c.country_code, href: `/scholarships/${c.slug}${home ? `/${home.slug}` : ""}` })) }]} />,
    });
  if (!home && group?.kind !== "level")
    items.push({
      id: "home",
      tab: "Your country",
      title: "Pick your home country",
      intro: `See only the ${kind}scholarships ${to} that are open to students from your country.`,
      children: (
        <>
          {picker}
          <div className="mt-8">
            <h3 className="t-h3 mb-4">Popular countries</h3>
            <PopularHomeCountries countries={homes.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code, popular: c.is_popular, href: `${base}/${c.slug}` }))} defaultSlug={HOME_COUNTRY_SLUG} />
          </div>
        </>
      ),
    });
  if (!C)
    items.push({
      id: "explore",
      tab: "Explore more",
      title: `More scholarships${from ? ` for students${from}` : ""}`,
      children: <ScholarshipChips rows={[{ title: "By funding", chips: groups("funding") }, { title: "By provider", chips: groups("provider") }, ...(home ? [] : [{ title: "By education level", chips: groups("level") }])]} />,
    });
  items.push({
    id: "faq",
    tab: "FAQ",
    title: "Frequently asked questions",
    children: (
      <Faq
        items={[
          ...(group?.kind === "funding" ? [] : [{
            q: `Are there fully funded ${kind}${where}?`,
            a: full.length > 0 ? `Yes. On our list: ${names(full)}. Fully funded means it pays the tuition fee and gives money for living costs.` : `We have not confirmed one${from}. Universities can have their own awards, so ask the one you choose.`,
          }]),
          {
            q: `Which ${kind}${where} are open now?`,
            a: open.length > 0 ? `${join(open.map(({ s, item }) => `${s.name} (${item.round.label.replace("Open", "open")})`))}. Always confirm the date on the official website.` : "We have not confirmed an open round today. Most rounds open once a year, so check the deadline section of each scholarship.",
          },
          ...(closedTo.length > 0 ? [{ q: `Which ${kind}scholarships ${to} are not open to students from ${H}?`, a: `${names(closedTo)}. By the rules we found on the official pages, students from ${H} cannot apply. The rules can change every year.` }] : []),
          { q: "Do I need a university offer before I apply?", a: "It depends on the scholarship. Some need an offer first, some start with the scholarship application, and some are part of the university application. Each scholarship page explains it." },
        ]}
      />
    ),
  });

  return (
    <main>
      <DetailHero
        destination={C}
        crumbs={[{ label: "Home", href: "/" }, { label: "Scholarships", href: "/scholarships" }, ...(C || group ? [{ label: C ?? group!.name, href: home && base }] : []), ...(home ? [{ label: home.name }] : [])]}
        tile={country && home ? <PairTile from={home.country_code} to={country.country_code} /> : country || home ? <CountryTile code={(country ?? home)!.country_code} /> : undefined}
        title={withHighlight(!C ? groupTitle(group, H) : home ? `{Scholarships} in {${C}} for students from {${H}}` : `{Scholarships} in {${C}} for {international students}`)}
        lead={
          C
            ? home ? `The scholarships to study in ${C} that are open to students from ${H}: what they pay for, how to apply and when.` : `Scholarships to study in ${C}: who can apply, what they pay for, how to apply and when.`
            : group
              ? `${group.text} ${home ? `This page lists the ones open to students from ${H}.` : "See who can apply, how to apply and when."}`
              : `The scholarships to study abroad that are open to students from ${H}: what they pay for, how to apply and when.`
        }
        facts={[
          ...(home && country ? [{ icon: ShieldCheck, label: "Student want to study from", value: <span className="row" style={{ gap: 12, flexWrap: "wrap", alignItems: "center" }}><FlagOnly name={home.name} code={home.country_code} /><ArrowRight className="ico" aria-hidden /><FlagOnly name={country.name} code={country.country_code} /></span> }] : []),
          { icon: Award, label: home ? "Open to you" : "Scholarships", value: String(list.length) },
          ...(group?.kind === "funding" ? [] : [{ icon: Wallet, label: "Fully funded", value: String(full.length) }]),
          { icon: CalendarClock, label: "Last verified", value: SCHOLARSHIPS_CHECKED },
        ]}
      />
      <SubNav items={items.map((x) => ({ id: x.id, label: x.tab }))} />
      <SectionBands items={items} about={C ? `${C} scholarship` : `${kind}scholarship`} from={country?.slug} />
      <NextStepsBand
        items={[
          { icon: Landmark, title: country ? `Study in ${C}${home ? ` from ${H}` : ""}` : "Choose a country", desc: "Universities, costs and intakes", key: "study-abroad", href: country && `/study-abroad/${country.slug}${home ? `/international-students/${home.slug}` : ""}` },
          { icon: Plane, title: "Student visa", desc: C ? `Rules and documents for ${C}` : "Rules and documents by country", key: "student-visa", href: country && `/visa/${country.slug}${home ? `/${home.slug}` : ""}` },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about="scholarships to study" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

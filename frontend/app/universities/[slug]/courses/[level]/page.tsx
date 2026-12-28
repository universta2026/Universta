import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Award, Building2, GraduationCap, Globe, Landmark, MessageCircle, Timer } from "lucide-react";
import { CountryTile } from "@/components/shared/PlaceTile";
import SectionBands from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import UniversityCourseList from "@/components/universities/UniversityCourseList";
import UniversityLevels from "@/components/universities/UniversityLevels";
import { DetailHero, LeadBand, NextStepsBand, NotAvailable, withHighlight } from "@/components/shared/ui";
import { getCourses, getStudyLevels, getUniversity, getUniversityProfile } from "@/lib/api";

type Props = { params: Promise<{ slug: string; level: string }> };

// /universities/<slug>/courses/<level> : every course one university offers at one study level ("University + Level",
// e.g. the MBA courses of a university). Linked from the "Study levels" cards of the university and of its courses page.
// Also answers /study-abroad/<country>/universities/<slug>/courses/<level> (that route re-uses this component).
async function load(slug: string, level: string) {
  const [u, levels] = await Promise.all([getUniversity(slug), getStudyLevels()]);
  const lvl = levels.find((l) => l.slug === level);
  return u && lvl ? { u, lvl, levels } : null;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug, level } = await params;
  const d = await load(slug, level);
  return d
    ? {
        title: `${d.lvl.name} courses at ${d.u.name} | Universta`,
        description: `All ${d.lvl.name} courses you can study at ${d.u.name}: duration and fees.`,
        alternates: { canonical: `/universities/${d.u.slug}/courses/${d.lvl.slug}` },
      }
    : { title: "Courses not found | Universta" };
}

export default async function UniversityLevelCoursesPage({ params }: Props) {
  const { slug, level } = await params;
  const d = await load(slug, level);
  if (!d) notFound();
  const { u, lvl, levels } = d;
  const p = await getUniversityProfile(u.slug); // scholarships fact in the hero
  const first = await getCourses({ university_slug: u.slug, level: lvl.slug, page_size: 24 });
  const flag = u.country_code.length === 2 ? u.country_code : null;
  const count = first.total ? first.total.toLocaleString("en-US") : "";

  return (
    <main>
      <DetailHero
        destination={u.country_slug ? u.country_name : undefined}
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Universities", href: "/universities" },
          { label: u.name, href: `/universities/${u.slug}` },
          { label: "Courses", href: `/universities/${u.slug}/courses` },
          { label: lvl.name },
        ]}
        tile={<CountryTile code={flag} />}
        title={withHighlight(`${lvl.name} courses at {${u.name.replace(/[{}]/g, "")}}`)}
        lead={`Every ${lvl.name} course ${u.name} offers. Pick one to see its duration, fees and how to apply.`}
        facts={[
          { icon: GraduationCap, label: `${lvl.name} courses`, value: count || <NotAvailable /> },
          { icon: Timer, label: "Typical duration", value: lvl.duration || <NotAvailable /> },
          { icon: Landmark, label: "Country", value: u.country_name },
          { icon: Award, label: "Scholarships", value: p?.scholarships ? <a className="fact-link" href={`/universities/${u.slug}#scholarships`}>Offered</a> : <NotAvailable /> },
        ]}
      />
      <SubNav
        items={[
          { id: "all-courses", label: `${lvl.name} courses` },
          { id: "other-levels", label: "Other study levels" },
        ]}
      />
      <SectionBands
        about={u.name}
        items={[
          {
            id: "all-courses",
            title: `${count} ${lvl.name} courses at ${u.name}`.trim(),
            intro: "Search by course name. Open a course for its details.",
            children: <UniversityCourseList slug={u.slug} levels={levels} initial={first} fixedLevel={lvl.slug} />,
          },
          {
            id: "other-levels",
            title: "Other study levels",
            intro: `More courses at ${u.name}, by study level.`,
            children: <UniversityLevels slug={u.slug} name={u.name} except={lvl.slug} />,
          },
        ]}
      />
      <NextStepsBand
        eyebrow={false}
        title="Your next step"
        items={[
          { icon: Building2, title: `About ${u.name}`, desc: "Fees, admission, rankings and campus", key: "university", href: `/universities/${u.slug}` },
          { icon: Globe, title: `All courses at ${u.name}`, desc: "Every level and subject", key: "courses", href: `/universities/${u.slug}/courses` },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${lvl.name} courses at ${u.name}`} />
    </main>
  );
}

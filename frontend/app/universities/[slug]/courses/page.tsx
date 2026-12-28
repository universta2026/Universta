import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Award, BookOpen, Building2, GraduationCap, Globe, Landmark, MessageCircle } from "lucide-react";
import { CountryTile } from "@/components/shared/PlaceTile";
import SectionBands from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import UniversityCourseList from "@/components/universities/UniversityCourseList";
import { DetailHero, LeadBand, NextStepsBand, NotAvailable, withHighlight } from "@/components/shared/ui";
import UniversityLevels from "@/components/universities/UniversityLevels";
import { getCourses, getStudyLevels, getUniversity, getUniversityCourses, getUniversityProfile } from "@/lib/api";

type Props = { params: Promise<{ slug: string }> };

// /universities/<slug>/courses : every course one university offers ("University + Courses"), as the cards of /courses.
// The same page also answers /study-abroad/<country>/universities/<slug>/courses (that route re-uses this component).
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const u = await getUniversity((await params).slug);
  return u
    ? { title: `Courses at ${u.name} | Universta`, description: `All courses you can study at ${u.name}: levels, duration and fees.`, alternates: { canonical: `/universities/${u.slug}/courses` } }
    : { title: "University not found | Universta" };
}

export default async function UniversityCoursesPage({ params }: Props) {
  const u = await getUniversity((await params).slug);
  if (!u) notFound();
  const p = await getUniversityProfile(u.slug); // scholarships fact in the hero
  const [first, levels, uc] = await Promise.all([getCourses({ university_slug: u.slug, page_size: 24 }), getStudyLevels(), getUniversityCourses(u.slug, 1, 1)]);
  const flag = u.country_code.length === 2 ? u.country_code : null;
  const levelNames = new Set(first.items.map((c) => c.study_level_slug)); // fallback if the level list is empty
  const levelList = levels.length ? levels : [...levelNames].map((slug) => ({ slug, name: slug })) as typeof levels;

  return (
    <main>
      <DetailHero
        destination={u.country_slug ? u.country_name : undefined}
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Universities", href: "/universities" },
          { label: u.name, href: `/universities/${u.slug}` },
          { label: "Courses" },
        ]}
        tile={<CountryTile code={flag} />}
        title={withHighlight(`Courses at {${u.name.replace(/[{}]/g, "")}}`)}
        lead={`Browse every course ${u.name} offers. Pick one to see its level, duration, fees and how to apply.`}
        facts={[
          { icon: GraduationCap, label: "Courses", value: first.total ? first.total.toLocaleString("en-US") : <NotAvailable /> },
          { icon: BookOpen, label: "Subjects", value: uc.subjects.length ? String(uc.subjects.length) : <NotAvailable /> },
          { icon: Landmark, label: "Country", value: u.country_name },
          { icon: Award, label: "Scholarships", value: p?.scholarships ? <a className="fact-link" href={`/universities/${u.slug}#scholarships`}>Offered</a> : <NotAvailable /> },
        ]}
      />
      <SubNav items={[{ id: "all-courses", label: "All courses" }, { id: "study-levels", label: "Study levels" }]} />
      <SectionBands
        about={u.name}
        items={[
          {
            id: "all-courses",
            title: `${first.total ? first.total.toLocaleString("en-US") : ""} courses at ${u.name}`.trim(),
            intro: "Search by course name or filter by study level. Open a course for its details.",
            children: <UniversityCourseList slug={u.slug} levels={levelList} initial={first} />,
          },
          {
            id: "study-levels",
            title: `Study levels at ${u.name}`,
            intro: "Choose a level to see only its courses.",
            children: <UniversityLevels slug={u.slug} name={u.name} />,
          },
        ]}
      />
      <NextStepsBand
        eyebrow={false}
        title="Your next step"
        items={[
          { icon: Building2, title: `About ${u.name}`, desc: "Fees, admission, rankings and campus", key: "university", href: `/universities/${u.slug}` },
          { icon: Globe, title: "All universities", desc: "Search and compare universities worldwide", key: "universities", href: "/universities" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${u.name} courses`} />
    </main>
  );
}

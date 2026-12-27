import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Award, BookOpen, Building2, GraduationCap, Landmark, MessageCircle, Globe } from "lucide-react";
import { CountryTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubjectsGrid from "@/components/subjects/SubjectsGrid";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, LeadBand, NextStepsBand, NotAvailable, withHighlight } from "@/components/shared/ui";
import { getPageContent, getSubjects, getUniversity, getUniversityCourses, getUniversityProfile, text } from "@/lib/api";
import { fill } from "@/lib/eligibility";
import { onlyOfferedSpecializations } from "@/lib/university-page";

type Props = { params: Promise<{ slug: string }> };

// /universities/<slug>/subjects : the subjects one university offers ("University + Subjects").
// Same layout as /study-abroad/<country>/subjects: hero + enquiry form, tab bar, numbered bands, next steps, enquiry banner.
// Subjects come from the university_subjects links (GET /subjects?university=<slug>). Texts come from page_content
// "university-subjects" (all optional: the last argument of t() is the fallback); {university} is replaced.
// Each subject links to /universities/<slug>/<subject> (the "University + Subject" page).
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const u = await getUniversity((await params).slug);
  return u
    ? { title: `Subjects at ${u.name} | Universta`, description: `Subjects and specializations you can study at ${u.name}.`, alternates: { canonical: `/universities/${u.slug}/subjects` } }
    : { title: "University not found | Universta" };
}

export default async function UniversitySubjectsPage({ params }: Props) {
  const u = await getUniversity((await params).slug);
  if (!u) notFound();
  const p = await getUniversityProfile(u.slug); // scholarships fact in the hero
  const [linked, content, uc] = await Promise.all([
    getSubjects(undefined, u.slug).catch(() => []),
    getPageContent("university-subjects").catch(() => ({})),
    getUniversityCourses(u.slug, 1, 1),
  ]);
  // Subjects linked to the university; when none are linked yet, the subjects its own courses are matched to.
  const subjects = onlyOfferedSpecializations(linked.length > 0 ? linked : uc.subjects.map((x) => ({ ...x.subject, specializations: [] })), uc.subjects);
  const v = { university: u.name };
  const t = (section: string, key: string, fallback: string) => fill(text(content, section, key, fallback), v);

  const specCount = subjects.reduce((n, s) => n + s.specializations.length, 0);
  const flag = u.country_code.length === 2 ? u.country_code : null;

  const items: BandItem[] = [
    {
      id: "all-subjects",
      title: t("list", "title", "{subjects} subjects at {university}").replace("{subjects}", String(subjects.length)),
      intro: t("list", "intro", "Pick a subject to see its courses, fees, scholarships and entry requirements at {university}."),
      children: (
        <SubjectsGrid
          subjects={subjects}
          hrefBase={`/universities/${u.slug}`}
          searchPlaceholder={t("search", "placeholder", "Search a subject or specialization")}
          emptyMessage={t("list", "empty_message", "We are still adding the subjects of this university. Talk to our experts to find the right course.")}
        />
      ),
    },
  ];

  const nav = [{ id: "all-subjects", label: t("nav", "all", "All subjects") }];

  return (
    <main>
      <DetailHero
        destination={u.country_slug ? u.country_name : undefined}
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Universities", href: "/universities" },
          { label: u.name, href: `/universities/${u.slug}` },
          { label: "Subjects" },
        ]}
        tile={<CountryTile code={flag} />}
        title={withHighlight(fill(t("hero", "title", "Subjects at {university}"), { university: `{${u.name.replace(/[{}]/g, "")}}` }))}
        lead={t("hero", "intro", "Explore the subject areas and specializations you can study at {university}.")}
        facts={[
          { icon: BookOpen, label: "Subjects", value: String(subjects.length) },
          { icon: GraduationCap, label: "Specializations", value: String(specCount) },
          { icon: Landmark, label: "Courses", value: uc.total ? String(uc.total) : <NotAvailable /> },
          { icon: Award, label: "Scholarships", value: p?.scholarships ? <a className="fact-link" href={`/universities/${u.slug}#scholarships`}>Offered</a> : <NotAvailable /> },
        ]}
      />
      <SubNav items={nav} />
      <SectionBands items={items} about={u.name} />

      <NextStepsBand
        eyebrow={false}
        title={t("next_steps", "title", "Your next step")}
        items={[
          { icon: Building2, title: `About ${u.name}`, desc: "Fees, admission, rankings and campus", key: "university", href: `/universities/${u.slug}` },
          { icon: Globe, title: "All universities", desc: "Search and compare universities worldwide", key: "universities", href: "/universities" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${u.name} subjects`} lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

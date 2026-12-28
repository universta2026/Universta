import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowRight, Building2, BookOpen, FileCheck, Landmark, MessageCircle, ShieldCheck } from "lucide-react";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";
import { homeFaq, requirementBands, requirementNav } from "@/components/study-abroad/HomeRequirementBands";
import { PairTile } from "@/components/shared/PlaceTile";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SpecializationGrid from "@/components/subjects/SpecializationGrid";
import { FlagOnly, focusName, type Focus } from "@/components/study-abroad/StudyAbroadFromView";
import SubjectIcon from "@/components/shared/SubjectIcon";
import SubjectsGrid from "@/components/subjects/SubjectsGrid";
import SubNav from "@/components/shared/SubNav";
import { DetailHero, Faq, LeadBand, NextStepsBand, Note, withHighlight } from "@/components/shared/ui";
import { getCountrySections, getPageContent, getSubjects, text } from "@/lib/api";
import { fill } from "@/lib/eligibility";
import { plainText } from "@/lib/plain-text";
import { focusPath, loadUniversityPage, universityCrumbs, uniBase } from "@/lib/university-page";

// What a student from <home> needs to study at a university:
//   /universities/<slug>/subjects/international-students/<home>                                  (its subjects)
//   /universities/<slug>/<subject>[/<specialization>][/<level>]/international-students/<home>   (one subject)
// and the same under /study-abroad/<country>/universities/<slug>/... when `country` is set.
// The requirement blocks (eligibility, exams, visa...) are the university's country's own sections: the rules belong to the country.
// Text is editable in page_content (page_key "university-international", section "from"); the last argument of t() is the fallback.
export async function universityFromMetadata(slug: string, home: string, focus?: Focus, country?: string): Promise<Metadata> {
  const d = await loadUniversityPage(slug, { country, home, focus });
  if (!d?.home) return { title: "Page not found | Universta" };
  return { title: `${d.focus ? `Study ${focusName(d.focus)}` : "Subjects"} at ${d.u.name} from ${d.home.name} | Universta` };
}

export default async function UniversityFromView({ slug, home: homeSlug, focus: f, country }: { slug: string; home: string; focus?: Focus; country?: string }) {
  const d = await loadUniversityPage(slug, { country, home: homeSlug, focus: f });
  if (!d?.dest || !d.home) notFound();
  const { u, dest, home, countries, focus, offered } = d;
  const [content, sections, allSubjects] = await Promise.all([
    getPageContent("university-international").catch(() => ({})),
    getCountrySections(dest.slug),
    getSubjects().catch(() => []),
  ]);
  const label = focus ? focusName(focus) : "subjects";
  const base = uniBase(u.slug, country);
  const path = focusPath(focus);
  const v = { country: dest.name, home: home.name, university: u.name, focus: label };
  const t = (key: string, fallback: string) => fill(text(content, "from", key, fallback), v);

  // Subjects page: the university's subjects, each opening its own page for this home country.
  // A subject page without a specialization lists its specializations the same way.
  const choose: BandItem[] = !focus
    ? [
        {
          id: "subjects",
          title: t("subjects_title", "Subjects at {university} for students from {home}"),
          intro: t("subjects_intro", "Pick a subject to see what a student from {home} needs to study it at {university}.") || undefined,
          children: (
            <SubjectsGrid
              subjects={offered}
              hrefBase={base}
              hrefSuffix={`/international-students/${home.slug}`}
              searchPlaceholder={t("search", "Search a subject or specialization")}
              emptyMessage={t("empty_subjects", "We are still adding the subjects of this university. Talk to our experts to find the right course.")}
            />
          ),
        },
      ]
    : !focus.spec && focus.subject.specializations.length > 0
      ? [
          {
            id: "specializations",
            title: t("specializations_title", "{focus} specializations at {university}"),
            intro: t("specializations_intro", "Pick a specialization to see what a student from {home} needs to study it at {university}.") || undefined,
            children: (
              <SpecializationGrid
                items={focus.subject.specializations.map((sp) => ({
                  id: sp.id,
                  name: sp.name,
                  description: sp.description ? plainText(sp.description) : undefined,
                  href: `${base}/${focus.subject.slug}/${sp.slug}${focus.level ? `/${focus.level.slug}` : ""}/international-students/${home.slug}`,
                }))}
              />
            ),
          },
        ]
      : [];

  // The subjects (or specializations) list is the main content of this page, so it comes first; the overview follows.
  const items: BandItem[] = [
    ...choose,
    {
      id: "overview",
      title: t("overview_title", "Studying {focus} at {university} as a student from {home}"),
      children: (
        <>
          <div style={{ marginBottom: 24, maxWidth: 520 }}>
            <p className="muted small" style={{ marginBottom: 8 }}>{t("change_home", "Showing details for students from {home}. Not from {home}? Pick your home country:")}</p>
            <HomeCountryPicker
              pathBase={`${base}/${path}/international-students`}
              placeholder={t("change_home_placeholder", "Search your home country")}
              focus=""
              current={home.slug}
              countries={countries.filter((c) => c.slug !== dest.slug).map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
            />
          </div>
          <div className="rich-panel">
            <p>{t("overview_text", "Planning to study {focus} at {university} from {home}? This page lists what you need, in the order you will need it: whether you are eligible, the exams to take, how to apply, the student visa, what it costs and the scholarships open to you.")}</p>
          </div>
          <div className="mt-6">
            <Note>{t("overview_note", "Requirements for students from {home} can differ from other countries. Always confirm the latest rules on the official {country} and university sites before you apply.")}</Note>
          </div>
        </>
      ),
    },
    ...requirementBands(sections, dest, home, t),
    { id: "faq", title: t("faq_title", "Frequently asked questions"), children: <Faq items={homeFaq(t)} /> },
  ];

  const nav = [
    ...choose.map((b) => ({ id: b.id, label: b.id === "subjects" ? "Subjects" : "Specializations" })),
    { id: "overview", label: t("nav_overview", "Overview") },
    ...requirementNav,
    { id: "faq", label: "FAQ" },
  ];

  return (
    <main>
      <DetailHero
        destination={dest.name}
        crumbs={[...universityCrumbs(d, !!country), { label: t("crumb", "International students"), href: `${base}/${path}/international-students` }, { label: home.name }]}
        tile={focus ? <SubjectIcon name={focus.subject.icon_key} slug={focus.subject.slug} size="lg" /> : <PairTile from={home.country_code} to={dest.country_code} />}
        title={withHighlight(
          focus
            ? fill(text(content, "from", "subject_title", "Study {focus} at {university} from {home}"), { focus: `{${label}}`, university: `{${u.name}}`, home: `{${home.name}}` })
            : fill(text(content, "from", "title", "Subjects at {university} from {home}"), { university: `{${u.name}}`, home: `{${home.name}}` }),
        )}
        lead={t("intro", "Everything a student from {home} needs to know to study {focus} at {university}: eligibility, exams, applications, the student visa, costs and scholarships.")}
        facts={[
          {
            icon: ShieldCheck,
            label: t("route_label", "Student want to study from"),
            value: (
              <span className="row" style={{ gap: 12, flexWrap: "wrap", alignItems: "center" }}>
                <FlagOnly name={home.name} code={home.country_code} />
                <ArrowRight className="ico" aria-hidden />
                <Link className="fact-link" href={`/study-abroad/${dest.slug}`}>
                  <FlagOnly name={dest.name} code={dest.country_code} />
                </Link>
              </span>
            ),
          },
          { icon: Building2, label: t("university_label", "University"), value: <Link className="fact-link" href={`/universities/${u.slug}`}>{u.name}</Link> },
          { icon: BookOpen, label: t("subjects_label", "Subjects"), value: String(offered.length) },
        ]}
      />
      <SubNav items={nav} />
      <SectionBands items={items} about={`${label} at ${u.name}`} from={dest.slug} />

      <NextStepsBand
        title={text(content, "next_steps", "title", "Your next step")}
        items={[
          { icon: Building2, title: `About ${u.name}`, desc: "Fees, admission, rankings and campus", key: "university", href: `/universities/${u.slug}` },
          { icon: Landmark, title: `Study in ${dest.name} from ${home.name}`, desc: "Country-wide requirements", key: "country", href: `/study-abroad/${dest.slug}/international-students/${home.slug}` },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: MessageCircle, title: "Find a consultant", desc: "Verified, reviewed advisers", key: "consultants" },
        ]}
      />
      <LeadBand about={`${label} at ${u.name} from ${home.name}`} lead={{ subjects: allSubjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })), ...(focus ? { subject: focus.subject.name, ...(focus.spec ? { specialization: focus.spec.name } : {}), ...(focus.level ? { level: focus.level.name } : {}) } : {}) }} />
    </main>
  );
}

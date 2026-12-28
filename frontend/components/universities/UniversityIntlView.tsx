import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Building2, Globe } from "lucide-react";
import InternationalPickPage from "@/components/international/InternationalPickPage";
import { CountryTile } from "@/components/shared/PlaceTile";
import { focusName, type Focus } from "@/components/study-abroad/StudyAbroadFromView";
import SubjectIcon from "@/components/shared/SubjectIcon";
import { withHighlight } from "@/components/shared/ui";
import { getPageContent, text } from "@/lib/api";
import { fill } from "@/lib/eligibility";
import { focusPath, loadUniversityPage, universityCrumbs, uniBase } from "@/lib/university-page";

// "Pick your home country" for a university's subjects or one of its subjects:
//   /universities/<slug>/subjects/international-students
//   /universities/<slug>/<subject>[/<specialization>][/<level>]/international-students
// and the same under /study-abroad/<country>/universities/<slug>/... when `country` is set.
// The visitor lands on .../international-students/<home> (UniversityFromView).
// Text is editable in page_content (page_key "university-international", section "intl"); the last argument of t() is the fallback.
export async function universityIntlMetadata(slug: string, focus?: Focus, country?: string): Promise<Metadata> {
  const d = await loadUniversityPage(slug, { country, focus });
  if (!d?.dest) return { title: "Page not found | Universta" };
  return { title: `${d.focus ? `Study ${focusName(d.focus)}` : "Subjects"} at ${d.u.name} as an international student | Universta` };
}

export default async function UniversityIntlView({ slug, focus: f, country }: { slug: string; focus?: Focus; country?: string }) {
  const d = await loadUniversityPage(slug, { country, focus: f });
  if (!d?.dest) notFound();
  const { u, dest, countries, focus } = d;
  const content = await getPageContent("university-international").catch(() => ({}));
  const label = focus ? focusName(focus) : "subjects";
  const v = { country: dest.name, university: u.name, focus: label };
  const t = (key: string, fallback: string) => fill(text(content, "intl", key, fallback), v);
  const hl = { country: `{${dest.name}}`, university: `{${u.name}}`, focus: `{${label}}` };

  return (
    <InternationalPickPage
      crumbs={[...universityCrumbs(d, !!country), { label: t("crumb", "International students") }]}
      tile={focus ? <SubjectIcon name={focus.subject.icon_key} slug={focus.subject.slug} size="lg" /> : <CountryTile code={dest.country_code} />}
      title={withHighlight(
        focus
          ? fill(text(content, "intl", "subject_title", "Study {focus} at {university} as an {international student}"), hl)
          : fill(text(content, "intl", "title", "Subjects at {university} for {international students}"), hl),
      )}
      lead={t("intro", "Tell us where you are from. We will show what you need to study {focus} at {university}: eligibility, exams, applications, the student visa, costs and scholarships.")}
      facts={[
        { icon: Globe, label: t("home_label", "Home countries"), value: `${countries.length - 1} countries` },
        {
          icon: Building2,
          label: t("university_label", "University"),
          value: (
            <Link className="fact-link" href={`/universities/${u.slug}`}>
              {u.name}
            </Link>
          ),
        },
      ]}
      destination={dest}
      countries={countries}
      pathBase={`${uniBase(u.slug, country)}/${focusPath(focus)}/international-students`}
      about={`${label} at ${u.name}`}
      t={t}
    />
  );
}

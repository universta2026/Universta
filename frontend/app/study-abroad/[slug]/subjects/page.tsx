import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { Landmark } from "lucide-react";
import SubjectsExplorer from "@/components/SubjectsExplorer";
import { CtaBand, Ph, SecHead, withHighlight } from "@/components/ui";
import { LEVEL_GUIDE } from "@/components/site-config";
import { getPageContent, getSubjects, text } from "@/lib/api";
import { fill } from "@/lib/eligibility";
import { getScopedPlace, subjectHref } from "@/lib/place";

type Props = { params: Promise<{ slug: string }> };

// /study-abroad/uk/subjects : the subjects page, with the country filled in.
// Texts come from page_content "subjects" (shared with /subjects); {country} is replaced.
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const place = await getScopedPlace((await params).slug);
  return { title: place ? `Subjects to Study in ${place.name} | Universta` : "Page not found | Universta" };
}

export default async function CountrySubjectsPage({ params }: Props) {
  const place = await getScopedPlace((await params).slug);
  if (!place) notFound();
  const [subjects, content] = await Promise.all([getSubjects(), getPageContent("subjects")]);
  const v = { country: place.name };
  const t = (section: string, key: string, fallback: string) => fill(text(content, section, key, fallback), v);

  const copy = {
    title: t("country_hero", "title", "Subjects to study in {country}"),
    intro: t("country_hero", "intro", "Explore subject areas and specializations available for students planning to study in {country}."),
    searchPlaceholder: t("search", "placeholder", "Search a subject or specialization"),
    searchButton: t("search", "button", "Search"),
    emptyMessage: t("list", "empty_message", "No subjects match your search. Try a different word or clear the filters."),
    allEyebrow: t("list", "eyebrow", "All subjects"),
    allTitle: t("list", "title", "{subjects} subjects, {specializations} specializations"),
    allIntro: t("list", "intro", "Each subject page shows study levels, universities, costs and careers in {country}."),
  };
  const featured = subjects.flatMap((s) =>
    s.specializations.filter((sp) => sp.is_featured).map((sp) => ({ ...sp, subjectName: s.name, subjectSlug: s.slug })),
  );

  return (
    <main>
      <SubjectsExplorer
        subjects={subjects}
        copy={copy}
        place={place}
        quickLinks={featured.slice(0, 5).map((f) => ({ name: f.name, slug: f.slug, subjectSlug: f.subjectSlug }))}
      />
      {featured.length > 0 && (
        <section className="section bg-cloud">
          <div className="shell">
            <SecHead eyebrow={t("popular", "eyebrow", "Popular specializations")} title={t("popular", "title", "What students are exploring")} />
            <div className="grid g-4">
              {featured.slice(0, 8).map((f) => (
                <Link className="card" href={subjectHref(`${f.subjectSlug}/${f.slug}`, place)} key={f.id}>
                  <span className="caption">{f.subjectName}</span>
                  <h3 className="card-title mt-2">{f.name}</h3>
                  <div className="card-meta mt-4">
                    <span>
                      <Landmark className="ico" aria-hidden />
                      <Ph>N</Ph> universities
                    </span>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}
      <section className="section">
        <div className="shell">
          <SecHead eyebrow={t("levels", "eyebrow", "Study levels")} title={t("levels", "title", "Not sure which level fits?")} intro={t("levels", "intro", "Every subject can be studied at several levels. Here is what each one means.")} />
          <div className="grid g-4">
            {LEVEL_GUIDE.map((l) => (
              <div className="card" key={l.name}>
                <span className="tag">{l.duration}</span>
                <h3 className="card-title mt-4">{l.name}</h3>
                <p className="muted small mt-2">{l.blurb}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
      <CtaBand
        title={withHighlight(t("cta", "title", "Can’t decide on a subject? {Let’s talk.}"))}
        text={t("cta", "text", "Tell us what you enjoy and where you want to go. We’ll suggest subjects and courses that fit - and explain the career paths.")}
        lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }}
      />
    </main>
  );
}

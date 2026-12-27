import Link from "next/link";
import { BookOpen, GraduationCap, Landmark, Layers } from "lucide-react";
import SubjectsExplorer from "@/components/subjects/SubjectsExplorer";
import { BandSection } from "@/components/shared/CountryBlocks";
import { DetailHero, LeadBand, Ph, withHighlight } from "@/components/shared/ui";
import { WorldTile } from "@/components/shared/PlaceTile";
import { LEVEL_GUIDE } from "@/components/shared/site-config";
import { getPageContent, getSubjects, getUniversityFilters, text } from "@/lib/api";

// Server component: runs on the Next.js server, calls FastAPI, sends ready HTML to the browser.
export default async function SubjectsPage() {
  const [subjects, content, facets] = await Promise.all([
    getSubjects(),
    getPageContent("subjects"), // rows in Directus: page_key = "subjects"
    getUniversityFilters(), // same total as the /universities page
  ]);

  // Every text comes from Directus (page_content). The last value is the fallback.
  // In a title, a word wrapped in { } becomes the blue highlight block.
  const copy = {
    title: text(content, "hero", "title", "Start with what you {love} to learn"),
    intro: text(
      content,
      "hero",
      "intro",
      "Pick a subject to see its specializations, study levels, top universities and the careers it leads to.",
    ).replace("{count}", String(subjects.length)),
    searchPlaceholder: text(content, "search", "placeholder", "Search a subject or specialization"),
    searchButton: text(content, "search", "button", "Search"),
    emptyMessage: text(
      content,
      "list",
      "empty_message",
      "No subjects match your search. Try a different word or clear the filters.",
    ),
    allTitle: text(content, "list", "title", "{subjects} subjects, {specializations} specializations"),
    allIntro: text(
      content,
      "list",
      "intro",
      "Each subject page shows study levels, universities, costs by country and careers.",
    ),
    popularTitle: text(content, "popular", "title", "What students are exploring"),
    levelsTitle: text(content, "levels", "title", "Not sure which level fits?"),
    levelsIntro: text(
      content,
      "levels",
      "intro",
      "Every subject can be studied at several levels. Here is what each one means.",
    ),
  };

  // "Popular" = specializations marked is_featured in Directus.
  const featured = subjects.flatMap((s) =>
    s.specializations.filter((sp) => sp.is_featured).map((sp) => ({ ...sp, subjectName: s.name, subjectSlug: s.slug })),
  );

  return (
    <main>
      <DetailHero
        crumbs={[{ label: text(content, "crumbs", "home", "Home"), href: "/" }, { label: text(content, "crumbs", "subjects", "Subjects") }]}
        tile={<WorldTile />}
        title={withHighlight(copy.title)}
        lead={copy.intro}
        facts={[
          { icon: BookOpen, label: text(content, "facts", "subjects_label", "Subjects"), value: String(subjects.length) },
          { icon: Layers, label: text(content, "facts", "specializations_label", "Specializations"), value: String(subjects.reduce((n, s) => n + s.specializations.length, 0)) },
          {
            icon: Landmark,
            label: text(content, "facts", "universities_label", "Universities"),
            value: facets ? facets.total.toLocaleString("en-US") : <Ph>NUMBER</Ph>,
          },
          { icon: GraduationCap, label: text(content, "facts", "courses_label", "Courses"), value: <Ph>NUMBER</Ph> },
        ]}
      />

      <div className="bands">
        <SubjectsExplorer
          subjects={subjects}
          copy={copy}
          quickLinks={featured.slice(0, 5).map((f) => ({ name: f.name, slug: f.slug, subjectSlug: f.subjectSlug }))}
        />

        {featured.length > 0 && (
          <div className="band">
            <div className="shell">
              <div className="detail-main">
                <BandSection id="popular" title={copy.popularTitle} viewAll={false}>
                  <div className="grid g-4">
                    {featured.slice(0, 8).map((f) => (
                      <Link className="card" href={`/subjects/${f.subjectSlug}/${f.slug}`} key={f.id}>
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
                </BandSection>
              </div>
            </div>
          </div>
        )}

        <div className="band">
          <div className="shell">
            <div className="detail-main">
              <BandSection id="levels" title={copy.levelsTitle} intro={copy.levelsIntro} viewAll={false}>
                <div className="grid g-4">
                  {LEVEL_GUIDE.map((l) => (
                    <div className="card" key={l.name}>
                      <span className="tag">{l.duration}</span>
                      <h3 className="card-title mt-4">{l.name}</h3>
                      <p className="muted small mt-2">{l.blurb}</p>
                    </div>
                  ))}
                </div>
              </BandSection>
            </div>
          </div>
        </div>
      </div>

      <LeadBand about="studying" lead={{ subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) }} />
    </main>
  );
}

import type { Metadata } from "next";
import { GraduationCap, Landmark, Layers } from "lucide-react";
import CourseBrowser from "@/components/courses/CourseBrowser";
import { DetailHero, LeadBand, withHighlight } from "@/components/shared/ui";
import { WorldTile } from "@/components/shared/PlaceTile";
import { getCourses, getPageContent, getStudyLevels, getSubjects, getUniversityCities, getUniversityFilters, text, type CourseQuery } from "@/lib/api";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

const PAGE_SIZE = 24;
const one = (v: string | string[] | undefined) => (Array.isArray(v) ? v[0] : v)?.trim() || undefined;

function parse(sp: Record<string, string | string[] | undefined>): CourseQuery {
  const page = Number(one(sp.page));
  return {
    q: one(sp.q),
    country: one(sp.country),
    university: one(sp.university),
    city: one(sp.city),
    level: one(sp.level),
    specialization: one(sp.specialization),
    intake: one(sp.intake),
    sort: one(sp.sort),
    page: Number.isInteger(page) && page > 0 && page <= 500 ? page : 1,
  };
}

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  const content = await getPageContent("courses");
  const filtered = Object.keys(await searchParams).length > 0;
  return {
    title: text(content, "meta", "title", "Find courses at universities worldwide | Universta"),
    description: text(content, "meta", "description", "Search courses by country, university, city, study level, specialization and intake."),
    alternates: { canonical: "/courses" },
    robots: filtered ? { index: false, follow: true } : undefined, // filter combinations are not separate pages for Google
  };
}

// /courses : filters on top, then one card per course of a university at a study level.
// The filtering itself happens in <CourseBrowser> without reloading the page.
export default async function CoursesPage({ searchParams }: Props) {
  const query = parse(await searchParams); // a shared / bookmarked filtered address opens already filtered
  const [result, cities, levels, subjects, facets, content] = await Promise.all([
    getCourses({ ...query, page_size: PAGE_SIZE }),
    query.country ? getUniversityCities(query.country) : Promise.resolve([]),
    getStudyLevels(),
    getSubjects().catch(() => []),
    getUniversityFilters(),
    getPageContent("courses"), // rows in Directus: page_key = "courses"
  ]);

  return (
    <main>
      <DetailHero
        crumbs={[{ label: text(content, "crumbs", "home", "Home"), href: "/" }, { label: text(content, "crumbs", "courses", "Courses") }]}
        tile={<WorldTile />}
        title={withHighlight(text(content, "hero", "title", "Find your {course}"))}
        lead={text(content, "hero", "intro", "Search courses by country, university, city, study level, specialization and intake.")}
        facts={[
          { icon: GraduationCap, label: text(content, "facts", "courses_label", "Courses"), value: result.total.toLocaleString("en-US") },
          { icon: Landmark, label: text(content, "facts", "countries_label", "Countries"), value: String(facets?.countries.length ?? "-") },
          { icon: Layers, label: text(content, "facts", "levels_label", "Study levels"), value: String(levels.length || "-") },
        ]}
      />

      <div className="bands">
        <CourseBrowser
          initial={{ query, result, cities }}
          levels={levels}
          subjects={subjects}
          countries={facets?.countries ?? []}
          copy={{
            searchTitle: text(content, "search", "title", "Search and filter"),
            searchIntro: text(content, "search", "intro", "Pick a country, university, city, study level, specialization or intake. The results update as you go."),
            listTitle: text(content, "list", "title", "All courses"),
            filteredTitle: text(content, "list", "filtered_title", "Search results"),
            empty: text(content, "list", "empty", "Courses will appear here soon."),
            emptyFiltered: text(content, "list", "empty_filtered", "No courses match these filters. Try different filters or clear them."),
          }}
        />
      </div>

      <LeadBand about="courses" />
    </main>
  );
}

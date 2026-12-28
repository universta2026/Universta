import type { Metadata } from "next";
import { Globe, Landmark, MapPin } from "lucide-react";
import InternationalUniversities from "@/components/universities/InternationalUniversities";
import UniversityBrowser from "@/components/universities/UniversityBrowser";
import { BandSection } from "@/components/shared/CountryBlocks";
import { DetailHero, LeadBand, withHighlight } from "@/components/shared/ui";
import { WorldTile } from "@/components/shared/PlaceTile";
import { getCountries, getPageContent, getUniversities, getUniversityCities, getUniversityFilters, getSubject, text, type UniversityQuery } from "@/lib/api";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

const PAGE_SIZE = 24;
const one = (v: string | string[] | undefined) => (Array.isArray(v) ? v[0] : v)?.trim() || undefined;

function parse(sp: Record<string, string | string[] | undefined>): UniversityQuery {
  const page = Number(one(sp.page));
  return {
    q: one(sp.q),
    continent: one(sp.continent),
    country: one(sp.country),
    city: one(sp.city),
    type: one(sp.type),
    ownership: one(sp.ownership),
    subject: one(sp.subject), // ?subject=<slug>: only universities that offer that subject (links from the subject pages)
    sort: one(sp.sort),
    page: Number.isInteger(page) && page > 0 ? page : 1,
  };
}

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  const content = await getPageContent("universities");
  const filtered = Object.keys(await searchParams).length > 0;
  return {
    title: text(content, "meta", "title", "Universities and colleges worldwide | Universta"),
    description: text(content, "meta", "description", "Browse universities and colleges by country and type."),
    alternates: { canonical: "/universities" },
    robots: filtered ? { index: false, follow: true } : undefined, // filter combinations are not separate pages for Google
  };
}

// /universities : search + filters on top, the most popular universities under them, then every published
// university as a card. The filtering itself happens in <UniversityBrowser> without reloading the page.
export default async function UniversitiesPage({ searchParams }: Props) {
  const query = parse(await searchParams); // a shared / bookmarked filtered address opens already filtered
  const [result, facets, cities, popular, countries, content, subjectFilter] = await Promise.all([
    getUniversities({ ...query, page_size: PAGE_SIZE }),
    getUniversityFilters(query.continent),
    getUniversityCities(query.country, query.continent),
    getUniversities({ sort: "popular", page_size: 6 }),
    getCountries(),
    getPageContent("universities"), // rows in Directus: page_key = "universities"
    query.subject ? getSubject(query.subject).catch(() => null) : Promise.resolve(null), // its name, for the "showing universities that offer ..." note
  ]);

  return (
    <main>
      <DetailHero
        crumbs={[{ label: text(content, "crumbs", "home", "Home"), href: "/" }, { label: text(content, "crumbs", "universities", "Universities") }]}
        tile={<WorldTile />}
        title={withHighlight(text(content, "hero", "title", "Find your {university}"))}
        lead={text(content, "hero", "intro", "Browse universities and colleges by country and type, then open a profile to see the details.")}
        facts={[
          { icon: Landmark, label: text(content, "facts", "universities_label", "Universities"), value: (facets?.total ?? result.total).toLocaleString("en-US") },
          { icon: Globe, label: text(content, "facts", "countries_label", "Countries"), value: String(facets?.countries.length ?? "-") },
          { icon: MapPin, label: text(content, "facts", "continents_label", "Continents"), value: String(facets?.continents.length ?? "-") },
        ]}
      />

      <div className="bands">
        <UniversityBrowser
          initial={{ query, result, facets, cities }}
          subjectName={subjectFilter?.name ?? query.subject ?? null}
          popular={popular.items}
          copy={{
            searchTitle: text(content, "search", "title", "Search and filter"),
            searchIntro: text(content, "search", "intro", "Search by name, then narrow the list by country and type. The results update as you go."),
            popularTitle: text(content, "popular", "title", "Most popular universities"),
            popularIntro: text(content, "popular", "intro", "Large, well-known universities that students look at first."),
            listTitle: text(content, "list", "title", "All universities"),
            filteredTitle: text(content, "list", "filtered_title", "Search results"),
            empty: text(content, "list", "empty", "Universities will appear here soon."),
            emptyFiltered: text(content, "list", "empty_filtered", "No universities match these filters. Try a different word or clear the filters."),
          }}
        />

        <div className="band" id="from-your-country">
          <div className="shell">
            <div className="detail-main">
              <BandSection
                id="home"
                title={text(content, "international", "section_title", "Universities open to students from your country")}
                intro={text(content, "international", "section_intro", "Choose your home country to see universities abroad that welcome international students. The list changes right here.")}
                viewAll={false}
              >
                <InternationalUniversities
                  countries={countries.map((c) => ({ name: c.name, slug: c.slug, code: c.country_code }))}
                  copy={{
                    placeholder: text(content, "international", "placeholder", "Search your home country"),
                    title: text(content, "international", "title", "Universities for students from {country}"),
                    intro: text(content, "international", "intro", "Universities in other countries that report international students, largest international community first."),
                    prompt: text(content, "international", "prompt", "Pick your home country above to see universities for you."),
                    empty: text(content, "international", "empty", "No universities with international students found yet."),
                    more: text(content, "international", "more", "Show more universities"),
                  }}
                />
              </BandSection>
            </div>
          </div>
        </div>
      </div>

      <LeadBand about="universities" />
    </main>
  );
}

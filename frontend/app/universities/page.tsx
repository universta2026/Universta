import type { Metadata } from "next";
import Link from "next/link";
import { Globe, Landmark, MapPin } from "lucide-react";
import { UniversityListCard } from "@/components/UniversityCards";
import InternationalUniversities from "@/components/InternationalUniversities";
import UniversityFilters from "@/components/UniversityFilters";
import { DetailHero, LeadBand, SecHead, withHighlight } from "@/components/ui";
import { WorldTile } from "@/components/PlaceTile";
import { getCountries, getPageContent, getUniversities, getUniversityCities, getUniversityFilters, getSubject, text, type UniversityQuery } from "@/lib/api";

type Props = { searchParams: Promise<Record<string, string | string[] | undefined>> };

const PAGE_SIZE = 24;
const SORTS: [string, string][] = [
  ["popular", "Most popular"],
  ["name", "Name A-Z"],
  ["students", "Most students"],
  ["founded", "Oldest first"],
];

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
    subject: one(sp.subject),
    sort: one(sp.sort),
    page: Number.isInteger(page) && page > 0 ? page : 1,
  };
}

// Link to another page / sort of the same filtered list.
function href(query: UniversityQuery, patch: UniversityQuery) {
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries({ ...query, ...patch })) {
    if (v === undefined || v === "" || (k === "page" && v === 1) || (k === "sort" && v === "popular")) continue;
    params.set(k, String(v));
  }
  const qs = params.toString();
  return qs ? `/universities?${qs}` : "/universities";
}

export async function generateMetadata({ searchParams }: Props): Promise<Metadata> {
  const content = await getPageContent("universities");
  const filtered = Object.keys(await searchParams).length > 0;
  return {
    title: text(content, "meta", "title", "Universities and colleges worldwide | Universta"),
    description: text(content, "meta", "description", "Browse universities and colleges by country, city and type."),
    alternates: { canonical: "/universities" },
    robots: filtered ? { index: false, follow: true } : undefined, // filter combinations are not separate pages for Google
  };
}

// /universities : every published university of the dataset as a card, with search, filters and pages.
export default async function UniversitiesPage({ searchParams }: Props) {
  const query = parse(await searchParams);
  const filtered = Boolean(query.q || query.continent || query.country || query.city || query.type || query.ownership || query.subject);
  const showPopular = !filtered && query.page === 1 && !query.sort; // the "most popular" row is for the plain list only
  const [result, facets, cities, popular, countries, content, subjectFilter] = await Promise.all([
    getUniversities({ ...query, page_size: PAGE_SIZE }),
    getUniversityFilters(query.continent),
    getUniversityCities(query.country, query.continent),
    showPopular ? getUniversities({ sort: "popular", page_size: 6 }) : Promise.resolve(null),
    getCountries(),
    getPageContent("universities"), // rows in Directus: page_key = "universities"
    query.subject ? getSubject(query.subject).catch(() => null) : Promise.resolve(null), // ?subject=<slug>: shown as a filter note
  ]);

  const { items, total, page, pages } = result;
  const first = total === 0 ? 0 : (page - 1) * PAGE_SIZE + 1;

  return (
    <main>
      <DetailHero
        crumbs={[{ label: text(content, "crumbs", "home", "Home"), href: "/" }, { label: text(content, "crumbs", "universities", "Universities") }]}
        tile={<WorldTile />}
        title={withHighlight(text(content, "hero", "title", "Find your {university}"))}
        lead={text(content, "hero", "intro", "Browse universities and colleges by country, city and type, then open a profile to see the details.")}
        facts={[
          { icon: Landmark, label: text(content, "facts", "universities_label", "Universities"), value: (facets?.total ?? total).toLocaleString("en-US") },
          { icon: Globe, label: text(content, "facts", "countries_label", "Countries"), value: String(facets?.countries.length ?? "-") },
          { icon: MapPin, label: text(content, "facts", "continents_label", "Continents"), value: String(facets?.continents.length ?? "-") },
        ]}
      />

      {popular && popular.items.length > 0 && (
        <section className="section bg-cloud">
          <div className="shell">
            <SecHead
              eyebrow={text(content, "popular", "eyebrow", "Most popular")}
              title={text(content, "popular", "title", "Most popular universities")}
              intro={text(content, "popular", "intro", "Large, well-known universities that students look at first.")}
            />
            <div className="grid g-3">
              {popular.items.map((u) => (
                <UniversityListCard key={u.id} u={u} />
              ))}
            </div>
          </div>
        </section>
      )}

      <section className="section" id="all-universities">
        <div className="shell">
          <SecHead eyebrow={text(content, "list", "eyebrow", "All universities")} title={text(content, "list", "title", "Search and filter")} />
          {query.subject && (
            <p className="small" style={{ marginBottom: 16 }}>
              Showing universities that offer <strong>{subjectFilter?.name ?? query.subject}</strong>.{" "}
              <Link href={href({ ...query, subject: undefined }, { page: 1 })}>Show all universities</Link>
            </p>
          )}
          <UniversityFilters facets={facets} current={query} cities={cities} />

          <div className="uni-results-head">
            <p className="muted">
              {total === 0
                ? "No universities found"
                : `Showing ${first.toLocaleString("en-US")}-${Math.min(page * PAGE_SIZE, total).toLocaleString("en-US")} of ${total.toLocaleString("en-US")} universities`}
            </p>
            <p className="small">
              Sort:{" "}
              {SORTS.map(([key, label], i) => (
                <span key={key}>
                  {i > 0 && " · "}
                  {(query.sort ?? "popular") === key ? <strong>{label}</strong> : <Link href={href(query, { sort: key, page: 1 })}>{label}</Link>}
                </span>
              ))}
            </p>
          </div>

          {items.length > 0 ? (
            <div className="grid g-3">
              {items.map((u) => (
                <UniversityListCard key={u.id} u={u} />
              ))}
            </div>
          ) : (
            <div className="empty">
              <p>
                {filtered
                  ? text(content, "list", "empty_filtered", "No universities match these filters. Try a different word or clear the filters.")
                  : text(content, "list", "empty", "Universities will appear here soon.")}
              </p>
              {filtered && (
                <Link className="btn btn-outline btn-sm" href="/universities">
                  Clear filters
                </Link>
              )}
            </div>
          )}

          {pages > 1 && <Pager query={query} page={page} pages={pages} />}
        </div>
      </section>

      <section className="section bg-cloud" id="from-your-country">
        <div className="shell">
          <SecHead
            eyebrow={text(content, "international", "eyebrow", "International students")}
            title={withHighlight(text(content, "international", "section_title", "Universities open to students from {your country}"))}
            intro={text(content, "international", "section_intro", "Choose your home country to see universities abroad that welcome international students. The list changes right here.")}
          />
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
        </div>
      </section>

      <LeadBand about="universities" />
    </main>
  );
}

function Pager({ query, page, pages }: { query: UniversityQuery; page: number; pages: number }) {
  // 1 ... 4 5 [6] 7 8 ... 40
  const nums = new Set([1, pages, page - 2, page - 1, page, page + 1, page + 2].filter((n) => n >= 1 && n <= pages));
  const sorted = [...nums].sort((a, b) => a - b);
  return (
    <nav className="pager" aria-label="Pages">
      {page > 1 && <Link href={href(query, { page: page - 1 })} rel="prev">Previous</Link>}
      {sorted.map((n, i) => (
        <span key={n} style={{ display: "contents" }}>
          {i > 0 && n - sorted[i - 1] > 1 && <span className="is-gap">…</span>}
          {n === page ? <span aria-current="page">{n}</span> : <Link href={href(query, { page: n })}>{n}</Link>}
        </span>
      ))}
      {page < pages && <Link href={href(query, { page: page + 1 })} rel="next">Next</Link>}
    </nav>
  );
}

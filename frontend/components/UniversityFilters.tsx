import Link from "next/link";
import { Search } from "lucide-react";
import type { FacetCount, UniversityFacets, UniversityQuery } from "@/lib/api";

// Filter bar of /universities. A plain GET form: no JavaScript needed, the URL holds the filters
// (so a filtered list can be shared and Google can index it), and the page re-renders on the server.
export default function UniversityFilters({
  facets,
  current,
  cities = [],
}: {
  facets: UniversityFacets | null;
  current: UniversityQuery;
  cities?: FacetCount[]; // suggestions for the city box (cities of the chosen country / continent)
}) {
  const has = Boolean(current.q || current.continent || current.country || current.city || current.type || current.ownership);
  return (
    <form className="uni-filters" method="get" action="/universities" role="search">
      {current.subject && <input type="hidden" name="subject" value={current.subject} />}
      <div className="field">
        <label htmlFor="uf-q">Search</label>
        <div className="input-icon">
          <Search className="ico" aria-hidden />
          <input id="uf-q" className="input" type="search" name="q" defaultValue={current.q ?? ""} placeholder="University, acronym or city" />
        </div>
      </div>

      <Select id="uf-continent" name="continent" label="Continent" value={current.continent} all="All continents" options={facets?.continents} />
      <Select id="uf-country" name="country" label="Country" value={current.country} all="All countries" options={facets?.countries} />
      <div className="field">
        <label htmlFor="uf-city">City</label>
        <input id="uf-city" className="input" type="text" name="city" list="uf-cities" defaultValue={current.city ?? ""} placeholder="Any city" autoComplete="off" />
        <datalist id="uf-cities">
          {cities.map((c) => (
            <option key={c.value} value={c.value} />
          ))}
        </datalist>
      </div>
      <Select id="uf-type" name="type" label="Type" value={current.type} all="All types" options={facets?.types} />
      <Select id="uf-ownership" name="ownership" label="Public / private" value={current.ownership} all="Any" options={facets?.ownerships} />

      <div className="uni-filters-actions">
        <button className="btn btn-primary" type="submit">
          Search
        </button>
        {has && (
          <Link className="link" href="/universities">
            Clear
          </Link>
        )}
      </div>
    </form>
  );
}

function Select({
  id,
  name,
  label,
  value,
  all,
  options = [],
}: {
  id: string;
  name: string;
  label: string;
  value?: string;
  all: string;
  options?: { value: string; label: string; count: number }[];
}) {
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <select id={id} className="select" name={name} defaultValue={value ?? ""}>
        <option value="">{all}</option>
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label} ({o.count.toLocaleString("en-US")})
          </option>
        ))}
      </select>
    </div>
  );
}

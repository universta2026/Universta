import Link from "next/link";
import { Building2, Compass, Globe, MapPin } from "lucide-react";
import type { ReactNode } from "react";
import { Flag } from "@/components/shared/Flag";
import type { University } from "@/lib/api";

type Step = { key: string; label: string; value: ReactNode; icon: ReactNode };

// "Where it is" as a route: Continent -> Country -> Region -> City -> the university (the destination pin).
// Steps with no data are skipped, so the route is always connected with no gaps. The map is looked up by name and place.
export default function LocationRoadmap({ u }: { u: University }) {
  const flag = u.country_code.length === 2 ? u.country_code : null;
  const countryHref = u.country_slug ? `/study-abroad/${u.country_slug}` : null;
  const listCountry = `/universities?country=${u.country_slug ?? u.country_code}`;

  const steps: Step[] = [
    u.continent && { key: "continent", label: "Continent", value: u.continent, icon: <Globe className="ico" aria-hidden /> },
    {
      key: "country",
      label: "Country",
      value: countryHref ? <Link href={countryHref}>{u.country_name}</Link> : u.country_name,
      icon: flag ? <Flag code={flag} w={22} h={16} /> : <Globe className="ico" aria-hidden />,
    },
    u.region && u.region !== u.city && { key: "region", label: "Region / state", value: u.region, icon: <Compass className="ico" aria-hidden /> },
    u.city && { key: "city", label: "City", value: u.city, icon: <Building2 className="ico" aria-hidden /> },
    { key: "uni", label: "You are here", value: u.name, icon: <MapPin className="ico" aria-hidden /> },
  ].filter(Boolean) as Step[];

  return (
    <div className="roadmap-card">
      <ol className="roadmap" aria-label={`Where ${u.name} is`}>
        {steps.map((s, i) => (
          <li key={s.key} className={i === steps.length - 1 ? "is-dest" : undefined}>
            <span className="roadmap-dot">{s.icon}</span>
            <span className="roadmap-k">{s.label}</span>
            <span className="roadmap-v">{s.value}</span>
          </li>
        ))}
        {u.other_campus_cities && (
          <li className="roadmap-more">
            <span className="roadmap-k">Other campuses</span>
            <span className="roadmap-v roadmap-chips">
              {u.other_campus_cities
                .split(/[,;]+/)
                .map((c) => c.trim())
                .filter(Boolean)
                .map((c) => (
                  <span className="tag tag-cloud" key={c}>
                    {c}
                  </span>
                ))}
            </span>
          </li>
        )}
      </ol>

      <div className="roadmap-side">
        {/* Map found by name and place (no coordinates in the dataset yet); keyless Google Maps embed, loaded only when scrolled to. */}
        <div className="roadmap-map" style={{ padding: 0, overflow: "hidden" }}>
          <iframe
            title={`Map: ${u.name}`}
            src={`https://www.google.com/maps?q=${encodeURIComponent([u.name, u.city, u.country_name].filter(Boolean).join(", "))}&output=embed`}
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
            style={{ border: 0, width: "100%", height: "100%", minHeight: 220, display: "block" }}
          />
        </div>
        <div className="roadmap-links">
          <Link className="btn btn-outline btn-sm" href={listCountry}>
            More universities in {u.country_name}
          </Link>
          {u.city && (
            <Link className="btn btn-outline btn-sm" href={`${listCountry}&city=${encodeURIComponent(u.city)}`}>
              All universities in {u.city}
            </Link>
          )}
        </div>
      </div>
    </div>
  );
}

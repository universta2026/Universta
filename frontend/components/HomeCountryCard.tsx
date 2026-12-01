"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Globe } from "lucide-react";
import { fill, HOME_STORAGE_KEY, internationalHref } from "@/lib/eligibility";
import { Flag } from "./Flag";
import { withHighlight } from "./ui";

export type HomeCardCopy = {
  title: string; // "Study {field} from {country}"
  titleGeneric: string; // "Study {field} as an international student"
  text: string; // "... {country} ..."
  textGeneric: string;
  link: string;
};

// "Study engineering from India" block above the enquiry form on subject, specialization and level pages.
// The home country is the one the visitor chose on the international-student page (kept in this browser only).
// Until they choose, it links to the generic "international student" page. All text and countries come from the API.
export default function HomeCountryCard({
  copy,
  field,
  subject,
  spec,
  level,
  destination,
  countries,
  variant = "card",
}: {
  variant?: "card" | "banner"; // "card" = sidebar box, "banner" = wide strip inside the page content
  copy: HomeCardCopy;
  field: string; // e.g. "Engineering"
  subject: string; // subject slug
  spec?: string;
  level?: string;
  destination?: string; // country-scoped pages: link to /study-abroad/<destination>/<subject>/.../international-students/<home>
  countries: { name: string; slug: string; code?: string | null }[]; // published countries from the API
}) {
  const [home, setHome] = useState<{ slug: string; name: string; code?: string | null } | null>(null);

  useEffect(() => {
    try {
      const v = JSON.parse(localStorage.getItem(HOME_STORAGE_KEY) ?? "null");
      const match = countries.find((c) => c.slug === v?.slug); // only trust a country the API still knows
      if (match) setHome({ slug: match.slug, name: match.name, code: match.code });
    } catch {
      /* storage blocked: show the generic version */
    }
  }, [countries]);

  const title = home ? fill(copy.title, { field, country: `{${home.name}}` }) : fill(copy.titleGeneric, { field });
  const text = home ? fill(copy.text, { field, country: home.name }) : fill(copy.textGeneric, { field });

  const href = internationalHref({ subject, from: home?.slug, spec, level, destination });

  if (variant === "banner") {
    return (
      <div className="home-banner">
        <span className="ico-tile home-banner-ico">
          {home?.code ? <Flag code={home.code} w={28} h={20} /> : <Globe className="ico" aria-hidden />}
        </span>
        <div className="home-banner-text">
          <h3 className="t-h4">{withHighlight(title)}</h3>
          <p className="muted small mt-2">{text}</p>
        </div>
        <Link className="btn btn-primary home-banner-btn" href={href}>
          {copy.link}
          <ArrowRight className="ico" aria-hidden />
        </Link>
      </div>
    );
  }

  return (
    <div className="card home-card">
      <span className="ico-tile">
        {home?.code ? <Flag code={home.code} w={28} h={20} /> : <Globe className="ico" aria-hidden />}
      </span>
      <h3 className="t-h4 mt-4">{withHighlight(title)}</h3>
      <p className="muted small mt-2">{text}</p>
      <Link className="link-arrow mt-4" href={href}>
        {copy.link}
        <ArrowRight className="ico" aria-hidden />
      </Link>
    </div>
  );
}

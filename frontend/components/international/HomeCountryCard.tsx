"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowRight, Globe } from "lucide-react";
import { fill, internationalHref } from "@/lib/eligibility";
import HomeCountryPicker from "./HomeCountryPicker";
import { HOME_COUNTRY_SLUG } from "@/components/shared/site-config";
import { Flag } from "@/components/shared/Flag";
import { withHighlight } from "@/components/shared/highlight";

export type HomeCardCopy = {
  title: string; // "Study {field} from {country}"
  titleGeneric: string; // "Study {field} as an international student"
  text: string; // "... {country} ..."
  textGeneric: string;
  link: string;
};

// "Study engineering from India" block above the enquiry form on subject, specialization and level pages.
// The home country is India until the visitor picks another one under the banner (automatic detection comes later).
// "Check my eligibility" opens that country's international-student page. All text and countries come from the API.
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
  // The home country of this banner is the site default (India) until the visitor picks another one below it.
  // It is deliberately NOT read from the choice made on the international-student pages: automatic detection
  // (from the visitor's location) will replace the default later. The pick below is kept in this page only.
  const fallback = countries.find((c) => c.slug === HOME_COUNTRY_SLUG) ?? null;
  const [picked, setPicked] = useState<{ slug: string; name: string; code?: string | null } | null>(null);

  // On a country page the visitor cannot study "in India from India": show the generic version there.
  const chosen = picked ?? fallback;
  const home = chosen && chosen.slug !== destination ? chosen : null;

  const title = home ? fill(copy.title, { field, country: `{${home.name}}` }) : fill(copy.titleGeneric, { field });
  const text = home ? fill(copy.text, { field, country: home.name }) : fill(copy.textGeneric, { field });

  // "Check my eligibility" opens the international-student page for the country chosen here.
  const href = internationalHref({ subject, from: home?.slug, spec, level, destination });

  // Temporary chooser under the banner (until location detection exists).
  const chooser = (
    <div className="home-banner-pick" style={{ marginTop: 12, maxWidth: 420 }}>
      <p className="muted small" style={{ marginBottom: 6 }}>Not from {home?.name ?? "there"}? Choose your home country</p>
      <HomeCountryPicker
        remember={false}
        placeholder="Search your home country"
        focus={field}
        current={home?.slug}
        countries={countries.filter((c) => c.slug !== destination)}
        onSelect={setPicked}
      />
    </div>
  );

  if (variant === "banner") {
    return (
      <>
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
        {chooser}
      </>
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
      {chooser}
    </div>
  );
}

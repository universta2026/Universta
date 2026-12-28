import type { ReactNode } from "react";
import Link from "next/link";
import { ArrowRight, Briefcase, Clock, Wallet, Banknote } from "lucide-react";
import { FactGrid, Panel } from "@/components/shared/CoursePanels";
import { Note } from "@/components/shared/ui";
import { getVisaGuide, getVisaPair, inRupees, isFreeMovement } from "@/lib/visa";

type Place = { slug: string; name: string; country_code: string | null };

// The student visa of a country in short, for every page that is not a visa page: same data as /visa/<country>[/<home>]
// (visa_guides / visa_pairs) and a link to it, so the figures are kept in one place. A field without data is left out.
// `heading` = a title above the boxes, where the page section has no title of its own.
// `fallback` = the country's older visa text, shown only when the country has no visa guide.
export default async function VisaSummary({ country, home, heading, fallback }: { country: Place; home?: Place; heading?: string; fallback: ReactNode }) {
  const [g, p] = await Promise.all([getVisaGuide(country.slug), home ? getVisaPair(country.slug, home.slug) : null]);
  if (!g) return fallback;

  if (home && isFreeMovement(country.country_code, home.country_code))
    return (
      <Note>
        Citizens of {home.name} do not need a student visa to study in {country.name} (EU, EEA and Swiss free movement). You may have to register your stay after you arrive. If you hold another passport, see the{" "}
        <Link href={`/visa/${country.slug}`}>{country.name} student visa guide</Link>.
      </Note>
    );

  const rs = (x?: string) => inRupees(x, p?.currency === "INR" || home?.slug === "india");
  const inOwn = (x?: string) => x && `${rs(x)} in ${country.name}'s currency`;
  const facts = [
    { icon: Banknote, label: "Visa fee", main: rs(p?.fee_home ?? g.fee?.amount), note: p?.fee_home ? inOwn(g.fee?.amount) : rs(g.fee?.note) },
    { icon: Wallet, label: "Funds to show", main: rs(p?.funds_home ?? g.funds?.amount), note: p?.funds_home ? inOwn(g.funds?.amount) : rs(g.funds?.note) },
    { icon: Clock, label: "Processing time", main: g.processing?.range, note: p?.processing_home ? undefined : g.processing?.note },
    { icon: Briefcase, label: "Work while studying", main: g.work?.hours, note: g.work?.note },
  ].filter((f) => f.main);
  const extra = p?.extra_documents ?? [];

  return (
    <>
      {heading && <h3 className="card-title course-block-title">{heading}</h3>}
      {g.visa_name && (
        <p className="mb-4">
          Visa type: <strong>{g.visa_name}</strong>
          {g.code && ` (${g.code})`}
        </p>
      )}
      <FactGrid
        items={facts.map((f) => ({
          icon: f.icon,
          label: f.label,
          value: (
            <>
              {f.main}
              {f.note && <span className="muted small" style={{ display: "block", fontWeight: 400, marginTop: 4 }}>{f.note}</span>}
            </>
          ),
        }))}
      />
      {home && (p?.apply_route || p?.processing_home || extra.length > 0) && (
        <div className="mt-4">
          <Panel>
            <h3 className="card-title">Applying from {home.name}</h3>
            {p?.apply_route && <p className="mt-2">{p.apply_route}</p>}
            {p?.processing_home && <p className="mt-2">{p.processing_home}</p>}
            {extra.length > 0 && (
              <ul className="mt-2">
                {extra.map((d) => (
                  <li key={d.document}>
                    <strong>{d.document}</strong>
                    {d.note && `: ${rs(d.note)}`}
                  </li>
                ))}
              </ul>
            )}
          </Panel>
        </div>
      )}
      <p className="caption mt-4">
        {!home && isFreeMovement(country.country_code, country.country_code) && "EU, EEA and Swiss citizens do not need a student visa here. "}
        {!(p?.last_verified ?? g.last_verified) && "Indicative figures from public sources, not yet checked against the official authority. "}
        Rules and fees change often: confirm on the official immigration site before you apply.
      </p>
      <Link className="btn-flow mt-4" href={`/visa/${country.slug}${home ? `/${home.slug}` : ""}`}>
        Full {country.name} visa guide{home ? ` for students from ${home.name}` : ""}
        <ArrowRight className="ico" aria-hidden />
      </Link>
    </>
  );
}

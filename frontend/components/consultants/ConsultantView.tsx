import Link from "next/link";
import { Award, Building2, CircleCheck, Compass, FileCheck, Globe, Landmark, MapPin, Phone, Plane } from "lucide-react";
import { CheckCards, Panel } from "@/components/shared/CoursePanels";
import { Flag } from "@/components/shared/Flag";
import SectionBands, { type BandItem } from "@/components/shared/SectionBands";
import SubNav from "@/components/shared/SubNav";
import UniversityWebsiteLink from "@/components/leads/UniversityWebsiteLink";
import { HELPLINE } from "@/components/shared/site-config";
import { DetailHero, Faq, LeadBand, NextStepsBand, Note, NotAvailable, withHighlight, withLeadOptions } from "@/components/shared/ui";
import { getCountries, getSubjects } from "@/lib/api";
import { placeHref, slug, type Consultant } from "@/lib/consultants";
import { codeForName } from "@/lib/flags";
import { safeHref } from "@/lib/url";

// /consultants/<slug> : one consultant. Only what the directory and consultant_details hold is stated; a details section with
// no data (services, partner universities, coaching, gallery) is hidden. Never call a listing verified or recommended.
export default async function ConsultantView({ c }: { c: Consultant }) {
  const [subjects, countries] = await Promise.all([getSubjects().catch(() => []), getCountries().catch(() => [])]);
  const lead = { subjects: subjects.map((s) => ({ name: s.name, specializations: s.specializations.map((x) => x.name) })) };
  const websiteLead = await withLeadOptions(lead);
  const [office] = c.offices;
  const place = [office.area, c.city, c.state].filter((x, i, a) => x && a.indexOf(x) === i).join(", ");
  const stateHref = placeHref({ state: slug(c.state) });
  const cityHref = placeHref({ state: slug(c.state), city: slug(c.city) });
  const services = c.services ?? [];
  const partners = c.partners ?? [];
  const coaching = c.coaching ?? [];
  const gallery = (c.gallery ?? []).map((u) => safeHref(u)).filter((u): u is string => Boolean(u));
  const source = safeHref(c.source_url);
  const checked = c.checked_on && new Date(c.checked_on).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });

  // The exact Google Maps listing when we have it, otherwise a search for the name and address.
  const cid = office.map.match(/[?&]cid=(\d+)/)?.[1];
  const query = encodeURIComponent(`${c.name}, ${office.address}`);
  const mapHref = office.map || `https://www.google.com/maps/search/?api=1&query=${query}`;
  const mapEmbed = `https://www.google.com/maps?${cid ? `cid=${cid}` : `q=${query}`}&output=embed`;

  const steps = [
    { label: "State", value: <Link href={stateHref}>{c.state}</Link>, Icon: Compass },
    ...(c.city !== c.state ? [{ label: "City", value: <Link href={cityHref}>{c.city}</Link>, Icon: Building2 }] : []),
    ...(office.area && office.area !== c.city ? [{ label: "Area", value: office.area, Icon: Landmark }] : []),
    { label: "Address", value: office.address, Icon: MapPin },
  ];

  const items: (BandItem & { tab: string; hidden?: boolean })[] = [
    {
      id: "about",
      tab: "About",
      title: `About ${c.name}`,
      children: (
        <>
          <Panel>
            {c.about && <p>{c.about}</p>}
            <p>
              {c.name} is listed as a study abroad consultant in {place}.{c.multi && " It also has branches in other places."}
              {c.destinations.length > 0 && ` We found ${c.destinations.length === 1 ? "one study destination" : `${c.destinations.length} study destinations`} named for it.`}
              {!c.focus && " We could not confirm that this office offers study abroad services, so ask before you visit."}
            </p>
            {(checked || source) && (
              <p className="caption">
                {checked && `Details checked on ${checked}.`}{" "}
                {source && (
                  <a href={source} target="_blank" rel="noopener noreferrer nofollow">
                    Source
                  </a>
                )}
              </p>
            )}
          </Panel>
          <div className="mt-6">
            <Note>We have not vetted or rated this consultant, and a listing is not a recommendation.</Note>
          </div>
        </>
      ),
    },
    {
      id: "countries",
      tab: "Countries",
      title: "Countries they cater to",
      intro: c.destinations.length > 0 ? "The countries we found named for this consultant. It may help with others too." : null,
      children:
        c.destinations.length > 0 ? (
          <div className="cons-tiles">
            {c.destinations.map((name) => {
              const country = countries.find((x) => x.name === name);
              const inside = (
                <>
                  <Flag code={country?.country_code ?? codeForName(name)} w={28} h={20} />
                  <strong>{name}</strong>
                </>
              );
              return country ? (
                <Link className="card cons-tile" href={`/study-abroad/${country.slug}`} key={name}>
                  {inside}
                </Link>
              ) : (
                <div className="card cons-tile" style={{ cursor: "default" }} key={name}>
                  {inside}
                </div>
              );
            })}
          </div>
        ) : (
          <NotAvailable />
        ),
    },
    // From consultant_details: each section shows only when it has data.
    { id: "services", tab: "Services", title: "Services they provide", children: <CheckCards items={services} />, hidden: services.length === 0 },
    {
      id: "partners",
      tab: "Partner universities",
      title: "Partner universities",
      intro: "Universities the consultant names publicly as partners. We have not confirmed these partnerships.",
      children: (
        <div className="cons-tiles">
          {partners.map((p) => (
            <div className="card cons-tile" style={{ cursor: "default" }} key={`${p.name}|${p.country}`}>
              <Flag code={p.country ? (countries.find((x) => x.name === p.country)?.country_code ?? codeForName(p.country)) : undefined} w={28} h={20} />
              <span>
                <strong>{p.name}</strong>
                {p.country && <span className="caption" style={{ display: "block" }}>{p.country}</span>}
              </span>
            </div>
          ))}
        </div>
      ),
      hidden: partners.length === 0,
    },
    { id: "coaching", tab: "Coaching", title: "Coaching they provide", children: <CheckCards items={coaching} />, hidden: coaching.length === 0 },
    {
      id: "gallery",
      tab: "Gallery",
      title: "Gallery",
      children: (
        <div className="cons-tiles">
          {gallery.map((src, i) => (
            // eslint-disable-next-line @next/next/no-img-element -- photos come from many hosts
            <img className="card cons-photo" src={src} alt={`${c.name}, photo ${i + 1}`} loading="lazy" key={src} />
          ))}
        </div>
      ),
      hidden: gallery.length === 0,
    },
    {
      id: "contact",
      tab: "Contact",
      title: "Contact and location",
      children: (
        <div className="roadmap-card">
          <ol className="roadmap" aria-label={`Where ${c.name} is`}>
            {steps.map(({ label, value, Icon }, i) => (
              <li key={label} className={i === steps.length - 1 ? "is-dest" : undefined}>
                <span className="roadmap-dot">
                  <Icon className="ico" aria-hidden />
                </span>
                <span className="roadmap-k">{label}</span>
                <span className="roadmap-v">{value}</span>
              </li>
            ))}
          </ol>
          <div className="roadmap-side">
            <div className="roadmap-map" style={{ padding: 0, overflow: "hidden" }}>
              <iframe
                title={`Map: ${c.name}`}
                src={mapEmbed}
                loading="lazy"
                referrerPolicy="no-referrer-when-downgrade"
                style={{ border: 0, width: "100%", height: "100%", minHeight: 260, display: "block" }}
              />
            </div>
            <div className="roadmap-links">
              <a className="btn btn-primary btn-sm" href={`tel:${HELPLINE.tel}`}>
                <Phone className="ico ico-sm" aria-hidden /> Universta: {HELPLINE.display}
              </a>
              {c.website && (
                <UniversityWebsiteLink
                  name={c.name}
                  url={c.website}
                  lead={websiteLead}
                  intro="Tell us a little about you, then we will take you to the consultant's website."
                  button={{
                    className: "btn btn-outline btn-sm",
                    children: (
                      <>
                        <Globe className="ico ico-sm" aria-hidden /> Visit website
                      </>
                    ),
                  }}
                />
              )}
              <a className="btn btn-outline btn-sm" href={mapHref} target="_blank" rel="noopener noreferrer">
                <MapPin className="ico ico-sm" aria-hidden /> View on map
              </a>
            </div>
          </div>
        </div>
      ),
    },
    {
      id: "faq",
      tab: "FAQ",
      title: "Frequently asked questions",
      children: (
        <Faq
          items={[
            { q: `Where is ${c.name}?`, a: `${office.address}. Offices can move, so check before you travel.` },
            {
              q: `Which countries does ${c.name} help with?`,
              a: c.destinations.length > 0 ? `We found these named for it: ${c.destinations.join(", ")}. Ask about any other country.` : "We did not find any countries named for it. Ask us and we will help you check.",
            },
            { q: `Does ${c.name} have other branches?`, a: c.multi ? "Yes, it has branches in other places too. Search its name on the consultants page to see the ones we list." : "We found only this office." },
            { q: `How do I contact ${c.name}?`, a: `Call Universta on ${HELPLINE.display} or send an enquiry, and we will help you with the next step.${c.website ? " You can also open the consultant's website from the contact section." : ""}` },
            { q: "What should I ask at the first meeting?", a: "Ask what is free and what is charged, which universities pay them a commission, and what is refunded if you are refused a place or a visa. Get the answers in writing." },
          ]}
        />
      ),
    },
  ];
  const shown = items.filter((s) => !s.hidden).map((s) => ({ ...s, viewAll: false as const }));

  return (
    <main>
      <DetailHero
        crumbs={[{ label: "Home", href: "/" }, { label: "Study abroad consultants", href: "/consultants" }, { label: c.state, href: stateHref }, { label: c.name }]}
        title={withHighlight(`${c.name}, {study abroad consultant} in {${c.city}}`)}
        lead={office.address}
        facts={[
          { icon: MapPin, label: "Location", value: [...new Set([office.area || c.city, c.city])].join(", ") },
          { icon: Globe, label: "Countries", value: c.destinations.length > 0 ? String(c.destinations.length) : <NotAvailable /> },
          { icon: Building2, label: "Branches", value: c.multi ? "Multiple branches" : "One office found" },
          { icon: CircleCheck, label: "Study abroad services", value: c.focus ? "Confirmed" : "Not confirmed" },
        ]}
      />
      <SubNav items={shown.map((s) => ({ id: s.id, label: s.tab }))} />
      <SectionBands items={shown} about="study abroad" />
      <NextStepsBand
        items={[
          { icon: Globe, title: "Study abroad", desc: "Compare countries", key: "study-abroad" },
          { icon: Plane, title: "Student visa", desc: "Documents, fees and steps", key: "student-visa" },
          { icon: FileCheck, title: "Pick your test", desc: "IELTS, TOEFL, PTE, GRE", key: "exams" },
          { icon: Award, title: "Scholarships", desc: "Funding for your studies", key: "scholarships" },
        ]}
      />
      <LeadBand about="studying" lead={lead} />
    </main>
  );
}

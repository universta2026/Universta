import type { Metadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import { ArrowUpRight, Building2, Calendar, GraduationCap, Users } from "lucide-react";
import { CountryTile } from "@/components/PlaceTile";
import { AsideLinks, Band, DetailHero, Kv, LeadBand, Note, Section, Source } from "@/components/ui";
import { getUniversity, type University } from "@/lib/api";

type Props = { params: Promise<{ slug: string }> };

const number = (n: number | null) => (n ? n.toLocaleString("en-US") : null);
const placeOf = (u: University) => [u.city, u.region && u.region !== u.city ? u.region : null, u.country_name].filter(Boolean).join(", ");

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const u = await getUniversity((await params).slug);
  if (!u) return { title: "University not found | Universta" };
  return {
    title: `${u.name}${u.city ? `, ${u.city}` : ""} - ${u.country_name} | Universta`,
    description: `${u.name} in ${placeOf(u)}.${u.institution_type ? ` ${u.institution_type}.` : ""} Location, type, students and official website.`,
    alternates: { canonical: `/universities/${u.slug}` },
  };
}

// /universities/<slug> : the page of one university.
export default async function UniversityPage({ params }: Props) {
  const u = await getUniversity((await params).slug);
  if (!u) notFound();

  const flag = u.country_code.length === 2 ? u.country_code : null;
  const details: [string, React.ReactNode][] = (
    [
      ["Full name", u.name],
      ["Name in local language", u.name_local],
      ["Also known as", u.acronym],
      ["Type", u.institution_type],
      ["Category / level", u.official_category],
      ["Public / private", u.ownership],
      ["Founded", u.founded_year],
    ] as [string, React.ReactNode][]
  ).filter(([, v]) => v);

  const where: [string, React.ReactNode][] = (
    [
      ["Country", u.country_slug ? <Link key="c" href={`/study-abroad/${u.country_slug}`}>{u.country_name}</Link> : u.country_name],
      ["Continent", u.continent],
      ["Main city", u.city],
      ["Region / state", u.region],
      ["Other campus cities", u.other_campus_cities],
    ] as [string, React.ReactNode][]
  ).filter(([, v]) => v);

  const students: [string, React.ReactNode][] = (
    [
      ["Total students", number(u.total_students)],
      ["International students", number(u.international_students)],
      ["International students note", u.international_students_status],
    ] as [string, React.ReactNode][]
  ).filter(([, v]) => v);

  const ids: [string, React.ReactNode][] = (
    [
      ["ROR", u.ror_id ? <a key="r" href={`https://ror.org/${u.ror_id.replace(/^https?:\/\/ror\.org\//, "")}`} target="_blank" rel="noopener noreferrer">{u.ror_id}</a> : null],
      ["Wikidata", u.wikidata_id ? <a key="w" href={`https://www.wikidata.org/wiki/${encodeURIComponent(u.wikidata_id)}`} target="_blank" rel="noopener noreferrer">{u.wikidata_id}</a> : null],
      ["Official register ID", u.official_register_id],
    ] as [string, React.ReactNode][]
  ).filter(([, v]) => v);

  // Structured data for Google. "<" is escaped so the text can never close the script tag.
  const jsonLd = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "CollegeOrUniversity",
    name: u.name,
    ...(u.acronym && { alternateName: u.acronym }),
    ...(u.website && { url: u.website }),
    ...(u.founded_year && { foundingDate: String(u.founded_year) }),
    address: { "@type": "PostalAddress", ...(u.city && { addressLocality: u.city }), ...(u.region && { addressRegion: u.region }), addressCountry: u.country_name },
  }).replace(/</g, "\u003c");

  return (
    <main>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: jsonLd }} />
      <DetailHero
        crumbs={[
          { label: "Home", href: "/" },
          { label: "Universities", href: "/universities" },
          { label: u.name },
        ]}
        tile={<CountryTile code={flag} />}
        title={u.name}
        lead={placeOf(u)}
        destination={u.country_slug ? u.country_name : undefined}
        facts={[
          { icon: Building2, label: "Type", value: u.institution_type ?? "-" },
          { icon: Calendar, label: "Founded", value: u.founded_year ?? "-" },
          { icon: Users, label: "Students", value: number(u.total_students) ?? "-" },
          { icon: GraduationCap, label: "International", value: number(u.international_students) ?? "-" },
        ]}
      />

      <div className="bands">
        <Band>
          <Section id="overview" title="About this university">
            {u.needs_verification && (
              <Note>Some details of this university are still being verified. Check the official website before you apply.</Note>
            )}
            <Kv rows={details} />
            {u.website && (
              <p className="mt-6">
                <a className="btn btn-primary" href={u.website} target="_blank" rel="noopener noreferrer">
                  Visit official website
                  <ArrowUpRight className="ico" aria-hidden />
                </a>
              </p>
            )}
          </Section>
        </Band>

        <Band>
          <Section id="location" title="Where it is">
            <Kv rows={where} />
            <p className="mt-6">
              <Link className="link-arrow" href={`/universities?${u.country_slug ? `country=${u.country_slug}` : `country=${u.country_code}`}`}>
                More universities in {u.country_name}
              </Link>
            </p>
          </Section>
        </Band>

        {students.length > 0 && (
          <Band>
            <Section id="students" title="Students">
              <Kv rows={students} />
            </Section>
          </Band>
        )}

        {(ids.length > 0 || u.sources) && (
          <Band>
            <Section id="sources" title="Data and sources">
              {ids.length > 0 && <Kv rows={ids} />}
              {u.sources && <Source>Source: {u.sources}</Source>}
            </Section>
          </Band>
        )}

        <Band>
          <AsideLinks
            title="Keep exploring"
            links={[
              { label: "All universities", href: "/universities" },
              ...(u.country_slug ? [{ label: `Study in ${u.country_name}`, href: `/study-abroad/${u.country_slug}` }] : []),
              { label: "Browse subjects", href: "/subjects" },
            ]}
          />
        </Band>
      </div>

      <LeadBand about={u.name} />
    </main>
  );
}

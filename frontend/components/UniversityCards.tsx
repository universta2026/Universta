import Link from "next/link";
import { ArrowUpRight, BookOpen, Calendar, GraduationCap, MapPin, Trophy, Users, Wallet } from "lucide-react";
import { Flag } from "./Flag";
import Ph from "./Ph";
import type { SectionItem, UniversityCard } from "@/lib/api";

// University cards for a country (shown on the study-abroad pages).
// There is no universities table yet: today a university is a country_sections row (title, subtitle, url) where the
// subtitle reads "<main campus> - <rank>", e.g. "Oxford - QS 2027: 4th". `toUniversity` splits it. When the backend
// gets real fields (logo, other campuses, courses link) pass them in and they replace the fallbacks below.
export type University = {
  id: string;
  name: string;
  logo?: string | null; // image URL; a monogram of the initials is shown when missing
  mainCampus?: string | null;
  otherCampuses?: string[];
  rank?: string | null;
  url?: string | null; // official site
  coursesUrl?: string | null; // falls back to the official site
};

export function toUniversity(it: SectionItem): University {
  const [campus, ...rest] = (it.subtitle ?? "").split(" - ");
  const rank = rest.join(" - ").trim();
  return { id: it.id, name: it.title, mainCampus: rank ? campus.trim() : null, rank: rank || (it.subtitle ?? null), url: it.url };
}

const initials = (name: string) =>
  name
    .replace(/\b(the|of|and|university|college)\b/gi, " ")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join("") || name.slice(0, 2).toUpperCase();

export default function UniversityCards({
  items,
  country,
  countryCode,
  viewUniversity = "View university",
  viewCourses = "View courses",
}: {
  items: University[];
  country: string;
  countryCode?: string | null;
  viewUniversity?: string;
  viewCourses?: string;
}) {
  return (
    <div className="grid g-2">
      {items.map((u) => {
        const external = u.url?.startsWith("http");
        const coursesHref = u.coursesUrl ?? u.url ?? undefined;
        return (
          <article className="card uni-card" key={u.id}>
            <div className="uni-top">
              <span className="uni-logo" aria-hidden={!u.logo}>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                {u.logo ? <img src={u.logo} alt={`${u.name} logo`} /> : initials(u.name)}
              </span>
              <div className="uni-id">
                <h3 className="card-title">{u.name}</h3>
                <p className="uni-country">
                  <Flag code={countryCode} w={18} h={13} />
                  {country}
                </p>
              </div>
              {u.url && (
                <a className="uni-view" href={u.url} {...(external ? { target: "_blank", rel: "noopener noreferrer" } : {})}>
                  {viewUniversity}
                  <ArrowUpRight className="ico" aria-hidden />
                </a>
              )}
            </div>

            {(u.mainCampus || (u.otherCampuses?.length ?? 0) > 0) && (
              <div className="uni-campus">
                <MapPin className="ico" aria-hidden />
                <div>
                  {u.mainCampus && (
                    <p>
                      <span className="uni-k">Main campus</span> {u.mainCampus}
                    </p>
                  )}
                  {(u.otherCampuses?.length ?? 0) > 0 && (
                    <p>
                      <span className="uni-k">Other campuses</span> {u.otherCampuses!.join(", ")}
                    </p>
                  )}
                </div>
              </div>
            )}

            <div className="uni-foot">
              {u.rank ? (
                <span className="tag tag-blue uni-rank">
                  <Trophy className="ico" aria-hidden />
                  {u.rank}
                </span>
              ) : (
                <span />
              )}
              {coursesHref && (
                <a className="btn btn-outline btn-sm" href={coursesHref} {...(coursesHref.startsWith("http") ? { target: "_blank", rel: "noopener noreferrer" } : {})}>
                  <BookOpen className="ico" aria-hidden />
                  {viewCourses}
                </a>
              )}
            </div>
          </article>
        );
      })}
    </div>
  );
}

const number = (n: number) => n.toLocaleString("en-US");

// Card of the /universities directory: one university of the dataset, linking to its own page.
export function UniversityListCard({ u }: { u: UniversityCard }) {
  const place = [u.city, u.region && u.region !== u.city ? u.region : null].filter(Boolean).join(", ");
  const href = `/universities/${u.slug}`;
  return (
    <article className="card uni-card">
      <div className="uni-top">
        <span className="uni-logo" aria-hidden>
          {initials(u.name)}
        </span>
        <div className="uni-id">
          <h3 className="card-title">
            <Link href={href}>{u.name}</Link>
          </h3>
          <p className="uni-country">
            <Flag code={u.country_code.length === 2 ? u.country_code : null} w={18} h={13} />
            {u.country_name}
          </p>
        </div>
      </div>

      {place && (
        <div className="uni-campus">
          <MapPin className="ico" aria-hidden />
          <p>{place}</p>
        </div>
      )}

      <div className="uni-tags">
        {u.institution_type && <span className="tag tag-cloud">{u.institution_type}</span>}
        {u.ownership && <span className="tag tag-blue">{u.ownership}</span>}
      </div>

      <dl className="uni-stats">
          {u.total_students ? (
            <div>
              <dt>
                <Users className="ico" aria-hidden /> Students
              </dt>
              <dd>{number(u.total_students)}</dd>
            </div>
          ) : null}
          {u.international_students ? (
            <div>
              <dt>
                <GraduationCap className="ico" aria-hidden /> International
              </dt>
              <dd>{number(u.international_students)}</dd>
            </div>
          ) : null}
          {u.founded_year ? (
            <div>
              <dt>
                <Calendar className="ico" aria-hidden /> Founded
              </dt>
              <dd>{u.founded_year}</dd>
            </div>
          ) : null}
          {/* Not in the dataset yet: placeholders until ranking, fee and course data are added (see DUMMY_DATA_LOG.md). */}
          <div>
            <dt>
              <Trophy className="ico" aria-hidden /> Ranking
            </dt>
            <dd>
              <Ph>RANK</Ph>
            </dd>
          </div>
          <div>
            <dt>
              <Wallet className="ico" aria-hidden /> Tuition / year
            </dt>
            <dd>
              <Ph>FEE</Ph>
            </dd>
          </div>
          <div>
            <dt>
              <BookOpen className="ico" aria-hidden /> Courses
            </dt>
            <dd>
              <Ph>N</Ph>
            </dd>
          </div>
      </dl>

      <div className="uni-foot">
        {u.website ? (
          <a className="uni-view" href={u.website} target="_blank" rel="noopener noreferrer">
            Website
            <ArrowUpRight className="ico" aria-hidden />
          </a>
        ) : (
          <span />
        )}
        <Link className="btn btn-outline btn-sm" href={href}>
          View university
        </Link>
      </div>
    </article>
  );
}

"use client";

import { useEffect, useRef, useState, useTransition } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, Building2, LocateFixed, MapPin, Phone, Search } from "lucide-react";
import { findNearby, searchName } from "@/app/consultants/actions";
import { placeHref, placeNames, type Consultant, type ConsultantQuery, type ConsultantSearch, type NameSearch, type Nearby, type Option } from "@/lib/consultants";
import { Flag } from "@/components/shared/Flag";
import { HELPLINE } from "@/components/shared/site-config";
import { initials } from "@/components/universities/UniversityCards";
import { Pager } from "@/components/universities/UniversityBrowser";

const SHOWN = 12; // options shown before "Show all"
const TOP = 6; // "Top consultants" of a place: the first ones of its list, shown above the picker
const num = (n: number) => n.toLocaleString("en-US");
// The position is rounded to about 10 km, so the distance is too.
const away = (km: number) => (km < 10 ? "less than 10 km away" : `about ${num(km < 100 ? Math.round(km / 5) * 5 : Math.round(km / 10) * 10)} km away`);
const people = (n: number) => `${num(n)} consultant${n === 1 ? "" : "s"}`;

export type Place = { name: string; slug: string; code: string | null };

// /consultants: search box, six consultants near the visitor, then the states. A place page (state -> city -> area): the next
// step as links to the pages below it, the destination filter and the list. Everything chosen is in the address.
export default function ConsultantFinder({ search, places }: { search: ConsultantSearch; places: Place[] }) {
  const router = useRouter();
  const [loading, startLoading] = useTransition();
  const results = useRef<HTMLDivElement>(null);

  const { query, states, cities, areas, destinations, items, total, page, pages } = search;
  const { state, city, area, destination } = query;
  const names = placeNames(search);
  const { here } = names;
  const top = state && page === 1 ? items.slice(0, TOP) : [];
  const rest = items.slice(top.length);
  const guide = places.find((p) => p.name === names.destination);

  // A new page of the list: start at its top (after it has loaded, because the top six above it are only on page 1).
  const lastPage = useRef(page);
  useEffect(() => {
    if (lastPage.current === page) return;
    lastPage.current = page;
    results.current?.scrollIntoView({ block: "start" });
  }, [page]);

  // Filter and page of the same place; a new filter starts at page 1.
  const go = (next: ConsultantQuery) => startLoading(() => router.push(placeHref({ ...query, page: 1, ...next }), { scroll: false }));

  // Back one level from the deepest choice.
  const back = area
    ? { label: `All areas in ${names.city || names.state}`, href: placeHref({ state, city, destination }) }
    : city
      ? { label: `All cities in ${names.state}`, href: placeHref({ state, destination }) }
      : { label: "All states", href: placeHref({ destination }) };

  const step = !state
    ? { title: "Choose your state", options: states, href: (v: string) => placeHref({ state: v, destination }) }
    : cities.length > 0 && !city
      ? { title: `Choose your city in ${names.state}`, options: cities, href: (v: string) => placeHref({ state, city: v, destination }) }
      : areas.length > 0 && !area
        ? { title: `Choose your area in ${names.city || names.state}`, options: areas, href: (v: string) => placeHref({ state, city, area: v, destination }) }
        : null;

  return (
    <div className="cons" aria-busy={loading}>
      {!state && (
        <>
          <NameResults places={places} />
          <NearbyList places={places} />
        </>
      )}
      {top.length > 0 && (
        <div>
          <h3 className="t-h3">
            Top consultants in {here}
            {names.destination && ` for ${names.destination}`}
          </h3>
          <p className="small muted mt-2">Picked by how complete the listing is, not by ratings.</p>
          <div className="grid g-3 mt-4">
            {top.map((c) => (
              <ConsultantCard key={c.id} c={c} places={places} />
            ))}
          </div>
        </div>
      )}

      <div className="cons-panel">
        {state && (
          <Link className="link cons-back" href={back.href}>
            <ArrowLeft className="ico ico-sm" aria-hidden /> {back.label}
          </Link>
        )}

        {step && (
          <Options title={step.title} options={step.options}>
            {(o) => (
              <Link key={o.value} className="card is-link cons-tile" href={step.href(o.value)}>
                <MapPin className="ico" aria-hidden />
                <span>
                  <strong>{o.label}</strong>
                  <span className="caption muted">{people(o.count)}</span>
                </span>
              </Link>
            )}
          </Options>
        )}

        {(destinations.length > 0 || destination) && (
          <Options title="Where do you want to study?" options={destinations} selected={destination ?? undefined} chips>
            {(o) => {
              const on = o.value === destination;
              return (
                <button key={o.value} type="button" aria-pressed={on} className={`chip${on ? " is-on" : ""}`} onClick={() => go({ destination: on ? undefined : o.value })}>
                  <Flag code={places.find((p) => p.name === o.label)?.code} w={20} h={14} />
                  {o.label}
                </button>
              );
            }}
          </Options>
        )}
        {destination && (
          <p className="small muted">
            Only consultants whose website names {names.destination} are shown. Others may help with it too.{" "}
            {guide && (
              <Link className="link" href={`/study-abroad/${guide.slug}`}>
                Read about studying in {names.destination}
              </Link>
            )}
          </p>
        )}
      </div>

      <div ref={results} style={{ scrollMarginTop: 140 }}>
        <div className="uni-results-head">
          <h3 className="t-h3" aria-live="polite">
            {state ? `${people(total)} in ${here}` : ""}
          </h3>
          {state && total > 0 && <p className="small muted">{top.length > 0 ? (rest.length > 0 ? `The top ${top.length} are above, the rest follow` : "All shown above") : "Most complete listings first"}</p>}
        </div>
        {rest.length > 0 && (
          <div className="grid g-2" style={{ opacity: loading ? 0.55 : 1, transition: "opacity .15s" }}>
            {rest.map((c) => (
              <ConsultantCard key={c.id} c={c} places={places} />
            ))}
          </div>
        )}
        {state && total === 0 && (
          <div className="empty">
            <p>No consultant in {here} names this destination on its website.</p>
            <button type="button" className="btn btn-outline btn-sm" onClick={() => go({ destination: undefined })}>
              Show all consultants in {here}
            </button>
          </div>
        )}
        {pages > 1 && state && (
          <Pager
            page={page}
            pages={pages}
            onPage={(n) => {
              go({ page: n });
            }}
          />
        )}
      </div>
    </div>
  );
}

// The search box and its results. Typing waits a moment before asking the server.
function NameResults({ places }: { places: Place[] }) {
  const [text, setText] = useState("");
  const [data, setData] = useState<NameSearch | null>(null);
  const seq = useRef(0);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => void (timer.current && clearTimeout(timer.current)), []);

  function run(value: string, page = 1, wait = 0) {
    const mine = ++seq.current;
    if (timer.current) clearTimeout(timer.current);
    if (value.trim().length < 2) return setData(null);
    timer.current = setTimeout(async () => {
      const r = await searchName(value, page).catch(() => null);
      if (mine === seq.current) setData(r);
    }, wait);
  }

  return (
    <div>
      <div className="field">
        <label htmlFor="cons-q">Search consultants</label>
        <div className="input-icon">
          <Search className="ico" aria-hidden />
          <input
            id="cons-q"
            className="input"
            type="search"
            value={text}
            placeholder="Consultant name, area or city"
            onChange={(e) => {
              setText(e.target.value);
              run(e.target.value, 1, 350);
            }}
          />
        </div>
      </div>
      {data && (
        <>
          <p className="muted mt-4" aria-live="polite">
            {data.total === 0 ? "No consultant matches your search." : `${people(data.total)} found`}
          </p>
          {data.items.length > 0 && (
            <div className="grid g-2 mt-4">
              {data.items.map((c) => (
                <ConsultantCard key={c.id} c={c} places={places} />
              ))}
            </div>
          )}
          {data.pages > 1 && <Pager page={data.page} pages={data.pages} onPage={(n) => run(text, n)} />}
        </>
      )}
    </div>
  );
}

// Six consultants picked from the visitor's location (the browser asks for permission first).
function NearbyList({ places }: { places: Place[] }) {
  const [status, setStatus] = useState<"locating" | "done" | "off">("locating");
  const [data, setData] = useState<Nearby | null>(null);

  function locate() {
    if (!navigator.geolocation) return setStatus("off");
    setStatus("locating");
    navigator.geolocation.getCurrentPosition(
      async ({ coords }) => {
        // two decimals (about 1 km) is enough to find the nearest city
        const r = await findNearby(Number(coords.latitude.toFixed(2)), Number(coords.longitude.toFixed(2))).catch(() => null);
        setData(r);
        setStatus(r ? "done" : "off");
      },
      () => setStatus("off"),
      { timeout: 10000, maximumAge: 600000 },
    );
  }
  useEffect(locate, []);

  return (
    <div>
      <h3 className="t-h3">Top consultants in your area</h3>
      <p className="small muted mt-2" aria-live="polite">
        {status === "locating"
          ? "Finding consultants near you... allow location access if your browser asks."
          : status === "off"
            ? "Turn on location to see consultants near you, or choose your state below."
            : data?.items.length
              ? `Your nearest consultants are in ${data.city}${data.items[0].km === undefined ? "" : `, ${away(data.items[0].km)}`}. Picked by distance and how complete the listing is, not by ratings.`
              : "We could not find a listed consultant near you. Choose your state below."}
      </p>
      {status === "off" && (
        <button type="button" className="btn btn-outline btn-sm mt-4" onClick={locate}>
          <LocateFixed className="ico" aria-hidden /> Use my location
        </button>
      )}
      {status === "done" && data && data.items.length > 0 && (
        <div className="grid g-3 mt-4">
          {data.items.map((c) => (
            <ConsultantCard key={c.id} c={c} places={places} />
          ))}
        </div>
      )}
    </div>
  );
}

function Options({ title, options, selected, chips, children }: { title: string; options: Option[]; selected?: string; chips?: boolean; children: (o: Option) => React.ReactNode }) {
  const [all, setAll] = useState(false);
  return (
    <div>
      <h3 className="card-title">{title}</h3>
      <div className={chips ? "cons-chips" : "cons-tiles"}>
        {options.filter((o, i) => all || i < SHOWN || o.value === selected).map(children)}
        {options.length > SHOWN && (
          <button type="button" className="btn btn-ghost btn-sm" aria-expanded={all} onClick={() => setAll(!all)}>
            {all ? "Show fewer" : `Show all ${options.length}`}
          </button>
        )}
      </div>
    </div>
  );
}

function ConsultantCard({ c, places }: { c: Consultant & { km?: number }; places: Place[] }) {
  const [office] = c.offices;
  const [shown, setShown] = useState(false); // the number shows after a click on "Universta"
  return (
    <article className="card uni-card">
      <div className="uni-top">
        <span className="uni-logo" aria-hidden>
          {initials(c.name.replace(/[^\p{L}\p{N}\s]/gu, " "))}
        </span>
        <div className="uni-id">
          <h3 className="card-title">
            <Link href={`/consultants/${c.slug}`}>{c.name}</Link>
          </h3>
          <p className="uni-country">{[office.area, c.city].filter((x, i, a) => x && a.indexOf(x) === i).join(", ")}{c.km !== undefined && ` · ${away(c.km)}`}</p>
        </div>
      </div>

      <div className="uni-tags">
        {c.multi && (
          <span className="tag tag-blue">
            <Building2 className="ico ico-sm" aria-hidden /> Multiple branches
          </span>
        )}
        {c.destinations.slice(0, 5).map((d) => (
          <span className="tag tag-cloud" key={d} style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
            <Flag code={places.find((p) => p.name === d)?.code} w={16} h={11} />
            {d}
          </span>
        ))}
        {c.destinations.length > 5 && <span className="tag tag-cloud">+{c.destinations.length - 5} more</span>}
      </div>

      <div className="uni-foot cons-foot">
        {shown ? (
          <a className="btn btn-primary btn-sm" href={`tel:${HELPLINE.tel}`}>
            <Phone className="ico" aria-hidden /> {HELPLINE.display}
          </a>
        ) : (
          <button type="button" className="btn btn-primary btn-sm" onClick={() => setShown(true)}>
            <Phone className="ico" aria-hidden /> Universta
          </button>
        )}
        <a className="btn btn-ghost btn-sm" href="#advice">
          Enquire Now
        </a>
      </div>
    </article>
  );
}

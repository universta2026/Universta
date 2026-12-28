"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Building2, LocateFixed, MapPin, Phone, Search } from "lucide-react";
import { findConsultants, findNearby, searchName } from "@/app/consultants/actions";
import type { Consultant, ConsultantQuery, ConsultantSearch, NameSearch, Nearby, Option } from "@/lib/consultants";
import { Flag } from "@/components/shared/Flag";
import { HELPLINE } from "@/components/shared/site-config";
import { initials } from "@/components/universities/UniversityCards";
import { Pager } from "@/components/universities/UniversityBrowser";

const SHOWN = 12; // options shown before "Show all"
const num = (n: number) => n.toLocaleString("en-US");
const people = (n: number) => `${num(n)} consultant${n === 1 ? "" : "s"}`;

export type Place = { name: string; slug: string; code: string | null };

// Search box, then six consultants near the visitor, then state -> city -> area one tap at a time.
// Lists come from server actions; the address bar keeps the chosen place so it can be shared.
export default function ConsultantFinder({ initial, places }: { initial: ConsultantSearch; places: Place[] }) {
  const [data, setData] = useState(initial);
  const [loading, setLoading] = useState(false);
  const [failed, setFailed] = useState(false);
  const seq = useRef(0);
  const top = useRef<HTMLDivElement>(null);
  const results = useRef<HTMLDivElement>(null);

  const { query, states, cities, areas, destinations, items, total, page, pages } = data;

  async function go(next: ConsultantQuery) {
    const mine = ++seq.current;
    setLoading(true);
    setFailed(false);
    const r = await findConsultants(next).catch(() => null);
    if (mine !== seq.current) return; // a newer choice is on its way
    setLoading(false);
    if (!r) return setFailed(true);
    setData(r);
    const params = new URLSearchParams();
    for (const [k, v] of Object.entries(r.query)) if (v && !(k === "page" && v === 1)) params.set(k, String(v));
    const qs = params.toString();
    window.history.replaceState(window.history.state, "", qs ? `/consultants?${qs}` : "/consultants");
  }

  // Choosing or leaving a place: the panel changes under the visitor's finger, so bring its top back into view if it scrolled away.
  function place(next: ConsultantQuery) {
    void go({ destination: query.destination, ...next }).then(() => {
      if ((top.current?.getBoundingClientRect().top ?? 0) < 0) top.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  const { state, city, area, destination } = query;
  const label = (options: Option[], value?: string) => options.find((o) => o.value === value)?.label ?? value ?? "";
  const names = { state: label(states, state), city: label(cities, city), area: label(areas, area), destination: label(destinations, destination) };
  const here = names.area === "Other areas" ? `other parts of ${names.city || names.state}` : names.area || names.city || names.state;
  const guide = places.find((p) => p.name === names.destination);

  // Back one level from the deepest choice.
  const back = area ? () => place({ state, city }) : city ? () => place({ state }) : () => place({});

  const step = !state
    ? { key: "state", title: "Choose your state", options: states, pick: (v: string) => place({ state: v }) }
    : cities.length > 0 && !city
      ? { key: `city-${state}`, title: `Choose your city in ${names.state}`, options: cities, pick: (v: string) => place({ state, city: v }) }
      : areas.length > 0 && !area
        ? { key: `area-${state}-${city}`, title: `Choose your area in ${names.city || names.state}`, options: areas, pick: (v: string) => place({ state, city, area: v }) }
        : null;

  return (
    <div className="cons" aria-busy={loading}>
      <NameResults places={places} />
      <NearbyList places={places} />

      <div ref={top} className="cons-panel">
        {state && (
          <button type="button" className="link cons-back" onClick={back}>
            <ArrowLeft className="ico ico-sm" aria-hidden /> {area || city ? "Back" : "All states"}
          </button>
        )}

        {step && (
          <Options key={step.key} title={step.title} options={step.options}>
            {(o) => (
              <button key={o.value} type="button" className="card is-link cons-tile" onClick={() => step.pick(o.value)}>
                <MapPin className="ico" aria-hidden />
                <span>
                  <strong>{o.label}</strong>
                  <span className="caption muted">{people(o.count)}</span>
                </span>
              </button>
            )}
          </Options>
        )}

        {(destinations.length > 0 || destination) && (
          <Options title="Where do you want to study?" options={destinations} selected={destination} chips>
            {(o) => {
              const on = o.value === destination;
              return (
                <button key={o.value} type="button" aria-pressed={on} className={`chip${on ? " is-on" : ""}`} onClick={() => go({ ...query, page: 1, destination: on ? undefined : o.value })}>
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
            {failed ? "Could not load consultants. Please try again." : state ? `${people(total)} in ${here}` : ""}
          </h3>
          {state && total > 0 && <p className="small muted">Most complete listings first</p>}
        </div>
        {items.length > 0 && (
          <div className="grid g-2" style={{ opacity: loading ? 0.55 : 1, transition: "opacity .15s" }}>
            {items.map((c) => (
              <ConsultantCard key={c.id} c={c} places={places} />
            ))}
          </div>
        )}
        {state && total === 0 && (
          <div className="empty">
            <p>No consultant in {here} names this destination on its website.</p>
            <button type="button" className="btn btn-outline btn-sm" onClick={() => go({ ...query, page: 1, destination: undefined })}>
              Show all consultants in {here}
            </button>
          </div>
        )}
        {pages > 1 && state && (
          <Pager
            page={page}
            pages={pages}
            onPage={(n) => {
              void go({ ...query, page: n });
              results.current?.scrollIntoView({ behavior: "smooth", block: "start" });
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
              ? `Nearest to you: ${data.city}. Picked by distance and how complete the listing is, not by ratings.`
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

function ConsultantCard({ c, places }: { c: Consultant; places: Place[] }) {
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
          <p className="uni-country">{[office.area, c.city].filter((x, i, a) => x && a.indexOf(x) === i).join(", ")}</p>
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

      <div className="uni-campus">
        <MapPin className="ico" aria-hidden />
        <p>
          {office.area && <strong>{office.area}</strong>}
          <span style={{ display: "block" }}>{office.address}</span>
        </p>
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

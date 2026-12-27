"use client";

import { useEffect, useState, useTransition } from "react";
import { Globe } from "lucide-react";
import { loadInternationalUniversities } from "@/app/universities/actions";
import { HOME_STORAGE_KEY } from "@/lib/eligibility";
import type { UniversityCard, UniversityPage } from "@/lib/api";
import HomeCountryPicker from "@/components/international/HomeCountryPicker";
import { Flag } from "@/components/shared/Flag";
import { UniversityListCard } from "./UniversityCards";

type Home = { name: string; slug: string; code?: string | null };

// "Universities for students from <country>": the visitor picks a home country and the list below is replaced on
// this same page (no redirect). The choice is remembered in this browser, like on the subject pages.
export default function InternationalUniversities({
  countries,
  copy,
}: {
  countries: Home[];
  copy: { placeholder: string; title: string; intro: string; prompt: string; empty: string; more: string };
}) {
  const [home, setHome] = useState<Home | null>(null);
  const [items, setItems] = useState<UniversityCard[]>([]);
  const [meta, setMeta] = useState<Pick<UniversityPage, "total" | "page" | "pages"> | null>(null);
  const [failed, setFailed] = useState(false);
  const [pending, start] = useTransition();

  function load(c: Home, page: number) {
    setFailed(false);
    start(async () => {
      try {
        const r = await loadInternationalUniversities(c.slug, page);
        setItems((prev) => (page === 1 ? r.items : [...prev, ...r.items]));
        setMeta({ total: r.total, page: r.page, pages: r.pages });
      } catch {
        setFailed(true);
      }
    });
  }

  function choose(c: Home) {
    setHome(c);
    setItems([]);
    setMeta(null);
    load(c, 1);
  }

  // Come back to the country chosen earlier (the same key the subject pages use).
  useEffect(() => {
    try {
      const v = JSON.parse(localStorage.getItem(HOME_STORAGE_KEY) ?? "null");
      const match = countries.find((c) => c.slug === v?.slug);
      if (match) choose(match);
    } catch {
      /* storage blocked: wait for the visitor to choose */
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const title = home ? copy.title.replace("{country}", home.name) : copy.title.replace("{country}", "your country");

  return (
    <div className="intl-unis">
      <div className="intl-unis-pick">
        <h3 className="t-h4">{title}</h3>
        <p className="muted small mt-2">{copy.intro}</p>
        <div className="mt-4">
          <HomeCountryPicker countries={countries} current={home?.slug} focus="" placeholder={copy.placeholder} onSelect={choose} />
        </div>
        {home && (
          <p className="intl-unis-home mt-4">
            <Flag code={home.code} w={22} h={16} /> {home.name}
          </p>
        )}
      </div>

      <div aria-live="polite" className="mt-6">
        {!home && (
          <div className="empty">
            <Globe className="ico" aria-hidden />
            <p>{copy.prompt}</p>
          </div>
        )}
        {home && failed && <div className="empty"><p>Could not load universities. Please try again.</p></div>}
        {home && !failed && meta && items.length === 0 && (
          <div className="empty">
            <p>{copy.empty}</p>
          </div>
        )}
        {items.length > 0 && (
          <>
            <p className="muted small">
              {meta?.total.toLocaleString("en-US")} universities abroad list international students
            </p>
            <div className="grid g-3 mt-4">
              {items.map((u) => (
                <UniversityListCard key={u.id} u={u} />
              ))}
            </div>
            {meta && meta.page < meta.pages && home && (
              <p className="mt-6" style={{ textAlign: "center" }}>
                <button className="btn btn-outline" type="button" disabled={pending} onClick={() => load(home, meta.page + 1)}>
                  {pending ? "Loading..." : copy.more}
                </button>
              </p>
            )}
          </>
        )}
        {home && pending && items.length === 0 && <p className="muted small">Loading universities...</p>}
      </div>
    </div>
  );
}

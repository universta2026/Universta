import type { Metadata } from "next";
import { notFound, permanentRedirect } from "next/navigation";
import { cache } from "react";
import ConsultantsView from "@/components/consultants/ConsultantsView";
import { searchConsultants } from "@/lib/api";
import { placeHref, placeNames, slug } from "@/lib/consultants";

export type Query = Promise<Record<string, string | undefined>>;
const pageNo = (v?: string) => parseInt(v ?? "", 10) || undefined;

// /consultants/<state>, /consultants/<state>/<city> and /consultants/<state>/<city>/<area>. A state with a single city has
// no city step, so its areas come straight after it: /consultants/delhi/rohini.
// Cached so the metadata and the page share one lookup. null = the API did not answer.
const findPlace = cache(async (path: string, destination?: string, page?: number) => {
  const [state, second, area, ...rest] = path.split("/");
  if (rest.length > 0) notFound();
  const found = await searchConsultants({ state, city: second, area, destination, page });
  if (!found) return null;
  if (found.query.state !== state) notFound();
  if (!second || (found.query.city === second && (found.query.area ?? undefined) === area)) return found;
  if (found.query.city || area) notFound();
  // not a city of this state: an area, when the state has a single city
  const byArea = await searchConsultants({ state, area: second, destination, page });
  if (!byArea || byArea.query.area === second) return byArea;
  if (found.cities.length === 0 && found.items.some((c) => slug(c.city) === second)) permanentRedirect(placeHref({ state })); // that single city itself
  notFound();
});

export async function placeMetadata(path: string): Promise<Metadata> {
  const found = await findPlace(path, undefined, undefined);
  if (!found) return {};
  const where = placeNames(found).full;
  return {
    title: `Study abroad consultants in ${where} | Universta`,
    description: `Study abroad consultants in ${where}, with the countries they help with. Narrow the list by area and by where you want to study.`,
    alternates: { canonical: placeHref(found.query) },
    robots: { index: false, follow: true }, // like /consultants
  };
}

export default async function ConsultantPlacePage({ path, query }: { path: string; query: Query }) {
  const { destination, page } = await query;
  return <ConsultantsView search={await findPlace(path, destination, pageNo(page))} />;
}

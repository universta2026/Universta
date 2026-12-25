"use server";

import { nearestConsultants, searchByText, searchConsultants } from "@/lib/api";
import type { ConsultantQuery, ConsultantSearch, NameSearch, Nearby } from "@/lib/consultants";

const clean = (v: unknown) => (typeof v === "string" && /^[a-z0-9-]{1,80}$/.test(v) ? v : undefined);

// The search box: consultant name, area or city.
export async function searchName(text: string, page = 1): Promise<NameSearch | null> {
  const q = typeof text === "string" ? text.trim().slice(0, 80) : "";
  if (q.length < 2) return null;
  return searchByText(q, Number.isInteger(page) ? page : 1);
}

// The visitor's position is only used to pick the nearest city; it is not stored.
export async function findNearby(lat: number, lon: number): Promise<Nearby | null> {
  if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) return null;
  return nearestConsultants(lat, lon);
}

// The filter steps and the list for what the visitor picked, so the page changes without a reload.
export async function findConsultants(input: ConsultantQuery): Promise<ConsultantSearch | null> {
  return searchConsultants({
    state: clean(input?.state),
    city: clean(input?.city),
    area: clean(input?.area),
    destination: clean(input?.destination),
    page: Number.isInteger(input?.page) ? input.page : 1,
  });
}

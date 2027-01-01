"use server";

import { nearestConsultants, searchByText } from "@/lib/api";
import type { NameSearch, Nearby } from "@/lib/consultants";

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

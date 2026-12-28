import type { Metadata } from "next";
import ConsultantsView from "@/components/consultants/ConsultantsView";
import { findConsultants } from "./actions";

// /consultants : study-abroad consultants in India by state, city and area. noindex until the backend serves the listings.
export const metadata: Metadata = {
  title: "Study abroad consultants in India by state and area | Universta",
  description: "Find study abroad consultants near you in India. Pick your state, city and area, then filter by the country you want to study in.",
  alternates: { canonical: "/consultants" },
  robots: { index: false, follow: true },
};

export default async function Page({ searchParams }: { searchParams: Promise<Record<string, string | undefined>> }) {
  const { state, city, area, destination, page } = await searchParams;
  return <ConsultantsView search={await findConsultants({ state, city, area, destination, page: Number(page) || 1 })} />;
}

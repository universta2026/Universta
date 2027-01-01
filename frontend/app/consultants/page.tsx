import type { Metadata } from "next";
import { permanentRedirect } from "next/navigation";
import type { Query } from "@/components/consultants/ConsultantPlacePage";
import ConsultantsView from "@/components/consultants/ConsultantsView";
import { searchConsultants } from "@/lib/api";
import { placeHref } from "@/lib/consultants";

// /consultants : search, consultants near the visitor, and the states. Each state, city and area has its own page below this one.
export const metadata: Metadata = {
  title: "Study abroad consultants in India by state and area | Universta",
  description: "Find study abroad consultants near you in India. Pick your state, city and area, then filter by the country you want to study in.",
  alternates: { canonical: "/consultants" },
  robots: { index: false, follow: true },
};

export default async function Page({ searchParams }: { searchParams: Query }) {
  const { state, city, area, destination } = await searchParams;
  if (state) permanentRedirect(placeHref({ state, city, area, destination })); // the old ?state= links
  return <ConsultantsView search={await searchConsultants({ destination })} />;
}

import type { Metadata } from "next";
import VisaHubView from "@/components/visa/VisaHubView";
import { getCountries, getVisaHub } from "@/lib/api";

// /visa : the visa hub. noindex until the visa data is real (the pages still show [PLACEHOLDER] boxes).
export const metadata: Metadata = {
  title: "Student visa guides by country | Universta",
  description: "Pick a study destination and see its student visa: types, documents, fees, processing time and the steps, also for students from your own country.",
  alternates: { canonical: "/visa" },
  robots: { index: false, follow: true },
};

export default async function Page() {
  const [countries, hub] = await Promise.all([getCountries(), getVisaHub()]);
  return <VisaHubView countries={countries} hub={hub} />;
}

import type { Metadata } from "next";
import ScholarshipsView from "@/components/scholarships/ScholarshipsView";

// /scholarships : scholarships for studying abroad. noindex until the backend serves the list.
export const metadata: Metadata = {
  title: "Scholarships to study abroad by country, level and deadline | Universta",
  description: "Find scholarships to study abroad: government, university and private funding for bachelor's, master's and PhD students, with who can apply and the deadlines.",
  alternates: { canonical: "/scholarships" },
  robots: { index: false, follow: true },
};

export const dynamic = "force-dynamic"; // the finder reads its filters from the address, and open / closed depends on today's date

export default function Page() {
  return <ScholarshipsView />;
}

import type { Metadata } from "next";
import SavedView from "@/components/SavedView";
import { Band, DetailHero, LeadBand, withHighlight } from "@/components/ui";

export const metadata: Metadata = { title: "Saved | Universta" };

// /saved : the visitor's saved pages, grouped by country. Saves live in the browser (see lib/saved.ts).
export default function SavedPage() {
  return (
    <main>
      <DetailHero
        crumbs={[{ label: "Home", href: "/" }, { label: "Saved" }]}
        title={withHighlight("Your {saved} explorations")}
        lead="Everything you save is filed under its country, so each country's whole exploration stays together."
      />
      <Band>
        <SavedView />
      </Band>
    </main>
  );
}

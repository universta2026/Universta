import type { ReactNode } from "react";
import { AdSlot, BandSection, CtaStrip } from "./CountryBlocks";
import { Band } from "./ui";

export type BandItem = { id: string; title: string; intro?: string | null; children: ReactNode; extra?: ReactNode; viewAll?: string | false };

// The study-abroad page layout for any page made of sections: each section is a full-width band
// (white / light blue alternating, big page number in the corner), with call-to-action strips and
// ad slots slotted in between by position. Pass only the sections that should show.
export default function SectionBands({ items, about, from }: { items: BandItem[]; about: string; from?: string }) {
  const extras = (i: number): ReactNode => {
    if (i === 1)
      return (
        <CtaStrip
          title={`Get your personal ${about} shortlist`}
          text="Tell us your field and budget. We match you with universities, scholarships and intakes that fit."
          primary="Talk to an expert"
          secondary="Get a free shortlist"
        />
      );
    if (i === 2) return <AdSlot size="wide" />;
    if (i === 5) return <AdSlot />;
    return null;
  };

  return (
    <div className="bands">
      {items.map((b, i) => (
        <Band key={b.id}>
          <BandSection id={b.id} title={b.title} intro={b.intro} from={from} viewAll={b.viewAll}>
            {b.children}
          </BandSection>
          {b.extra}
          {extras(i)}
        </Band>
      ))}
    </div>
  );
}

import Link from "next/link";
import CostsTable from "@/components/CostsTable";
import RichText from "@/components/RichText";
import { itemEdit } from "@/lib/visual-editing";
import type { SectionItem } from "@/lib/api";

// One block. A single item with text is shown as plain text (visa rules, eligibility...);
// several items, or items without text, are shown as cards (universities, courses, scholarships...).
export default function CountryItems({ items, sponsored, from, asTable, home }: { items: SectionItem[]; sponsored: string; from: string; asTable?: boolean; home?: string }) {
  // Subject links (/subjects/engineering/...) open the country's own page (/study-abroad/<country>/engineering/...).
  // Other internal links carry ?from=<country> so the target page can say "in <country>".
  const withFrom = (url: string) => {
    const m = url.match(/^\/subjects(?:\/([^?#]*))?(.*)$/);
    // With a home country (the "students from <home>" pages) a subject link opens that subject's page for that pair.
    if (m && home && m[1]) return `/study-abroad/${from}/${m[1].replace(/\/$/, "")}/international-students/${home}`;
    if (m) return `/study-abroad/${from}/${m[1]?.replace(/\/$/, "") || "subjects"}${m[2] ?? ""}`;
    return url.includes("?") ? url : `${url}?from=${encodeURIComponent(from)}`;
  };
  if (items.length === 1 && items[0].body && asTable) return <CostsTable html={items[0].body} />;
  if (items.length === 1 && items[0].body) {
    return (
      <div className="rich-panel" {...itemEdit("country_sections", items[0].id, ["title", "subtitle", "body", "url"])}>
        <RichText html={items[0].body} />
      </div>
    );
  }
  return (
    <div className="grid g-3">
      {items.map((it, i) => (
        <div className={`card info-card${it.url ? " is-link" : ""}`} key={it.id} {...itemEdit("country_sections", it.id, ["title", "subtitle", "body", "url"])}>
          <span className="info-no">{String(i + 1).padStart(2, "0")}</span>
          {it.is_sponsored && <span className="tag tag-cloud">{sponsored}</span>}
          <h3 className="card-title">
            {it.url ? (
              it.url.startsWith("http") ? (
                <a className="stretched" href={it.url} target="_blank" rel="noopener noreferrer sponsored" style={{ color: "inherit" }}>
                  {it.title}
                </a>
              ) : (
                <Link className="stretched" href={withFrom(it.url)} style={{ color: "inherit" }}>
                  {it.title}
                </Link>
              )
            ) : (
              it.title
            )}
          </h3>
          {it.subtitle && <p className="caption">{it.subtitle}</p>}
          {it.body && (
            <div className="mt-4">
              <RichText html={it.body} />
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

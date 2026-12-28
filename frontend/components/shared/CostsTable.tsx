import RichText from "./RichText";
import { DataTable } from "./ui";

// The "Cost of studying" text is written as one rich-text block: an intro paragraph, a bulleted list
// ("Tuition: roughly ...") and a closing note. It is shown with the shared <DataTable> (same look as the
// cost tables on the subject pages) as three columns: Topic | Amount | Duration, one row per bullet.
//   Topic    = the text before the colon ("Tuition")
//   Amount   = the first amount in the bullet ("£11,000-£40,000"), "Free" if it says free, else "-"
//   Duration = how often it is paid ("Per year", "Per month", "Per semester"), else "-"
// A bullet with no "Topic:" and no amount is not a cost, so it is left out. No list: the text is shown unchanged.

const MONEY =
  /(?:[A-Z]{1,3}\s?[£€$¥₹]|US\$|CA\$|NZ\$|A\$|[£€$¥₹]|AUD\s|CAD\s|USD\s|EUR\s|GBP\s)\s?\d[\d,.]*(?:\s?[-–]\s?(?:[A-Z]{0,3}[£€$¥₹])?\s?\d[\d,.]*)?\+?/;
const PERIOD = /(?:\ba|\bper|\beach|\/)\s?(year|month|semester|week)\b/i;

const amountOf = (plain: string) => {
  const m = plain.match(MONEY);
  if (m) return m[0].trim();
  return /\bfree\b|\bno tuition\b/i.test(plain) ? "Free" : "-";
};
const durationOf = (plain: string) => {
  const m = plain.match(PERIOD);
  return m ? `Per ${m[1].toLowerCase()}` : "-";
};

const strip = (html: string) => html.replace(/<[^>]+>/g, "").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&");

export default function CostsTable({ html }: { html: string }) {
  const list = html.match(/<ul[^>]*>([\s\S]*?)<\/ul>/i);
  const items = list ? [...list[1].matchAll(/<li[^>]*>([\s\S]*?)<\/li>/gi)].map((m) => m[1].trim()) : [];
  if (!list || items.length === 0) {
    return (
      <div className="rich-panel">
        <RichText html={html} />
      </div>
    );
  }
  const before = html.slice(0, list.index);
  const after = html.slice((list.index ?? 0) + list[0].length);

  const rows = items.flatMap((r, i) => {
    const m = r.match(/^([^:<]{1,60}):\s*([\s\S]+)$/);
    const plain = strip(m ? m[2] : r);
    const amount = amountOf(plain);
    if (!m && amount === "-") return []; // not a cost line
    return [[<strong key={`t${i}`}>{m ? m[1].trim() : "Other"}</strong>, amount, durationOf(plain)]];
  });

  return (
    <div>
      {before.trim() && <RichText html={before} />}
      <div className="mt-6">
        <DataTable head={["Topic", "Amount", "Duration"]} rows={rows} />
      </div>
      {after.trim() && (
        <div className="mt-4">
          <RichText html={after} />
        </div>
      )}
    </div>
  );
}

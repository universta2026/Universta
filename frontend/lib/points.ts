// Turns one long scraped paragraph into short points, in full (nothing is cut), so the page shows a tick list instead of a wall of text.
// Rules: split at the end of a sentence (not after "e.g.", "i.e.", "approx." and the like, not inside a number such as 1.5);
// a sentence that is a list written with semicolons ("passport copy; transcripts; proof of funds") becomes one point per item.
const ABBREVIATION = /(?:\b(?:e\.g|i\.e|etc|vs|approx|incl|min|max|est|no|nos|dr|mr|mrs|ms|prof|st|inc|ltd)|\b[A-Z])\.$/i;

export function toPoints(text: string | null | undefined): string[] {
  const clean = (text ?? "").replace(/\s+/g, " ").trim();
  if (!clean) return [];

  // 1. sentences
  const raw = clean.split(/(?<=[.!?])\s+(?=[A-Z0-9“"‘'(])/);
  const sentences: string[] = [];
  for (const part of raw) {
    const last = sentences.length - 1;
    if (last >= 0 && ABBREVIATION.test(sentences[last])) sentences[last] += ` ${part}`;
    else sentences.push(part);
  }

  // 2. semicolon lists
  const points: string[] = [];
  for (const s of sentences) {
    const items = s.split(/;\s+/).map((x) => x.trim()).filter(Boolean);
    if (items.length >= 3) points.push(...items.map((x) => x.replace(/[;,]$/, "")));
    else points.push(s);
  }
  return points.filter((p) => p.length > 1);
}

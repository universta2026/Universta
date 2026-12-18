// Required documents of a course as table rows: { type, document, note }.
// The course content has the documents as one text. Where it is a list ("Typically required for international applicants:
// passport copy; certified academic transcripts and diploma (with translation if requested); ...") each item becomes a row, its
// type read from the words in it and its bracket text moved to the note. Any other text (page chunks of the university) is
// not a list and gives no rows: the caller then shows the typical checklist and the text below it.

export type DocumentRow = { type: string; document: string; note: string | null };

// Checked in this order: "Australian student visa (CoE) documents" is a visa document, "English proficiency evidence" a language one.
const TYPES: [string, RegExp][] = [
  ["Visa", /\b(visa|residence|permit|coe|i-20)\b/i],
  ["Financial", /\b(funds|financ|bank|sponsor|affordab)/i],
  ["Language", /\b(language|english|ielts|toefl|pte|duolingo|german test|testdaf|dele|delf)\b/i],
  ["Identity", /\b(passport|identity|id card|birth certificate)\b/i],
  ["Application", /\b(cv|resume|résumé|statement|motivation|personal statement|reference|recommendation|portfolio|essay|sop|lor)\b/i],
  ["Academic", /\b(transcript|certificate|diploma|degree|marks?|grade|academic|school|qualification)/i],
];

export const documentType = (text: string): string => TYPES.find(([, re]) => re.test(text))?.[0] ?? "Other";

const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

// "certified academic transcripts and diploma (with translation if requested)" -> document + note
function row(item: string): DocumentRow {
  const m = item.match(/^(.*?)\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)\s*(.*)$/);
  const document = m ? `${m[1]} ${m[3]}`.replace(/\s+/g, " ").trim() : item.trim();
  const note = m ? m[2].trim() : null;
  return { type: documentType(`${document} ${note ?? ""}`), document: cap(document || item.trim()), note: note ? cap(note) : null };
}

const toRows = (items: string[]) => items.map((i) => i.trim()).filter(Boolean).map(row);

// text: content.documents of the course (or null); typical: the checklist to use when the text is not a list.
export function documentRows(text: string | null | undefined, typical: string[]): { rows: DocumentRow[]; fromList: boolean; footer: string | null } {
  const t = (text ?? "").trim();
  const m = t.match(/^(?:typically required[^:]*|required documents?|documents? required[^:]*):\s*([^|]+)/i);
  if (m && m[1].includes(";")) {
    // "item; item; item. Confirm the exact list with the university." : the list ends at the first full stop followed by a sentence.
    const [list, ...rest] = m[1].split(/\.\s+(?=[A-Z])/);
    const rows = toRows(list.replace(/\.$/, "").split(";"));
    if (rows.length >= 2) return { rows, fromList: true, footer: rest.join(". ").trim() || null };
  }
  return { rows: toRows(typical), fromList: false, footer: null };
}

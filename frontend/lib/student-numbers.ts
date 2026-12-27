// International students per destination, from official statistics. Shown on the country cards (components/shared/ContinentCards.tsx).
// Only add a country with a published source. `growth` = % change on the year before; leave it out when numbers did not grow.
// Definitions differ per country (e.g. the US count includes graduates on OPT), so do not rank countries by these.
// Update once a year. Last checked: 2026-12-24.
export type StudentNumbers = { count: string; period: string; source: string; url: string; growth?: number };

const NUMBERS: Record<string, StudentNumbers> = {
  US: { count: "1.15M students", period: "2025/26", source: "IIE Open Doors", url: "https://monitor.icef.com/2026/11/new-international-enrolments-in-us-fell-18-in-2025-26-new-data-says-trend-is-continuing" },
  AU: { count: "739,000 students", period: "January to August 2026", source: "Australian Department of Education", url: "https://www.education.gov.au/international-data/international-student-monthly-summary-and-data-tables" },
  CA: { count: "691,000 students", period: "end of 2025", source: "IRCC", url: "https://www.canada.ca/en/immigration-refugees-citizenship/corporate/transparency/transition-binders/deputy-minister-2026/international-student-program.html" },
  GB: { count: "659,000 students", period: "2025/26", source: "HESA", url: "https://thepienews.com/taught-masters-slump-drives-27k-drop-in-uk-international-students/" },
  DE: { count: "426,000 students", period: "winter 2025/26", source: "DAAD", growth: 6, url: "https://www.daad.de/de/pressemitteilungen/2026/deutschland-bleibt-weltweit-gefragter-standort-fuer-studium-und-promotion/" },
  FR: { count: "353,000 students", period: "2025/26", source: "French Ministry of Higher Education", growth: 7, url: "https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-11/NF%20Mobilit%C3%A9%20internationale%202025-26.pdf" },
  NL: { count: "130,000 students", period: "2025/26", source: "Nuffic", url: "https://www.nuffic.nl/en/node/2082" },
  NZ: { count: "91,000 enrolments", period: "January to August 2026", source: "New Zealand Ministry of Education", growth: 9, url: "https://monitor.icef.com/2026/12/new-zealands-international-enrolment-up-9-for-year-to-date-through-august-2026/" },
  IE: { count: "44,500 students", period: "2024/25", source: "HEA", growth: 10, url: "https://monitor.icef.com/?p=47180" },
};

export const studentNumbers = (code?: string | null): StudentNumbers | undefined => NUMBERS[(code ?? "").trim().toUpperCase()];

# Visa pages: the data each box needs

Pages: `/student-visa` (hub), `/student-visa/<country>` (a destination), `/student-visa/<country>/<home>` (a destination for students from one home country).
The code contract is `frontend/lib/visa.ts` (`VisaGuide` per destination, `VisaPair` per destination + home). Every field below is one box on the page; a missing field shows `[ITS NAME]` in the same box, so a country can be filled one field at a time.
The demo for Australia (and Australia for students from India) is `frontend/lib/visa-demo.ts`: invented sample figures, to review the layout only.

**Rules for all data:** take facts from the destination government's own pages; store the source URL and the date checked; write amounts exactly as the authority prints them, with the currency; no marketing text; English.

## A. Per destination country (one `VisaGuide` row per country, ~226)

| Field | Type | Page box | Example |
|---|---|---|---|
| `visa_name`, `code` | text | Hero fact "Visa", at-a-glance "Visa" | Student visa (subclass 500) / Subclass 500 |
| `authority`, `authority_url`, `portal` | text, url, text | Sources box | Department of Home Affairs / ImmiAccount (online) |
| `last_verified` | date | "Last verified" line under Sources | 2026-11-30 |
| `validity` | text | At a glance "Validity" | Up to 5 years, matched to the course length |
| `fee` | amount + note | Hero fact and at-a-glance "Visa fee" | AUD 2,500, "for applications lodged from 1 July 2026" |
| `processing` | range + note | Hero fact and "Processing time" | 4 to 8 weeks, "higher education" |
| `funds` | amount + note | "Funds to show" | AUD 29,710 a year, "living costs, plus tuition and travel" |
| `work` | hours + note | Hero fact and "Work while studying" | Up to 48 hours a fortnight, "in term" |
| `biometrics`, `interview` | text | At a glance | Only if requested / Not usually required |
| `health_cover`, `english` | text | Documents and eligibility context | OSHC for the whole visa / IELTS, TOEFL, PTE, unless exempt |
| `post_study` | text | "Staying after you graduate" heading | Temporary Graduate visa (subclass 485) |
| `can_do` | 4 short lines: study, stay, work, family | "What you can do on this visa" | one sentence each |
| `updates[]` | `{date, text}` | "Latest rule changes" (2 notes) | 2026-10-02, "Student visa application rules changed" |
| `types[]` | `{name, code, for, validity}` | "Student visa types" table | Student Guardian visa / 590 / parent of a student under 18 / length of course |
| `eligibility[]` | text list | "Who can apply" checklist | An offer and a Confirmation of Enrolment from a registered provider |
| `documents[]` | `{type, document, note}` | "Documents" table | Financial / Evidence of funds / "tuition, living costs and travel for the first year" |
| `steps[]` | `{title, text, time}` in order | "How to apply" numbered cards | Apply online and pay the fee / ... / 1 day |
| `fees[]` | `{item, amount, note}` | "Fees and related costs" table | Health examination / AUD 300 to 500 / if requested |
| `processing_by_level[]` | `{level, time}` | "Processing time" table | Vocational education (VET) / 6 weeks to 3 months |
| `work_rules[]` | text list | "Work rules" panel | No hour limit in official course breaks. |
| `post_study_options[]` | `{name, duration, note}` | "Staying after you graduate" panel | Post-Study Work stream / 2 to 4 years / depends on qualification |
| `faq[]` | `{q, a}`, 4 or more | FAQ | Can I work on a student visa? |
| `links[]` | `{label, url}` | "Official sources" | Student visa listing, Department of Home Affairs |

`type` in documents: Identity, Academic, Language, Application, Financial, Health, Character (add others if a country needs them).

## B. Per destination + home country (one `VisaPair` row, ~50,000 possible; fill the ones with real facts first)

| Field | Type | Page box | Example (Australia / India) |
|---|---|---|---|
| `currency` | code | Table headers | INR |
| `fee_home`, `funds_home` | text | Hero fact and at-a-glance, in the home currency | About Rs 1.4 lakh / About Rs 16.5 lakh a year |
| `apply_route` | text | "How to apply from <home>" panel | Online through ImmiAccount; biometrics at a visa centre in India if requested |
| `apply_at[]` | `{city, place, what}` | "Where to apply" table | New Delhi / Visa application centre / Biometrics, if requested |
| `extra_documents[]` | `{type, document, note}` | Documents table, marked "Applicants from <home>" | Financial / Education loan sanction letter / from a recognised bank |
| `money[]` | `{item, destination_amount, home_amount, note}` | "Fees and funds in <currency>" table | Visa fee / AUD 2,500 / About Rs 1.4 lakh |
| `checks[]` | `{title, text}`, 4 | "What officers check" cards | Source of funds / ... |
| `refusal_reasons[]` | text list | "Common reasons for refusal" | Funds whose source is not clear |
| `processing_home` | text | "Processing time" panel | Usually 4 to 8 weeks; apply 10 weeks before the course starts |
| `faq[]` | `{q, a}` | FAQ (shown before the destination's) | Do students from India need to visit the embassy? |
| `last_verified` | date | Sources | 2026-11-30 |

A pair with none of `apply_route`, `apply_at`, `extra_documents`, `money`, `checks` has nothing of its own: it should not be indexed (its canonical becomes the country page).

## C. Hub `/student-visa`

Real now: the destination list (countries table), the six general steps, the general documents table and the FAQ.
Needs data: "Visa guides ready" (count of countries with a complete guide) and "Last checked" (latest `last_verified`). Both can be computed from section A.

## D. Order to fill

1. India as the home country (section B for the main destinations), then Nepal, Pakistan, Bangladesh, Nigeria, China, Sri Lanka.
2. Destinations: Australia, Canada, United Kingdom, United States, Germany, Ireland, New Zealand, France, then the rest.

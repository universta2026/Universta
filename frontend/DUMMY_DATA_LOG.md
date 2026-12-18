# Dummy data log

Places where the frontend shows **dummy / illustrative data** instead of real data. Replace each one when the
real data (backend table, Directus field or verified source) exists, then remove the entry here.

All figures below are made up for illustration (rough ranges), are NOT verified, and are the same for every subject.

| Added | Where (file) | What is dummy | Shown on | Replace with |
|---|---|---|---|---|
| 2026-12-04 | `components/ui.tsx` -> `DUMMY_COSTS`, `CostTable` | Tuition / year, living / year, post-study work for UK, US, Canada, Australia, Germany, Ireland. Level pages show "1–4 years" as duration | "Where to study" / "Costs" table on subject, specialization, level and specialization+level pages | Per-country cost data from the backend (verified from university / government sites) |
| 2026-12-04 | `components/ui.tsx` -> `DUMMY_CAREERS`, `CareersTable` | Roles (generic), starting salaries, demand | "Careers and salaries" table on subject and specialization pages | Per-subject / per-specialization career data (labour-market source) |
| 2026-12-04 | `components/ui.tsx` -> `StatCards` | "100+" universities, "6" countries, "$12k–$40k" tuition | Overview cards on subject and specialization pages | Counts from the universities / courses tables once they exist |
| 2026-12-06 | `components/UniversityCards.tsx` -> `UniversityListCard` | `QS [RANK]`, courses `[N]`, scholarships `[N]` | Every card on `/universities` and the nearby / popular rows | QS ranking, course-count and scholarship-count fields on `universities` (and the courses / scholarships tables) |
| 2026-12-06 | `app/universities/[slug]/page.tsx` | `[RANK]`, `[FEE]` hero facts; description; Courses, Fees, Admission, Rankings, Scholarships, Campus, map and Contact sections are all bracketed placeholders | `/universities/<slug>` | University description, courses, fees, admission, ranking, scholarship, campus and contact data. Name, place, type, students, website and nearby universities are real |
| 2026-12-06 | `components/SubjectView.tsx` (section `scholarships`, general subject page) | Scholarship / where / amount / who can apply / deadline rows are `<Ph>` placeholders | "Scholarships" section of `/subjects/<slug>` (the country-scoped subject pages already show the country's real scholarships) | A `scholarships` list on the subject API (`subject.scholarships`, already read by the page); the placeholder table then disappears by itself |

## Still placeholders (`<Ph>` brackets such as [NUMBER]), not filled yet
- Hero facts "Universities" / "Courses" (`SubjectView.tsx`, `SpecializationView.tsx`, `LevelPageView.tsx`)
- Career role tags on level pages ("Where it can take you") and "What you'll study" modules on specialization pages
- Study-abroad country / continent pages

## Related content in the database (not frontend)
- Courses and Universities sections on subject pages read "Updated in future" until those tables exist.
  Seeds: `backend/seed_subject_content_*.sql`.
| 2026-12-08 | `components/UniversitySubjectView.tsx` | Description, Courses, Fees, Entry requirements, Scholarships tables and the `NUMBER` / `MONTH` hero facts are bracketed placeholders | `/universities/<slug>/<subject>`, `.../<specialization>`, `.../<level>` | Per-university course, fee, entry-requirement, intake and scholarship data. University, subject, specializations, levels and the offered-subject check are real |
| 2026-12-08 | `components/UniversityFromView.tsx`, `components/CountryUniversitiesView.tsx` | Requirement blocks come from the country sections; a block with no rows shows "Nothing listed here yet". Per-university and per-subject international-student rules are not collected | `.../international-students/<home>` pages of universities and of `/study-abroad/<country>/universities` | University-level admission rules for international students |
| 2026-12-08 | `components/UniversityCtas.tsx` | CTA designs A-G are drafts for the team to pick from; the dev-only "CTA x" tags and any unwanted designs are removed once chosen. Intake chips are the generic Jan / May / Sep list, not this university's own intakes | `/universities/<slug>` | University-specific intakes and deadlines |
| 2026-12-18 | `lib/visa-demo.ts` (read by `lib/visa.ts`), `components/VisaView.tsx`, `components/VisaHubView.tsx` | Whole visa pages: a complete SAMPLE for Australia (`/student-visa/australia`) and Australia for students from India (`/student-visa/australia/india`), with invented/unverified fees, funds, times, centres and checks. Every other visa page shows `[PLACEHOLDER]` boxes. The hub's "Visa guides ready" and "Last checked" are placeholders. All visa pages are `noindex` | `/student-visa`, `/student-visa/<country>`, `/student-visa/<country>/<home>` | Real visa data per destination and per destination + home country (field list: `docs/visa-data-needed.md`); then delete `lib/visa-demo.ts`, point `getVisaGuide` / `getVisaPair` at the API and remove `noindex` |
| 2026-12-18 | `lib/visa-demo.ts` | Added a complete SAMPLE for India as a destination (`/student-visa/india`) and India for students from Nigeria (`/student-visa/india/nigeria`): invented/unverified fees, times, offices and checks, for the CEO showcase | `/student-visa/india`, `/student-visa/india/nigeria` | Real visa data (see `docs/visa-data-needed.md`); then delete the demo entries |

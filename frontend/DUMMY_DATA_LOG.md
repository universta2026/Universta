# Dummy data log

Places where the frontend shows **dummy / illustrative data** instead of real data. Replace each one when the
real data (backend table, Directus field or verified source) exists, then remove the entry here.

All figures below are made up for illustration (rough ranges), are NOT verified, and are the same for every subject.

| Added | Where (file) | What is dummy | Shown on | Replace with |
|---|---|---|---|---|
| 2026-12-04 | `components/ui.tsx` -> `DUMMY_COSTS`, `CostTable` | Tuition / year, living / year, post-study work for UK, US, Canada, Australia, Germany, Ireland. Level pages show "1–4 years" as duration | "Where to study" / "Costs" table on subject, specialization, level and specialization+level pages | Per-country cost data from the backend (verified from university / government sites) |
| 2026-12-04 | `components/ui.tsx` -> `DUMMY_CAREERS`, `CareersTable` | Roles (generic), starting salaries, demand | "Careers and salaries" table on subject and specialization pages | Per-subject / per-specialization career data (labour-market source) |
| 2026-12-04 | `components/ui.tsx` -> `StatCards` | "100+" universities, "6" countries, "$12k–$40k" tuition | Overview cards on subject and specialization pages | Counts from the universities / courses tables once they exist |
| 2026-12-06 | `components/UniversityCards.tsx` -> `UniversityListCard` | `QS [RANK]` (courses and scholarships are live: `courses_total`, `has_scholarships` of `/api/universities`) | Every card on `/universities` and the nearby / popular rows | QS ranking fields on `universities` |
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

| 2026-12-21 | `visa_guides` / `visa_pairs` rows loaded from `data/reference/visa_data_per_country.xlsx` (`backend/scripts/loaders/load_visa.py`) | Every visa figure is a RESEARCH LEAD from agency / aggregator pages, mostly marked "Sources conflict", not checked on the official site; `last_verified` is empty and `is_reviewed` is false. The pages show an "Indicative information" note until `last_verified` is set. Pair rows (India to every destination) only hold INR amounts, processing time and the authority text | `/student-visa`, `/student-visa/<country>`, `/student-visa/<country>/india` | Verify each row on the official site, fill `last_verified` and `is_reviewed` in Directus, and fill the pair columns (apply_at, extra_documents, checks, refusal_reasons, faq) |
| 2026-12-25 | `consultants`, `consultant_details` tables (loader `backend/scripts/loaders/load_consultants.py`) | Real rows from `data/consultant_details_template.xlsx` + the state-wise Excel directory (researched 26 Oct 2026; all 7,455 rows, including 1,653 without a confirmed study-abroad focus). About, services, partner universities and coaching are filled for 748 offices (the 25 biggest consultant websites, read on 2026-12-25 with a source link per row); the other offices and every gallery are empty, so those sections are hidden. City coordinates for "near you" are loaded only with `--cities` (GeoNames, CC BY 4.0, from `.preview/cities.json`) | `/consultants` | Fill the template's detail columns and re-run the loader; load the city coordinates |

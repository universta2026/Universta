# Universta: Project Overview

**Prepared:** 1 January 2027, from the current code (pre-launch).
**Purpose:** source material for the website's documentation. Sections 1-6 describe the product, 7-10 how it is built and run, and 11 what is still open before launch.

## 1. What Universta is

Universta is a study-abroad website. It helps a student decide what to study, where, at which university, and how to get there: entry exams, scholarships, student visa and consultants.

Pages can be made specific to the student. For example, someone can move from "Study in Australia" to "Business in Australia" to "MBA in Finance in Australia for students from India".

Main audience: international students. India is the default home country when the visitor's location is unknown.

## 2. What visitors can do

| Section | Address | What it offers |
|---|---|---|
| Subjects | `/subjects` | Fields of study, their specializations and study levels |
| Study abroad | `/study-abroad` | Destination countries, browsable by continent |
| Universities | `/universities` | Search and filters, university profiles, nearby universities |
| Courses | `/courses` | Course search and individual course pages |
| Scholarships | `/scholarships` | By destination, home country, study level, funding type and provider |
| Exams | `/exams` | Guides to 57 exams: format, scores, fees, preparation |
| Student visa | `/visa` | Guides by destination, and by destination + home country |
| Consultants | `/consultants` | Study-abroad consultants in India by state, city and area |
| International students | `/international-student` | Starting point for choosing a field as an international student |

Across the site, visitors also find:

- **Advice forms:** a short step-by-step form in the page hero, and a "Get free advice" form (see section 11 for their current state).
- **Save button:** keeps items in the visitor's own browser. There are no user accounts.

"Coaching" appears in the navigation but has not been built.

## 3. How pages are organised

Pages combine up to six things: **country, university, subject, specialization, study level and home country**. One template serves every combination of the same type, so new content creates new pages without new code.

| Page type | Example address |
|---|---|
| Subject | `/subjects/business-management` |
| Subject + specialization + level | `/subjects/business-management/finance-business-management/mba` |
| Country | `/study-abroad/australia` |
| Country + subject | `/study-abroad/australia/business-management` |
| Country + home country | `/study-abroad/australia/international-students/india` |
| University | `/universities/<university>` |
| University + course | `/universities/<university>/courses/<level>/<course>` |
| Scholarship | `/scholarships/chevening` |
| Exam | `/exams/ielts` |
| Visa + home country | `/visa/australia/india` |
| Consultants by place | `/consultants/<state>/<city>/<area>` |

The complete list of templates is in `frontend/lib/page-map.ts`.

## 4. Content rules

- Headings highlight the words that define the page (country, subject, level, home country).
- Courses appear second, directly after the overview.
- A page about one country does not show comparisons with other countries.
- Visa pages ask students to confirm on the official immigration site before applying.
- Consultant cards show Universta's helpline, not the consultant's own phone or email. Consultants are not described as verified or rated; "top" means the most complete listings.

## 5. How content is managed

Editors work in **Directus**, a content management system (CMS). No coding is needed to change text or publish content.

| Role | Can do |
|---|---|
| Editor | Write and edit content. Cannot publish new items or delete |
| Reviewer | Check and publish content |
| Administrator | Everything, including users and settings |

**Publishing flow:** draft -> pending review -> published -> archived. Visitors only see published content.

An editor's change to an item that is *already published* goes live at once, and reviewers are notified.

The CMS also provides:

- A visual editor: click a text on the page to edit it, and preview drafts
- Scheduled publishing and expiry dates
- Automatic redirects when a page address changes
- Notifications for content waiting for review and for new enquiries
- Dashboards for the review queue, content health and leads

## 6. Where the information comes from

| Content | Source and state |
|---|---|
| Exams | 57 guides, researched mainly from exam bodies' pages in December 2026. Some fees are estimates and need a re-check |
| Scholarships | 29 scholarships, read on the funders' own pages (checked 29 December 2026). Stored in the website code, not yet in the CMS |
| Visa | Collected from agency and aggregator pages. **Not yet verified on official sites** |
| Consultants | 7,455 listings, researched in October 2026. 1,653 have no confirmed study-abroad focus. Detailed profiles are filled for only part of them |
| Subjects, countries, universities, courses | Stored in the database and managed in the CMS |

## 7. Technology

| Part | Technology |
|---|---|
| Website | Next.js 15, React 19, TypeScript, Tailwind CSS 4 |
| API | Python, FastAPI, SQLAlchemy 2, Alembic |
| Database | PostgreSQL 16 |
| CMS | Directus 11 |
| Production | Docker Compose, Caddy (HTTPS), Redis |

## 8. How it fits together

```
Editors  -> Directus (CMS) -> PostgreSQL <- API (FastAPI) <- Website (Next.js) <- Visitors
```

- The CMS and the API share one database.
- The website gets its content from the API. Visitors' browsers never contact the API or database directly.
- Published changes normally appear within about 30 seconds, or sooner when the CMS clears the website cache.

| Folder | Contents |
|---|---|
| `frontend/` | Website |
| `backend/` | API, database structure, CMS setup scripts |
| `deploy/` | Production setup and instructions |
| `docs/`, `data/` | Documentation and source data |

## 9. Hosting plan

The production setup is prepared for one DigitalOcean server:

- Website on the main domain and CMS on `cms.<domain>`, both with automatic HTTPS
- API, database and Redis closed to the internet
- A backup script for daily database backups, kept for 14 days by default

Setup, go-live checks, updates and rollback are covered in `deploy/README.md`.

## 10. Security and privacy

- CMS access is controlled by role. Two-factor sign-in for reviewers and administrators is a go-live step.
- Formatted CMS content is cleaned before it is shown.
- The enquiry API has a hidden-field spam check but no rate limiting.
- Passwords and keys are kept out of the code repository.

## 11. Open items before launch

### Must be resolved

| Item | Current state |
|---|---|
| **Advice forms do not save leads** | Both forms show "Thanks - we've got it", but nothing is sent or stored. The API can already receive enquiries; the forms need connecting |
| **Illustrative figures on subject pages** | University counts, tuition, living costs, salaries and job demand are made up. The tables are labelled "illustrative"; the headline cards ("100+ universities", "$12k-$40k") are not |
| **Visa data is unverified** | Each guide needs checking against the official immigration site |
| **Privacy, Terms and Cookies pages** | Footer links exist but lead nowhere |

### Should be resolved

| Item | Current state |
|---|---|
| Home page | Not built; `/` sends visitors to `/subjects` |
| Search engine visibility | Exams, scholarships, visa and consultants are deliberately hidden from search engines until their data is confirmed. There is no sitemap or robots file |
| Placeholders | Some pages still show bracketed values such as `[NUMBER]` |
| Newsletter box | Not connected |
| Footer links | About us, Contact, Careers, Press and the Partners links lead nowhere |
| Saved items | Items can be saved, but there is no page that lists them |
| Analytics | Uses Vercel Analytics, which is made for sites hosted on Vercel. Needs a decision, as the plan is DigitalOcean |
| Automated tests | None; checks are manual |

The detailed list of temporary data is in `frontend/DUMMY_DATA_LOG.md`.

## 12. Glossary

| Term | Meaning |
|---|---|
| CMS | The tool editors use to manage content (Directus) |
| API | The service that passes content from the database to the website |
| Specialization | A narrower field within a subject, such as Finance within Business |
| Home country | The country the student comes from |
| Destination | The country the student wants to study in |
| Template | One page design reused for many pages |

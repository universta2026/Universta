# Universta

Study-abroad website. It is one design system, not a set of separate pages.

- `frontend/` Next.js 15 (App Router), React 19, TypeScript
- `backend/` FastAPI, SQLAlchemy 2, Alembic, Postgres, Directus (CMS)
- `deploy/` production Docker Compose and Caddy (see `deploy/README.md`)
- `docs/PROJECT_DOCUMENTATION.md` full reference. Parts may be out of date, so check the code.

## Backend and data

- The backend and live database run on a teammate's machine, reached through ngrok. The URL is `API_URL` in `frontend/.env.local`. Do not look for a local database or start Docker unless asked.
- Before data work, send one request to the API. `ERR_NGROK_8012` means the tunnel is up but the app behind it is not: report it, don't debug the frontend.
- Send requests one at a time, about 1 per second. The tunnel drops under bursts.
- Before blaming the backend for an error, rule out your own change.
- After pulling backend changes, the backend owner must run `alembic upgrade head` and restart. Say so when it applies.
- Do not run `backend/scripts/tools/coverage_audit.py` in full (about 1 hour of requests) until asked.

## Commands

- Frontend: `npm run dev` in `frontend/`
- Type check: `npx tsc --noEmit` in `frontend/`
- API: `python -m uvicorn app.main:app --reload --port 8000` in `backend/`

## Do

- Reuse shared components before writing markup: `components/shared/ui.tsx` (`Band`, `DataTable`, `Faq`, `Note`, `NotAvailable`, `StatCards`), `SectionBands`, `CoursePanels` (`FactGrid`, `Panel`), `Flag`, `VisaSummary`. Extend one if it lacks something.
- Use the styles in `app/universta.css`.
- Keep code minimal and limited to the task.
- Load the changed page and check it before calling it done, at desktop and phone width for UI work. Say what you did not verify.
- Render CMS HTML with `RichText` (or `stripHtml` for plain text).
- Pass only serializable props from server to client components (no functions).
- Visa data comes from the visa guides. Show it with `VisaSummary`.
- When you add made-up or placeholder data, record it in `frontend/DUMMY_DATA_LOG.md`, and remove the entry once it is real.

## Don't

- Don't run `next build` or a second `next dev` inside `frontend/` while a dev server is running (port 3000 or 3001). Both write `.next` and break the running site. Test in a copy elsewhere.
- Don't stop a server you didn't start.
- Don't commit or push unless asked at that moment.
- Don't delete untracked files or data without listing them and getting approval.
- Don't present guessed or unverified figures (fees, visa, student numbers) as facts.
- Don't add new tables, endpoints, retries or dummy data without asking.
- Don't remove or reorder existing page sections unless asked.

## Page content rules

- Hero headings: every word that defines the page (country, subject, specialization, level, home country, "international student") gets the blue highlight using `{ }` in the title.
- A page scoped to one country shows no cross-country sections (where to study, costs by country, compare countries).
- Hero form: the first popular country is the page's destination, never the home country. The home country comes first only in the "Pick your home country" grid (visitor location, India as fallback).
- Home-country pair pages, section order: overview, eligibility, subjects/specializations, courses, universities, exams, scholarships, then the rest.

## When unsure

If a request can be read two ways (which page, which component, which data), ask one short question before building.

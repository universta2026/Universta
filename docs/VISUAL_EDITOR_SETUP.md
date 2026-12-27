# Directus Visual Editor – how it is configured

Editors open the real Next.js site inside Directus, click a piece of text and edit that field in a side
drawer/popover. Auth, roles, revisions and the activity log stay in Directus. FastAPI still only reads the
database (architecture rules 2 and 3 are not touched).

Tested with Directus 11.17.4 (field access checks need Directus >= 11.16 and `@directus/visual-editing` >= 2.0).

```
Directus Visual Editor module (:8055)
   └─ iframe ─> Next.js site (:3000) ── fetch ──> FastAPI (:8000) ──> PostgreSQL
                  │  elements carry data-directus="collection:..;item:<id>;fields:..;mode:.."
                  └─ @directus/visual-editing apply() draws the edit overlays and talks to Directus
```

---

## 1. What was changed in the code

### Backend
| File | Change |
|---|---|
| `backend/app/routers/pages.py` | `GET /api/pages/{page_key}` also returns `ids`: `{section_key: {content_key: page_content row id}}` |
| `backend/app/schemas/schemas.py` | `PageContentOut` has a new optional field `ids` (additive, existing clients are not affected) |
| `backend/docker-compose.yml` | Directus env vars for the iframe (see section 2) |

Restart uvicorn after pulling (or run it with `--reload`) so `/api/pages` returns `ids`.

### Frontend
| File | Change |
|---|---|
| `frontend/package.json` | new dependency `@directus/visual-editing` (^2.1.0) |
| `frontend/lib/visual-editing.ts` (new) | helpers `editAttr`, `pageEdit`, `itemEdit` that build the `data-directus` attribute |
| `frontend/components/layout/VisualEditingInit.tsx` (new) | client component: calls `apply()` only when the site runs inside an iframe, removes overlays on navigation |
| `frontend/app/layout.tsx` | mounts `<VisualEditingInit />` |
| `frontend/lib/api.ts` | `getPageContent` keeps the row ids under the reserved section `__ids` as `{"section.key": id}` so the existing `text()` calls are unchanged |
| `frontend/.env.local` (not committed) | `NEXT_PUBLIC_DIRECTUS_URL=http://localhost:8055` |

The attribute string is built by our own helper (same format as the library's `setAttr()`), so server
components do not import a browser-only package. The attributes contain only collection name, row id and
field names. No content or secrets.

### Elements that are editable today
| Where | Collection | Fields |
|---|---|---|
| Subject, level, specialization pages: "about" and "why" blocks, and all cards (`SubjectBlocks.tsx`) | `subject_sections` | title, subtitle, body, url |
| Country pages: every block and card (`StudyAbroadCountryView.tsx`) | `country_sections` | title, subtitle, body, url |
| `/studyabroad` hero title and intro | `page_content` | content_value |
| "Study <subject> in <country> for students from <home>" pages (`StudyAbroadFromView.tsx`): overview, eligibility, application, visa, cost, exams, scholarships, intakes, courses, universities, FAQ | `international_student` | the block's own fields, e.g. `visa_title,visa_body`. **Only blocks an editor has written (an override row) are clickable.** Text built from templates has no row. Inside the editor a yellow strip says so and links to "add an item" in Directus (`OverrideHint.tsx`). `backend/directus_setup/international_student.py` sets up the form and the editor permissions. |

### What is clickable automatically (preview mode, step 5)
In preview mode (the Visual Editor opens `/api/draft`) `lib/api.ts` appends an invisible marker (`lib/stega.ts`, 74 zero-width
characters at the END of the string) to every editable text it receives from FastAPI, and `components/layout/VisualEditingInit.tsx`
turns each marker into `data-directus` on the element that shows the text. So without any change in a page component these
are clickable:

| What | Collection / field |
|---|---|
| every `text(content, ...)` text whose `page_content` row exists | `page_content.content_value` |
| names and descriptions of subjects and specializations | `subjects` / `specializations`: `name`, `description` |
| university names | `universities.name` |
| country descriptions (country NAMES are not marked: the code compares them with literals) | `countries.description` |

Visitors never receive a marker. A text is only clickable when its `page_content` row exists:
`python backend/directus_setup/05_seed_page_text.py` creates the missing rows from the defaults written in the code (it never touches
an existing row and skips keys whose default differs between pages). Texts whose default is built at run time
(`` `Where to study ${short}` ``) have no row yet. The defaults in the code are only used while a row is missing, so once
seeded, change a text in Directus (not in the code).
Blocks that are columns of a parent row (a subject's "about", a country's "visa") carry `edit` in the API response (preview only) so the
editor opens the real row. Use `blockEdit(item, ...)` for items from the API and `itemEdit(...)` for ids you know.

### How to make another element editable
- Text from `page_content` (`text(content, "section", "key", fallback)`): add the spread to the element
  ```tsx
  import { pageEdit } from "@/lib/visual-editing";
  <h2 {...pageEdit(content, "section", "key")}>{text(content, "section", "key", "Default")}</h2>
  ```
  It only works when a row exists in `page_content` for that key. If the text comes from the code
  fallback there is no row, so no overlay.
- A `subject_sections` / `country_sections` item:
  ```tsx
  <div {...itemEdit("country_sections", item.id, ["title", "body"])}>
  ```
  Third argument is the field list; a fourth argument sets the mode (`"drawer"` default, `"modal"`, `"popover"`).

---

## 2. Docker / Directus environment (`backend/docker-compose.yml`)

```yaml
CONTENT_SECURITY_POLICY_DIRECTIVES__FRAME_SRC: "http://localhost:3000"  # allow Directus to show the site in an iframe (critical)
CORS_ENABLED: "true"
CORS_ORIGIN: "http://localhost:3000"
CACHE_AUTO_PURGE: "true"                                                 # edits show up without waiting for cache expiry
```

Apply with `docker compose up -d directus` (a plain restart does not pick up compose changes).
In production set the FRAME_SRC and CORS_ORIGIN values to the real site URL (comma-separate several).

---

## 3. One-time setup inside Directus (admin)

1. **Settings → Project Settings → Visual Editor**: add the site URL, e.g. `http://localhost:3000/`.
   - No leading or trailing spaces. A leading space made Directus report "not added".
   - Click the Save check mark at the top right.
2. **Settings → Project Settings → Modules**: make sure **Visual Editor** is enabled. Saved as `module_bar` in `directus_settings`.
3. **Roles and policies** for editors (Directus 11: Settings → Access Policies, attach the policy to the role):
   - Role has **App Access** on, **Admin Access** off.
   - Policy permissions:

   | Collection | Read | Create | Update | Delete |
   |---|---|---|---|---|
   | `page_content`, `subject_sections`, `country_sections` | yes | yes | yes | optional |
   | `subjects`, `specializations`, `countries`, `study_levels` | yes | optional | yes | no |

   Update permission on a field is what makes its overlay clickable; elements without it stay inert.
   Optionally restrict fields (e.g. hide `slug`) with Custom permissions.
4. Log in as an editor and open **Visual Editor** in the left module bar.

To check what is saved:
```
docker compose exec -T db psql -U abroad -d abroad -c "select visual_editor_urls from directus_settings;"
```

---

## 4. Running it locally

```
cd backend  && docker compose up -d            # PostgreSQL + Directus
cd backend  && uvicorn app.main:app --reload   # FastAPI (:8000)
cd frontend && npm run dev                      # Next.js (:3000)
```
Then open http://localhost:8055 -> Visual Editor.

---

## 5. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Module says the URL is not added | Stray space in the URL, or settings not saved. Re-enter and save; hard-refresh (Ctrl+Shift+R) |
| No Visual Editor icon for an editor | Module disabled in Project Settings, role has no App Access, or the user has not re-logged in |
| Site is blank in the editor | Next.js not running on :3000, or `FRAME_SRC` not applied (recreate the container, check with `docker compose exec directus env`) |
| Overlays never appear | Site must be loaded inside the editor; check `NEXT_PUBLIC_DIRECTUS_URL`; check the browser console |
| An element has no overlay | The user has no Update permission on that field, or the text has no `page_content` row (code fallback), or the element was not wired yet |
| Edit saved but site shows old text | The site reads published data via FastAPI with `revalidate: 30`, so wait up to ~30 s |
| `/studyabroad` hero has no overlay | FastAPI running an old copy; restart it so `/api/pages` returns `ids` |

---

## 6. Known limitations / next steps

- ~~Only the elements in section 1 are wired~~ done (step 5): see "What is clickable automatically". Not wired: country and study-level names, text defaults built at run time, `international_student` blocks that have no override row.
- ~~`page_content.content_value` JSON code editor~~ done: the column is TEXT (migration `j1f8b6c2e5a9`) and edited as plain text.
- ~~Names and descriptions not wired~~ done (step 5), except country / level names.
- ~~No draft preview~~ done (step 4): the Visual Editor opens `{SITE_URL}/api/draft`, which turns on Next.js draft mode for logged-in CMS users; the site then also shows `draft` and `pending_review` items (never `archived`). See `backend/directus_setup/04_preview.py`. Needs `PREVIEW_TOKEN` (backend/.env) = `API_PREVIEW_TOKEN` (frontend/.env.local).
- `data-directus` attributes are always present in the public HTML (only ids and field names). The docs suggest rendering them only inside the editor; that would make pages dynamic, so it was not done.

Reference: https://directus.com/docs/guides/content/visual-editor/frontend-library ,
https://directus.com/docs/frameworks/nextjs/visual-editor

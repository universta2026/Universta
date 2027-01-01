# directus_setup

Every Directus configuration change lives here as an idempotent script (safe to re-run, also on production).
Credentials: `DIRECTUS_URL`, `DIRECTUS_EMAIL`, `DIRECTUS_PASSWORD` (an admin) in the environment or `backend/.env`.
Generated admin passwords go to `.credentials.txt` (git-ignored).

| Script | Purpose |
|---|---|
| `01_access.py` | Real admin user, roles Administrator / Reviewer / Editor, policies, fixes the "Editor inherits Administrator" bug, password policy |
| `02_permissions.py` | Declarative permissions for Editor and Reviewer (rebuilt on every run) + fixes the broken `uuid` flag on foreign-key fields |
| `02_permissions_check.py` | Creates temporary users, tests allowed and forbidden actions on a throw-away subject, cleans up |
| `03_editor_ui.py` | Sidebar folders, friendly names, status colours, university field groups, bookmarks, Review-queue dashboard, branding |
| `03_editor_ui_check.py` | Checks bookmarks, dashboard and plain-text page content as real editor / reviewer users |
| `04_preview.py` | Visual Editor opens in preview mode; Preview link on each collection |
| `04_preview_check.py` | End-to-end check: visitor vs preview on the API and the site, with throw-away drafts |
| `05_seed_page_text.py` | Creates the missing `page_content` rows from the default texts in the frontend code (`--dry-run` to preview) |
| `05_wiring_check.py` | Renders pages in preview mode, runs the real scanner (jsdom), checks every clickable target exists |
| `06_flows.py` | Flows: clear website cache on any content change, notify reviewers on pending_review, stamp published_at / reviewed_by, announce new enquiries (every minute) |
| `06_flows_check.py` | Tests each flow by its effect (about 4 minutes): notifications, stamps, a stale-vs-fresh cache control, an enquiry through the API |
| `06b_tools_check.py` | Tests the editor tools end to end (about 2 minutes): scheduling, redirects + the real middleware, enquiry reminders and assignment, dashboards, saved views |
| `06b_middleware_check.mjs` | Helper of the above: runs the real `frontend/middleware.ts` in Node against the real API |
| `06c_edit_notice_check.py` | Tests the 'Published content was edited' notification (about 30 s) |
| `international_student.py` | Editing screen of the `international_student` collection |
| `visa.py` | Editing screens of `visa_guides` and `visa_pairs` (student visa pages): grouped fields, list editors |
| `exams.py` | Editing screens of the exam collections (`/exams`, `/exams/<slug>`): one form per exam with a group per page section, list editors, sections and countries edited inside the exam. Run after `03_editor_ui.py`, then run `02_permissions.py` again |

Rules: one policy per role. Editors set status only to draft / pending_review; only Reviewers publish.

Exams: `exams` has a status like other content. `exam_sections` and `exam_place_map` have none: they are live when their exam is published, editors may change them, and flow 9 tells reviewers when an editor changes one of a published exam. `exam_categories` and `exam_places` are reviewer-only lookup lists. Directus cannot edit tables with a composite primary key, so both child tables have a uuid `id`. After a migration creates or recreates tables, clear the Directus system cache (`POST /utils/cache/clear?system=true`) or Directus does not see them.

Planned: 07 production config.

Notes on flows
- Visitor enquiries are written by FastAPI straight into the database, so Directus never sees them being created: flow "New enquiries" polls `enquiries.notified_at` instead of using an item-created trigger.
- A blocking (filter) flow only changes the saved data when its `return` option names a result (here `$last`).
- Directus emails every in-app notification to its recipient. Without SMTP that logs "Could not send notification via mail" (harmless). Configure SMTP in step 7 and the alerts arrive by email too.
- The cache secret is not stored in a flow: it comes from the container environment (`FLOWS_ENV_ALLOW_LIST` in docker-compose.yml).

Editor tools (flows in 06_flows.py, screens in 03_editor_ui.py, rules in 02_permissions.py)
- Scheduling: `publish_at` (reviewers only) publishes a draft / pending item, `expire_at` (editors may set it) archives a published one. Checked every minute; both dates are cleared afterwards so a later change of status is not undone.
- Redirects: changing a slug (subject, specialization, country, university) saves the old address in `redirects` automatically; reviewers can add more by hand. `frontend/middleware.ts` applies them (list cached for 30 s). A new `middleware.ts` is only loaded after restarting `npm run dev`.
- Dashboards (Insights): Review queue, Content health, Leads. Saved views: Scheduled, Expiring in 30 days, and for enquiries a Kanban Board, My enquiries, Unassigned, Overdue.
- Enquiries: new ones are announced within a minute, one still "new" after 24 hours gets one reminder (checked every 15 minutes), assigning one notifies the assignee.
- Editing published content: an editor's change to a published item goes live at once (this is how the Visual Editor works). Reviewers and administrators are notified (who, what, link; silent for their own edits, drafts and repeat saves within 10 minutes). Check it in the saved view "Changed in the last 7 days" of each collection; undo it from the item's Revisions. If you later want editors' changes held until approval, the alternative is a "proposed changes" queue instead of live edits.

"""Step 3 - the editing experience in Directus. Presentation only: it never touches a row of content and never changes the
database schema. Idempotent.

    python directus_setup/03_editor_ui.py          (admin credentials, see common.py)

  1. Sidebar: collections sorted into folders (Study Destinations, Subjects & Levels, Universities, Exams, Site Text, Leads),
     friendly names, icons, notes and display templates; technical tables (alembic_version, join tables) hidden.
  2. Fields (page_content.content_value became TEXT in migration j1f8b6c2e5a9): interface for every field that had none, one status look everywhere (coloured labels), notes on slugs,
     `universities` split into collapsible groups, `enquiries` readable, `page_content` edited as plain text (it was a raw
     JSON code editor) with the three keys locked once a row exists.
  3. Bookmarks (saved views) for the review queue: "Pending review", "Drafts", "Needs verification", "New enquiries".
  4. Insights dashboard "Review queue": how many items wait for review.
  5. Branding and appearance: project name, colour, logo, login page text, and the Universta blue / white theme
     (light by default; overrides the stock purple Directus theme, also in dark mode).
"""
import json
import mimetypes
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from common import URL, call, login, q

BLUE = "#033EFF"
FRONTEND_PUBLIC = Path(__file__).resolve().parents[2] / "frontend" / "public"

STATUS_CHOICES = [
    {"text": "Draft", "value": "draft", "foreground": "#4B5563", "background": "#E5E7EB"},
    {"text": "Pending review", "value": "pending_review", "foreground": "#92400E", "background": "#FDE68A"},
    {"text": "Published", "value": "published", "foreground": "#065F46", "background": "#A7F3D0"},
    {"text": "Archived", "value": "archived", "foreground": "#991B1B", "background": "#FECACA"},
]
STATUS_COLLECTIONS = ["countries", "country_sections", "international_student", "page_content", "specializations",
                      "study_levels", "subjects", "subject_sections", "universities", "courses", "visa_guides", "visa_pairs", "exams"]

# folder id -> (label, icon, note)
FOLDERS = {
    "grp_destinations": ("Study Destinations", "public", "Country pages and the 'students from X studying in Y' pages."),
    "grp_subjects": ("Subjects & Levels", "school", "Subjects, specializations, study levels and the blocks on their pages."),
    "grp_universities": ("Universities", "account_balance", "University profiles."),
    "grp_exams": ("Exams", "quiz", "Study-abroad exams: the /exams page and one page per exam."),
    "grp_site": ("Site Text", "article", "Texts that appear on the website pages and the popular searches."),
    "grp_leads": ("Leads", "contact_mail", "Enquiries sent by visitors. Personal data: reviewers only."),
}
# collection -> (folder, label singular, label plural, icon, note, display template)
COLLECTIONS = {
    "countries": ("grp_destinations", "Country", "Countries", "flag", "One row per destination country (and home country).", "{{name}}"),
    "country_sections": ("grp_destinations", "Country page block", "Country page blocks", "view_agenda", "Blocks and cards on a country page: why study here, visa, cost, ...", "{{section}} - {{title}}"),
    "international_student": ("grp_destinations", "Home to destination page", "Home to destination pages", "travel_explore", "Reviewed facts for one home country to one destination (optionally one subject). Empty sections keep the automatic text.", "{{destination_country_id.name}} ← {{home_country_id.name}} · {{subject_id.name}}"),
    "visa_guides": ("grp_destinations", "Visa guide", "Visa guides", "flight_takeoff", "Student-visa facts of one destination country (page /student-visa/<country>). Take every figure from the government site and fill the source links and the date checked.", "{{country_id.name}}"),
    "visa_pairs": ("grp_destinations", "Visa for home country", "Visa for home countries", "badge", "What differs for a student from one home country going to one destination (page /student-visa/<country>/<home>).", "{{destination_country_id.name}} ← {{home_country_id.name}}"),
    "subjects": ("grp_subjects", "Subject", "Subjects", "menu_book", "Fields of study. Each has its own page.", "{{name}}"),
    "specializations": ("grp_subjects", "Specialization", "Specializations", "science", "Specializations inside a subject.", "{{name}}"),
    "study_levels": ("grp_subjects", "Study level", "Study levels", "layers", "Foundation, Bachelor's, Master's ... Fixed list: ask an administrator to add one.", "{{name}}"),
    "subject_sections": ("grp_subjects", "Subject page block", "Subject page blocks", "view_agenda", "Blocks and cards on subject, level and specialization pages.", "{{section}} - {{title}}"),
    "universities": ("grp_universities", "University", "Universities", "school", "University profiles. Use the bookmarks to find the ones that need checking.", "{{name}} ({{city}}, {{country_name}})"),
    "courses": ("grp_universities", "Course", "Courses", "menu_book", "Courses crawled from official university sites. Draft until a reviewer checks the name, level, subjects and fees against the source page.", "{{name}} ({{level}})"),
    "exams": ("grp_exams", "Exam", "Exams", "quiz", "One exam: its card on /exams and its page /exams/<slug>. Sections and the countries where it is used are edited inside the exam. An empty fact shows 'Not available': never fill one by guessing.", "{{name}}"),
    "exam_sections": ("grp_exams", "Exam section", "Exam sections", "segment", "The sections (papers) of an exam: one tab each in the Syllabus of the exam page. Easiest to edit from the exam itself.", "{{exam_slug.name}} · {{name}}"),
    "exam_categories": ("grp_exams", "Exam group", "Exam groups", "category", "The six groups of exams (tabs on /exams). Reviewers only.", "{{tab_label}}"),
    "exam_places": ("grp_exams", "Exam country", "Exam countries", "public", "Countries and territories for 'search by country' on /exams: the languages universities ask for and the entrance exam. The name must be spelled as in Countries. Reviewers only.", "{{name}}"),
    "page_content": ("grp_site", "Page text", "Page text", "article", "Texts on the pages (headings, buttons, intros). The three key fields only say WHERE a text appears: do not change them.", "{{page_key}} / {{section_key}} / {{content_key}}"),
    "popular_searches": ("grp_site", "Popular search", "Popular searches", "trending_up", "Suggested searches shown on the site.", "{{label}}"),
    "redirects": ("grp_site", "Redirect", "Redirects", "alt_route", "Old address to new address. Created automatically when a slug changes; reviewers can add more (for example for a campaign link).", "{{from_path}} → {{to_path}}"),
    "enquiries": ("grp_leads", "Enquiry", "Enquiries", "mail", "Messages from visitors. Personal data: handle with care.", "{{full_name}} · {{email}}"),
}
HIDDEN = ["alembic_version", "subject_study_levels", "university_specializations", "university_study_levels", "university_subjects",
          "course_subjects", "course_specializations", "exam_place_map"]

SLUG_NOTE = "Part of the page address. Changing it breaks existing links to the page: ask a reviewer."

# universities: collapsible groups
UNI_GROUPS = [
    ("g_u_basics", "Basics", "badge", "open", ["name", "acronym", "name_local", "slug", "status", "is_popular", "institution_type", "ownership", "official_category", "founded_year", "website"]),
    ("g_u_location", "Location", "location_on", "closed", ["country_id", "country_name", "country_code", "continent", "region", "city", "other_campus_cities"]),
    ("g_u_students", "Students", "groups", "closed", ["total_students", "international_students", "international_students_status"]),
    ("g_u_rank", "Rankings", "leaderboard", "closed", ["qs_rank", "qs_year", "qs_source"]),
    ("g_u_quality", "Data quality", "fact_check", "closed", ["data_confidence", "needs_verification", "sources", "display_order"]),
    ("g_u_ids", "Identifiers", "tag", "closed", ["ror_id", "wikidata_id", "official_register_id"]),
]
M2O_NAME = {"interface": "select-dropdown-m2o", "options": {"template": "{{name}}"}, "display": "related-values", "display_options": {"template": "{{name}}"}}
M2O_USER = {"interface": "select-dropdown-m2o", "options": {"template": "{{first_name}} {{last_name}}"}, "display": "related-values", "display_options": {"template": "{{first_name}} {{last_name}}"}}


# ---- Directus appearance: Universta blue / white (names follow Directus' --theme--* CSS variables) ----
# Brand tokens from frontend/app/universta.css: blue #033EFF, ink #0A0E27, cloud #F5F7FB, line #E3E7F2, amber #FFB020.
THEME_LIGHT = {
    "borderRadius": "8px",
    "fonts": {"display": {"fontFamily": "Montserrat, system-ui, sans-serif", "fontWeight": "700"},
              "sans": {"fontFamily": "Inter, system-ui, sans-serif", "fontWeight": "500"}},
    "foreground": "#0A0E27", "foregroundAccent": "#0A0E27", "foregroundSubdued": "#6B7189", "foregroundNormal": "#4A5068",
    "background": "#FFFFFF", "backgroundNormal": "#F5F7FB", "backgroundAccent": "#E9EDF7", "backgroundSubdued": "#F8FAFE",
    "borderColor": "#E3E7F2", "borderColorAccent": "#C9CEDD", "borderColorSubdued": "#EEF1F8",
    "primary": "#033EFF", "primaryBackground": "#EEF2FF", "primarySubdued": "#B4C5FF", "primaryAccent": "#0233D6",
    "secondary": "#FFB020", "secondaryBackground": "#FFF4DB", "secondarySubdued": "#FFE2A0",
    "success": "#12805C", "successBackground": "#E6F5EF", "successSubdued": "#BFE5D6", "successAccent": "#0E6648",
    "warning": "#B54708", "warningBackground": "#FFF1E0", "warningSubdued": "#FFD9AD", "warningAccent": "#8F3906",
    "danger": "#D92D20", "dangerBackground": "#FDECEA", "dangerSubdued": "#F9C4BF", "dangerAccent": "#B42318",
    "navigation": {
        "background": "#FFFFFF", "borderWidth": "1px", "borderColor": "#E3E7F2",
        # light module bar (the left icon strip) with a white logo tile; blue only marks the active module
        "project": {"background": "#FFFFFF", "foreground": "#0A0E27", "borderWidth": "1px", "borderColor": "#E3E7F2"},
        "modules": {"background": "#FFFFFF", "borderWidth": "1px", "borderColor": "#E3E7F2",
                    "button": {"foreground": "#6B7189", "foregroundHover": "#033EFF", "foregroundActive": "#FFFFFF",
                               "background": "transparent", "backgroundHover": "#EEF2FF", "backgroundActive": "#033EFF"}},
        "list": {"background": "#FFFFFF", "backgroundHover": "#F5F7FB", "backgroundActive": "#EEF2FF",
                 "foreground": "#4A5068", "foregroundHover": "#0A0E27", "foregroundActive": "#033EFF",
                 "icon": {"foreground": "#6B7189", "foregroundHover": "#0A0E27", "foregroundActive": "#033EFF"},
                 "divider": {"borderColor": "#E3E7F2"}},
    },
    "header": {"background": "#FFFFFF", "borderWidth": "1px", "borderColor": "#E3E7F2", "boxShadow": "0 1px 2px rgba(10,14,39,.05)",
               "headline": {"foreground": "#6B7189"}},
    "sidebar": {"background": "#F5F7FB", "foreground": "#4A5068", "borderWidth": "1px", "borderColor": "#E3E7F2",
                "section": {"toggle": {"background": "#FFFFFF", "foreground": "#0A0E27", "borderWidth": "1px", "borderColor": "#E3E7F2"}}},
    "form": {"field": {"input": {"background": "#FFFFFF", "backgroundSubdued": "#F5F7FB", "foreground": "#0A0E27", "foregroundSubdued": "#6B7189",
                                 "borderColor": "#C9CEDD", "borderColorHover": "#829EFF", "borderColorFocus": "#033EFF"}}},
    "popover": {"menu": {"background": "#FFFFFF", "boxShadow": "0 8px 24px rgba(10,14,39,.12)"}},
    # login page: white form panel with blue text and the colour logo; the blue is the artwork side
    "public": {"background": "#FFFFFF", "foreground": "#4A5068", "foregroundAccent": "#033EFF",
               "art": {"background": "#033EFF", "primary": "#4A72FF", "secondary": "#FFB020"},
               "form": {"field": {"input": {"background": "#FFFFFF", "foreground": "#0A0E27", "foregroundSubdued": "#6B7189",
                                            "borderColor": "#C9CEDD", "borderColorHover": "#829EFF", "borderColorFocus": "#033EFF"}}}},
}
# For people who choose dark in their profile: same brand on the ink colour, so it is never the stock purple.
THEME_DARK = {
    "borderRadius": "8px",
    "fonts": THEME_LIGHT["fonts"],
    "foreground": "#F5F7FB", "foregroundAccent": "#FFFFFF", "foregroundSubdued": "#A3A9BE", "foregroundNormal": "#C9CEDD",
    "background": "#0A0E27", "backgroundNormal": "#121738", "backgroundAccent": "#1B2150", "backgroundSubdued": "#0E1230",
    "borderColor": "#262C5C", "borderColorAccent": "#3A4180", "borderColorSubdued": "#1B2150",
    "primary": "#4A72FF", "primaryBackground": "#121A4D", "primarySubdued": "#2A3A8F", "primaryAccent": "#829EFF",
    "navigation": {"background": "#0E1230", "project": {"background": "#FFFFFF", "foreground": "#0A0E27"},
                   "modules": {"background": "#04124A"}, "list": {"backgroundActive": "#121A4D", "foregroundActive": "#829EFF",
                                                                "icon": {"foregroundActive": "#829EFF"}}},
}
CUSTOM_CSS = """/* Universta CMS: fonts of the Brand Kit (Montserrat headings, Inter text). Colours come from the theme settings. */
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@600;700;800&display=swap");
::selection { background: #DCE4FF; color: #0A0E27; }
"""


def upload(token: str, path: Path, title: str) -> str:
    """Upload a file once (matched by title) and return its id."""
    found = call("GET", "/files" + q(filter={"title": {"_eq": title}}, fields="id", limit=-1), token=token)["data"]
    for row in found:
        # the database row can outlive the file itself (storage wiped, container recreated): only trust one that can be served
        try:
            urllib.request.urlopen(urllib.request.Request(f"{URL}/assets/{row['id']}", headers={"Authorization": f"Bearer {token}"}), timeout=30).close()
            return row["id"]
        except urllib.error.HTTPError:
            # broken record: detach it from the settings (a foreign key points at it), remove it, upload again below
            cur = call("GET", "/settings?fields=project_logo,public_foreground,public_background,public_favicon", token=token)["data"]
            call("PATCH", "/settings", {k: None for k, v in cur.items() if v == row["id"]}, token)
            call("DELETE", f"/files/{row['id']}", token=token)
    boundary = uuid.uuid4().hex
    ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="title"\r\n\r\n{title}\r\n'
            f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\nContent-Type: {ctype}\r\n\r\n').encode() \
        + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(URL + "/files", data=body, method="POST", headers={
        "Authorization": f"Bearer {token}", "Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["data"]["id"]


def field(token: str, collection: str, name: str, meta: dict) -> None:
    call("PATCH", f"/fields/{collection}/{name}", {"meta": meta}, token)


def main() -> None:
    token = login()
    existing_collections = {c["collection"]: c for c in call("GET", "/collections", token=token)["data"]}

    # ---- 1. sidebar ----
    for i, (fid, (label, icon, note)) in enumerate(FOLDERS.items(), start=1):
        meta = {"icon": icon, "note": note, "sort": i, "collapse": "open", "hidden": False,
                "translations": [{"language": "en-US", "translation": label}]}
        if fid in existing_collections:
            call("PATCH", f"/collections/{fid}", {"meta": meta}, token)
        else:
            call("POST", "/collections", {"collection": fid, "meta": meta, "schema": None}, token)
    for i, (c, (folder, one, many, icon, note, template)) in enumerate(COLLECTIONS.items(), start=1):
        meta = {"group": folder, "icon": icon, "note": note, "display_template": template, "hidden": False, "sort": i,
                "translations": [{"language": "en-US", "translation": many, "singular": one, "plural": many}]}
        if c in ("country_sections", "subject_sections"):
            meta["sort_field"] = "display_order"
        if c in ("exams", "exam_sections", "exam_categories"):
            meta["sort_field"] = "sort_order"
        call("PATCH", f"/collections/{c}", {"meta": meta}, token)
    for c in HIDDEN:
        call("PATCH", f"/collections/{c}", {"meta": {"hidden": True, "group": None}}, token)

    # ---- 2. fields ----
    # status: same coloured look everywhere
    for c in STATUS_COLLECTIONS:
        field(token, c, "status", {
            "interface": "select-dropdown", "options": {"choices": [{"text": x["text"], "value": x["value"]} for x in STATUS_CHOICES]},
            "display": "labels", "display_options": {"choices": STATUS_CHOICES, "showAsDot": True}, "width": "half",
            "note": "Only 'Published' is shown on the website. Editors can pick Draft or Pending review; a reviewer publishes."})
    for c in ("countries", "specializations", "study_levels", "subjects", "universities"):
        field(token, c, "slug", {"interface": "input", "note": SLUG_NOTE, "width": "half"})
    for c in ("countries", "subjects", "specializations", "study_levels", "universities", "popular_searches"):
        field(token, c, "display_order", {"interface": "input", "width": "half", "note": "Lower numbers come first."})
    for c in ("countries", "study_levels"):
        field(token, c, "id", {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"]})
    for f_ in ("name", "slug"):
        field(token, "study_levels", f_, {"interface": "input", "width": "half"})
    field(token, "subjects", "created_by", {**M2O_USER, "readonly": True, "special": ["user-created", "m2o"], "width": "half"})

    # page_content: plain text instead of a JSON code box; keys locked once the row exists
    lock = [{"name": "Keys are locked once saved", "rule": {"_and": [{"id": {"_nnull": True}}]}, "readonly": True}]
    for i, k in enumerate(("page_key", "section_key", "content_key"), start=1):
        field(token, "page_content", k, {"interface": "input", "width": "third", "sort": i, "conditions": lock,
                                         "note": "Where the text appears. Do not change." if i == 1 else None})
    field(token, "page_content", "content_value", {
        "interface": "input-multiline", "width": "full", "sort": 4, "options": {"trim": False}, "special": None,  # was cast-json (JSONB column)
        "note": "The text shown on the website. Keep placeholders such as {count} exactly as they are."})
    field(token, "page_content", "status", {"sort": 5})

    # enquiries
    for i, (f_, m) in enumerate({
        "id": {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"]},
        "full_name": {"interface": "input", "readonly": True, "width": "half"},
        "email": {"interface": "input", "readonly": True, "width": "half"},
        "phone": {"interface": "input", "readonly": True, "width": "half"},
        "planned_intake": {"interface": "input", "readonly": True, "width": "half"},
        "preferred_country_id": {**M2O_NAME, "readonly": True, "width": "half"},
        "source_page": {"interface": "input", "readonly": True, "width": "half"},
        "status": {"interface": "select-dropdown", "width": "half",
                   "options": {"choices": [{"text": "New", "value": "new"}, {"text": "Contacted", "value": "contacted"},
                                           {"text": "In progress", "value": "in_progress"}, {"text": "Closed", "value": "closed"}]},
                   "display": "labels", "display_options": {"showAsDot": True, "choices": [
                       {"text": "New", "value": "new", "foreground": "#1E40AF", "background": "#DBEAFE"},
                       {"text": "Contacted", "value": "contacted", "foreground": "#92400E", "background": "#FDE68A"},
                       {"text": "In progress", "value": "in_progress", "foreground": "#5B21B6", "background": "#EDE9FE"},
                       {"text": "Closed", "value": "closed", "foreground": "#065F46", "background": "#A7F3D0"}]}},
        "assigned_to": {**M2O_USER, "width": "half", "note": "Who follows this enquiry up."},
        "internal_notes": {"interface": "input-multiline", "width": "full", "note": "Only the team sees this."},
        "created_at": {"interface": "datetime", "readonly": True, "width": "half", "display": "datetime", "display_options": {"relative": True}},
        "updated_at": {"interface": "datetime", "readonly": True, "hidden": True},
    }.items(), start=1):
        field(token, "enquiries", f_, {**m, "sort": i})

    # universities: collapsible groups
    existing = {f["field"] for f in call("GET", "/fields/universities", token=token)["data"]}
    sort = 1
    field(token, "universities", "id", {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"], "sort": sort})
    for gid, name, icon, start, members in UNI_GROUPS:
        sort += 1
        body = {"interface": "group-detail", "special": ["alias", "no-data", "group"], "sort": sort, "width": "full",
                "options": {"start": start, "headerIcon": icon}, "translations": [{"language": "en-US", "translation": name}]}
        if gid in existing:
            field(token, "universities", gid, body)
        else:
            call("POST", "/fields/universities", {"field": gid, "type": "alias", "meta": {**body, "field": gid, "collection": "universities"}}, token)
        for m in members:
            sort += 1
            extra = {}
            if m == "country_id":
                extra = {**M2O_NAME}
            elif m in ("needs_verification", "is_popular"):
                extra = {"interface": "boolean"}
            elif m == "other_campus_cities":
                extra = {"interface": "input-multiline"}
            elif m not in ("status", "slug", "display_order", "ownership", "data_confidence"):
                extra = {"interface": "input"}
            if m == "status":
                extra = {}
            field(token, "universities", m, {"group": gid, "sort": sort, "width": "half", **extra})
    for t in ("created_at", "updated_at"):
        sort += 1
        field(token, "universities", t, {"hidden": True, "readonly": True, "sort": sort})

    # scheduling: reviewers set publish_at, editors may set expire_at (see 02_permissions.py)
    SCHEDULED = ["countries", "country_sections", "subjects", "specializations", "subject_sections", "universities", "international_student"]
    for c in SCHEDULED:
        field(token, c, "publish_at", {"interface": "datetime", "width": "half", "display": "datetime", "display_options": {"relative": True},
                                       "note": "Reviewers only. At this time (checked every minute) a draft or pending item is published."})
        field(token, c, "expire_at", {"interface": "datetime", "width": "half", "display": "datetime", "display_options": {"relative": True},
                                      "note": "Optional. At this time a published item is archived and leaves the site (deadlines, intakes, offers)."})

    # redirects
    for i, (f_, m) in enumerate({
        "id": {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"]},
        "from_path": {"interface": "input", "width": "full", "required": True, "validation": {"_and": [{"from_path": {"_regex": "^/[^ ]*$"}}]},
                      "validation_message": "Start with / and use no spaces, for example /subjects/old-name", "note": "The old address, starting with /. Example: /subjects/old-name"},
        "to_path": {"interface": "input", "width": "full", "required": True, "validation": {"_and": [{"to_path": {"_regex": "^(/[^ ]*|https://[^ ]+)$"}}]},
                    "validation_message": "A path starting with / or a link starting with https://", "note": "Where visitors go instead: a path (/subjects/new-name) or an https:// link."},
        "permanent": {"interface": "boolean", "width": "half", "options": {"label": "Permanent (301, search engines move to the new address)"}},
        "match_children": {"interface": "boolean", "width": "half", "options": {"label": "Also redirect the pages below it"},
                           "note": "On: /subjects/old/bachelors goes to /subjects/new/bachelors."},
        "is_active": {"interface": "boolean", "width": "half", "options": {"label": "Active"}},
        "source": {"interface": "select-dropdown", "readonly": True, "width": "half",
                   "options": {"choices": [{"text": "Created automatically", "value": "auto"}, {"text": "Added by hand", "value": "manual"}]}},
        "note": {"interface": "input-multiline", "width": "full"},
        "created_at": {"interface": "datetime", "readonly": True, "width": "half", "display": "datetime", "display_options": {"relative": True}},
    }.items(), start=1):
        field(token, "redirects", f_, {**m, "sort": i})
    field(token, "enquiries", "sla_alerted_at", {"hidden": True, "readonly": True, "interface": "datetime"})

    # ---- 3. bookmarks (global saved views) ----
    def bookmark(collection: str, name: str, filt: dict, icon: str, color: str, fields: list[str], layout: str = "tabular", options: dict | None = None,
                 sort: list[str] | None = None) -> None:
        found = call("GET", "/presets" + q(filter={"_and": [{"bookmark": {"_eq": name}}, {"collection": {"_eq": collection}},
                                                             {"user": {"_null": True}}, {"role": {"_null": True}}]}, fields="id", limit=1), token=token)["data"]
        body = {"bookmark": name, "collection": collection, "layout": layout, "filter": filt, "icon": icon, "color": color,
                "layout_query": {"tabular": {"fields": fields, **({"sort": sort} if sort else {})}} if layout == "tabular" else {layout: {}},
                "layout_options": {layout: options} if options else None, "user": None, "role": None}
        call("PATCH", f"/presets/{found[0]['id']}", body, token) if found else call("POST", "/presets", body, token)

    cols = {"countries": ["name", "status"], "country_sections": ["section", "title", "country_id.name", "status"],
            "international_student": ["destination_country_id.name", "home_country_id.name", "subject_id.name", "status"],
            "page_content": ["page_key", "section_key", "content_key", "content_value", "status"],
            "specializations": ["name", "subject_id.name", "status"], "study_levels": ["name", "status"],
            "subjects": ["name", "status"], "subject_sections": ["section", "title", "subject_id.name", "status"],
            "universities": ["name", "country_name", "city", "qs_rank", "status"],
            "courses": ["name", "level", "university_id.name", "fee_status", "status"],
            "visa_guides": ["country_id.name", "visa_name", "last_verified", "is_reviewed", "status"],
            "visa_pairs": ["destination_country_id.name", "home_country_id.name", "last_verified", "is_reviewed", "status"],
            "exams": ["name", "category_id.tab_label", "fee_usd", "details_checked_on", "status"]}
    for c in STATUS_COLLECTIONS:
        bookmark(c, "Pending review", {"_and": [{"status": {"_eq": "pending_review"}}]}, "rate_review", "#F59E0B", cols[c])
        bookmark(c, "Drafts", {"_and": [{"status": {"_eq": "draft"}}]}, "edit_note", "#6B7280", cols[c])
    # what editors changed on live pages (their edits go live at once; reviewers are notified, this is the list to check)
    for c in STATUS_COLLECTIONS:
        bookmark(c, "Changed in the last 7 days", {"_and": [{"status": {"_eq": "published"}}, {"updated_at": {"_gt": "$NOW(-7 days)"}}]},
                 "history", "#F59E0B", [*cols[c][:-1], "updated_at", "status"], sort=["-updated_at"])
    bookmark("universities", "Needs verification", {"_and": [{"needs_verification": {"_eq": True}}]}, "fact_check", "#EF4444", cols["universities"])
    bookmark("universities", "Popular", {"_and": [{"is_popular": {"_eq": True}}]}, "star", "#F59E0B", cols["universities"])
    lead_cols = ["full_name", "email", "planned_intake", "assigned_to.first_name", "created_at", "status"]
    bookmark("enquiries", "New enquiries", {"_and": [{"status": {"_eq": "new"}}]}, "mark_email_unread", BLUE, lead_cols)
    # the board: one column per status; dragging a card to another column changes its status
    bookmark("enquiries", "Board", {}, "view_kanban", BLUE, [], layout="kanban", options={
        "groupField": "status", "titleField": "full_name", "textField": "planned_intake", "dateField": "created_at", "userField": "assigned_to",
        "showUngrouped": False})
    bookmark("enquiries", "My enquiries", {"_and": [{"assigned_to": {"_eq": "$CURRENT_USER"}}, {"status": {"_neq": "closed"}}]}, "person", "#12805C", lead_cols)
    bookmark("enquiries", "Unassigned", {"_and": [{"assigned_to": {"_null": True}}, {"status": {"_in": ["new", "contacted", "in_progress"]}}]}, "person_off", "#F59E0B", lead_cols)
    bookmark("enquiries", "Overdue (new for over 24 h)", {"_and": [{"status": {"_eq": "new"}}, {"created_at": {"_lt": "$NOW(-24 hours)"}}]}, "alarm", "#EF4444", lead_cols)
    bookmark("enquiries", "Closed", {"_and": [{"status": {"_eq": "closed"}}]}, "task_alt", "#6B7189", lead_cols)
    for c in SCHEDULED:
        bookmark(c, "Scheduled", {"_and": [{"status": {"_neq": "published"}}, {"publish_at": {"_nnull": True}}]}, "schedule", BLUE, [*(cols.get(c, ["name"])[:-1]), "publish_at", "status"])
        bookmark(c, "Expiring in 30 days", {"_and": [{"status": {"_eq": "published"}}, {"expire_at": {"_nnull": True}}, {"expire_at": {"_lt": "$NOW(+30 days)"}}]}, "event_busy", "#EF4444", [*(cols.get(c, ["name"])[:-1]), "expire_at", "status"])
    bookmark("redirects", "Created automatically", {"_and": [{"source": {"_eq": "auto"}}]}, "auto_fix_high", BLUE, ["from_path", "to_path", "match_children", "is_active", "created_at"])

    # ---- 4. Insights dashboards (panels are rebuilt on every run, so editing the lists below is enough) ----
    # The dashboard grid is measured in 18 px units and drawn at that size (Directus' "Fit to screen" button is off by default and not
    # remembered), so a layout wider than the window gets a horizontal scrollbar. Three cards per row, DASH_WIDTH = 63 units =
    # 1,134 px: fits a laptop window without scrolling. A row with fewer cards is stretched, so every row ends at the same edge.
    DASH_WIDTH, METRIC_H, CHART_H, PER_ROW = 63, 8, 12, 3

    def dashboard(name: str, icon: str, color: str, note: str, panels: list[dict]) -> None:
        found = call("GET", "/dashboards" + q(filter={"name": {"_eq": name}}, fields="id", limit=1), token=token)["data"]
        dash_id = found[0]["id"] if found else call("POST", "/dashboards", {"name": name, "icon": icon, "color": color, "note": note}, token)["data"]["id"]
        old = call("GET", "/panels" + q(filter={"dashboard": {"_eq": dash_id}}, fields="id", limit=-1), token=token)["data"]
        if old:
            call("DELETE", "/panels", [o["id"] for o in old], token)
        # rows first: PER_ROW metric cards share a row, a chart takes a whole row
        rows, current = [], []
        for pn in panels:
            if pn.get("type", "metric") == "metric":
                current.append(pn)
                if len(current) == PER_ROW:
                    rows.append(current)
                    current = []
            else:
                if current:
                    rows.append(current)
                    current = []
                rows.append([pn])
        if current:
            rows.append(current)
        y = 1
        for row in rows:
            n, x = len(row), 1
            base, extra = divmod(DASH_WIDTH, n)
            height = CHART_H if row[0].get("type", "metric") != "metric" else METRIC_H
            for i, pn in enumerate(row):
                width = base + (1 if i < extra else 0)
                kind = pn.get("type", "metric")
                opts = {"collection": pn["collection"], "filter": pn["filter"]}
                if kind == "metric":
                    opts |= {"field": "id", "function": "count"}
                else:
                    opts |= {"dateField": pn["date"], "valueField": "id", "function": "count", "precision": "day", "range": pn.get("range", "1 month"), "color": color}
                call("POST", "/panels", {"dashboard": dash_id, "name": pn["name"], "icon": pn.get("icon", icon), "color": pn.get("color", color), "show_header": True,
                                         "type": kind, "position_x": x, "position_y": y, "width": width, "height": height, "options": opts}, token)
                x += width
            y += height

    queue = [("Subjects", "subjects"), ("Subject blocks", "subject_sections"), ("Specializations", "specializations"),
             ("Country blocks", "country_sections"), ("Home to destination", "international_student"),
             ("Page text", "page_content"), ("Universities", "universities"), ("Courses", "courses"), ("Countries", "countries"),
             ("Exams", "exams")]
    dashboard("Review queue", "rate_review", "#F59E0B", "Content waiting for a reviewer.",
              [{"name": f"{label}: pending review", "collection": c, "filter": {"status": {"_eq": "pending_review"}}} for label, c in queue])

    EMPTY = lambda f: {"_or": [{f: {"_null": True}}, {f: {"_empty": True}}]}
    published = {"status": {"_eq": "published"}}
    dashboard("Content health", "health_and_safety", "#12805C", "What needs attention: gaps, items stuck in review, stale pages, scheduled changes.", [
        # row 1: missing content
        {"name": "Subjects without a description", "collection": "subjects", "filter": {"_and": [published, EMPTY("description")]}},
        {"name": "Specializations without a description", "collection": "specializations", "filter": {"_and": [published, EMPTY("description")]}},
        {"name": "Countries without a description", "collection": "countries", "filter": {"_and": [published, EMPTY("description")]}},
        # row 2: waiting too long for a reviewer
        {"name": "Subjects: in review for 7+ days", "collection": "subjects", "filter": {"_and": [{"status": {"_eq": "pending_review"}}, {"updated_at": {"_lt": "$NOW(-7 days)"}}]}, "color": "#F59E0B"},
        {"name": "Subject blocks: in review for 7+ days", "collection": "subject_sections", "filter": {"_and": [{"status": {"_eq": "pending_review"}}, {"updated_at": {"_lt": "$NOW(-7 days)"}}]}, "color": "#F59E0B"},
        {"name": "Country blocks: in review for 7+ days", "collection": "country_sections", "filter": {"_and": [{"status": {"_eq": "pending_review"}}, {"updated_at": {"_lt": "$NOW(-7 days)"}}]}, "color": "#F59E0B"},
        # row 3: old content and scheduled changes
        {"name": "Subjects not edited for 6 months", "collection": "subjects", "filter": {"_and": [published, {"updated_at": {"_lt": "$NOW(-180 days)"}}]}, "color": "#6B7189"},
        {"name": "Countries not edited for 6 months", "collection": "countries", "filter": {"_and": [published, {"updated_at": {"_lt": "$NOW(-180 days)"}}]}, "color": "#6B7189"},
        {"name": "Scheduled to publish: subjects", "collection": "subjects", "filter": {"_and": [{"status": {"_neq": "published"}}, {"publish_at": {"_nnull": True}}]}, "color": "#033EFF"},
        # row 4: universities, and what is about to expire
        {"name": "Universities without a website", "collection": "universities", "filter": {"_and": [published, EMPTY("website")]}},
        {"name": "Universities to verify", "collection": "universities", "filter": {"_and": [published, {"needs_verification": {"_eq": True}}]}, "color": "#EF4444"},
        {"name": "Expiring within 30 days: country blocks", "collection": "country_sections", "filter": {"_and": [published, {"expire_at": {"_lt": "$NOW(+30 days)"}}]}, "color": "#033EFF"},
    ])
    open_lead = {"status": {"_in": ["new", "contacted", "in_progress"]}}
    dashboard("Leads", "contact_mail", "#033EFF", "Enquiries from visitors: what is new, who handles it, what is overdue.", [
        {"name": "New", "collection": "enquiries", "filter": {"status": {"_eq": "new"}}},
        {"name": "New for over 24 hours", "collection": "enquiries", "filter": {"_and": [{"status": {"_eq": "new"}}, {"created_at": {"_lt": "$NOW(-24 hours)"}}]}, "color": "#EF4444"},
        {"name": "Open and unassigned", "collection": "enquiries", "filter": {"_and": [open_lead, {"assigned_to": {"_null": True}}]}, "color": "#F59E0B"},
        {"name": "In progress", "collection": "enquiries", "filter": {"status": {"_eq": "in_progress"}}},
        {"name": "Received in the last 7 days", "collection": "enquiries", "filter": {"created_at": {"_gt": "$NOW(-7 days)"}}},
        {"name": "Received in the last 30 days", "collection": "enquiries", "filter": {"created_at": {"_gt": "$NOW(-30 days)"}}},
        {"name": "Enquiries per day (30 days)", "type": "time-series", "collection": "enquiries", "filter": {}, "date": "created_at"},
    ])

    # ---- 5. branding ----
    logo = upload(token, FRONTEND_PUBLIC / "universta-logo.png", "Universta logo (colour)")  # module bar and login page: both white
    call("PATCH", "/settings", {
        "project_name": "Universta CMS", "project_descriptor": "Content management", "project_color": BLUE, "project_logo": logo,
        "public_foreground": logo, "public_note": "Universta content team. Sign in with your work account.",
        "default_language": "en-US",
        # appearance: always the light blue / white theme unless a person picks otherwise in their profile (was "auto" = dark on dark-mode PCs)
        "default_appearance": "light", "theme_light_overrides": THEME_LIGHT, "theme_dark_overrides": THEME_DARK, "custom_css": CUSTOM_CSS}, token)
    print("editor UI configured: folders, fields, bookmarks, dashboard, branding")


if __name__ == "__main__":
    main()

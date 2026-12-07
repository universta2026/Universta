"""Sets up the Directus editing screen of the international_student collection (overrides for one home country).

    python setup_directus_international_student.py
    DIRECTUS_URL=https://cms.example.com DIRECTUS_EMAIL=... DIRECTUS_PASSWORD=... python setup_directus_international_student.py

It only changes how the fields look and are grouped in Directus (dropdowns for countries / subject, rich-text editors,
list editors instead of raw JSON, one collapsible group per page section). It does not touch any row. Safe to re-run.
Defaults match the local docker-compose Directus.
"""
import json
import os
import sys
import urllib.error
import urllib.request

URL = os.environ.get("DIRECTUS_URL", "http://localhost:8055").rstrip("/")
EMAIL = os.environ.get("DIRECTUS_EMAIL", "admin@example.com")
PASSWORD = os.environ.get("DIRECTUS_PASSWORD", "123456789")
COLLECTION = "international_student"
EDITOR_POLICY = os.environ.get("DIRECTUS_EDITOR_POLICY", "Content Editing")


def call(method: str, path: str, body=None, token: str | None = None):
    req = urllib.request.Request(
        URL + path,
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r) if r.length != 0 else {}
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path} failed: {e.code} {e.read().decode()[:300]}")


TOOLBAR = ["undo", "redo", "bold", "italic", "underline", "h2", "h3", "numlist", "bullist", "link", "removeformat", "code"]
RICH = {"interface": "input-rich-text-html", "options": {"toolbar": TOOLBAR}, "width": "full"}


def lst(template: str, fields: list[dict]) -> dict:
    return {"interface": "list", "options": {"template": template, "addLabel": "Add item", "fields": fields}, "special": ["cast-json"], "width": "full"}


def sub(field: str, name: str, interface="input", width="half") -> dict:
    return {"field": field, "name": name, "type": "text" if interface != "input" else "string", "meta": {"field": field, "interface": interface, "width": width, "options": {"toolbar": TOOLBAR} if interface == "input-rich-text-html" else None}}


ITEMS = lst("{{title}}", [sub("title", "Title"), sub("subtitle", "Short description"), sub("body", "Details", "input-rich-text-html", "full"), sub("url", "Link (optional)")])
FAQ = lst("{{q}}", [sub("q", "Question", "input", "full"), sub("a", "Answer", "input-multiline", "full")])
TITLE = {"interface": "input", "width": "full"}
INTRO = {"interface": "input-multiline", "width": "full"}

# (group id, group name, note, fields in the group: name -> field meta)
GROUPS = [
    ("g_head", "Page head", "Title, intro and overview of the page. Usually the built-in text is fine: leave empty.", {
        "title": {**TITLE, "note": "Replaces 'Study <subject> in <country> for students from <country>'."},
        "meta_title": {**TITLE, "note": "Browser tab / Google title."},
        "intro": INTRO, "overview": RICH}),
    ("g_eligibility", "Eligibility", "Qualifications from the home country that are accepted, grades, equivalence.", {
        "eligibility_title": TITLE, "eligibility_body": RICH}),
    ("g_specializations", "Specializations", "Only the sentence above the list of specializations.", {"specializations_intro": INTRO}),
    ("g_courses", "Courses", "", {"courses_intro": INTRO, "courses": ITEMS}),
    ("g_universities", "Universities", "", {"universities_intro": INTRO, "universities": ITEMS}),
    ("g_exams", "Exams", "English tests, waivers for this home country, other exams.", {"exams_intro": INTRO, "exams": ITEMS}),
    ("g_scholarships", "Scholarships", "Funding open to students from this home country.", {"scholarships_intro": INTRO, "scholarships": ITEMS}),
    ("g_application", "Application", "Documents, legalisation, translation for this home country.", {
        "application_title": TITLE, "application_body": RICH}),
    ("g_visa", "Visa", "Most valuable section: application centre, processing time, exemptions for this home country.", {
        "visa_title": TITLE, "visa_body": RICH}),
    ("g_cost", "Cost", "Only figures specific to this home country.", {"cost_title": TITLE, "cost_body": RICH}),
    ("g_intakes", "Intakes", "", {"intakes_intro": INTRO, "intakes": ITEMS}),
    ("g_faq", "FAQ", "Questions applicants from this home country ask.", {"faq": FAQ}),
]

M2O = {"interface": "select-dropdown-m2o", "options": {"template": "{{name}}"}, "display": "related-values", "display_options": {"template": "{{name}}"}, "width": "half"}


def main() -> None:
    token = call("POST", "/auth/login", {"email": EMAIL, "password": PASSWORD})["data"]["access_token"]

    call("PATCH", f"/collections/{COLLECTION}", {"meta": {
        "icon": "travel_explore",
        "note": "Reviewed facts for one home country -> destination country (optionally one subject). Pages are built automatically; fill only the sections where you have real facts. An empty section keeps the automatic text.",
        "display_template": "{{destination_country_id.name}} ← {{home_country_id.name}} · {{subject_id.name}}",
        "sort_field": None,
    }}, token)

    existing = {f["field"] for f in call("GET", f"/fields/{COLLECTION}", token=token)["data"]}
    sort = 0

    def meta(field: str, m: dict, **extra) -> None:
        nonlocal sort
        sort += 1
        call("PATCH", f"/fields/{COLLECTION}/{field}", {"meta": {"sort": sort, **m, **extra}}, token)

    # special uuid: Directus makes the id itself when an editor creates an item (the table has no database default)
    meta("id", {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"], "width": "full"})
    meta("destination_country_id", {**M2O, "required": True, "note": "Where the student wants to study."})
    meta("home_country_id", {**M2O, "required": True, "note": "Country the student is applying from."})
    meta("subject_id", {**M2O, "width": "full", "note": "Leave EMPTY to apply to every subject (visa rules rarely depend on the subject). A row for one subject wins over the all-subject row, block by block."})
    meta("status", {"interface": "select-dropdown", "options": {"choices": [
        {"text": "Draft", "value": "draft"}, {"text": "Pending review", "value": "pending_review"},
        {"text": "Published", "value": "published"}, {"text": "Archived", "value": "archived"}]},
        "display": "labels", "width": "half", "note": "Only 'Published' rows are shown on the website."})
    meta("is_reviewed", {"interface": "boolean", "options": {"label": "Facts checked by an editor"}, "display": "boolean", "width": "half"})

    for gid, name, note, fields in GROUPS:
        sort += 1
        body = {"interface": "group-detail", "special": ["alias", "no-data", "group"], "sort": sort, "width": "full",
                "note": note or None, "options": {"start": "closed", "headerIcon": "edit_note"}}
        if gid in existing:
            call("PATCH", f"/fields/{COLLECTION}/{gid}", {"meta": body}, token)
        else:
            call("POST", f"/fields/{COLLECTION}", {"field": gid, "type": "alias", "meta": {**body, "field": gid, "collection": COLLECTION}}, token)
        # the group's display name
        call("PATCH", f"/fields/{COLLECTION}/{gid}", {"meta": {"translations": [{"language": "en-US", "translation": name}]}}, token)
        for field, m in fields.items():
            meta(field, m, group=gid)

    sort += 1
    call("PATCH", f"/fields/{COLLECTION}/created_at", {"meta": {"hidden": True, "readonly": True, "sort": sort + 1, "interface": "datetime", "width": "half"}}, token)
    call("PATCH", f"/fields/{COLLECTION}/updated_at", {"meta": {"hidden": True, "readonly": True, "sort": sort + 2, "interface": "datetime", "width": "half"}}, token)
    # Editors (the "Content Editing" policy, same as country_sections) may read, create and edit these overrides.
    # Without update permission the Visual Editor shows no clickable overlay.
    policies = call("GET", "/policies?fields=id,name&limit=-1", token=token)["data"]
    editor = next((p for p in policies if p["name"].strip().lower() == EDITOR_POLICY.lower()), None)
    if editor is None:
        print(f"note: policy '{EDITOR_POLICY}' not found; give your editors permissions on {COLLECTION} yourself")
    else:
        have = {(p["collection"], p["action"]) for p in call("GET", f"/permissions?filter[policy][_eq]={editor['id']}&limit=-1&fields=collection,action", token=token)["data"]}
        for action in ("create", "read", "update", "delete", "share"):
            if (COLLECTION, action) not in have:
                call("POST", "/permissions", {"policy": editor["id"], "collection": COLLECTION, "action": action, "fields": ["*"], "permissions": {}, "validation": {}}, token)
        missing = [c for c in ("countries", "subjects") if (c, "read") not in have]
        if missing:
            print(f"note: the editor policy cannot read {missing}: the country / subject dropdowns need that")
    print(f"{COLLECTION}: Directus editing screen configured at {URL}")


if __name__ == "__main__":
    sys.exit(main())

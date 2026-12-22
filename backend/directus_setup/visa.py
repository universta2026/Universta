"""Sets up the Directus editing screens of visa_guides and visa_pairs (student visa pages).

    python directus_setup/visa.py   (credentials: see common.py)

Run 02_permissions.py / 03_editor_ui.py first (folder, permissions, bookmarks); this script only changes how the FIELDS look:
country dropdowns, list editors instead of raw JSON, one collapsible group per box of the page. It does not touch any row.
Safe to re-run. The field list is docs/visa-data-needed.md; the page contract is frontend/lib/visa.ts.
"""
import sys

from common import call, login


def sub(field: str, name: str, interface="input", width="half") -> dict:
    return {"field": field, "name": name, "type": "text" if interface != "input" else "string",
            "meta": {"field": field, "interface": interface, "width": width}}


def lst(template: str, fields: list[dict]) -> dict:
    return {"interface": "list", "options": {"template": template, "addLabel": "Add item", "fields": fields}, "special": ["cast-json"], "width": "full"}


def lines(note: str = "") -> dict:  # list of plain text lines
    return {"interface": "list", "options": {"template": "{{text}}", "addLabel": "Add line", "fields": [sub("text", "Text", "input", "full")]},
            "special": ["cast-json"], "width": "full", "note": note or None}


LINE = {"interface": "input", "width": "half"}
WIDE = {"interface": "input", "width": "full"}
TEXT = {"interface": "input-multiline", "width": "full"}
DATE = {"interface": "datetime", "width": "half", "options": {"includeSeconds": False}, "display": "datetime"}
DOC = lst("{{type}}: {{document}}", [sub("type", "Type (Identity, Academic, Language, Application, Financial, Health, Character)"), sub("document", "Document"), sub("note", "Note", "input", "full")])
FAQ = lst("{{q}}", [sub("q", "Question", "input", "full"), sub("a", "Answer", "input-multiline", "full")])

M2O = {"interface": "select-dropdown-m2o", "options": {"template": "{{name}}"}, "display": "related-values", "display_options": {"template": "{{name}}"}, "width": "half"}
STATUS = {"interface": "select-dropdown", "options": {"choices": [
    {"text": "Draft", "value": "draft"}, {"text": "Pending review", "value": "pending_review"},
    {"text": "Published", "value": "published"}, {"text": "Archived", "value": "archived"}]},
    "display": "labels", "width": "half", "note": "Only 'Published' rows are shown on the website."}
REVIEWED = {"interface": "boolean", "options": {"label": "Facts checked against the official source"}, "display": "boolean", "width": "half"}

# collection -> (icon, note, display template, header fields, groups)
# group: (id, name, note, {field: meta})
GUIDE_GROUPS = [
    ("g_facts", "Facts strip", "Top of the page. Write amounts exactly as the authority prints them, with the currency.", {
        "visa_name": {**LINE, "note": "Student visa (subclass 500)"}, "code": {**LINE, "note": "Subclass 500"},
        "authority": LINE, "portal": {**LINE, "note": "Where the application is made, e.g. ImmiAccount (online)"},
        "authority_url": {**WIDE, "note": "Official page of the visa"},
        "validity": WIDE, "last_verified": DATE}),
    ("g_numbers", "Fee, time, funds, work", "Amount + short note each (e.g. AUD 2,500 / for applications lodged from 1 July 2026).", {
        "fee_amount": LINE, "fee_note": LINE, "processing_range": LINE, "processing_note": LINE,
        "funds_amount": LINE, "funds_note": LINE, "work_hours": LINE, "work_note": LINE}),
    ("g_context", "Interview, cover, English, stay-back", "", {
        "interview": LINE, "biometrics": LINE, "health_cover": WIDE, "english": WIDE, "post_study": WIDE}),
    ("g_can_do", "What you can do on this visa", "One short sentence each. All four are needed for the box to show.", {
        "can_do_study": TEXT, "can_do_stay": TEXT, "can_do_work": TEXT, "can_do_family": TEXT}),
    ("g_updates", "Latest rule changes", "Newest first; 2 notes are shown.", {
        "updates": lst("{{date}}: {{text}}", [sub("date", "Date (YYYY-MM-DD)"), sub("text", "What changed", "input", "full")])}),
    ("g_types", "Visa types", "", {
        "types": lst("{{name}} ({{code}})", [sub("name", "Name"), sub("code", "Code"), sub("for", "Who it is for", "input", "full"), sub("validity", "Validity")])}),
    ("g_eligibility", "Who can apply", "One requirement per line.", {"eligibility": lines()}),
    ("g_documents", "Documents", "", {"documents": DOC}),
    ("g_steps", "How to apply", "In order.", {
        "steps": lst("{{title}}", [sub("title", "Step", "input", "full"), sub("text", "What to do", "input-multiline", "full"), sub("time", "Time it takes")])}),
    ("g_fees", "Fees and related costs", "", {
        "fees": lst("{{item}}: {{amount}}", [sub("item", "Item"), sub("amount", "Amount"), sub("note", "Note", "input", "full")])}),
    ("g_processing", "Processing time by level", "", {
        "processing_by_level": lst("{{level}}: {{time}}", [sub("level", "Course level"), sub("time", "Time")])}),
    ("g_work", "Work rules", "", {"work_rules": lines()}),
    ("g_post_study", "Staying after you graduate", "", {
        "post_study_options": lst("{{name}} ({{duration}})", [sub("name", "Visa / stream"), sub("duration", "Duration"), sub("note", "Note", "input", "full")])}),
    ("g_faq", "FAQ", "Four or more.", {"faq": FAQ}),
    ("g_links", "Official sources", "Government pages the facts come from.", {
        "links": lst("{{label}}", [sub("label", "Label"), sub("url", "URL")])}),
]

PAIR_GROUPS = [
    ("g_money_home", "Home currency", "Amounts converted for the home country, rounded and marked 'about'.", {
        "currency": {**LINE, "note": "Code, e.g. INR"}, "last_verified": DATE, "fee_home": LINE, "funds_home": LINE}),
    ("g_route", "How and where to apply", "", {
        "apply_route": TEXT,
        "apply_at": lst("{{city}} - {{place}}", [sub("city", "City"), sub("place", "Office / centre"), sub("what", "What is done there", "input", "full")]),
        "processing_home": TEXT}),
    ("g_extra_docs", "Extra documents", "Asked of applicants from this home country on top of the destination list.", {"extra_documents": DOC}),
    ("g_money", "Fees and funds in both currencies", "", {
        "money": lst("{{item}}", [sub("item", "Item"), sub("destination_amount", "Destination amount"), sub("home_amount", "Home amount"), sub("note", "Note", "input", "full")])}),
    ("g_checks", "What officers check", "Four cards.", {
        "checks": lst("{{title}}", [sub("title", "Title", "input", "full"), sub("text", "Text", "input-multiline", "full")])}),
    ("g_refusal", "Common reasons for refusal", "", {"refusal_reasons": lines()}),
    ("g_faq", "FAQ", "Shown before the destination's own FAQ.", {"faq": FAQ}),
]

COLLECTIONS = {
    "visa_guides": ("flight_takeoff", "Visa facts of one destination country. A box left empty shows a placeholder on the page.", "{{country_id.name}}",
                    {"country_id": {**M2O, "required": True, "note": "Destination country"}}, GUIDE_GROUPS),
    "visa_pairs": ("badge", "What differs for a student from one home country going to one destination. A pair with no apply route, centres, extra documents, money table or checks has nothing of its own and is not indexed.",
                   "{{destination_country_id.name}} ← {{home_country_id.name}}",
                   {"destination_country_id": {**M2O, "required": True, "note": "Where the student wants to study."},
                    "home_country_id": {**M2O, "required": True, "note": "Country the student applies from."}}, PAIR_GROUPS),
}


def setup(token: str, collection: str, icon: str, note: str, template: str, head: dict, groups: list) -> None:
    call("PATCH", f"/collections/{collection}", {"meta": {"icon": icon, "note": note, "display_template": template, "sort_field": None}}, token)
    existing = {f["field"] for f in call("GET", f"/fields/{collection}", token=token)["data"]}
    sort = 0

    def meta(field: str, m: dict, **extra) -> None:
        nonlocal sort
        sort += 1
        call("PATCH", f"/fields/{collection}/{field}", {"meta": {"sort": sort, **m, **extra}}, token)

    # only primary keys may carry the uuid special (a foreign key with it gets a random uuid and fails)
    meta("id", {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"], "width": "full"})
    for f, m in head.items():
        meta(f, m)
    meta("status", STATUS)
    meta("is_reviewed", REVIEWED)
    for gid, name, gnote, fields in groups:
        sort += 1
        body = {"interface": "group-detail", "special": ["alias", "no-data", "group"], "sort": sort, "width": "full",
                "note": gnote or None, "options": {"start": "closed", "headerIcon": "edit_note"}}
        if gid in existing:
            call("PATCH", f"/fields/{collection}/{gid}", {"meta": body}, token)
        else:
            call("POST", f"/fields/{collection}", {"field": gid, "type": "alias", "meta": {**body, "field": gid, "collection": collection}}, token)
        call("PATCH", f"/fields/{collection}/{gid}", {"meta": {"translations": [{"language": "en-US", "translation": name}]}}, token)
        for field, m in fields.items():
            meta(field, m, group=gid)
    for i, f in enumerate(("created_at", "updated_at"), start=1):
        call("PATCH", f"/fields/{collection}/{f}", {"meta": {"hidden": True, "readonly": True, "sort": sort + i, "interface": "datetime", "width": "half"}}, token)
    print(f"{collection}: Directus editing screen configured")


def main() -> None:
    token = login()
    for collection, (icon, note, template, head, groups) in COLLECTIONS.items():
        setup(token, collection, icon, note, template, head, groups)
    print("Permissions, folder, bookmarks and preview links come from 02_permissions.py, 03_editor_ui.py and 04_preview.py.")


if __name__ == "__main__":
    sys.exit(main())

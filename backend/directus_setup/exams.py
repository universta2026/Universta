"""Sets up the Directus editing screens of the exam collections (pages /exams and /exams/<slug>).

    python directus_setup/exams.py   (credentials: see common.py)

Order: 03_editor_ui.py (folder, bookmarks), then this script, then 02_permissions.py AGAIN: an editor may only write the fields
that exist when 02 runs, and this script creates the 'sections' and 'places' lists. This script only changes how the FIELDS look:
list editors instead of raw JSON, one collapsible group per section of the exam page, and the exam's sections and countries
edited inside the exam (one-to-many lists). It does not touch any row or the database schema (it checks that the foreign keys
keep ON DELETE CASCADE, see o2m()). Safe to re-run. After a migration that creates or recreates these tables, clear the
Directus system cache first (POST /utils/cache/clear?system=true) or Directus does not see them.
Tables: backend/app/models/models.py (Exam, ExamSection, ExamPlaceMap, ExamCategory, ExamPlace); data: data/exams_data.xlsx.
One-column lists are stored as [{"text": ...}] because the list editor only edits objects; the API turns them into plain text.
"""
import sys

from common import call, login


def sub(field: str, name: str, interface="input", width="half") -> dict:
    return {"field": field, "name": name, "type": "text" if interface != "input" else "string",
            "meta": {"field": field, "interface": interface, "width": width}}


def lst(template: str, fields: list[dict], note: str = "") -> dict:
    return {"interface": "list", "options": {"template": template, "addLabel": "Add item", "fields": fields}, "special": ["cast-json"],
            "width": "full", "note": note or None}


def lines(note: str = "", label: str = "Text", key: str = "text", multiline: bool = False) -> dict:  # list of single texts
    return {"interface": "list", "options": {"template": "{{" + key + "}}", "addLabel": "Add line",
                                             "fields": [sub(key, label, "input-multiline" if multiline else "input", "full")]},
            "special": ["cast-json"], "width": "full", "note": note or None}


LINE = {"interface": "input", "width": "half"}
WIDE = {"interface": "input", "width": "full"}
TEXT = {"interface": "input-multiline", "width": "full"}
ORDER = {"interface": "input", "width": "half", "note": "Lower numbers come first."}
NA = "Leave empty when it is not confirmed: the page then shows 'Not available'. Never fill it by guessing."
STEPS = lst("{{title}}", [sub("title", "Step", "input", "full"), sub("text", "Explanation", "input-multiline", "full")])

# exams: fields above the groups, then (group id, name, note, {field: meta})
EXAM_HEAD = {
    "slug": {"interface": "input", "width": "half", "required": True,
             "note": "Page address: /exams/<slug>, lower case with hyphens. Set it when you create the exam; Directus locks it afterwards."},
    "name": {**LINE, "required": True, "note": "Short name, shown on cards and in the page title."},
    "category_id": {"interface": "select-dropdown-m2o", "options": {"template": "{{tab_label}}"}, "display": "related-values",
                    "display_options": {"template": "{{tab_label}}"}, "width": "half", "required": True, "note": "Group (tab on /exams)."},
    "status": {},  # look set by 03_editor_ui.py
    "sort_order": {**ORDER, "note": "Order in lists. Lower numbers come first."},
}
EXAM_GROUPS = [
    ("g_e_card", "Card and top of the page", "Shown on the card on /exams and in the facts strip of the exam page.", {
        "full_name": {**WIDE, "note": "Kept for reference; not shown on the page now."},
        "language": {**LINE, "note": "Only for tests of a language other than English, e.g. German. Empty for all other exams."},
        "used_for": {**WIDE, "note": "'Mainly used for' line of the card."},
        "used_in_more_places": {"interface": "boolean", "width": "half", "options": {"label": "Also used in countries that are not listed"}},
        "run_by": {**LINE, "note": NA},
        "about": {**TEXT, "note": "Short description at the top of the page."},
        "duration": {**LINE, "note": "Total time, e.g. 2 h 45 min. " + NA},
        "fee_usd": {**LINE, "note": "Fee in US dollars as text, e.g. 'About US$180 to 455'. 'About' = estimate."},
        "validity": {**LINE, "note": "How long a result counts, e.g. 2 years. " + NA},
        "official_url": {**WIDE, "note": "Official website (button under 'How to book'). Starts with https://"},
        "details_checked_on": {**LINE, "note": "Date the facts above were checked, e.g. 27 December 2026."}}),
    ("g_e_overview", "Overview", "Opening paragraphs, 'Do you need this exam?' and versions with similar names.", {
        "intro": lines("Opening paragraphs, in order.", "Paragraph", multiline=True),
        "need": lst("{{situation}}", [sub("situation", "Your situation", "input", "full"), sub("answer", "What to do", "input-multiline", "full")],
                    "Do you need this exam?"),
        "versions": lst("{{name}}", [sub("name", "Version"), sub("who", "Who it is for"), sub("differs", "What is different", "input-multiline", "full")],
                        "Versions with similar names. Empty = the table is hidden.")}),
    ("g_e_syllabus", "Syllabus (sections)", "One tab per section on the page, in order. Open a section to edit what is in it.", {
        "sections": {"interface": "list-o2m", "special": ["o2m"], "width": "full",
                     "options": {"template": "{{sort_order}}. {{name}} ({{time_text}})", "enableCreate": True, "enableSelect": False},
                     "display": "related-values", "display_options": {"template": "{{name}}"}}}),
    ("g_e_duration", "Duration and format", "Timetable of the test, ways to take it and tips for the test day.", {
        "schedule": lst("{{section}}: {{time_text}}", [sub("section", "Step"), sub("time_text", "Time"), sub("work", "What the student does", "input", "full")],
                        "Timetable, in order."),
        "schedule_note": {**TEXT, "note": "Text under the timetable."},
        "ways": lst("{{name}}", [sub("name", "Way"), sub("where_text", "Where"), sub("how", "How", "input-multiline", "full"), sub("results", "When results come")],
                    "Ways to take the test. Empty = hidden."),
        "ways_note": {**TEXT, "note": "Note under the ways (optional)."},
        "test_day": lines("Tips for the test day.", "Tip")}),
    ("g_e_fees", "Fees", "Prices are text on purpose: ranges and 'About' are allowed.", {
        "fees_intro": {**WIDE, "note": "First line of the Fees section."},
        "fees": lst("{{what}}: {{usd_price}}", [sub("what", "What you pay for, or the country"), sub("local_price", "Local price"), sub("usd_price", "In US dollars")]),
        "fees_note": {**TEXT, "note": "Text under the fee table."},
        "extra_fees_note": {**TEXT, "note": "Text above the other costs (optional)."},
        "extra_fees": lst("{{what}}: {{price}}", [sub("what", "What"), sub("price", "Price"), sub("when_needed", "When you need it", "input", "full")],
                          "Other costs. Empty = hidden.")}),
    ("g_e_scores", "Scores", "How the score is worked out, what it means, real examples and what to do after the result.", {
        "score_steps": lst("{{title}}", [sub("title", "Step", "input", "full"), sub("text", "Explanation", "input-multiline", "full")]),
        "score_tables": {"interface": "input-code", "options": {"language": "JSON", "lineNumber": True}, "special": ["cast-json"], "width": "full",
                         "note": 'Extra score tables (advanced). Each: {"title", "intro", "note", "heads": [column headings], "rows": [[one text per column]]}. Empty list [] = none.'},
        "levels": lst("{{score}}: {{level}}", [sub("score", "Score or range"), sub("level", "Level"), sub("meaning", "What it says", "input-multiline", "full")],
                      "What the scores mean. Empty = hidden."),
        "targets": lst("{{where_text}}: {{score}}", [sub("where_text", "University or country"), sub("score", "Score asked for"),
                                                       sub("detail", "Details", "input-multiline", "full"), sub("source_url", "Page it was read on", "input", "full")],
                       "Real examples of required scores, each with its source. Empty = hidden."),
        "after_result": STEPS}),
    ("g_e_booking", "How to book", "Step by step, in order.", {"booking_steps": STEPS}),
    ("g_e_faq", "FAQ", "", {
        "faq": lst("{{question}}", [sub("question", "Question", "input", "full"), sub("answer", "Answer", "input-multiline", "full")])}),
    ("g_e_places", "Where it is used", "Countries where universities ask for this exam, in page order (popular destinations are moved first on the page).", {
        "places": {"interface": "list-o2m", "special": ["o2m"], "width": "full",
                   "options": {"template": "{{place_name.name}}", "enableCreate": True, "enableSelect": False},
                   "display": "related-values", "display_options": {"template": "{{place_name.name}}"}}}),
    ("g_e_sources", "Sources (not shown)", "Pages the facts were read on. For checking and updating only; never shown on the site.", {
        "sources": lines("", "URL", key="url")}),
]

SECTION_HEAD = {
    "exam_slug": {"interface": "select-dropdown-m2o", "options": {"template": "{{name}}"}, "display": "related-values",
                  "display_options": {"template": "{{name}}"}, "width": "half", "required": True, "note": "Exam this section belongs to."},
    "section_id": {**LINE, "required": True, "note": "Short id, unique inside the exam (e.g. listening). Used in the page."},
    "sort_order": {**ORDER, "note": "Order of the tabs."},
    "name": {**LINE, "required": True},
    "time_text": {**LINE, "note": "Time as text, e.g. About 30 minutes."},
    "questions_text": {**LINE, "note": "Questions or tasks as text, e.g. 40 questions in 4 parts."},
    "summary": {**TEXT, "note": "What the section is about."},
}
SECTION_GROUPS = [
    ("g_s_content", "What is in it", "", {
        "parts": lst("{{part}}", [sub("part", "Part"), sub("amount", "How much"), sub("what_happens", "What happens", "input-multiline", "full")]),
        "types": lst("{{type}}", [sub("type", "Question type"), sub("task", "What the student does", "input-multiline", "full")],
                     "Types of question. Empty = hidden.")}),
    ("g_s_marking", "Marking", "Only for parts an examiner marks. Empty = answers are simply right or wrong.", {
        "criteria": lst("{{name}}", [sub("name", "Marking point"), sub("meaning", "What it means", "input-multiline", "full")]),
        "marking": {**TEXT, "note": "How the examiner's points become the section's score."}}),
    ("g_s_lists", "What to study, how to practise, be careful", "One line each.", {
        "study": lines("What to study.", "Line"),
        "practise": lines("How to practise.", "Line"),
        "rules": lines("Be careful: what costs marks.", "Line")}),
    ("g_s_example", "Example question", "Our own text in the style of the test, never a real test question. Empty title = no example.", {
        "example_title": WIDE,
        "example_text": lines("The question, paragraph by paragraph.", "Paragraph", multiline=True),
        "example_answer": {**TEXT, "note": "Answer, or how to answer."}}),
]

PLACE_MAP = {
    "id": {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"], "width": "full"},
    "exam_slug": {"interface": "select-dropdown-m2o", "options": {"template": "{{name}}"}, "display": "related-values",
                  "display_options": {"template": "{{name}}"}, "width": "half", "required": True},
    "place_name": {"interface": "select-dropdown-m2o", "options": {"template": "{{name}}"}, "display": "related-values",
                   "display_options": {"template": "{{name}}"}, "width": "half", "required": True, "note": "Country (from Exam countries)."},
    "sort_order": {**ORDER, "note": "Order on the exam page."},
}
CATEGORY = {
    "id": {**LINE, "note": "Short id used in the address (/exams#<id>). Locked once saved."},
    "sort_order": {**ORDER, "note": "Order of the tabs."},
    "tab_label": LINE, "title": WIDE, "intro": {**TEXT, "note": "Line under the heading."},
}
PLACE = {
    "name": {**LINE, "note": "Spelled exactly as in Countries, so the page finds the flag. Locked once saved."},
    "languages": {**WIDE, "note": "Languages universities ask for, e.g. 'German, or English for English-taught courses'."},
    "entrance": {**WIDE, "note": "Entrance exam, if any (shown under the country on admission-exam pages)."},
}


def o2m(token: str, many: str, fk: str, one_field: str) -> None:
    """The exam lists its rows of `many` (linked by `fk`) as `one_field`, sorted by sort_order. Directus metadata only:
    the foreign key belongs to Alembic. Directus drops and recreates a foreign key whose on_delete in the request differs from
    the database (a missing one counts as different), so the current schema is sent back unchanged and checked afterwards."""
    rel = next((r for r in call("GET", f"/relations/{many}", token=token)["data"] if r["field"] == fk), None)
    if rel is None or not rel.get("schema"):
        raise SystemExit(f"no foreign key {many}.{fk}: has the migration run, and was the Directus system cache cleared?")
    if rel["schema"]["on_delete"] != "CASCADE":
        raise SystemExit(f"{many}.{fk} has lost ON DELETE CASCADE: restore the schema with Alembic before running this script")
    # complete meta: the relation may have no Directus row yet
    meta = {"many_collection": many, "many_field": fk, "one_collection": rel["related_collection"],
            "one_field": one_field, "sort_field": "sort_order", "one_deselect_action": "delete"}
    schema = {k: rel["schema"][k] for k in ("on_delete", "on_update")}
    call("PATCH", f"/relations/{many}/{fk}", {"collection": many, "field": fk, "related_collection": rel["related_collection"],
                                             "schema": schema, "meta": meta}, token)
    after = call("GET", f"/relations/{many}/{fk}", token=token)["data"]
    if {k: after["schema"][k] for k in schema} != schema:
        raise SystemExit(f"Directus changed the foreign key {many}.{fk} ({after['schema']}): restore it with Alembic")


def form(token: str, collection: str, head: dict, groups: list, hidden: tuple = ()) -> None:
    existing = {f["field"] for f in call("GET", f"/fields/{collection}", token=token)["data"]}
    sort = 0

    def meta(field: str, m: dict, **extra) -> None:
        nonlocal sort
        sort += 1
        call("PATCH", f"/fields/{collection}/{field}", {"meta": {"sort": sort, **m, **extra}}, token)

    def alias(field: str, body: dict) -> None:
        if field in existing:
            call("PATCH", f"/fields/{collection}/{field}", {"meta": body}, token)
        else:
            call("POST", f"/fields/{collection}", {"field": field, "type": "alias", "meta": {**body, "field": field, "collection": collection}}, token)
            existing.add(field)

    for f, m in head.items():
        meta(f, m)
    for gid, name, gnote, fields in groups:
        sort += 1
        alias(gid, {"interface": "group-detail", "special": ["alias", "no-data", "group"], "sort": sort, "width": "full",
                    "note": gnote or None, "options": {"start": "closed", "headerIcon": "edit_note"},
                    "translations": [{"language": "en-US", "translation": name}]})
        for field, m in fields.items():
            if m.get("special") == ["o2m"]:  # one-to-many list: an alias field, no column
                sort += 1
                alias(field, {**m, "sort": sort, "group": gid})
            else:
                meta(field, m, group=gid)
    for f in hidden:
        if f in existing:
            sort += 1
            call("PATCH", f"/fields/{collection}/{f}", {"meta": {"hidden": True, "readonly": True, "sort": sort}}, token)
    print(f"{collection}: Directus editing screen configured")


def main() -> None:
    token = login()
    form(token, "exams", EXAM_HEAD, EXAM_GROUPS, hidden=("created_at", "updated_at"))
    o2m(token, "exam_sections", "exam_slug", "sections")
    o2m(token, "exam_place_map", "exam_slug", "places")
    # sections: the id is a plain key for Directus; editors work with section_id
    call("PATCH", "/fields/exam_sections/id", {"meta": {"hidden": True, "readonly": True, "interface": "input", "special": ["uuid"], "sort": 0}}, token)
    form(token, "exam_sections", SECTION_HEAD, SECTION_GROUPS)
    form(token, "exam_place_map", PLACE_MAP, [])
    form(token, "exam_categories", CATEGORY, [])
    form(token, "exam_places", PLACE, [])
    print("Permissions, folder, bookmarks and preview links come from 02_permissions.py, 03_editor_ui.py and 04_preview.py.")


if __name__ == "__main__":
    sys.exit(main())

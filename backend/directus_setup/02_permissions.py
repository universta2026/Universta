"""Step 2 - permissions of the Editor / Reviewer roles. Declarative and idempotent: it deletes every permission of the
two managed policies and recreates them from the tables below, so what is written here is exactly what exists.

    python directus_setup/02_permissions.py          (admin credentials, see common.py)

A role holds ONE policy. Do not give a Reviewer both: validation rules of every policy must pass (they are ANDed), so the
editor's "status only draft / pending_review" rule would also block reviewers from publishing. "Content Review" therefore
lists everything a reviewer may do, without the editor restrictions.

    Editor    read content, create + edit it, status only draft / pending_review, no slug edits,
              delete only own-collection drafts of sections / overrides, no enquiries
    Reviewer  same as editor + publish / archive, edit slugs, delete drafts and archived items, handle enquiries, see revisions
    Admin     everything (admin_access, not listed here)
"""
from common import call, login, q

EDITING, REVIEW = "Content Editing", "Content Review"
DRAFT_STATES = ["draft", "pending_review"]

# collections that have a `status` column
STATUS = ["countries", "country_sections", "international_student", "page_content", "specializations",
          "study_levels", "subjects", "subject_sections", "universities", "courses", "visa_guides", "visa_pairs", "exams"]
# reference / join tables without status: editors manage them freely
PLAIN = ["subject_study_levels", "university_specializations", "university_study_levels", "university_subjects", "popular_searches",
         "course_subjects", "course_specializations",
         # parts of an exam page (no status of their own: the exam's status decides whether the page is shown)
         "exam_sections", "exam_place_map"]
# lookup lists used by many rows: editors read them, reviewers manage them (a wrong change shows on many pages)
REFERENCE = ["exam_categories", "exam_places"]
# editors may not create these (structural: admin or reviewer adds them)
NO_EDITOR_CREATE = {"study_levels"}
# editors may delete drafts of these
EDITOR_DELETE_DRAFTS = {"country_sections", "subject_sections", "international_student", "visa_guides", "visa_pairs"}
# columns editors never write
# publish_at: only reviewers schedule a publication (a scheduled item is published without a further review). expire_at may be set
# by editors: it only takes content OFF the site.
EDITOR_LOCKED = {"slug", "published_at", "publish_at", "reviewed_by", "created_by", "updated_by", "created_at", "updated_at"}
# display_order of these is site structure, not content
EDITOR_NO_ORDER = {"countries", "subjects", "specializations", "study_levels", "universities"}


def perm(policy, collection, action, fields=("*",), filt=None, validation=None, presets=None):
    return {"policy": policy, "collection": collection, "action": action, "fields": list(fields),
            "permissions": filt or {}, "validation": validation or {}, "presets": presets}


def main() -> None:
    token = login()
    # BUG FIX: some foreign-key columns (reviewed_by, subject_sections.country_id, specializations.subject_id, ...) carried the
    # "uuid" special, so Directus filled them with a random uuid on create and the foreign key failed ("Invalid foreign key"):
    # nobody could create a subject, specialization or subject section. Only primary keys may carry "uuid".
    for f in call("GET", "/fields", token=token)["data"]:
        special = (f.get("meta") or {}).get("special") or []
        if "uuid" in special and f["field"] != "id" and not f["collection"].startswith("directus_"):
            meta = {"special": ["m2o"]}
            if not (f["meta"] or {}).get("interface"):
                meta.update(interface="select-dropdown-m2o", options={"template": "{{name}}"}, display="related-values", display_options={"template": "{{name}}"})
            call("PATCH", f"/fields/{f['collection']}/{f['field']}", {"meta": meta}, token)
            print(f"fixed uuid special on {f['collection']}.{f['field']}")
    pols = {p["name"].strip(): p["id"] for p in call("GET", "/policies?limit=-1&fields=id,name", token=token)["data"]}
    ed, rv = pols[EDITING], pols[REVIEW]
    columns = {c: [f["field"] for f in call("GET", f"/fields/{c}", token=token)["data"]
                   ] for c in STATUS + PLAIN + ["enquiries"]}

    spec: list[dict] = []
    in_draft = {"status": {"_in": DRAFT_STATES}}

    for c in STATUS:
        cols = columns[c]
        locked = EDITOR_LOCKED | ({"display_order"} if c in EDITOR_NO_ORDER else set())
        spec.append(perm(ed, c, "read"))
        if c not in NO_EDITOR_CREATE:
            spec.append(perm(ed, c, "create", fields=[f for f in cols if f not in locked - {"slug"}], validation=in_draft, presets={"status": "draft"}))
        spec.append(perm(ed, c, "update", fields=[f for f in cols if f not in locked], validation=in_draft))
        if c in EDITOR_DELETE_DRAFTS:
            spec.append(perm(ed, c, "delete", filt={"status": {"_eq": "draft"}}))
        # reviewers: read everything, create / update without the editor limits (publish, slug), delete drafts and archived
        spec.append(perm(rv, c, "read"))
        if c not in NO_EDITOR_CREATE:
            spec.append(perm(rv, c, "create"))
        spec.append(perm(rv, c, "update"))
        spec.append(perm(rv, c, "delete", filt={"status": {"_in": ["draft", "archived"]}}))

    for c in PLAIN:
        for a in ("read", "create", "update", "delete"):
            spec.append(perm(ed, c, a))
            spec.append(perm(rv, c, a))

    for c in REFERENCE:
        spec.append(perm(ed, c, "read"))
        for a in ("read", "create", "update", "delete"):
            spec.append(perm(rv, c, a))

    # redirects: editors may look, reviewers manage them (a wrong redirect takes a page off the site)
    spec.append(perm(ed, "redirects", "read"))
    for a in ("read", "create", "update", "delete"):
        spec.append(perm(rv, "redirects", a))

    # enquiries hold personal data: reviewers only, and only the handling fields are writable
    spec.append(perm(rv, "enquiries", "read"))
    spec.append(perm(rv, "enquiries", "update", fields=["status", "assigned_to", "internal_notes"]))

    # system collections the editing screens need
    own = {"user_created": {"_eq": "$CURRENT_USER"}}
    spec += [
        perm(ed, "directus_files", "read"),
        perm(ed, "directus_files", "create"),
        perm(ed, "directus_files", "update", filt={"uploaded_by": {"_eq": "$CURRENT_USER"}}),
        perm(ed, "directus_folders", "read"),
        perm(ed, "directus_users", "read", fields=["id", "first_name", "last_name", "avatar", "title"]),
        perm(ed, "directus_comments", "read"),
        perm(ed, "directus_comments", "create"),
        perm(ed, "directus_comments", "update", filt=own),
        perm(ed, "directus_comments", "delete", filt=own),
        # The item page of the CMS always asks for the "versions" of an item and for its history. Without read access that is an
        # error pop-up ("You don't have permission to access collection directus_versions"). Content versioning is not used here,
        # so this only lets the question be answered. History is limited to content: revisions hold full copies of rows, and the
        # enquiries table holds visitors' personal data.
        perm(ed, "directus_versions", "read", filt={"collection": {"_in": STATUS + PLAIN + REFERENCE}}),
        perm(ed, "directus_revisions", "read", filt={"collection": {"_in": STATUS + PLAIN + REFERENCE}}),
        # reviewer: same system access, plus history
        perm(rv, "directus_files", "read"),
        perm(rv, "directus_files", "create"),
        perm(rv, "directus_files", "update"),
        perm(rv, "directus_folders", "read"),
        perm(rv, "directus_users", "read", fields=["id", "first_name", "last_name", "avatar", "title"]),
        perm(rv, "directus_comments", "read"),
        perm(rv, "directus_comments", "create"),
        perm(rv, "directus_comments", "update", filt=own),
        perm(rv, "directus_comments", "delete", filt=own),
        perm(rv, "directus_revisions", "read"),
        perm(rv, "directus_versions", "read"),
        perm(rv, "directus_activity", "read"),
        perm(rv, "directus_dashboards", "read"),   # "Review queue" dashboard (03_editor_ui.py)
        perm(rv, "directus_panels", "read"),
    ]

    # rebuild
    for pid in (ed, rv):
        old = call("GET", "/permissions" + q(limit=-1, fields="id", filter={"policy": {"_eq": pid}}), token=token)["data"]
        if old:
            call("DELETE", "/permissions", [o["id"] for o in old], token)
    call("POST", "/permissions", spec, token)
    print(f"permissions rebuilt: {sum(1 for s in spec if s['policy'] == ed)} for {EDITING}, {sum(1 for s in spec if s['policy'] == rv)} for {REVIEW}")


if __name__ == "__main__":
    main()

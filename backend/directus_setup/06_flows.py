"""Step 6 - automation (Directus Flows). Declarative: every flow of this script is deleted and recreated on each run.

    python directus_setup/06_flows.py          (admin credentials, see common.py)

Flows
  1. Clear website cache      any content change -> POST {SITE_INTERNAL_URL}/api/revalidate, so edits show at once
  2. Notify reviewers         an item gets status pending_review -> in-app notification for reviewers and administrators
  3. Stamp publication        status becomes published on a subject / specialization -> published_at and reviewed_by are filled in
  4. New enquiries            every minute: enquiries nobody was told about -> notification for reviewers and administrators
                              (visitors' enquiries are written by FastAPI straight into the database, Directus never sees them
                              being created, so this flow polls enquiries.notified_at)
  5. Scheduled publishing     every minute: publish_at reached -> published; expire_at reached -> archived
  (Redirects on a slug change are NOT a flow: they are database triggers, migration m4c9e5f2b8d3. A blocking flow runs before the
   permission check and before the save, so a refused rename would still leave a redirect that hides a live page.)
  7. Stale enquiries          every 15 minutes: an enquiry still "new" after 24 hours -> one reminder
  8. Enquiry assigned         assigned_to changes -> notification for the new assignee
  9. Published content edited an EDITOR changes an item that is published (it goes live at once, by design) -> notification for
                              reviewers and administrators: who, which fields changed (old -> new), link. Silent for reviewers' / admins' own edits, drafts, and
                              repeat saves of the same item within 10 minutes (the Visual Editor saves field by field).
                              Sections and places of an exam have no status: they count as live when their exam is published.

The cache secret is not stored in the flow: it is read from the container environment (REVALIDATE_SECRET, see docker-compose.yml
FLOWS_ENV_ALLOW_LIST). Email is not part of this step: it needs SMTP (step 7); add a "Send Email" operation to flows 2 and 4 then.
"""
import json

from common import call, login, q

STATUS_COLLECTIONS = ["countries", "country_sections", "international_student", "page_content", "specializations",
                      "study_levels", "subjects", "subject_sections", "universities", "visa_guides", "visa_pairs", "exams"]
PLAIN_COLLECTIONS = ["subject_study_levels", "university_specializations", "university_study_levels", "university_subjects", "popular_searches",
                     "exam_sections", "exam_place_map", "exam_categories", "exam_places"]
# parts of an exam page without a status of their own: live when their exam is published (flow 9)
EXAM_PARTS = ["exam_sections", "exam_place_map"]
ALL_CONTENT = STATUS_COLLECTIONS + PLAIN_COLLECTIONS

TEAM_FILTER = {"_and": [{"status": {"_eq": "active"}}, {"role": {"name": {"_in": ["Reviewer", "Administrator"]}}}]}

# Each flow: name, icon, color, description, trigger, options, ops. An op: key, name, type, options, next (key) and reject (key).
FLOWS = [
    {
        "name": "Clear website cache", "icon": "published_with_changes", "color": "#033EFF",
        "description": "Content changed: ask the website to drop its cache so the edit shows at once (otherwise after 30 s).",
        "trigger": "event", "accountability": None,
        "options": {"type": "action", "scope": ["items.create", "items.update", "items.delete"], "collections": ALL_CONTENT},
        "ops": [
            {"key": "purge", "name": "Purge website cache", "type": "request", "options": {
                "method": "POST", "url": "{{$env.SITE_INTERNAL_URL}}/api/revalidate", "body": "{}",
                "headers": [{"header": "x-revalidate-secret", "value": "{{$env.REVALIDATE_SECRET}}"}, {"header": "content-type", "value": "application/json"}]}},
        ],
    },
    {
        "name": "Notify reviewers", "icon": "rate_review", "color": "#F59E0B",
        "description": "An item was set to Pending review: tell the reviewers and administrators.",
        "trigger": "event", "accountability": None,
        "options": {"type": "action", "scope": ["items.create", "items.update"], "collections": STATUS_COLLECTIONS},
        "ops": [
            {"key": "is_pending", "name": "Status is pending review?", "type": "condition", "next": "find_team",
             "options": {"filter": {"$trigger": {"payload": {"status": {"_eq": "pending_review"}}}}}},
            {"key": "find_team", "name": "Find reviewers", "type": "item-read", "next": "prepare", "options": {
                "collection": "directus_users", "permissions": "$full", "emitEvents": False,
                "query": {"filter": TEAM_FILTER, "fields": ["id"], "limit": -1}}},
            {"key": "prepare", "name": "Recipients and item", "type": "exec", "next": "notify", "options": {"code": """
module.exports = function (data) {
  const t = data.$trigger;
  const actor = data.$accountability && data.$accountability.user;
  return {
    // the person who submitted it does not need a notification about it
    recipients: (data.find_team || []).map((u) => u.id).filter((id) => id !== actor),
    item: String(t.key || (t.keys && t.keys[0]) || ''),
  };
};"""}},
            {"key": "notify", "name": "Send notification", "type": "notification", "options": {
                "permissions": "$full", "recipient": "{{prepare.recipients}}", "subject": "Waiting for review",
                "message": "An item in {{$trigger.collection}} was submitted for review.",
                "collection": "{{$trigger.collection}}", "item": "{{prepare.item}}"}},
        ],
    },
    {
        "name": "Stamp publication", "icon": "verified", "color": "#12805C",
        "description": "When a subject or specialization is published, record when and by whom (published_at, reviewed_by).",
        "trigger": "event", "accountability": None,
        # "return": a blocking flow saves what this names; without it Directus ignores the flow's result
        "options": {"type": "filter", "scope": ["items.update"], "collections": ["subjects", "specializations"], "return": "$last"},
        "ops": [
            {"key": "is_published", "name": "Status is published?", "type": "condition", "next": "stamp", "reject": "pass",
             "options": {"filter": {"$trigger": {"payload": {"status": {"_eq": "published"}}}}}},
            # in a blocking (filter) flow the last operation returns the payload that is saved
            {"key": "stamp", "name": "Add published_at and reviewed_by", "type": "exec", "options": {"code": """
module.exports = function (data) {
  const payload = Object.assign({}, data.$trigger.payload, { published_at: new Date().toISOString() });
  const user = data.$accountability && data.$accountability.user;
  if (user) payload.reviewed_by = user;
  return payload;
};"""}},
            # not a publication: hand the payload back untouched
            {"key": "pass", "name": "Keep payload", "type": "exec", "options": {"code": "module.exports = function (data) { return data.$trigger.payload; };"}},
        ],
    },
    {
        "name": "New enquiries", "icon": "mark_email_unread", "color": "#033EFF",
        "description": "Every minute: enquiries nobody was told about yet -> notification for reviewers and administrators.",
        "trigger": "schedule", "accountability": None, "options": {"cron": "* * * * *"},
        "ops": [
            {"key": "fresh", "name": "Enquiries not announced", "type": "item-read", "next": "find_team", "options": {
                "collection": "enquiries", "permissions": "$full", "emitEvents": False,
                "query": {"filter": {"notified_at": {"_null": True}}, "fields": ["id", "full_name"], "limit": 100}}},
            {"key": "find_team", "name": "Find reviewers", "type": "item-read", "next": "prepare", "options": {
                "collection": "directus_users", "permissions": "$full", "emitEvents": False,
                "query": {"filter": TEAM_FILTER, "fields": ["id"], "limit": -1}}},
            {"key": "prepare", "name": "Count and message", "type": "exec", "next": "any", "options": {"code": """
module.exports = function (data) {
  const rows = data.fresh || [];
  const names = rows.slice(0, 3).map((r) => r.full_name).join(', ');
  return {
    count: rows.length,
    ids: rows.map((r) => r.id),
    now: new Date().toISOString(),
    recipients: (data.find_team || []).map((u) => u.id),
    subject: rows.length === 1 ? 'New enquiry' : rows.length + ' new enquiries',
    message: names + (rows.length > 3 ? ' and ' + (rows.length - 3) + ' more' : ''),
    first: rows.length ? String(rows[0].id) : '',
  };
};"""}},
            {"key": "any", "name": "Any new enquiry?", "type": "condition", "next": "mark",
             "options": {"filter": {"prepare": {"count": {"_gt": 0}}}}},
            # stamp first: a lost notification is better than the same notification every minute
            {"key": "mark", "name": "Stamp notified_at", "type": "item-update", "next": "notify", "options": {
                "collection": "enquiries", "permissions": "$full", "emitEvents": False,
                "key": "{{prepare.ids}}", "payload": {"notified_at": "{{prepare.now}}"}}},
            {"key": "notify", "name": "Send notification", "type": "notification", "options": {
                "permissions": "$full", "recipient": "{{prepare.recipients}}", "subject": "{{prepare.subject}}",
                "message": "{{prepare.message}}", "collection": "enquiries", "item": "{{prepare.first}}"}},
        ],
    },
]


SCHEDULED = ["countries", "country_sections", "subjects", "specializations", "subject_sections", "universities", "international_student"]


def scheduling_flow() -> dict:
    ops = []
    for c in SCHEDULED:
        ops.append({"key": f"publish_{c}", "name": f"Publish due: {c}", "type": "item-update", "options": {
            "collection": c, "permissions": "$full", "emitEvents": True,  # events on: the cache purge and the publication stamp run too
            "query": {"filter": {"_and": [{"publish_at": {"_lte": "$NOW"}}, {"status": {"_in": ["draft", "pending_review"]}}]}},
            "payload": {"status": "published", "publish_at": None}}})
        ops.append({"key": f"expire_{c}", "name": f"Archive expired: {c}", "type": "item-update", "options": {
            "collection": c, "permissions": "$full", "emitEvents": True,
            "query": {"filter": {"_and": [{"expire_at": {"_lte": "$NOW"}}, {"status": {"_eq": "published"}}]}},
            "payload": {"status": "archived", "expire_at": None}}})
    for a, b in zip(ops, ops[1:]):
        a["next"] = b["key"]
    return {"name": "Scheduled publishing", "icon": "schedule", "color": "#033EFF",
            "description": "Every minute: publish_at reached -> published, expire_at reached -> archived. Reviewers set publish_at; editors may set expire_at.",
            "trigger": "schedule", "accountability": None, "options": {"cron": "* * * * *"}, "ops": ops}


FLOWS += [scheduling_flow()]

FLOWS += [
    {
        "name": "Stale enquiries", "icon": "alarm", "color": "#EF4444",
        "description": "Every 15 minutes: an enquiry still 'new' after 24 hours -> one reminder for reviewers and administrators.",
        "trigger": "schedule", "accountability": None, "options": {"cron": "*/15 * * * *"},
        "ops": [
            {"key": "late", "name": "Enquiries new for over 24 hours", "type": "item-read", "next": "find_team", "options": {
                "collection": "enquiries", "permissions": "$full", "emitEvents": False,
                "query": {"filter": {"_and": [{"status": {"_eq": "new"}}, {"sla_alerted_at": {"_null": True}}, {"created_at": {"_lt": "$NOW(-24 hours)"}}]},
                          "fields": ["id", "full_name"], "limit": 100}}},
            {"key": "find_team", "name": "Find reviewers", "type": "item-read", "next": "prepare", "options": {
                "collection": "directus_users", "permissions": "$full", "emitEvents": False,
                "query": {"filter": TEAM_FILTER, "fields": ["id"], "limit": -1}}},
            {"key": "prepare", "name": "Count and message", "type": "exec", "next": "any", "options": {"code": """
module.exports = function (data) {
  const rows = data.late || [];
  const names = rows.slice(0, 3).map((r) => r.full_name).join(', ');
  return {
    count: rows.length,
    ids: rows.map((r) => r.id),
    now: new Date().toISOString(),
    recipients: (data.find_team || []).map((u) => u.id),
    subject: rows.length === 1 ? 'Enquiry waiting for over 24 hours' : rows.length + ' enquiries waiting for over 24 hours',
    message: names + (rows.length > 3 ? ' and ' + (rows.length - 3) + ' more' : '') + ' still marked New.',
    first: rows.length ? String(rows[0].id) : '',
  };
};"""}},
            {"key": "any", "name": "Any late enquiry?", "type": "condition", "next": "mark", "options": {"filter": {"prepare": {"count": {"_gt": 0}}}}},
            {"key": "mark", "name": "Stamp sla_alerted_at", "type": "item-update", "next": "notify", "options": {
                "collection": "enquiries", "permissions": "$full", "emitEvents": False,
                "key": "{{prepare.ids}}", "payload": {"sla_alerted_at": "{{prepare.now}}"}}},
            {"key": "notify", "name": "Send notification", "type": "notification", "options": {
                "permissions": "$full", "recipient": "{{prepare.recipients}}", "subject": "{{prepare.subject}}",
                "message": "{{prepare.message}}", "collection": "enquiries", "item": "{{prepare.first}}"}},
        ],
    },
    {
        "name": "Published content edited", "icon": "edit_notifications", "color": "#F59E0B",
        "description": "An editor changed a published item. It is live already: tell the reviewers WHAT changed (field, old value -> new value) so they can check it or undo it in Revisions.",
        "trigger": "event", "accountability": None,
        "options": {"type": "action", "scope": ["items.update"], "collections": STATUS_COLLECTIONS + EXAM_PARTS},
        "ops": [
            {"key": "editor_role", "name": "Editor role", "type": "item-read", "next": "current", "options": {
                "collection": "directus_roles", "permissions": "$full", "emitEvents": False, "query": {"filter": {"name": {"_eq": "Editor"}}, "fields": ["id"], "limit": 1}}},
            {"key": "current", "name": "The item after the change", "type": "item-read", "next": "parent", "options": {
                "collection": "{{$trigger.collection}}", "permissions": "$full", "emitEvents": False, "key": "{{$trigger.keys}}", "query": {"fields": ["*"]}}},
            # a section or place of an exam has no status: it is live when its exam is published (nothing is found for other collections)
            {"key": "parent", "name": "The exam it belongs to", "type": "item-read", "next": "actor", "options": {
                "collection": "exams", "permissions": "$full", "emitEvents": False,
                "query": {"filter": {"slug": {"_eq": "{{current.exam_slug}}"}}, "fields": ["slug", "name", "status"], "limit": 1}}},
            {"key": "actor", "name": "Who edited", "type": "item-read", "next": "history", "options": {
                "collection": "directus_users", "permissions": "$full", "emitEvents": False, "key": "{{$accountability.user}}",
                "query": {"fields": ["id", "first_name", "last_name", "email"]}}},
            # the event only carries the NEW values; the history (full copy of the item after each change) gives the OLD ones
            {"key": "history", "name": "This change and the one before it", "type": "item-read", "next": "recent", "options": {
                "collection": "directus_revisions", "permissions": "$full", "emitEvents": False,
                "query": {"filter": {"_and": [{"collection": {"_eq": "{{$trigger.collection}}"}}, {"item": {"_in": "{{$trigger.keys}}"}}]},
                          "sort": ["-id"], "limit": 2, "fields": ["id", "data", "delta"]}}},
            {"key": "recent", "name": "Already announced a moment ago?", "type": "item-read", "next": "find_team", "options": {
                "collection": "directus_notifications", "permissions": "$full", "emitEvents": False,
                "query": {"filter": {"_and": [{"item": {"_in": "{{$trigger.keys}}"}}, {"subject": {"_eq": "Published content was edited"}},
                                              {"timestamp": {"_gt": "$NOW(-10 minutes)"}}]}, "fields": ["id"], "limit": 1}}},
            {"key": "find_team", "name": "Find reviewers", "type": "item-read", "next": "prepare", "options": {
                "collection": "directus_users", "permissions": "$full", "emitEvents": False,
                "query": {"filter": TEAM_FILTER, "fields": ["id"], "limit": -1}}},
            {"key": "prepare", "name": "Decide and write the message", "type": "exec", "next": "worth_telling", "options": {"code": """
module.exports = function (data) {
  const NL = String.fromCharCode(10);
  const role = (data.editor_role || [])[0];
  const item = [].concat(data.current || [])[0] || {};
  const user = [].concat(data.actor || [])[0] || {};
  const byEditor = !!(role && data.$accountability && data.$accountability.role === role.id);
  const exam = (data.parent || [])[0];
  const live = item.status === 'published' || (!('status' in item) && !!exam && exam.status === 'published');
  const fresh = !(data.recent || []).length;
  const actor = data.$accountability && data.$accountability.user;
  const own = item.name || item.title || (item.page_key ? item.page_key + ' / ' + item.content_key : '') || item.place_name || String(item.id || '');
  const label = exam && !('status' in item) ? exam.name + ' · ' + own : own;
  const who = ((user.first_name || '') + ' ' + (user.last_name || '')).trim() || user.email || 'An editor';

  // WHAT changed: the event carries the new values, the history entry before this change carries the old ones
  const payload = data.$trigger.payload || {};
  const NOISE = ['updated_at', 'updated_by', 'created_at', 'created_by', 'published_at', 'reviewed_by', 'date_updated', 'user_updated'];
  const fields = Object.keys(payload).filter((f) => NOISE.indexOf(f) < 0);
  const revs = data.history || [];
  // the newest history entry is this change when it lists the changed fields; then the one before it is the old state
  const isThisChange = !!(revs[0] && revs[0].delta && fields.some((f) => f in revs[0].delta));
  const before = (isThisChange ? revs[1] : revs[0]) || null;
  const old = before && before.data ? before.data : null;

  const show = (v) => {
    if (v === null || v === undefined) return '(empty)';
    let t = typeof v === 'object' ? JSON.stringify(v) : String(v);
    t = t.replace(/<[^>]*>/g, ' ').split('&nbsp;').join(' ').split('&amp;').join('&');
    t = t.split(NL).join(' ').split(String.fromCharCode(13)).join(' ').split(String.fromCharCode(9)).join(' ');
    while (t.indexOf('  ') >= 0) t = t.split('  ').join(' ');
    t = t.trim();
    if (t === '') return '(empty)';
    return t.length > 140 ? t.slice(0, 137) + '...' : t;
  };
  const pretty = (f) => { const t = f.split('_').join(' '); return t.charAt(0).toUpperCase() + t.slice(1); };
  const lines = fields.slice(0, 6).map((f) =>
    old && f in old
      ? '- **' + pretty(f) + '**: "' + show(old[f]) + '" → "' + show(payload[f]) + '"'
      : '- **' + pretty(f) + '**: now "' + show(payload[f]) + '"');
  if (fields.length > 6) lines.push('- ...and ' + (fields.length - 6) + ' more field(s)');

  const message = ['**' + who + '** edited **' + label + '** (' + data.$trigger.collection + '). It is live.', ''].concat(lines)
    .concat(['', 'To undo: open the item and use **Revisions** in the right-hand panel.']).join(NL);
  return {
    notify: byEditor && live && fresh,
    recipients: (data.find_team || []).map((u) => u.id).filter((id) => id !== actor),
    // exams are keyed by slug, not id
    item: String(item.id || item.slug || (data.$trigger.keys || [])[0] || ''),
    message: message,
  };
};"""}},
            {"key": "worth_telling", "name": "Editor, live item, not announced yet?", "type": "condition", "next": "notify",
             "options": {"filter": {"prepare": {"notify": {"_eq": True}}}}},
            {"key": "notify", "name": "Send notification", "type": "notification", "options": {
                "permissions": "$full", "recipient": "{{prepare.recipients}}", "subject": "Published content was edited",
                "message": "{{prepare.message}}", "collection": "{{$trigger.collection}}", "item": "{{prepare.item}}"}},
        ],
    },
    {
        "name": "Enquiry assigned", "icon": "person_add", "color": "#12805C",
        "description": "Someone is made responsible for an enquiry -> notification for that person.",
        "trigger": "event", "accountability": None,
        "options": {"type": "action", "scope": ["items.update"], "collections": ["enquiries"]},
        "ops": [
            {"key": "has_assignee", "name": "Assignee in the change?", "type": "condition", "next": "prepare",
             "options": {"filter": {"$trigger": {"payload": {"assigned_to": {"_nnull": True}}}}}},
            {"key": "prepare", "name": "Recipient", "type": "exec", "next": "notify", "options": {"code": """
module.exports = function (data) {
  const to = data.$trigger.payload.assigned_to;
  const actor = data.$accountability && data.$accountability.user;
  return { recipients: to && to !== actor ? [to] : [], item: String((data.$trigger.keys || [])[0] || '') };
};"""}},
            {"key": "notify", "name": "Send notification", "type": "notification", "options": {
                "permissions": "$full", "recipient": "{{prepare.recipients}}", "subject": "An enquiry was assigned to you",
                "message": "Please follow it up.", "collection": "enquiries", "item": "{{prepare.item}}"}},
        ],
    },
]


def build(flow: dict, token: str) -> None:
    created = call("POST", "/flows", {k: flow[k] for k in ("name", "icon", "color", "description", "trigger", "accountability", "options")} | {"status": "active"}, token)["data"]
    ids: dict[str, str] = {}
    for i, op in enumerate(flow["ops"]):
        row = call("POST", "/operations", {"flow": created["id"], "key": op["key"], "name": op["name"], "type": op["type"], "options": op["options"],
                                           "position_x": 19 + i * 20, "position_y": 1}, token)["data"]
        ids[op["key"]] = row["id"]
    for op in flow["ops"]:
        links = {}
        if op.get("next"):
            links["resolve"] = ids[op["next"]]
        if op.get("reject"):
            links["reject"] = ids[op["reject"]]
        if links:
            call("PATCH", f"/operations/{ids[op['key']]}", links, token)
    call("PATCH", f"/flows/{created['id']}", {"operation": ids[flow["ops"][0]["key"]]}, token)


def main() -> None:
    token = login()
    # the field the enquiries flow reads and writes: hidden from the editing form
    call("PATCH", "/fields/enquiries/notified_at", {"meta": {"hidden": True, "readonly": True, "interface": "datetime", "width": "half"}}, token)
    mine = {f["name"] for f in FLOWS}
    for old in call("GET", "/flows" + q(limit=-1, fields="id,name"), token=token)["data"]:
        # "Redirect on slug change: ..." was an earlier version of the redirect idea (now database triggers): remove it
        if old["name"] in mine or old["name"].startswith("Redirect on slug change"):
            call("DELETE", f"/flows/{old['id']}", token=token)
    for flow in FLOWS:
        build(flow, token)
        print(f"flow created: {flow['name']} ({len(flow['ops'])} steps)")


if __name__ == "__main__":
    main()

"""Verifies the "Published content was edited" notification (flow 9 of 06_flows.py) with temporary users and throw-away subjects.

    python directus_setup/06c_edit_notice_check.py          (admin credentials, see common.py)

Takes about half a minute. Needs Directus and FastAPI running.
"""
import json
import secrets
import sys
import time
import urllib.request

from common import call, login, q

API = "http://127.0.0.1:8000/api"
fails = 0


def check(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  {detail}"))


def wait_for(fn, seconds, step=1.0):
    end = time.time() + seconds
    while time.time() < end:
        got = fn()
        if got:
            return got
        time.sleep(step)
    return fn()


def main() -> int:
    admin = login()
    me = call("GET", "/users/me?fields=id", token=admin)["data"]["id"]
    roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=admin)["data"]}
    pw, tag = secrets.token_urlsafe(18), secrets.token_hex(3)
    users, subjects = {}, []
    SUBJECT = "Published content was edited"
    notes = lambda uid, item: [n for n in call("GET", "/notifications" + q(filter={"_and": [{"recipient": {"_eq": uid}}, {"item": {"_eq": item}}, {"subject": {"_eq": SUBJECT}}]}, fields="id,message,collection", limit=-1), token=admin)["data"]]
    try:
        for who in ("Editor", "Reviewer"):
            users[who] = call("POST", "/users", {"email": f"tmp-edit-{who.lower()}-{tag}@example.com", "first_name": f"Tmp{who}", "password": pw, "role": roles[who], "status": "active"}, admin)["data"]
        ed, rv = login(users["Editor"]["email"], pw), login(users["Reviewer"]["email"], pw)
        rid, eid = users["Reviewer"]["id"], users["Editor"]["id"]
        mk = lambda name, status: (lambda row: (subjects.append(row["id"]), row)[1])(
            call("POST", "/items/subjects", {"name": f"{name} {tag}", "slug": f"zz-{name.lower().replace(' ', '-')}-{tag}", "status": status}, admin)["data"])
        live, live2, draft = mk("ZZ live", "published"), mk("ZZ live two", "published"), mk("ZZ draft", "draft")
        # an earlier state to compare with (an administrator's change: silent, but it is recorded in the history)
        call("PATCH", f"/items/subjects/{live['id']}", {"description": "<p>Old words here</p>"}, admin)

        call("PATCH", f"/items/subjects/{live['id']}", {"about_title": "Edited by the editor", "description": "<p>New <b>words</b> here</p>"}, ed)
        got = wait_for(lambda: notes(rid, live["id"]), 20)
        check("an editor edits a published subject: the reviewer is notified", len(got) == 1 and got[0]["collection"] == "subjects", str(got))
        check("  the message names the editor and the item and says it is live", bool(got) and "TmpEditor" in got[0]["message"] and f"ZZ live {tag}" in got[0]["message"] and "live" in got[0]["message"], str(got))
        msg = got[0]["message"] if got else ""
        check("the message says WHAT changed: the field, the old text and the new text", "Description" in msg and "Old words here" in msg and "New words here" in msg, msg)
        check("  a second field changed in the same save is listed too", "About title" in msg and "Edited by the editor" in msg, msg)
        check("  HTML is shown as plain text, technical fields are left out", "<p>" not in msg and "<b>" not in msg and "Updated at" not in msg and "Updated by" not in msg, msg)
        check("  it tells the reviewer where to undo", "Revisions" in msg, msg)
        check("an administrator is notified too", len(notes(me, live["id"])) == 1)
        check("the editor is not notified about their own edit", not notes(eid, live["id"]))

        about = json.load(urllib.request.urlopen(f"{API}/subjects/{live['slug']}", timeout=30)).get("about") or {}
        check("the edit is live on the site immediately (by design)", about.get("title") == "Edited by the editor", str(about))

        call("PATCH", f"/items/subjects/{live['id']}", {"about_title": "Second edit"}, ed)
        time.sleep(4)
        check("a second save of the same item within 10 minutes does not notify again", len(notes(rid, live["id"])) == 1)

        # a very long text must be shortened, not pasted whole into the notification
        live3 = mk("ZZ live three", "published")
        call("PATCH", f"/items/subjects/{live3['id']}", {"description": "<p>" + "old " * 120 + "</p>"}, admin)
        call("PATCH", f"/items/subjects/{live3['id']}", {"description": "<p>" + "new " * 120 + "</p>"}, ed)
        got3 = wait_for(lambda: notes(rid, live3["id"]), 20)
        m3 = got3[0]["message"] if got3 else ""
        check("a very long text is shortened in the message", "..." in m3 and m3 != "" and max(len(x) for x in m3.split(chr(10))) < 330, f"{len(m3)} chars")

        call("PATCH", f"/items/subjects/{live2['id']}", {"about_title": "Edited by a reviewer"}, rv)
        time.sleep(5)
        check("a reviewer's own edit notifies nobody", not notes(rid, live2["id"]) and not notes(me, live2["id"]))

        call("PATCH", f"/items/subjects/{draft['id']}", {"about_title": "Draft work"}, ed)
        time.sleep(5)
        check("an editor working on a draft notifies nobody", not notes(rid, draft["id"]))

        bm = call("GET", "/presets" + q(filter={"bookmark": {"_eq": "Changed in the last 7 days"}}, fields="collection,filter", limit=-1), token=admin)["data"]
        bad = []
        for b in bm:
            try:
                call("GET", f"/items/{b['collection']}" + q(aggregate={"count": "id"}, filter=b["filter"]), token=admin)
            except SystemExit as e:
                bad.append((b["collection"], str(e)[:80]))
        check(f"the 'Changed in the last 7 days' view exists on {len(bm)} collections and its filter runs", len(bm) == 9 and not bad, str(bad))
        subj = next(b for b in bm if b["collection"] == "subjects")
        ids = {r["id"] for r in call("GET", "/items/subjects" + q(filter=subj["filter"], fields="id", limit=-1), token=admin)["data"]}
        check("  and it lists the edited subject", live["id"] in ids)
    finally:
        for sid in subjects:
            call("DELETE", f"/items/subjects/{sid}", token=admin)
            stray = call("GET", "/notifications" + q(filter={"item": {"_eq": sid}}, fields="id", limit=-1), token=admin)["data"]
            if stray:
                call("DELETE", "/notifications", [x["id"] for x in stray], admin)
        for u in users.values():
            old = call("GET", "/notifications" + q(filter={"recipient": {"_eq": u["id"]}}, fields="id", limit=-1), token=admin)["data"]
            if old:
                call("DELETE", "/notifications", [o["id"] for o in old], admin)
            call("DELETE", f"/users/{u['id']}", token=admin)
    print("\nall checks passed" if not fails else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

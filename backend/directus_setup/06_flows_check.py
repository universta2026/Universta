"""Verifies the step 6 flows by their real effects, with temporary users and throw-away rows (all deleted at the end).

    python directus_setup/06_flows_check.py          (admin credentials, see common.py)

Needs Directus, FastAPI and the site running. The enquiry flow runs once a minute and the cache test waits for a stale page, so this takes about 4 minutes.
"""
import json
import os
import re
import secrets
import sys
import time
import urllib.error
import urllib.request

from common import call, login, q

SITE = os.environ.get("SITE_URL", "http://localhost:3000").rstrip("/")
API = os.environ.get("API_URL_CHECK", "http://127.0.0.1:8000/api")
fails = 0


def check(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  {detail}"))


def page(path):
    try:
        with urllib.request.urlopen(SITE + path, timeout=120) as r:
            return re.sub(r"<[^>]+>", " ", r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}"


def wait_for(fn, seconds, step=1.0):
    end = time.time() + seconds
    while time.time() < end:
        got = fn()
        if got:
            return got
        time.sleep(step)
    return fn()


def notifications(admin, user_id):
    return call("GET", "/notifications" + q(filter={"recipient": {"_eq": user_id}}, fields="id,subject,collection,item,message", limit=-1), token=admin)["data"]


def main() -> int:
    admin = login()
    me = call("GET", "/users/me?fields=id", token=admin)["data"]["id"]
    roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=admin)["data"]}
    pw, tag = secrets.token_urlsafe(18), secrets.token_hex(3)
    users, subject, enquiry = {}, None, None
    try:
        for who in ("Editor", "Reviewer"):
            users[who] = call("POST", "/users", {"email": f"tmp-flow-{who.lower()}-{tag}@example.com", "password": pw, "role": roles[who], "status": "active"}, admin)["data"]
        ed, rv = login(users["Editor"]["email"], pw), login(users["Reviewer"]["email"], pw)
        rid = users["Reviewer"]["id"]
        before_admin = len(notifications(admin, me))
        slug = f"zz-flow-{tag}"
        subject = call("POST", "/items/subjects", {"name": f"ZZ flow A {tag}", "slug": slug, "status": "draft"}, admin)["data"]
        sid = subject["id"]

        print("-- Notify reviewers")
        call("PATCH", f"/items/subjects/{sid}", {"status": "pending_review"}, ed)
        got = wait_for(lambda: [n for n in notifications(admin, rid) if n["item"] == sid], 15)
        check("reviewer is notified when an editor submits an item", len(got) == 1 and got[0]["collection"] == "subjects", str(got))
        check("administrator is notified too", len(notifications(admin, me)) > before_admin)
        check("the editor who submitted is not notified", not notifications(admin, users["Editor"]["id"]))
        call("PATCH", f"/items/subjects/{sid}", {"about_title": "x"}, ed)
        time.sleep(3)
        check("an edit without a status change sends nothing", len([n for n in notifications(admin, rid) if n["item"] == sid]) == 1)

        print("-- Stamp publication")
        row = call("GET", f"/items/subjects/{sid}?fields=published_at,reviewed_by", token=admin)["data"]
        check("before publishing: published_at / reviewed_by are empty", row["published_at"] is None and row["reviewed_by"] is None, str(row))
        call("PATCH", f"/items/subjects/{sid}", {"status": "published"}, rv)
        row = call("GET", f"/items/subjects/{sid}?fields=status,published_at,reviewed_by", token=admin)["data"]
        check("reviewer publishes: published_at is set", row["status"] == "published" and row["published_at"] is not None, str(row))
        check("reviewer publishes: reviewed_by is the reviewer", row["reviewed_by"] == rid, str(row))
        call("PATCH", f"/items/subjects/{sid}", {"about_title": "edited"}, ed)
        row2 = call("GET", f"/items/subjects/{sid}?fields=published_at,reviewed_by,about_title", token=admin)["data"]
        check("a later text edit keeps the stamp", row2["published_at"] == row["published_at"] and row2["reviewed_by"] == rid and row2["about_title"] == "edited", str(row2))

        print("-- Clear website cache (with a control: flow off = stale, flow on = fresh)")
        flow_id = call("GET", "/flows" + q(filter={"name": {"_eq": "Clear website cache"}}, fields="id"), token=admin)["data"][0]["id"]
        shown = lambda text: wait_for(lambda: text in page(f"/subjects/{slug}"), 25, 0.5)
        check("site shows the new subject", shown(f"ZZ flow A {tag}"))
        try:
            call("PATCH", f"/flows/{flow_id}", {"status": "inactive"}, admin)
            time.sleep(1)
            page(f"/subjects/{slug}")  # make sure the page is cached
            call("PATCH", f"/items/subjects/{sid}", {"name": f"ZZ flow C {tag}"}, admin)
            stale = wait_for(lambda: f"ZZ flow C {tag}" in page(f"/subjects/{slug}"), 12, 0.5)
            check("control: with the flow OFF an edit is still hidden after 12 s (cache holds)", not stale)
        finally:
            call("PATCH", f"/flows/{flow_id}", {"status": "active"}, admin)
        time.sleep(1)
        call("PATCH", f"/items/subjects/{sid}", {"name": f"ZZ flow D {tag}"}, admin)
        t0 = time.time()
        check(f"with the flow ON an edit shows ({time.time() - t0:.0f}s)", shown(f"ZZ flow D {tag}"))

        print("-- New enquiries (runs once a minute)")
        data = json.dumps({"full_name": f"ZZ Flow Test {tag}", "email": f"zz-{tag}@example.com", "source_page": "/flow-check"}).encode()
        with urllib.request.urlopen(urllib.request.Request(API + "/enquiries", data=data, method="POST", headers={"Content-Type": "application/json"}), timeout=30) as r:
            check("a visitor submits an enquiry through the API", r.status == 201)
        found = lambda: call("GET", "/items/enquiries" + q(filter={"full_name": {"_eq": f"ZZ Flow Test {tag}"}}, fields="id,notified_at"), token=admin)["data"]
        enquiry = found()[0]["id"]
        check("a new enquiry starts without notified_at", found()[0]["notified_at"] is None)
        done = wait_for(lambda: found()[0]["notified_at"], 100, 3)
        check("within a minute the flow stamps notified_at", bool(done))
        n = [x for x in notifications(admin, rid) if "enquir" in (x["subject"] or "").lower() and f"ZZ Flow Test {tag}" in (x["message"] or "")]
        check("reviewer is notified about the enquiry", len(n) == 1, str(n))
        time.sleep(65)
        n2 = [x for x in notifications(admin, rid) if "enquir" in (x["subject"] or "").lower() and f"ZZ Flow Test {tag}" in (x["message"] or "")]
        check("and not again on the next run", len(n2) == 1, str(len(n2)))
    finally:
        if enquiry:
            call("DELETE", f"/items/enquiries/{enquiry}", token=admin)
        if subject:
            call("DELETE", f"/items/subjects/{subject['id']}", token=admin)
        for u in users.values():
            old = call("GET", "/notifications" + q(filter={"recipient": {"_eq": u["id"]}}, fields="id", limit=-1), token=admin)["data"]
            if old:
                call("DELETE", "/notifications", [o["id"] for o in old], admin)
            call("DELETE", f"/users/{u['id']}", token=admin)
        # notifications the administrator received from this run
        mine = call("GET", "/notifications" + q(filter={"_and": [{"recipient": {"_eq": me}}, {"_or": [{"message": {"_contains": tag}}, {"item": {"_eq": subject['id'] if subject else "x"}}]}]}, fields="id", limit=-1), token=admin)["data"]
        if mine:
            call("DELETE", "/notifications", [o["id"] for o in mine], admin)
    print("\nall checks passed" if not fails else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

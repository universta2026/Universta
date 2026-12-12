"""Verifies the editor tools: scheduled publishing / expiry, redirects, the content health dashboard, the enquiry board.
Uses temporary users and throw-away rows (all removed at the end). Takes about two minutes (the flows tick once a minute).

    python directus_setup/06b_tools_check.py          (admin credentials, see common.py)

Needs Directus and FastAPI running. The middleware is tested with the real middleware.ts in Node (06b_middleware_check.mjs).
"""
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

from common import BACKEND, call, login, q

API = os.environ.get("API_URL_CHECK", "http://127.0.0.1:8000/api")
fails = 0


def check(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  {detail}"))


def req(token, method, path, body=None):
    try:
        return 200, call(method, path, body, token)
    except SystemExit as e:
        return int(str(e).split("failed: ")[1][:3]), str(e)


def wait_for(fn, seconds, step=2.0):
    end = time.time() + seconds
    while time.time() < end:
        got = fn()
        if got:
            return got
        time.sleep(step)
    return fn()


def iso(minutes=0):
    return (datetime.now(timezone.utc) + timedelta(minutes=minutes)).isoformat()


def main() -> int:
    admin = login()
    me = call("GET", "/users/me?fields=id", token=admin)["data"]["id"]
    roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=admin)["data"]}
    pw, tag = secrets.token_urlsafe(18), secrets.token_hex(3)
    users, subjects, specs, enquiry, cron_flow = {}, [], [], None, None
    notif = lambda uid: call("GET", "/notifications" + q(filter={"recipient": {"_eq": uid}}, fields="id,subject,message,item", limit=-1), token=admin)["data"]
    try:
        for who in ("Editor", "Reviewer"):
            users[who] = call("POST", "/users", {"email": f"tmp-tools-{who.lower()}-{tag}@example.com", "password": pw, "role": roles[who], "status": "active"}, admin)["data"]
        ed, rv = login(users["Editor"]["email"], pw), login(users["Reviewer"]["email"], pw)
        rid, eid = users["Reviewer"]["id"], users["Editor"]["id"]
        mk = lambda name, slug, status: (lambda row: (subjects.append(row["id"]), row)[1])(
            call("POST", "/items/subjects", {"name": name, "slug": slug, "status": status}, admin)["data"])

        # ---- start the slow things first (flows tick once a minute) ----
        print("-- Scheduled publishing and expiry")
        due = mk(f"ZZ due {tag}", f"zz-due-{tag}", "draft")
        gone = mk(f"ZZ gone {tag}", f"zz-gone-{tag}", "published")
        later = mk(f"ZZ later {tag}", f"zz-later-{tag}", "draft")
        st, _ = req(ed, "PATCH", f"/items/subjects/{due['id']}", {"publish_at": iso(-1)})
        check("editor cannot schedule a publication", st in (400, 403), str(st))
        st, _ = req(rv, "PATCH", f"/items/subjects/{due['id']}", {"publish_at": iso(-1)})
        check("reviewer schedules a publication (due a minute ago)", st == 200, str(st))
        st, _ = req(ed, "PATCH", f"/items/subjects/{gone['id']}", {"expire_at": iso(-1)})
        check("editor sets an expiry (due a minute ago)", st == 200, str(st))
        req(rv, "PATCH", f"/items/subjects/{later['id']}", {"publish_at": iso(60)})

        # an enquiry that has been "new" for 25 hours; the reminder flow runs every 15 minutes, speed it up for the test
        data = json.dumps({"full_name": f"ZZ Late {tag}", "email": f"zz-late-{tag}@example.com"}).encode()
        urllib.request.urlopen(urllib.request.Request(API + "/enquiries", data=data, method="POST", headers={"Content-Type": "application/json"}), timeout=30)
        enquiry = call("GET", "/items/enquiries" + q(filter={"full_name": {"_eq": f"ZZ Late {tag}"}}, fields="id"), token=admin)["data"][0]["id"]
        call("PATCH", f"/items/enquiries/{enquiry}", {"created_at": iso(-25 * 60)}, admin)
        cron_flow = call("GET", "/flows" + q(filter={"name": {"_eq": "Stale enquiries"}}, fields="id,options"), token=admin)["data"][0]
        call("PATCH", f"/flows/{cron_flow['id']}", {"options": {"cron": "* * * * *"}}, admin)

        # ---- redirects (instant) ----
        print("-- Redirects")
        a, b, c = f"zz-red-a-{tag}", f"zz-red-b-{tag}", f"zz-red-c-{tag}"
        s = mk(f"ZZ redirect {tag}", a, "published")
        redirects = lambda: {r["from_path"]: r for r in call("GET", "/items/redirects" + q(filter={"from_path": {"_contains": f"-{tag}"}}, fields="*", limit=-1), token=admin)["data"]}
        st, _ = req(rv, "PATCH", f"/items/subjects/{s['id']}", {"slug": b})
        check("reviewer renames a subject: the save works", st == 200, str(st))
        r = redirects().get(f"/subjects/{a}")
        check("old address redirects to the new one (also below it, permanent, automatic)",
              bool(r) and r["to_path"] == f"/subjects/{b}" and r["match_children"] and r["permanent"] and r["source"] == "auto", str(r))
        api = {x["from_path"]: x for x in json.load(urllib.request.urlopen(API + "/redirects", timeout=30))}
        check("the API lists it for the website", f"/subjects/{a}" in api)
        # clashing manual rule + rename back
        call("POST", "/items/redirects", {"from_path": f"/subjects/{c}", "to_path": "/subjects", "source": "manual"}, admin)
        req(rv, "PATCH", f"/items/subjects/{s['id']}", {"slug": a})
        rr = redirects()
        check("renaming back removes the rule that would loop", f"/subjects/{a}" not in rr and rr.get(f"/subjects/{b}", {}).get("to_path") == f"/subjects/{a}", str(list(rr)))
        st, _ = req(rv, "PATCH", f"/items/subjects/{s['id']}", {"slug": c})
        rr = redirects()
        check("a clashing manual rule is replaced and the save still works", st == 200 and rr.get(f"/subjects/{c}") is None and rr.get(f"/subjects/{a}", {}).get("to_path") == f"/subjects/{c}", f"{st} {rr}")
        st, _ = req(rv, "PATCH", f"/items/subjects/{s['id']}", {"about_title": "no slug change"})
        n = len(redirects())
        check("an edit without a slug change creates no redirect", st == 200 and len(redirects()) == n)
        # specialization: two rules (/specializations/x and /subjects/<subject>/x)
        sp = call("POST", "/items/specializations", {"subject_id": s["id"], "name": f"ZZ spec {tag}", "slug": f"zz-sp-a-{tag}", "status": "published"}, admin)["data"]
        specs.append(sp["id"])
        req(rv, "PATCH", f"/items/specializations/{sp['id']}", {"slug": f"zz-sp-b-{tag}"})
        rr = redirects()
        check("a specialization gets both of its addresses redirected", f"/specializations/zz-sp-a-{tag}" in rr and f"/subjects/{c}/zz-sp-a-{tag}" in rr, str(list(rr)))
        # a change that is refused or fails must leave NO redirect (this is why redirects are database triggers, not flows)
        other = mk(f"ZZ other {tag}", f"zz-other-{tag}", "published")
        before = set(redirects())
        st, _ = req(ed, "PATCH", f"/items/subjects/{other['id']}", {"slug": f"zz-hijack-{tag}"})
        check("editor's refused slug change: no redirect is left behind", st in (400, 403) and set(redirects()) == before, f"{st} {set(redirects()) - before}")
        st, _ = req(rv, "PATCH", f"/items/subjects/{other['id']}", {"slug": c})  # c belongs to another subject: unique violation
        check("a slug change the database rejects (already taken): no redirect, the live page keeps its address",
              st >= 400 and set(redirects()) == before and call("GET", f"/items/subjects/{other['id']}?fields=slug", token=admin)["data"]["slug"] == f"zz-other-{tag}", str(st))
        draft = mk(f"ZZ draft {tag}", f"zz-draft-a-{tag}", "draft")
        req(rv, "PATCH", f"/items/subjects/{draft['id']}", {"slug": f"zz-draft-b-{tag}"})
        check("renaming a draft (never public) creates no redirect", set(redirects()) == before, str(set(redirects()) - before))
        # chains: A -> C exists; rename C -> D: A must point at D directly
        req(rv, "PATCH", f"/items/subjects/{s['id']}", {"slug": f"zz-red-d-{tag}"})
        rr = redirects()
        check("an older redirect is re-pointed at the newest address (no chains)", rr.get(f"/subjects/{a}", {}).get("to_path") == f"/subjects/zz-red-d-{tag}", str({k: v['to_path'] for k, v in rr.items()}))
        req(rv, "PATCH", f"/items/subjects/{s['id']}", {"slug": c})  # back to c for the middleware cases below
        st, _ = req(ed, "POST", "/items/redirects", {"from_path": f"/x-{tag}", "to_path": "/subjects"})
        check("editor cannot add redirects", st in (400, 403), str(st))
        st, _ = req(ed, "GET", "/items/redirects?limit=1")
        check("editor can read redirects", st == 200, str(st))
        st, _ = req(rv, "POST", "/items/redirects", {"from_path": f"/zz-bad path-{tag}", "to_path": "/subjects"})
        check("a redirect with a space in the address is refused", st in (400, 403), str(st))

        print("-- Middleware (the real middleware.ts, the real API)")
        base = f"/subjects/{a}"
        cases = [
            {"path": base, "search": "?from=india", "expect": {"kind": "redirect", "url": f"http://localhost:3000/subjects/{c}?from=india", "status": 308}},
            {"path": f"{base}/bachelors", "expect": {"kind": "redirect", "url": f"http://localhost:3000/subjects/{c}/bachelors", "status": 308}},
            {"path": f"{base}/", "expect": {"kind": "redirect", "url": f"http://localhost:3000/subjects/{c}", "status": 308}},
            {"path": f"/subjects/{c}", "expect": {"kind": "next"}},
            {"path": "/subjects", "expect": {"kind": "next"}},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(cases, f)
        run = subprocess.run(["node", str(BACKEND / "directus_setup" / "06b_middleware_check.mjs"), f.name, str(BACKEND.parent / "frontend")], capture_output=True, text=True, encoding="utf-8")
        os.unlink(f.name)
        if run.returncode:
            check("middleware ran", False, (run.stderr or run.stdout)[-300:])
        else:
            out = json.loads(run.stdout)
            check("middleware matcher: pages match, /api, /_next and files do not", not out["matcherErrors"], str(out["matcherErrors"]))
            for res in out["results"]:
                check(f"middleware {res['path']} -> {res['got'].get('url', 'no redirect')}", res["ok"], f"wanted {res['want']}, got {res['got']}")

        print("-- Enquiry assignment and the board")
        n0 = len(notif(rid))
        call("PATCH", f"/items/enquiries/{enquiry}", {"assigned_to": rid}, admin)
        got = wait_for(lambda: [x for x in notif(rid) if x["subject"] == "An enquiry was assigned to you"], 10)
        check("assigning an enquiry notifies the assignee", len(got) == 1, str(got))
        req(rv, "PATCH", f"/items/enquiries/{enquiry}", {"assigned_to": rid})
        time.sleep(3)
        check("assigning it to yourself notifies nobody", len([x for x in notif(rid) if x["subject"] == "An enquiry was assigned to you"]) == 1)
        board = call("GET", "/presets" + q(filter={"_and": [{"collection": {"_eq": "enquiries"}}, {"bookmark": {"_eq": "Board"}}]}, fields="layout,layout_options"), token=admin)["data"]
        check("the enquiry board (Kanban by status) exists", bool(board) and board[0]["layout"] == "kanban" and board[0]["layout_options"]["kanban"]["groupField"] == "status", str(board))

        print("-- Dashboards: every panel's filter runs")
        for name, want in (("Content health", 12), ("Leads", 7), ("Review queue", 8)):
            d = call("GET", "/dashboards" + q(filter={"name": {"_eq": name}}, fields="id"), token=admin)["data"]
            panels = call("GET", "/panels" + q(filter={"dashboard": {"_eq": d[0]["id"]}} if d else {"id": {"_null": True}}, fields="name,type,options,position_x,position_y,width", limit=-1), token=admin)["data"] if d else []
            rows = {}
            for pn in panels:
                rows.setdefault(pn["position_y"], []).append(pn)
            ragged = [y for y, r in rows.items() if sum(pn["width"] for pn in r) != 63 or len(r) > 3 or sorted(pn["position_x"] for pn in r)[0] != 1]
            check(f"  every row of '{name}' is at most 3 cards wide and fills the width (63 units, no gaps)", not ragged, str(ragged))
            check(f"dashboard '{name}' has {want} panels", len(panels) == want, str(len(panels)))
            bad = []
            for p in panels:
                if p["type"] != "metric":
                    continue
                st, res = req(admin, "GET", f"/items/{p['options']['collection']}" + q(aggregate={"count": "id"}, filter=p["options"]["filter"]))
                if st != 200:
                    bad.append((p["name"], st))
            check(f"  all metric filters of '{name}' are valid", not bad, str(bad))
        bms = call("GET", "/presets" + q(filter={"bookmark": {"_in": ["Scheduled", "Expiring in 30 days", "Overdue (new for over 24 h)", "Unassigned", "My enquiries"]}}, fields="bookmark,collection,filter", limit=-1), token=admin)["data"]
        badb = []
        for bm in bms:
            filt = json.loads(json.dumps(bm["filter"]).replace("$CURRENT_USER", me)) if bm["filter"] else {}
            st, _ = req(admin, "GET", f"/items/{bm['collection']}" + q(aggregate={"count": "id"}, filter=filt))
            if st != 200:
                badb.append((bm["bookmark"], bm["collection"], st))
        check(f"{len(bms)} saved views run without error", len(bms) == 17 and not badb, str(badb))

        # ---- collect the slow results ----
        print("-- Waiting for the once-a-minute flows (up to 90 s)")
        get = lambda i: call("GET", f"/items/subjects/{i['id']}?fields=status,publish_at,expire_at,published_at", token=admin)["data"]
        wait_for(lambda: get(due)["status"] == "published" and get(gone)["status"] == "archived", 90, 3)
        d, g, l = get(due), get(gone), get(later)
        check("publish_at reached: draft became published", d["status"] == "published", str(d))
        check("  and publish_at was cleared, published_at stamped", d["publish_at"] is None and d["published_at"] is not None, str(d))
        check("expire_at reached: published became archived", g["status"] == "archived" and g["expire_at"] is None, str(g))
        check("a future publish_at changes nothing", l["status"] == "draft" and l["publish_at"] is not None, str(l))
        done = wait_for(lambda: call("GET", f"/items/enquiries/{enquiry}?fields=sla_alerted_at", token=admin)["data"]["sla_alerted_at"], 70, 3)
        check("an enquiry 'new' for 25 h gets a reminder", bool(done))
        late = [x for x in notif(rid) if "waiting for over 24 hours" in (x["subject"] or "")]
        check("the reviewer received it", len(late) >= 1, str(late))
    finally:
        if cron_flow:
            call("PATCH", f"/flows/{cron_flow['id']}", {"options": cron_flow["options"]}, admin)
        if enquiry:
            call("DELETE", f"/items/enquiries/{enquiry}", token=admin)
        for sid in specs:
            call("DELETE", f"/items/specializations/{sid}", token=admin)
        for sid in subjects:
            call("DELETE", f"/items/subjects/{sid}", token=admin)
        mine = call("GET", "/items/redirects" + q(filter={"_or": [{"from_path": {"_contains": f"-{tag}"}}, {"to_path": {"_contains": f"-{tag}"}}]}, fields="id", limit=-1), token=admin)["data"]
        if mine:
            call("DELETE", "/items/redirects", [m["id"] for m in mine], admin)
        for u in users.values():
            old = call("GET", "/notifications" + q(filter={"recipient": {"_eq": u["id"]}}, fields="id", limit=-1), token=admin)["data"]
            if old:
                call("DELETE", "/notifications", [o["id"] for o in old], admin)
            call("DELETE", f"/users/{u['id']}", token=admin)
        stray = call("GET", "/notifications" + q(filter={"_and": [{"recipient": {"_eq": me}}, {"_or": [{"message": {"_contains": tag}}]}]}, fields="id", limit=-1), token=admin)["data"]
        if stray:
            call("DELETE", "/notifications", [x["id"] for x in stray], admin)
    print("\nall checks passed" if not fails else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

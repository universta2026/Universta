"""Verifies the step 2 permissions with throw-away Editor and Reviewer users.

Touches no real content: every check runs against a throw-away subject that this script creates and deletes,
and the temporary users are deleted at the end.

    python directus_setup/02_permissions_check.py      (admin credentials, see common.py)
"""
import secrets
import sys

from common import call, login, q

fails = 0


def req(token, method, path, body=None):
    try:
        return 200, call(method, path, body, token)
    except SystemExit as e:  # call() exits on HTTP errors
        msg = str(e)
        return int(msg.split("failed: ")[1][:3]), msg


def check(label, got, want_ok):
    global fails
    ok = (got[0] < 300) == want_ok
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}  -> {got[0]}" + ("" if ok else f"  {str(got[1])[:200]}"))


def main() -> int:
    admin = login()
    roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=admin)["data"]}
    pw = secrets.token_urlsafe(18)
    tag = secrets.token_hex(3)
    users, subject_id = [], None
    try:
        for who in ("Editor", "Reviewer"):
            users.append(call("POST", "/users", {"email": f"tmp-{who.lower()}-{tag}@example.com", "password": pw,
                                                 "role": roles[who], "status": "active"}, admin)["data"])
        ed, rv = (login(u["email"], pw) for u in users)
        subject_id = sid = call("POST", "/items/subjects", {"name": f"ZZ permission test {tag}", "slug": f"zz-permission-test-{tag}",
                                                           "status": "published", "about_title": "x"}, admin)["data"]["id"]

        print("-- Editor")
        check("read subjects", req(ed, "GET", "/items/subjects?limit=1"), True)
        check("edit text of a PUBLISHED item (visual editor case)", req(ed, "PATCH", f"/items/subjects/{sid}", {"about_title": "edited"}), True)
        check("set status = published", req(ed, "PATCH", f"/items/subjects/{sid}", {"status": "published"}), False)
        check("set status = pending_review", req(ed, "PATCH", f"/items/subjects/{sid}", {"status": "pending_review"}), True)
        call("PATCH", f"/items/subjects/{sid}", {"status": "published"}, admin)  # reset the throw-away row
        check("change slug", req(ed, "PATCH", f"/items/subjects/{sid}", {"slug": "zz-other"}), False)
        check("delete a subject", req(ed, "DELETE", f"/items/subjects/{sid}"), False)
        check("read enquiries", req(ed, "GET", "/items/enquiries?limit=1"), False)
        # opening an item in the CMS asks for its versions and history: without read access that is an error pop-up
        check("editor: versions of an item can be asked (no error pop-up when opening an item)", req(ed, "GET", f"/versions?filter[collection][_eq]=subjects&filter[item][_eq]={sid}"), True)
        check("editor: history of a content item can be read", req(ed, "GET", f"/revisions?filter[collection][_eq]=subjects&filter[item][_eq]={sid}"), True)
        # the history of enquiries holds visitors' personal data: an editor must get nothing, even though such a history exists
        enq = call("POST", "/items/enquiries", {"full_name": "ZZ History Test", "email": "zz-history@example.com"}, admin)["data"]["id"]
        try:
            call("PATCH", f"/items/enquiries/{enq}", {"internal_notes": "x"}, admin)
            made = call("GET", "/revisions" + q(filter={"item": {"_eq": enq}}, fields="id", limit=-1), token=admin)["data"]
            st, res = req(ed, "GET", f"/revisions?filter[item][_eq]={enq}")
            hidden = st == 403 or (st == 200 and res["data"] == [])
            check(f"editor: sees NO history of an enquiry (it exists: {len(made)} revision(s), personal data)", (200 if hidden and made else 500, f"{st} {str(res)[:120]}"), True)
            st, res = req(ed, "GET", "/revisions?filter[collection][_eq]=directus_users")
            check("editor: sees NO history of user accounts", (200 if st == 403 or (st == 200 and res["data"] == []) else 500, f"{st} {str(res)[:120]}"), True)
        finally:
            # the API cannot delete history rows (read-only by design); Directus clears old ones itself (activity retention)
            call("DELETE", f"/items/enquiries/{enq}", token=admin)

        print("-- Reviewer")
        check("publish (status = published)", req(rv, "PATCH", f"/items/subjects/{sid}", {"status": "published"}), True)
        check("read enquiries", req(rv, "GET", "/items/enquiries?limit=1"), True)
        check("read revisions", req(rv, "GET", "/revisions?limit=1"), True)
        check("delete a PUBLISHED subject", req(rv, "DELETE", f"/items/subjects/{sid}"), False)
    finally:
        if subject_id:
            call("DELETE", f"/items/subjects/{subject_id}", token=admin)
            # the review flow notified the administrators about the temporary subject: remove those notifications too
            stray = call("GET", "/notifications" + q(filter={"item": {"_eq": subject_id}}, fields="id", limit=-1), token=admin)["data"]
            if stray:
                call("DELETE", "/notifications", [x["id"] for x in stray], admin)
        for u in users:
            call("DELETE", f"/users/{u['id']}", token=admin)
    print("\nall checks passed" if not fails else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

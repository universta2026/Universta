"""Verifies step 3 as real Editor / Reviewer users (temporary users and one temporary page_content row, all removed again).

    python directus_setup/03_editor_ui_check.py      (admin credentials, see common.py)
"""
import secrets
import sys

from common import call, login, q

fails = 0


def req(token, method, path, body=None):
    try:
        return 200, call(method, path, body, token)
    except SystemExit as e:
        return int(str(e).split("failed: ")[1][:3]), str(e)


def check(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  {detail}"))


def main() -> int:
    admin = login()
    roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=admin)["data"]}
    pw, tag = secrets.token_urlsafe(18), secrets.token_hex(3)
    users, row = [], None
    try:
        for who in ("Editor", "Reviewer"):
            users.append(call("POST", "/users", {"email": f"tmp-{who.lower()}-{tag}@example.com", "password": pw, "role": roles[who], "status": "active"}, admin)["data"])
        ed, rv = (login(u["email"], pw) for u in users)

        st, res = req(ed, "GET", "/presets" + q(filter={"bookmark": {"_eq": "Pending review"}}, fields="id,collection", limit=-1))
        check("editor sees the 'Pending review' bookmarks", st == 200 and len(res["data"]) >= 5, f"{st} {str(res)[:120]}")
        st, res = req(ed, "GET", "/collections")
        names = {c["collection"] for c in res["data"]} if st == 200 else set()
        check("editor sees the folders and content collections", {"grp_subjects", "subjects", "page_content"} <= names, str(sorted(names))[:200])
        check("editor does not see enquiries", "enquiries" not in names)
        st, res = req(rv, "GET", "/dashboards" + q(fields="id,name"))
        check("reviewer sees the 'Review queue' dashboard", st == 200 and any(d["name"] == "Review queue" for d in res["data"]), f"{st} {str(res)[:120]}")
        st, res = req(rv, "GET", "/panels" + q(fields="id", limit=-1))
        check("reviewer reads its panels", st == 200 and len(res["data"]) >= 8, f"{st} {str(res)[:120]}")
        st, res = req(rv, "GET", "/items/subjects" + q(aggregate={"count": "id"}, filter={"status": {"_eq": "pending_review"}}))
        check("reviewer can count pending items (what the panels do)", st == 200, f"{st} {str(res)[:120]}")

        # plain-text editing of page_content: quotes, braces, unicode must come back as the same string in the JSON column
        text = f'He said "hi" - {{count}} fields & more éè {tag}'
        st, res = req(ed, "POST", "/items/page_content", {"page_key": "zz_test", "section_key": "a", "content_key": tag, "content_value": text, "status": "draft"})
        check("editor creates a page text as plain string", st == 200, f"{st} {str(res)[:200]}")
        if st == 200:
            row = res["data"]["id"]
            back = call("GET", f"/items/page_content/{row}", token=admin)["data"]["content_value"]
            check("stored value round-trips exactly", back == text, repr(back))
            st, res = req(ed, "PATCH", f"/items/page_content/{row}", {"content_value": text + " (edited)"})
            check("editor edits it again", st == 200, f"{st} {str(res)[:200]}")
    finally:
        if row:
            call("DELETE", f"/items/page_content/{row}", token=admin)
        for u in users:
            call("DELETE", f"/users/{u['id']}", token=admin)
    print("\nall checks passed" if not fails else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

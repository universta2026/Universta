"""Verifies step 4 (draft preview) end to end, with throw-away data (a draft, a pending and an archived subject and one
temporary editor user, all deleted at the end). Needs: Directus, FastAPI (PREVIEW_TOKEN set) and, for the last part,
the Next.js site (API_PREVIEW_TOKEN set) running.

    python directus_setup/04_preview_check.py      (admin credentials, see common.py)
"""
import json
import os
import secrets
import sys
import urllib.error
import urllib.request

from common import URL, call, login

API = os.environ.get("API_URL_CHECK", "http://127.0.0.1:8000")
SITE = os.environ.get("SITE_URL", "http://localhost:3000").rstrip("/")
TOKEN = os.environ.get("PREVIEW_TOKEN", "")
fails = 0


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def http(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=60) as r:
            return r.status, r.read().decode("utf-8", "replace"), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), e.headers
    except OSError as e:
        return 0, str(e), {}


def check(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  {detail}"))


def main() -> int:
    if not TOKEN:
        raise SystemExit("PREVIEW_TOKEN is not set (backend/.env)")
    admin = login()
    tag = secrets.token_hex(3)
    made, user = {}, None
    try:
        for status in ("draft", "pending_review", "archived", "published"):
            made[status] = call("POST", "/items/subjects", {"name": f"ZZ preview {status} {tag}", "slug": f"zz-preview-{status.replace('_', '-')}-{tag}",
                                                           "status": status, "about_title": "x"}, admin)["data"]
        slug = {s: made[s]["slug"] for s in made}

        print("-- API")
        for s in ("draft", "pending_review", "archived"):
            st, _, _ = http(f"{API}/api/subjects/{slug[s]}")
            check(f"visitor: {s} subject is hidden", st == 404, str(st))
        st, _, _ = http(f"{API}/api/subjects/{slug['published']}")
        check("visitor: published subject is shown", st == 200, str(st))
        for bad in ("wrong-token", ""):
            st, _, _ = http(f"{API}/api/subjects/{slug['draft']}", {"X-Preview-Token": bad})
            check(f"token {bad!r}: draft still hidden", st == 404, str(st))
        for s in ("draft", "pending_review", "published"):
            st, _, h = http(f"{API}/api/subjects/{slug[s]}", {"X-Preview-Token": TOKEN})
            check(f"preview token: {s} subject is shown", st == 200, str(st))
        check("preview responses are not cacheable", (h.get("Cache-Control") or "") == "no-store", str(h.get("Cache-Control")))
        st, _, _ = http(f"{API}/api/subjects/{slug['archived']}", {"X-Preview-Token": TOKEN})
        check("preview token: archived stays hidden", st == 404, str(st))
        st, body, _ = http(f"{API}/api/subjects", {"X-Preview-Token": TOKEN})
        listed = {x["slug"] for x in json.loads(body)} if st == 200 else set()
        check("preview list holds draft + pending, visitor list does not", slug["draft"] in listed and slug["pending_review"] in listed
              and not ({x["slug"] for x in json.loads(http(f"{API}/api/subjects")[1])} & {slug["draft"], slug["pending_review"]}))

        print("-- Site (Next.js)")
        st, _, _ = http(f"{SITE}/api/draft?redirect=/")
        if st == 0:
            print("SKIP  the site is not running on", SITE)
        else:
            check("/api/draft without a Directus session -> 401", st == 401, str(st))
            roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=admin)["data"]}
            pw = secrets.token_urlsafe(18)
            user = call("POST", "/users", {"email": f"tmp-preview-{tag}@example.com", "password": pw, "role": roles["Editor"], "status": "active"}, admin)["data"]
            req = urllib.request.Request(URL + "/auth/login", method="POST", data=json.dumps({"email": user["email"], "password": pw, "mode": "session"}).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                cookie = next((c.split(";")[0] for c in r.headers.get_all("Set-Cookie") if c.startswith("directus_session_token=")), None)
            check("editor logs in to Directus (session cookie)", cookie is not None)
            st, _, h = http(f"{SITE}/api/draft?redirect=/subjects/{slug['draft']}", {"Cookie": cookie or ""})
            bypass = next((c.split(";")[0] for c in h.get_all("Set-Cookie") or [] if c.startswith("__prerender_bypass")), None)
            check("/api/draft with an editor session -> redirect + preview cookie", st in (302, 307) and bypass is not None, f"{st} {bypass}")
            st, _, _ = http(f"{SITE}/api/draft?redirect=//evil.example", {"Cookie": cookie or ""})
            check("/api/draft refuses an outside redirect", st == 400, str(st))
            st, page, _ = http(f"{SITE}/subjects/{slug['draft']}")
            check("visitor: draft page is 404", st == 404, str(st))
            if bypass:
                headers = {"Cookie": f"{bypass}; {cookie}"}
                st, page, _ = http(f"{SITE}/subjects/{slug['draft']}", headers)
                check("preview cookie: draft page renders", st == 200 and f"ZZ preview draft {tag}" in page, str(st))
                check("preview banner is shown", "Preview: drafts" in page)
                st, page, _ = http(f"{SITE}/subjects/{slug['archived']}", headers)
                check("preview cookie: archived page is still 404", st == 404, str(st))
                st, page, _ = http(f"{SITE}/subjects/{slug['published']}")
                check("visitor: published page renders without banner", st == 200 and "Preview: drafts" not in page, str(st))
    finally:
        for s in made.values():
            call("DELETE", f"/items/subjects/{s['id']}", token=admin)
        if user:
            call("DELETE", f"/users/{user['id']}", token=admin)
    print("\nall checks passed" if not fails else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

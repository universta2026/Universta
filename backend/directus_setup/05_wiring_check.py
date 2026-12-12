"""Verifies step 5: in preview mode the site marks every editable text, and the browser-side scanner turns the markers into
data-directus attributes that point at rows which really exist. Visitors must receive no marker at all.

    python directus_setup/05_wiring_check.py          (admin credentials, see common.py)

Needs: Directus, FastAPI and the site running, and jsdom for the DOM part:  cd frontend && npm i --no-save jsdom
Creates one temporary editor user (deleted at the end).
"""
import json
import os
import secrets
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

from common import BACKEND, URL, call, login, q

SITE = os.environ.get("SITE_URL", "http://localhost:3000").rstrip("/")
API = os.environ.get("API_URL_CHECK", "http://127.0.0.1:8000/api")
FRONTEND = BACKEND.parent / "frontend"
START = "⁣"
fails = 0


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def http(url, headers=None):
    try:
        with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url, headers=headers or {}), timeout=180) as r:
            return r.status, r.read().decode("utf-8", "replace"), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), e.headers


def check(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  {detail}"))


def main() -> int:
    admin = login()
    jget = lambda p: json.load(urllib.request.urlopen(API + p, timeout=60))
    subjects, countries = jget("/subjects"), jget("/countries")
    uni = jget("/universities?limit=1")["items"][0]
    pages = ["/subjects", "/universities", "/study-abroad", "/international-student", f"/subjects/{subjects[0]['slug']}",
             f"/study-abroad/{countries[0]['slug']}", f"/universities/{uni['slug']}", f"/study-abroad/{countries[0]['slug']}/universities"]

    roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=admin)["data"]}
    pw, tag = secrets.token_urlsafe(18), secrets.token_hex(3)
    user = call("POST", "/users", {"email": f"tmp-wiring-{tag}@example.com", "password": pw, "role": roles["Editor"], "status": "active"}, admin)["data"]
    try:
        req = urllib.request.Request(URL + "/auth/login", method="POST", data=json.dumps({"email": user["email"], "password": pw, "mode": "session"}).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            session = next(c.split(";")[0] for c in r.headers.get_all("Set-Cookie") if c.startswith("directus_session_token="))
        st, _, h = http(f"{SITE}/api/draft?redirect=/", {"Cookie": session})
        bypass = next((c.split(";")[0] for c in h.get_all("Set-Cookie") or [] if c.startswith("__prerender_bypass")), None)
        check("editor enters preview mode", st in (302, 307) and bypass is not None, str(st))
        cookie = f"{bypass}; {session}"

        wanted: dict[str, set[str]] = {}
        for path in pages:
            st, public, _ = http(SITE + path)
            if st != 200:
                print(f"SKIP  {path} (visitor status {st})")
                continue
            check(f"visitor {path}: no marker in the HTML", START not in public)
            st, html, _ = http(SITE + path, {"Cookie": cookie})
            check(f"preview {path}: markers present", st == 200 and START in html, str(st))
            with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
                f.write(html)
            run = subprocess.run(["node", str(BACKEND / "directus_setup" / "05_dom_check.mjs"), f.name, str(FRONTEND)], capture_output=True, text=True, encoding="utf-8")
            os.unlink(f.name)
            if run.returncode != 0:
                check(f"preview {path}: DOM scan", False, (run.stderr or run.stdout)[-300:])
                continue
            res = json.loads(run.stdout)
            kinds = {}
            for e in res["found"]:
                kinds[e["collection"]] = kinds.get(e["collection"], 0) + 1
                wanted.setdefault(e["collection"], set()).add(e["item"])
            check(f"preview {path}: {res['added']} marked here, {kinds}", res["added"] and len(res["found"]) >= 3, str(res)[:200])
            check(f"preview {path}: second scan adds nothing (no re-apply loop)", res["again"] is False)

        print("-- every target exists in Directus")
        for collection, ids in wanted.items():
            ids = sorted(ids)
            got = call("GET", f"/items/{collection}" + q(filter={"id": {"_in": ids}}, fields="id", limit=-1), token=admin)["data"]
            check(f"{collection}: {len(got)}/{len(ids)} ids exist", len(got) == len(ids))
    finally:
        call("DELETE", f"/users/{user['id']}", token=admin)
    print("\nall checks passed" if not fails else f"\n{fails} CHECK(S) FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

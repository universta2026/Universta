"""Step 1 - access control. Safe to re-run (idempotent).

    DIRECTUS_ADMIN_EMAIL=you@company.com python directus_setup/01_access.py

What it does
  1. Creates a real Administrator user (DIRECTUS_ADMIN_EMAIL) with a random strong password, written to
     directus_setup/.credentials.txt (git-ignored) the first time. Existing user: password is left alone.
  2. Removes the parent role of "Editor". It used to be a child of Administrator, which silently made every
     editor a full admin.
  3. Creates the roles  Administrator / Reviewer / Editor  and the policies
        Content Editing  (editors: edit content, cannot publish - set in step 2)
        Content Review   (reviewers: everything an editor can, plus approve and publish - set in step 2)
     and links them. Duplicate role/policy links are removed.
  4. Moves users that still hold a policy directly (e.g. admin@example.com) onto a role.
  5. Suspends the default bootstrap account admin@example.com (known password) once the new admin works.
  6. Password policy (12+ chars) and a lower login-attempt limit.

Run it with an existing admin account: DIRECTUS_EMAIL / DIRECTUS_PASSWORD (env or backend/.env).
Re-runs can use the new admin too.
"""
import os
import secrets
import string
from pathlib import Path

from common import HERE, call, login, q

DEFAULT_ADMIN = "admin@example.com"

ROLES = [
    ("Administrator", "verified_user", "Full access. Developers and owners only."),
    ("Reviewer", "rate_review", "Checks content written by editors and publishes it."),
    ("Editor", "edit_note", "Writes and edits content. Cannot publish or delete."),
]
POLICIES = [
    # name, icon, description, admin_access, app_access
    ("Content Editing", "edit_note", "Edit site content in Directus and in the Visual Editor.", False, True),
    ("Content Review", "rate_review", "Approve and publish content.", False, True),
]
# role -> policies it holds
ROLE_POLICIES = {
    "Administrator": ["Administrator"],
    "Editor": ["Content Editing"],
    "Reviewer": ["Content Review"],   # ONE policy per role: see the note in 02_permissions.py
}


def strong_password(n: int = 20) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*-_"
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(n))
        if any(c.islower() for c in pw) and any(c.isupper() for c in pw) and any(c.isdigit() for c in pw) and any(c in "!@#$%^&*-_" for c in pw):
            return pw


def main() -> None:
    admin_email = os.environ.get("DIRECTUS_ADMIN_EMAIL")
    if not admin_email:
        raise SystemExit("Set DIRECTUS_ADMIN_EMAIL to the email of the real administrator account to create")
    token = login()

    roles = {r["name"]: r for r in call("GET", "/roles?limit=-1&fields=id,name,parent", token=token)["data"]}
    # names are matched after trimming: the original policy was saved as "Content Editing " (trailing space)
    policies = {p["name"].strip(): p for p in call("GET", "/policies?limit=-1&fields=id,name,admin_access", token=token)["data"]}

    # roles (no parents)
    for name, icon, desc in ROLES:
        body = {"name": name, "icon": icon, "description": desc}
        if name in roles:
            call("PATCH", f"/roles/{roles[name]['id']}", body, token)
        else:
            roles[name] = call("POST", "/roles", body, token)["data"]
            print(f"role created: {name}")
    # policies
    for name, icon, desc, adm, app in POLICIES:
        body = {"name": name, "icon": icon, "description": desc, "admin_access": adm, "app_access": app}
        if name in policies:
            call("PATCH", f"/policies/{policies[name]['id']}", body, token)
        else:
            policies[name] = call("POST", "/policies", body, token)["data"]
            print(f"policy created: {name}")

    # real administrator user
    users = call("GET", "/users" + q(limit=-1, fields="id,email,status,role"), token=token)["data"]
    by_email = {u["email"].lower(): u for u in users if u.get("email")}
    # CREDENTIALS_FILE: in the production container this is a mounted volume, so the password survives the one-off container
    cred_file = Path(os.environ.get("CREDENTIALS_FILE") or HERE / ".credentials.txt")
    if admin_email.lower() not in by_email:
        pw = strong_password()
        call("POST", "/users", {"email": admin_email, "password": pw, "first_name": "Admin", "role": roles["Administrator"]["id"], "status": "active"}, token)
        with open(cred_file, "a", encoding="utf-8") as f:
            f.write(f"{admin_email}\t{pw}\n")
        print(f"admin created: {admin_email}  (password saved in {cred_file}, change it after first login)")
    else:
        u = by_email[admin_email.lower()]
        call("PATCH", f"/users/{u['id']}", {"role": roles["Administrator"]["id"], "status": "active"}, token)
        print(f"admin exists: {admin_email} (role set to Administrator, password untouched)")

    # From here on act as the real admin when we know its password, because the bootstrap
    # account stops being an admin as soon as the parent role is removed.
    pw_line = next((l.split("\t")[1].strip() for l in reversed(cred_file.read_text(encoding="utf-8").splitlines()) if l.startswith(admin_email + "\t")), None) if cred_file.exists() else None
    if pw_line:
        token = login(admin_email, pw_line)

    # fix hierarchy: nobody inherits from Administrator
    for name in roles:
        if roles[name].get("parent"):
            call("PATCH", f"/roles/{roles[name]['id']}", {"parent": None}, token)
            print(f"role '{name}': parent role removed (it used to inherit Administrator)")

    # role <-> policy links, duplicates removed
    access = call("GET", "/access" + q(limit=-1, fields="id,role,user,policy,sort"), token=token)["data"]
    role_ids = {r["id"]: n for n, r in roles.items()}
    pol_ids = {p["id"]: n for n, p in policies.items()}
    seen, wanted = set(), {(roles[r]["id"], policies[p]["id"]) for r, ps in ROLE_POLICIES.items() for p in ps}
    for a in access:
        if a["role"] and a["role"] in role_ids and (a["role"], a["policy"]) in seen:
            call("DELETE", f"/access/{a['id']}", token=token)  # duplicate link
            continue
        if a["role"] in role_ids and a["role"] and (a["role"], a["policy"]) not in wanted:
            call("DELETE", f"/access/{a['id']}", token=token)  # stale link (e.g. Reviewer -> Content Editing)
            print(f"removed link {role_ids[a['role']]} -> {pol_ids.get(a['policy'], a['policy'])}")
            continue
        if a["role"]:
            seen.add((a["role"], a["policy"]))
        elif a["user"]:
            call("DELETE", f"/access/{a['id']}", token=token)  # policies belong on roles, not on single users
            print(f"removed direct user policy {pol_ids.get(a['policy'], a['policy'])} from a user")
    for role_id, pol_id in sorted(wanted - seen):
        call("POST", "/access", {"role": role_id, "policy": pol_id}, token)
        print(f"linked {role_ids[role_id]} -> {pol_ids[pol_id]}")

    # users without admin rights and without role -> Editor; park the default bootstrap account
    for u in call("GET", "/users" + q(limit=-1, fields="id,email,status,role"), token=token)["data"]:
        if u["email"] and u["email"].lower() == admin_email.lower():
            continue
        if u["email"] and u["email"].lower() == DEFAULT_ADMIN and pw_line:
            call("PATCH", f"/users/{u['id']}", {"status": "suspended", "role": roles["Editor"]["id"]}, token)
            print(f"{DEFAULT_ADMIN} suspended (default credentials are public knowledge)")
        elif not u["role"]:
            call("PATCH", f"/users/{u['id']}", {"role": roles["Editor"]["id"]}, token)

    call("PATCH", "/settings", {"auth_password_policy": "/^.{12,}$/", "auth_login_attempts": 10}, token)
    print("done: password policy = 12+ characters, 10 login attempts")


if __name__ == "__main__":
    main()

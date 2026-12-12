"""Creates (or updates) one CMS user with one of the roles from 01_access.py. Safe to repeat.

    DIRECTUS_USER_EMAIL=anna@company.com DIRECTUS_USER_NAME="Anna Smith" DIRECTUS_USER_ROLE=Reviewer python directus_setup/add_user.py

Roles: Reviewer (checks and publishes), Editor (writes, cannot publish), Administrator.
A NEW user gets a random strong password, written to directus_setup/.users.txt (git-ignored, one line "email<TAB>password").
It is a different file from .credentials.txt on purpose: the scripts read the LAST line of that one as the administrator login.
Once the CMS can send email (SMTP), invite people from Directus instead (Users > Invite) so nobody has to be handed a password.
"""
import os
import secrets
import string
import sys
from pathlib import Path

from common import HERE, call, login, q

ROLES = ("Reviewer", "Editor", "Administrator")


def strong_password(n: int = 20) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*-_"
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(n))
        if any(c.islower() for c in pw) and any(c.isupper() for c in pw) and any(c.isdigit() for c in pw) and any(c in "!@#$%^&*-_" for c in pw):
            return pw


def main() -> int:
    email = (os.environ.get("DIRECTUS_USER_EMAIL") or "").strip()
    role_name = os.environ.get("DIRECTUS_USER_ROLE", "Reviewer")
    name = (os.environ.get("DIRECTUS_USER_NAME") or "").strip()
    if not email or role_name not in ROLES:
        raise SystemExit(f"Set DIRECTUS_USER_EMAIL and DIRECTUS_USER_ROLE (one of {', '.join(ROLES)}); DIRECTUS_USER_NAME is optional")
    first, _, last = name.partition(" ")
    token = login()
    roles = {r["name"]: r["id"] for r in call("GET", "/roles?limit=-1&fields=id,name", token=token)["data"]}
    if role_name not in roles:
        raise SystemExit(f"role '{role_name}' does not exist yet: run 01_access.py first")
    existing = call("GET", "/users" + q(filter={"email": {"_eq": email}}, fields="id", limit=1), token=token)["data"]
    body = {"role": roles[role_name], "status": "active", **({"first_name": first} if first else {}), **({"last_name": last} if last else {})}
    if existing:
        call("PATCH", f"/users/{existing[0]['id']}", body, token)
        print(f"{email}: already exists, role set to {role_name} (password untouched)")
        return 0
    pw = strong_password()
    call("POST", "/users", {"email": email, "password": pw, **body}, token)
    users_file = Path(os.environ.get("USERS_FILE") or HERE / ".users.txt")
    with open(users_file, "a", encoding="utf-8") as f:
        f.write(f"{email}\t{pw}\n")
    print(f"{email}: created as {role_name}. Password saved in {users_file} (not shown here).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

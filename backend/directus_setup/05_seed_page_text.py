"""Step 5a - creates the missing page_content rows so that every text of the website can be edited in the Visual Editor.

    python directus_setup/05_seed_page_text.py --dry-run     (only report)
    python directus_setup/05_seed_page_text.py               (insert the missing rows)

A text on the site is `text(content, "section", "key", "default text")`. It can only be clicked in the Visual Editor when a
page_content row exists for it. This script reads the frontend source, finds every such call whose default text is a plain
string, and inserts a published row with exactly that default. The site looks the same afterwards (same words), but each text
is now an editable row.

Safety rules
  * existing rows are never touched (an editor may have changed them);
  * a key used in several places with DIFFERENT defaults is skipped and reported (one row would change the other places);
  * defaults that are built at runtime (template strings with ${...}) are skipped and counted.
The page keys of the files are listed in FILES below: add a file there when it starts to read page_content.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from common import BACKEND, call, login, q

FRONTEND = BACKEND.parent / "frontend"

# file -> (page_key, calls). A call is (function name, shape):
#   "text4"   text(content, section, key, fallback)
#   "t3"      t(section, key, fallback)
#   "t2:<s>"  t(key, fallback) with the fixed section <s>
#   "curry"   t(section)(key, fallback)
FILES: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "components/universities/CountryUniversitiesView.tsx": ("country-universities", [("text", "text4"), ("t", "curry")]),
    "components/international/HomeCountryBlock.tsx": ("international-student", [("text", "text4")]),
    "components/international/InternationalCountryView.tsx": ("international-student", [("text", "text4"), ("t", "t3")]),
    "components/international/InternationalLandingView.tsx": ("international-student", [("text", "text4")]),
    "components/study-abroad/StudyAbroadContinentView.tsx": ("study-abroad", [("text", "text4"), ("t", "t3")]),
    "components/study-abroad/StudyAbroadCountryView.tsx": ("study-abroad", [("text", "text4"), ("t", "t3")]),
    "components/study-abroad/StudyAbroadFromView.tsx": ("study-abroad", [("text", "text4"), ("t0", "t2:from"), ("t", "t2:from")]),
    "components/study-abroad/StudyAbroadInternationalView.tsx": ("study-abroad", [("text", "text4"), ("t", "t2:intl")]),
    "components/study-abroad/StudyAbroadView.tsx": ("study-abroad", [("text", "text4")]),
    "components/subjects/SubjectView.tsx": ("subject-detail", [("text", "text4")]),
    "components/universities/UniversityFromView.tsx": ("university-international", [("text", "text4"), ("t", "t2:from")]),
    "components/universities/UniversityIntlView.tsx": ("university-international", [("text", "text4"), ("t", "t2:intl")]),
    "app/international-student/page.tsx": ("international-student", [("text", "text4")]),
    "app/study-abroad/page.tsx": ("study-abroad", [("text", "text4")]),
    "app/study-abroad/[slug]/international-students/[home]/subjects/page.tsx": ("subjects", [("text", "text4"), ("t", "t3")]),
    "app/study-abroad/[slug]/subjects/page.tsx": ("subjects", [("text", "text4"), ("t", "t3")]),
    "app/subjects/page.tsx": ("subjects", [("text", "text4")]),
    "app/universities/page.tsx": ("universities", [("text", "text4")]),
    "app/universities/[slug]/subjects/page.tsx": ("university-subjects", [("text", "text4"), ("t", "t3")]),
}


def split_args(src: str, start: int) -> tuple[list[str], int] | None:
    """Arguments of the call whose '(' is at src[start-1]; returns (args, index after ')')."""
    args, depth, cur, i = [], 0, [], start
    while i < len(src):
        c = src[i]
        if c in "\"'`":
            j = i + 1
            while j < len(src) and src[j] != c:
                if src[j] == "\\":
                    j += 1
                elif c == "`" and src[j:j + 2] == "${":  # nested expression: skip to its closing brace
                    d = 1
                    j += 2
                    while j < len(src) and d:
                        d += (src[j] == "{") - (src[j] == "}")
                        j += 1
                    continue
                j += 1
            cur.append(src[i:j + 1])
            i = j + 1
            continue
        if src[i:i + 2] == "//":
            i = src.find("\n", i)
            i = len(src) if i < 0 else i
            continue
        if src[i:i + 2] == "/*":
            i = src.find("*/", i) + 2
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                args.append("".join(cur).strip())
                return args, i + 1
            depth -= 1
        elif c == "," and depth == 0:
            args.append("".join(cur).strip())
            cur = []
            i += 1
            continue
        cur.append(c)
        i += 1
    return None


def literal(expr: str) -> str | None:
    """Value of a plain string literal (or of 'a' + 'b'); None when it is computed at runtime."""
    expr = expr.strip()
    token = r'"(?:[^"\\]|\\.)*"' + r"|'(?:[^'\\]|\\.)*'" + r"|`[^`$]*`"
    pieces = re.findall(token + r"|\+", expr)
    # the whole expression must be made of literals joined by +
    if re.sub(token + r"|\+|\s+", "", expr) or not pieces or pieces[0] == "+" or pieces[-1] == "+":
        return None
    out = ""
    for p in pieces:
        if p == "+":
            continue
        body = p[1:-1]
        if p[0] == "`":
            if "\\" in body:
                return None
            out += body
        elif p[0] == '"':
            try:
                out += json.loads(p)
            except ValueError:
                return None
        else:
            out += body.replace("\\'", "'")
    return out


def find_calls(src: str, name: str):
    for m in re.finditer(r"(?<![\w.$])" + re.escape(name) + r"\(", src):
        got = split_args(src, m.end())
        if got:
            yield got[0], got[1]


def main() -> int:
    dry = "--dry-run" in sys.argv
    found: dict[tuple[str, str, str], dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    dynamic: list[tuple[str, str]] = []
    for rel, (page_key, calls) in FILES.items():
        src = (FRONTEND / rel).read_text(encoding="utf-8")
        for name, shape in calls:
            for args, end in find_calls(src, name):
                section = key = fallback = None
                if shape == "text4" and len(args) == 4:
                    section, key, fallback = literal(args[1]), literal(args[2]), args[3]
                elif shape == "t3" and len(args) == 3:
                    section, key, fallback = literal(args[0]), literal(args[1]), args[2]
                elif shape.startswith("t2:") and len(args) == 2:
                    section, key, fallback = shape[3:], literal(args[0]), args[1]
                elif shape == "curry" and len(args) == 1 and src[end:end + 1] == "(":
                    inner = split_args(src, end + 1)
                    if inner and len(inner[0]) == 2:
                        section, key, fallback = literal(args[0]), literal(inner[0][0]), inner[0][1]
                if section is None or key is None or fallback is None:
                    continue  # a wrapper definition or something that is not a text call
                value = literal(fallback)
                if value is None:
                    dynamic.append((rel, f"{section}.{key}"))
                    continue
                found[(page_key, section, key)][value].append(rel)

    conflicts = {k: v for k, v in found.items() if len(v) > 1}
    seedable = {k: next(iter(v)) for k, v in found.items() if len(v) == 1}

    token = login()
    have = {(r["page_key"], r["section_key"], r["content_key"]) for r in
            call("GET", "/items/page_content" + q(limit=-1, fields="page_key,section_key,content_key"), token=token)["data"]}
    new = [{"page_key": p, "section_key": s, "content_key": k, "content_value": v, "status": "published"}
           for (p, s, k), v in sorted(seedable.items()) if (p, s, k) not in have]

    print(f"texts found in the source: {len(found)} static, {len(dynamic)} built at runtime (skipped), {len(conflicts)} with conflicting defaults (skipped)")
    print(f"already in the database: {len(seedable) - len(new)}   to insert: {len(new)}")
    for (p, s, k), v in sorted(conflicts.items()):
        print(f"  CONFLICT {p}.{s}.{k}: " + " | ".join(f"{t[:40]!r} in {', '.join(sorted(set(f.split('/')[-1] for f in fs)))}" for t, fs in v.items()))
    if dynamic:
        print("  runtime defaults, not editable yet: " + ", ".join(sorted({d for _, d in dynamic}))[:600])
    if dry or not new:
        return 0
    for i in range(0, len(new), 100):
        call("POST", "/items/page_content", new[i:i + 100], token)
    print(f"inserted {len(new)} rows into page_content")
    return 0


if __name__ == "__main__":
    sys.exit(main())

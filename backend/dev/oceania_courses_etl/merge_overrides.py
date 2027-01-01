"""Merge the web-search results into data/website_overrides.json {university_id: {url, evidence, name}}.
  part_*.json    -> keyed by index into data/no_website_list.json      (first 323 universities)
  au_part_*.json -> keyed by index into data/no_website_list_au.json   (remaining Australian universities)
Rejects non-official-looking domains.  Existing overrides are kept; results are added/updated."""
import json, re, sys
from pathlib import Path
from urllib.parse import urlparse

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = Path(__file__).parent / "data"
BAD = re.compile(r"(wikipedia|wikiwand|wiki|facebook|instagram|twitter|x\.com|linkedin|youtube|google\.|yelp|"
                 r"studyportals|educations\.com|topuniversities|unirank|4icu|whed\.net|studywithnewzealand|"
                 r"nzqa\.govt|tequila|cricos|teqsa|goodschools|ratemyagent|mapquest|yellowpages|yellow\.co)", re.I)
BLOCK = {"Austin College UNE"}  # accommodation page on a parent site, not a course provider

f = D / "website_overrides.json"
over = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
before = len(over)
rejected, notfound = [], 0
for list_file, pattern in (("no_website_list.json", "part_*.json"), ("no_website_list_au.json", "au_part_*.json")):
    lp = D / list_file
    if not lp.exists():
        continue
    lst = json.loads(lp.read_text(encoding="utf-8"))
    for p in sorted((D / "override_parts").glob(pattern)):
        if pattern == "part_*.json" and p.name.startswith("au_"):
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        notfound += len(d.get("not_found", {}))
        for idx, v in d.get("found", {}).items():
            u = lst[int(idx)]
            host = urlparse(v["url"]).netloc.lower()
            if urlparse(v["url"]).scheme not in ("http", "https") or BAD.search(host) or u["name"] in BLOCK:
                rejected.append((u["name"], v["url"])); continue
            over[u["id"]] = {"url": v["url"], "evidence": v["evidence"], "name": u["name"]}
f.write_text(json.dumps(over, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"overrides {before} -> {len(over)} | rejected {len(rejected)} | not found (in parts read) {notfound}")
for r in rejected: print("REJECTED", r)

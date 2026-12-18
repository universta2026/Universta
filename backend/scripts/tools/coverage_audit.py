"""Coverage audit: does each country have the data its website pages need?

READ-ONLY. It only sends GET requests to the public API (the same calls the website makes). It writes nothing to the database or
the backend; its only output is a report file (and a json) in docs/reports/.

    python backend/scripts/tools/coverage_audit.py                       # every country that has courses
    python backend/scripts/tools/coverage_audit.py --countries germany,spain
    python backend/scripts/tools/coverage_audit.py --resume              # continue today's run after a stop
    python backend/scripts/tools/coverage_audit.py --api https://host/api --delay 1.5 --sample 20

What it checks for every country, per kind of page (the routes are the same for every country, so this is about DATA):
  country page      the 11 content blocks (why, subjects, courses, universities, exams, scholarships, visa, applications, intakes,
                    costs, eligibility) and the subjects listed on it versus the subjects its courses really match
  university pages  how many universities have at least one course (sampled)
  course pages      level known, subject matched, text blocks filled, fallback rows, structured facts, a clean documents list,
                    list -> detail links that work (sampled)
  subject x level   how many country + subject + study level pages have at least --min-courses courses (the "thin page" count)

One request at a time with a pause, because a tunnelled API drops under bursts. If 5 requests in a row fail it stops and keeps what
it has (use --resume to continue). Standard library only.
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[3]  # repo root
SECTION_KEYS = ["why", "subjects", "courses", "universities", "exams", "scholarships", "visa", "applications", "intakes", "costs", "eligibility"]
CONTENT_FIELDS = ["about", "eligibility", "intakes", "scholarships", "documents", "admission"]
FACTS = ["duration", "intake", "start_dates", "application_deadline", "credits", "study_mode", "language_of_instruction", "course_fee_text", "university_fee_text"]


class Down(Exception):
    pass


class Api:
    def __init__(self, base, delay):
        self.base, self.delay, self.calls, self.fails = base.rstrip("/"), delay, 0, 0

    def _once(self, url):
        hdr = {"ngrok-skip-browser-warning": "1"}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()
        except Exception:  # some Python/TLS builds fail the tunnel handshake that curl passes
            r = subprocess.run(["curl", "-s", "-m", "60", "-w", "\n%{http_code}", "-H", "ngrok-skip-browser-warning: 1", url], capture_output=True)
            body, _, code = r.stdout.rpartition(b"\n")
            return (int(code) if code.strip().isdigit() else 0), body

    def get(self, path):
        """json of path, or None (404 / not json). Raises Down after 5 failures in a row."""
        for attempt in range(3):
            time.sleep(self.delay)
            self.calls += 1
            code, body = self._once(self.base + path)
            if code == 200:
                try:
                    self.fails = 0
                    return json.loads(body.decode("utf-8"))
                except ValueError:
                    pass
            elif code in (404, 422):
                self.fails = 0
                return None
            self.fails += 1
            if self.fails >= 5:
                raise Down("5 requests in a row failed: the API or the tunnel is down")
            time.sleep(3 * (attempt + 1))
        return None


def find_api():
    if os.environ.get("API_URL"):
        return os.environ["API_URL"]
    env = ROOT / "frontend" / ".env.local"
    if env.exists():
        m = re.search(r"^API_URL=(\S+)", env.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1)
    sys.exit("No API address: pass --api or set API_URL (frontend/.env.local has it).")


def pct(a, b):
    return round(100 * a / b) if b else 0


def audit_country(api, slug, subjects, levels, a):
    total = api.get(f"/courses?page_size=1&country={slug}")["total"]
    out = {"slug": slug, "courses": total, "flags": []}

    # --- country page
    secs = api.get(f"/countries/{slug}/sections") or {}
    out["sections"] = {k: len(secs.get(k) or []) for k in SECTION_KEYS}
    out["missing_sections"] = [k for k, n in out["sections"].items() if n == 0]
    listed = api.get(f"/subjects?country={slug}") or []
    out["subjects_listed"] = len(listed)

    # --- courses by level and by subject (one count each)
    by_level = {l: api.get(f"/courses?page_size=1&country={slug}&level={l}")["total"] for l in levels}
    by_subject = {s: api.get(f"/courses?page_size=1&country={slug}&subject={s}")["total"] for s in subjects}
    out["by_level"] = {k: v for k, v in by_level.items() if v}
    out["by_subject"] = {k: v for k, v in by_subject.items() if v}
    out["level_known_pct"] = pct(sum(by_level.values()), total)
    out["subjects_with_courses"] = len(out["by_subject"])

    # --- subject x level pages: how many have enough courses
    cells = {}
    for s in out["by_subject"]:
        for l in out["by_level"]:
            cells[f"{s}/{l}"] = api.get(f"/courses?page_size=1&country={slug}&subject={s}&level={l}")["total"]
    out["cells"] = len(cells)
    out["cells_ready"] = sum(1 for v in cells.values() if v >= a.min_courses)
    out["cells_empty"] = sum(1 for v in cells.values() if v == 0)

    # --- universities: how many have at least one course (sample)
    ulist = api.get(f"/universities?page_size=1&country={slug}")
    out["universities"] = ulist["total"]
    rnd = random.Random(slug)
    pages = max(1, -(-ulist["total"] // 24))  # ulist came from page_size=1; the pages below hold 24
    ups = []
    for p in rnd.sample(range(1, pages + 1), min(pages, a.sample)):
        items = (api.get(f"/universities?page_size=24&page={p}&country={slug}") or {}).get("items") or []
        if items:
            ups.append(rnd.choice(items)["slug"])
    with_courses = 0
    for u in ups:
        uc = api.get(f"/universities/{u}/courses")
        with_courses += 1 if uc and uc.get("total", 0) > 0 else 0
    out["uni_sample"], out["uni_with_courses"] = len(ups), with_courses

    # --- course pages (sample)
    cp = api.get(f"/courses?page_size=24&page=1&country={slug}")
    pages = cp["pages"] if cp else 1
    picked = []
    for p in rnd.sample(range(1, pages + 1), min(pages, a.sample)):
        items = (api.get(f"/courses?page_size=24&page={p}&country={slug}") or {}).get("items") or []
        if items:
            picked.append(rnd.choice(items)["slug"])
    n = 0
    agg = {"broken": 0, "no_content": 0, "fallback": 0, "subject": 0, "level": 0, "doc_list": 0, "doc_any": 0}
    field = {f: 0 for f in CONTENT_FIELDS}
    facts = {f: 0 for f in FACTS}
    for c in picked:
        d = api.get("/courses/" + urllib.parse.quote(c))
        if d is None:
            agg["broken"] += 1
            continue
        n += 1
        ct = d.get("content") or {}
        if not any(ct.get(f) for f in CONTENT_FIELDS):
            agg["no_content"] += 1
        if "fallback" in (ct.get("verification") or "").lower() or "not accessible" in (ct.get("verification") or "").lower():
            agg["fallback"] += 1
        agg["subject"] += 1 if d.get("subjects") else 0
        agg["level"] += 1 if d.get("study_level") not in (None, "", "Not classified") else 0
        doc = ct.get("documents") or ""
        agg["doc_any"] += 1 if doc else 0
        agg["doc_list"] += 1 if re.match(r"^typically required[^:]*:[^|]*;", doc, re.I) else 0
        for f in CONTENT_FIELDS:
            field[f] += 1 if ct.get(f) else 0
        for f in FACTS:
            v = d.get(f)
            facts[f] += 1 if v else 0
    out["course_sample"] = n
    out["course_broken_links"] = agg["broken"]
    out["course_stats"] = {
        "level_known": pct(agg["level"], n), "subject_matched": pct(agg["subject"], n), "no_content": pct(agg["no_content"], n),
        "fallback_rows": pct(agg["fallback"], n), "documents_clean_list": pct(agg["doc_list"], n),
        "content_fields": {f: pct(v, n) for f, v in field.items()}, "facts": {f: pct(v, n) for f, v in facts.items()},
    }

    # --- what needs attention (plain rules, so the report says what to fix)
    fl = out["flags"]
    cs = out["course_stats"]
    if out["missing_sections"]:
        fl.append(f"country page has no content for: {', '.join(out['missing_sections'])}")
    if out["subjects_listed"] < out["subjects_with_courses"]:
        fl.append(f"country page lists {out['subjects_listed']} subjects but courses match {out['subjects_with_courses']}")
    if out["level_known_pct"] < 80:
        fl.append(f"{100 - out['level_known_pct']}% of courses have no study level (level pages cannot list them)")
    if out["uni_sample"] and pct(with_courses, out["uni_sample"]) < 50:
        fl.append(f"only ~{pct(with_courses, out['uni_sample'])}% of universities have a course (their pages are empty)")
    if out["cells"] and pct(out["cells_ready"], out["cells"]) < 60:
        fl.append(f"{out['cells'] - out['cells_ready']} of {out['cells']} subject x level pages have fewer than {a.min_courses} courses")
    if n and cs["no_content"] > 30:
        fl.append(f"{cs['no_content']}% of sampled courses have no page content")
    if n and cs["fallback_rows"] > 30:
        fl.append(f"{cs['fallback_rows']}% of sampled courses are fallback rows (course page could not be read)")
    if n and max(cs["facts"].values()) < 10:
        fl.append("duration, intake, mode, language and deadline are empty on nearly every course (facts strip shows dashes)")
    if n and cs["documents_clean_list"] < 50:
        fl.append(f"only {cs['documents_clean_list']}% of courses have a documents list that can be shown as a table")
    if agg["broken"]:
        fl.append(f"{agg['broken']} of {len(picked)} sampled courses are in the list but their page returns 404")
    return out


def render(results, a, api_calls):
    L = [f"# Coverage audit - {date.today()}", "",
         f"API: `{a.api}` - {api_calls} read-only requests - sample of {a.sample} per country - a subject x level page counts as ready at {a.min_courses}+ courses.", "",
         "Sampled percentages are estimates (small samples); counts are exact.", ""]
    L += ["| Country | Courses | Universities (with a course) | Level known | Subjects listed / matched | Subject x level ready | Content filled | Fallback rows | Docs table-ready |", "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        cs = r["course_stats"]
        L.append(f"| {r['slug']} | {r['courses']:,} | {r['universities']:,} (~{pct(r['uni_with_courses'], r['uni_sample'])}%) | {r['level_known_pct']}% | {r['subjects_listed']} / {r['subjects_with_courses']} | "
                 f"{r['cells_ready']}/{r['cells']} | {100 - cs['no_content']}% | {cs['fallback_rows']}% | {cs['documents_clean_list']}% |")
    L += ["", "## Needs attention", ""]
    for r in results:
        L.append(f"### {r['slug']}")
        L += [f"- {f}" for f in r["flags"]] or ["- nothing flagged"]
        L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", help="API address, e.g. https://host/api (default: API_URL or frontend/.env.local)")
    ap.add_argument("--countries", help="comma separated slugs (default: every country that has courses)")
    ap.add_argument("--sample", type=int, default=12, help="universities and courses sampled per country")
    ap.add_argument("--min-courses", type=int, default=3, help="courses a subject x level page needs to count as ready")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests")
    ap.add_argument("--resume", action="store_true", help="skip countries already in today's json")
    ap.add_argument("--out", default=str(ROOT / "docs" / "reports"))
    a = ap.parse_args()
    a.api = a.api or find_api()
    api = Api(a.api, a.delay)
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = out_dir / f"coverage_audit_{date.today()}"
    jpath = stem.with_suffix(".json")
    results = json.loads(jpath.read_text(encoding="utf-8")) if a.resume and jpath.exists() else []
    done = {r["slug"] for r in results}

    try:
        subjects = [s["slug"] for s in api.get("/subjects")]
        levels = [l["slug"] for l in api.get("/study-levels")]
        if a.countries:
            todo = [(c.strip(), None) for c in a.countries.split(",")]
        else:
            print("finding the countries that have courses...", file=sys.stderr)
            allc = [c["slug"] for c in api.get("/countries")]
            probe = [(c, (api.get(f"/courses?page_size=1&country={c}") or {}).get("total", 0)) for c in allc]
            todo = sorted([p for p in probe if p[1] > 0], key=lambda p: -p[1])
            print(f"{len(todo)} countries have courses: {', '.join(f'{c} ({n:,})' for c, n in todo)}", file=sys.stderr)
        for slug, _ in todo:
            if slug in done:
                continue
            print(f"auditing {slug} ...", file=sys.stderr)
            results.append(audit_country(api, slug, subjects, levels, a))
            jpath.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")  # saved after every country
            stem.with_suffix(".md").write_text(render(results, a, api.calls), encoding="utf-8")
    except Down as e:
        print(f"STOPPED: {e}. Partial results are saved; run again with --resume.", file=sys.stderr)
    print(render(results, a, api.calls))
    print(f"\nreport: {stem.with_suffix('.md')}\ndata:   {jpath}", file=sys.stderr)


if __name__ == "__main__":
    main()

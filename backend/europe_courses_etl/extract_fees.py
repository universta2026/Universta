"""FEES step: read tuition-fee text that is literally printed on each course's own official page.

  python extract_fees.py --pilot 40      # try 40 course pages, print what is found, write nothing
  python extract_fees.py                 # all course pages (resumable; results in data/fees/fees.json)

Rules (nothing is invented):
  * Only pages that belong to at most MAX_COURSES_PER_PAGE courses are used (a shared listing page cannot tell us
    which course a fee belongs to).  Shared pages are recorded as 'shared_page'.
  * A fee is a line of visible page text that contains a currency amount AND a fee word; it is stored verbatim
    together with the page URL.  The audience (international / domestic) is stored only if that word is in the line
    or in the heading line just above it.
  * No fee text on the page => 'no_fee_on_page' (the fee is simply not recorded).
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from bs4 import BeautifulSoup
from openpyxl import load_workbook

import config
import crawler

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FEES_DIR = config.DATA_DIR / "fees"
FEES_FILE = FEES_DIR / "fees.json"
MAX_COURSES_PER_PAGE = 3

MONEY = re.compile(r"(?:(?:€|EUR|£|GBP|CHF|RUB|₽|руб\.?|US\$|USD|\$)\s?\d[\d.,]*\d|\d[\d.,]*\d\s?(?:€|EUR|euros?|£|GBP|CHF|₽|руб\.?|рублей))", re.I)
FEE_WORD = re.compile(r"(\bfees?\b|\btuition\b|\bcosts?\b|per\s+(?:year|annum|credit|semester|term|course)|\bannual\b|"
                      r"geb[uü]hr|studiengeb|semesterbeitrag|studienbeitrag|\bbeitrag\b|\bkosten\b|"
                      r"\btasas?\b|\bprecio\b|matr[ií]cula|\bcoste|\bimporte\b|cr[eé]dito|\bfrais\b|стоимост|оплат)", re.I)
NOISE = re.compile(r"(bewerbungsgeb|aufnahmepr[uü]fung|anmeldegeb|tasa de (?:solicitud|admisi)|application fee|enrol(?:ment)? fee|"
                   r"late fee|refund|scholarship|bursar|beca\b|stipend|valued at|worth up to|"
                   r"accommodation|rent|registration|per week|"
                   r"student services and amenities|sasf|overseas health|ossc|visa|bond|parking|textbook)", re.I)
INTL = re.compile(r"(international|non[- ]eu|nicht[- ]eu|drittstaat|ausl[aä]nd|extracomunitari|no comunitari|extranjer|иностран)", re.I)
DOM = re.compile(r"(domestic|\beu\b|eu/eea|\beea\b|comunitari|inl[aä]nder|estudiantes nacionales|граждан)", re.I)


def fee_lines(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style", "noscript", "nav", "footer", "header"]):
        t.decompose()
    lines = [re.sub(r"\s+", " ", l).strip() for l in soup.get_text("\n").split("\n")]
    lines = [l for l in lines if l]
    out, seen = [], set()
    for i, l in enumerate(lines):
        if len(l) > 400 or not MONEY.search(l):
            continue
        ctx = l if FEE_WORD.search(l) else None
        if ctx is None and i > 0 and FEE_WORD.search(lines[i - 1]) and len(lines[i - 1]) < 120:
            ctx = lines[i - 1] + " | " + l           # label on previous line, amount on this one
        if ctx is None or NOISE.search(ctx):
            continue
        prev = lines[i - 1] if i > 0 and len(lines[i - 1]) < 80 else ""
        scope = ctx + " " + prev
        aud = "international" if INTL.search(scope) and not DOM.search(ctx) else \
              "domestic" if DOM.search(scope) and not INTL.search(ctx) else \
              "both/unclear" if INTL.search(scope) and DOM.search(scope) else "not stated"
        if ctx in seen:
            continue
        seen.add(ctx)
        out.append({"text": ctx[:300], "amounts": MONEY.findall(ctx)[:4], "audience": aud})
        if len(out) >= 6:
            break
    return out


def course_urls() -> dict[str, int]:
    wb = load_workbook(config.OUTPUT_XLSX, read_only=True)
    cnt: dict[str, int] = defaultdict(int)
    for r in wb["Courses"].iter_rows(min_row=2, values_only=True):
        if r[6]:
            cnt[r[6]] += 1
    return cnt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", type=int, default=0)
    args = ap.parse_args()
    cnt = course_urls()
    FEES_DIR.mkdir(parents=True, exist_ok=True)
    done = json.loads(FEES_FILE.read_text(encoding="utf-8")) if FEES_FILE.exists() and not args.pilot else {}
    todo = []
    for u, n in cnt.items():
        if u in done:
            continue
        if n > MAX_COURSES_PER_PAGE:
            done[u] = {"status": "shared_page", "courses_on_page": n, "fees": []}
        elif u.lower().split("?")[0].endswith((".pdf", ".doc", ".docx")):
            done[u] = {"status": "document_not_read", "fees": []}
        else:
            todo.append(u)
    if args.pilot:
        import random
        random.seed(11)
        todo = random.sample(todo, min(args.pilot, len(todo)))
    print(f"course pages: {len(cnt)} | to fetch: {len(todo)}", flush=True)

    fetcher = crawler.Fetcher()

    def work(u):
        try:
            final, html, st = fetcher.get(u)
            if st != "ok":
                return u, {"status": st, "fees": []}
            fees = fee_lines(html)
            return u, {"status": "fee_found" if fees else "no_fee_on_page", "page_url": final, "fees": fees}
        except Exception as exc:
            return u, {"status": f"error: {type(exc).__name__}", "fees": []}

    n = 0
    with ThreadPoolExecutor(max_workers=config.WORKERS) as pool:
        for u, res in pool.map(work, todo):
            done[u] = res
            n += 1
            if args.pilot:
                print(res["status"], u)
                for f in res["fees"][:2]:
                    print("    ", f["audience"], "|", f["text"][:160])
            elif n % 200 == 0:
                FEES_FILE.write_text(json.dumps(done, ensure_ascii=False), encoding="utf-8")
                print(f"{n}/{len(todo)} fetched", flush=True)
    if not args.pilot:
        FEES_FILE.write_text(json.dumps(done, ensure_ascii=False), encoding="utf-8")
        from collections import Counter
        print(Counter(v["status"].split(":")[0] for v in done.values()))


main()

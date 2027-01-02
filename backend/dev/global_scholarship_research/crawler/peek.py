"""python -m crawler.peek URL [URL ...] [--words a,b] [--chars N] : read pages and print the part about funding plus the scholarship links."""
import argparse
import re
import sys

from crawler.website_crawler import Crawler

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser()
ap.add_argument("urls", nargs="+")
ap.add_argument("--chars", type=int, default=1800)
ap.add_argument("--start", default="")
ap.add_argument("--links", type=int, default=12)
a = ap.parse_args()
c = Crawler()
for u in a.urls:
    p = c.fetch(u)
    print(f"\n=== {u}\n    [{p['status']}] {p['title'][:90]} | {p['error'] or ''} | {len(p['text'])} chars")
    t = p["text"]
    m = re.search(a.start or r"(?i)scholarship|bolsa|beca|ajut|bourse|burs", t)
    i = max(0, m.start() - 100) if m else 0
    print(t[i: i + a.chars])
    for x in p["links"][: a.links]:
        print("   ->", x[0][:70], "|", x[1])

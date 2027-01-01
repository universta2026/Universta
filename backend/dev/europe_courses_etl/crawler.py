"""EXTRACT (2/2): polite crawler.  Honours robots.txt, rate-limits per host, bounded in pages/bytes/time."""
from __future__ import annotations

import gzip
import hashlib
import re
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from urllib import robotparser
from urllib.parse import urljoin, urldefrag, urlparse

import requests
from bs4 import BeautifulSoup

import config
from extract_db import University
from parse_courses import extract_courses

STRONG = ("course", "programme", "program", "degree", "qualification", "undergrad", "postgrad", "bachelor",
          "master", "diploma", "handbook", "catalogue", "catalog", "prospectus",
          "grado", "titulaciones", "estudios", "oferta-formativa", "oferta-academica", "studiengang", "studiengaenge",
          "studium", "studienangebot", "formation", "licence", "diplome", "bakalavr", "magistr", "obrazovatel", "programmy", "napravleni")
MEDIUM = ("study", "subject", "major", "faculty", "school", "college")
NEGATIVE = re.compile(r"(news|event|blog|staff|people|alumni|giving|donat|career|job|contact|login|library|"
                      r"policy|privacy|cookie|sitemap|media|calendar|campus-map|shop|store|research-|"
                      r"vacanc|tender|publication|annual-report)", re.I)
SKIP_EXT = re.compile(r"\.(pdf|docx?|xlsx?|pptx?|zip|rar|jpe?g|png|gif|svg|webp|mp[34]|css|js|ico|xml|gz)(\?|$)", re.I)


@dataclass
class CrawlResult:
    status: str = "pending"
    notes: str = ""
    pages_fetched: int = 0
    courses: list = field(default_factory=list)       # dicts from parse_courses + source_page_url
    pages: list = field(default_factory=list)         # URLs actually read


class Fetcher:
    def __init__(self, save_raw: bool = False):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": config.USER_AGENT, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.8"})
        self._robots: dict[str, tuple[robotparser.RobotFileParser | None, list[str], float]] = {}
        self._next_ok: dict[str, float] = {}
        self._lock = threading.Lock()
        self.save_raw = save_raw

    # -- robots.txt ------------------------------------------------------
    def _robots_for(self, root: str):
        with self._lock:
            if root in self._robots:
                return self._robots[root]
        rp, sitemaps, delay = robotparser.RobotFileParser(), [], config.REQUEST_DELAY_SECONDS
        try:
            r = self.session.get(root + "/robots.txt", timeout=config.REQUEST_TIMEOUT_SECONDS)
            if r.status_code >= 500:
                rp.disallow_all = True            # RFC 9309: server error => treat as disallow
            elif r.status_code >= 400:
                rp.allow_all = True               # no robots.txt => allowed
            else:
                lines = r.text.splitlines()
                rp.parse(lines)
                sitemaps = [l.split(":", 1)[1].strip() for l in lines if l.lower().startswith("sitemap:")]
                cd = rp.crawl_delay(config.USER_AGENT)
                if cd:
                    delay = min(float(cd), config.MAX_CRAWL_DELAY_SECONDS)
        except requests.RequestException:
            rp.allow_all = True
        with self._lock:
            self._robots[root] = (rp, sitemaps, delay)
        return rp, sitemaps, delay

    def sitemaps(self, url: str) -> list[str]:
        p = urlparse(url)
        return self._robots_for(f"{p.scheme}://{p.netloc}")[1]

    def allowed(self, url: str) -> bool:
        p = urlparse(url)
        return self._robots_for(f"{p.scheme}://{p.netloc}")[0].can_fetch(config.USER_AGENT, url)

    # -- fetching --------------------------------------------------------
    def get(self, url: str, accept_xml: bool = False):
        """Return (final_url, text, status).  status 'ok' | 'blocked_by_robots' | 'error: ...'"""
        if not self.allowed(url):
            return url, None, "blocked_by_robots"
        p = urlparse(url)
        delay = self._robots_for(f"{p.scheme}://{p.netloc}")[2]
        with self._lock:                                   # per-host politeness
            wait = self._next_ok.get(p.netloc, 0) - time.time()
            self._next_ok[p.netloc] = max(time.time(), self._next_ok.get(p.netloc, 0)) + delay
        if wait > 0:
            time.sleep(wait)
        try:
            r = self.session.get(url, timeout=config.REQUEST_TIMEOUT_SECONDS, stream=True, allow_redirects=True)
            ctype = r.headers.get("Content-Type", "").lower()
            if r.status_code != 200:
                return r.url, None, f"error: HTTP {r.status_code}"
            if not (("html" in ctype) or (accept_xml and "xml" in ctype) or (accept_xml and "text/plain" in ctype)):
                return r.url, None, f"error: content-type {ctype or 'unknown'}"
            body = r.raw.read(config.MAX_PAGE_BYTES + 1, decode_content=True)
            text = body[: config.MAX_PAGE_BYTES].decode(r.encoding or r.apparent_encoding or "utf-8", errors="replace")
            if self.save_raw:
                self._save_raw(url, body)
            return r.url, text, "ok"
        except requests.RequestException as exc:
            return url, None, f"error: {type(exc).__name__}"

    def _save_raw(self, url: str, body: bytes):
        config.RAW_DIR.mkdir(parents=True, exist_ok=True)
        name = hashlib.sha1(url.encode()).hexdigest()[:16] + ".html.gz"
        (config.RAW_DIR / name).write_bytes(gzip.compress(body))


def _score(url: str, text: str) -> int:
    path = urlparse(url).path.lower()
    text = (text or "").lower()
    s = 0
    for w in STRONG:
        s += 3 * ((w in path) + (w in text))
    for w in MEDIUM:
        s += 1 * ((w in path) + (w in text))
    return s


def _same_site(host: str, root_host: str) -> bool:
    root = root_host[4:] if root_host.startswith("www.") else root_host
    return host == root_host or host == root or host.endswith("." + root)


def _links(html: str, page_url: str, root_host: str) -> list[tuple[int, str]]:
    soup = BeautifulSoup(html, "lxml")
    out: dict[str, int] = {}
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.lower().startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        url = urldefrag(urljoin(page_url, href))[0]
        p = urlparse(url)
        if p.scheme not in ("http", "https") or not _same_site((p.hostname or "").lower(), root_host):
            continue
        if SKIP_EXT.search(url) or NEGATIVE.search(p.path):
            continue
        sc = _score(url, a.get_text(" ", strip=True))
        if sc >= 2:
            out[url] = max(out.get(url, 0), sc)
    return sorted(((s, u) for u, s in out.items()), reverse=True)


def _sitemap_urls(fetcher: Fetcher, start_url: str, root_host: str) -> list[str]:
    p = urlparse(start_url)
    cands = fetcher.sitemaps(start_url) or [f"{p.scheme}://{p.netloc}/sitemap.xml"]
    urls: list[str] = []
    queue, seen = deque(cands[:3]), set()
    while queue and len(seen) < 4:
        sm = queue.popleft()
        if sm in seen or sm.lower().endswith(".gz"):
            continue
        seen.add(sm)
        _, text, st = fetcher.get(sm, accept_xml=True)
        if st != "ok" or not text:
            continue
        locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", text)
        if "<sitemapindex" in text:
            locs.sort(key=lambda u: -_score(u, ""))
            queue.extend(locs[:2])
        else:
            urls.extend(u for u in locs if _same_site((urlparse(u).hostname or "").lower(), root_host)
                        and not SKIP_EXT.search(u) and not NEGATIVE.search(urlparse(u).path))
    urls.sort(key=lambda u: -_score(u, ""))
    return [u for u in urls if _score(u, "") >= 3][: config.SITEMAP_CANDIDATES]


def crawl_university(fetcher: Fetcher, uni: University) -> CrawlResult:
    res = CrawlResult()
    if not uni.site_url:
        res.status = "no_website_in_db"
        res.notes = "DB has no usable website" if not uni.website_db else f"unusable website in DB: {uni.website_db}"
        return res

    deadline = time.time() + config.UNIVERSITY_TIME_BUDGET_SECONDS
    start = uni.site_url
    final, html, st = fetcher.get(start)
    if st != "ok" and start.startswith("https://"):                   # some sites only answer on http
        final, html, st = fetcher.get("http://" + start[len("https://"):])
    if st != "ok":
        res.status = "blocked_by_robots" if st == "blocked_by_robots" else "unreachable"
        res.notes = st
        return res
    root_host = (urlparse(final).hostname or "").lower()

    seen: set[str] = {final}
    queue: list[tuple[int, int, str]] = []                            # (-score, depth, url)

    def visit(url: str, depth: int, text: str | None):
        res.pages_fetched += 1
        res.pages.append(url)
        for c in extract_courses(text, url):
            c["source_page_url"] = url
            res.courses.append(c)
        if depth < config.MAX_DEPTH:
            for sc, link in _links(text, url, root_host):
                if link not in seen:
                    seen.add(link)
                    queue.append((-sc, depth + 1, link))

    visit(final, 0, html)
    for u in _sitemap_urls(fetcher, final, root_host):
        if u not in seen:
            seen.add(u)
            queue.append((-_score(u, "") - 1, 1, u))

    while queue and res.pages_fetched < config.MAX_PAGES_PER_UNIVERSITY and time.time() < deadline:
        if len(res.courses) >= config.MAX_COURSES_PER_UNIVERSITY:
            break
        queue.sort()
        _, depth, url = queue.pop(0)
        f_url, text, st = fetcher.get(url)
        if st == "ok" and text:
            visit(f_url, depth, text)

    res.status = "ok_courses_found" if res.courses else "ok_no_courses_found"
    if not res.courses:
        res.notes = "Site read but no qualification titles matched (could be JavaScript-rendered or non-standard naming)"
    elif time.time() >= deadline:
        res.notes = "time budget reached"
    return res


def crawl_govt_listing(fetcher: Fetcher, url: str) -> tuple[list[dict], str]:
    final, html, st = fetcher.get(url)
    if st != "ok":
        return [], st
    courses = extract_courses(html, final)
    for c in courses:
        c["source_page_url"] = final
    return courses, "ok"

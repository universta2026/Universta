"""Downloads public pages politely: robots.txt is obeyed, one request at a time per host with a pause, retries only for temporary
errors. No logins, CAPTCHAs or blocks are bypassed: a refused page is logged as refused. The plain text of every page is kept in cache/."""
import hashlib
import io
import json
import logging
import re
import ssl
import time
import zipfile
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx
import truststore
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8"))
CACHE = ROOT / "cache"
log = logging.getLogger("crawler")
WORDS = ("scholar", "bursar", "fellowship", "financial", "grant", "funding", "stipend", "waiver", "beca", "bolsa", "bourse", "stipend", "ajut", "beque", "burse", "award")


def cache_path(url: str) -> Path:
    return CACHE / (hashlib.sha1(url.encode()).hexdigest()[:20] + ".json")


def cached(url: str) -> dict | None:
    p = cache_path(url)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


class Crawler:
    def __init__(self):
        self.http = httpx.Client(headers={"User-Agent": SETTINGS["user_agent"], "Accept-Language": "en;q=0.9,*;q=0.5"}, timeout=SETTINGS["timeout_seconds"], follow_redirects=True,
                                 verify=truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT))  # the system's certificates, as in a browser
        self.robots: dict[str, RobotFileParser | None] = {}
        self.last: dict[str, float] = {}

    def _pause(self, host: str):
        wait = self.last.get(host, 0) + SETTINGS["delay_seconds_per_host"] - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self.last[host] = time.monotonic()

    def allowed(self, url: str) -> bool:
        s = urlsplit(url)
        base = f"{s.scheme}://{s.netloc}"
        if base not in self.robots:
            rp = RobotFileParser()
            try:
                self._pause(s.netloc)
                r = self.http.get(base + "/robots.txt")
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            except httpx.HTTPError:
                rp.parse([])
            self.robots[base] = rp
        return self.robots[base].can_fetch(SETTINGS["user_agent"], url)

    def fetch(self, url: str, fresh: bool = False) -> dict:
        """{url, final_url, status, accessed, title, text, links, error}. Saved to cache/ when the page was read."""
        if not fresh and (hit := cached(url)):
            return hit
        out = {"url": url, "final_url": url, "status": None, "accessed": date.today().isoformat(), "title": "", "text": "", "links": [], "error": None}
        if not self.allowed(url):
            return {**out, "error": "robots.txt does not allow it"}
        for attempt in range(SETTINGS["retries"] + 1):
            try:
                self._pause(urlsplit(url).netloc)
                r = self.http.get(url)
                out["status"], out["final_url"], out["error"] = r.status_code, str(r.url), None
                if r.status_code in (429, 500, 502, 503, 504) and attempt < SETTINGS["retries"]:
                    time.sleep(3 * (attempt + 1))
                    continue
                break
            except httpx.HTTPError as e:
                out["error"] = f"{type(e).__name__}: {e}"[:200]
                if "CERTIFICATE" in out["error"].upper():
                    break
                time.sleep(2 * (attempt + 1))
        if out["error"] is None and out["status"] != 200:
            out["error"] = f"HTTP {out['status']}"
        if out["error"]:
            log.warning("%s -> %s", url, out["error"])
            return out
        self._read(r, out)
        out["text"] = out["text"][: SETTINGS["max_text_chars"]]
        if out["text"]:
            cache_path(url).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
        else:
            out["error"] = "no readable text (scanned file or a page built by JavaScript)"
        return out

    def _read(self, r: httpx.Response, out: dict):
        kind = r.headers.get("content-type", "")
        if "pdf" in kind or r.content[:5] == b"%PDF-":
            from pypdf import PdfReader
            try:
                out["text"] = " ".join(" ".join((p.extract_text() or "").split()) for p in PdfReader(io.BytesIO(r.content)).pages)
            except Exception as e:  # a broken PDF must not stop the batch
                log.warning("%s: unreadable PDF (%s)", r.url, e)
            return
        if r.content[:4] == b"PK\x03\x04":  # Word
            try:
                xml = zipfile.ZipFile(io.BytesIO(r.content)).read("word/document.xml").decode("utf-8")
                out["text"] = " ".join(re.sub(r"<[^>]+>", "", xml.replace("</w:p>", " ").replace("</w:tc>", " ")).split())
            except (KeyError, zipfile.BadZipFile) as e:
                log.warning("%s: unreadable file (%s)", r.url, e)
            return
        soup = BeautifulSoup(r.text, "html.parser")
        out["title"] = " ".join((soup.title.string or "").split()) if soup.title else ""
        seen = set()
        for a in soup.find_all("a", href=True):
            href, label = urljoin(str(r.url), a["href"]).split("#")[0], " ".join(a.get_text(" ").split())
            if href.startswith("http") and href not in seen and any(w in (href + label).lower() for w in WORDS):
                seen.add(href)
                out["links"].append([label[:120], href])
        for t in soup(["script", "style", "noscript", "svg", "nav", "footer"]):
            t.decompose()
        out["text"] = " ".join(soup.get_text(" ").split())

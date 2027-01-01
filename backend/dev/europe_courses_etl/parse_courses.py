"""TRANSFORM: pull course/programme names out of HTML.

Strict rule: a name is only returned if it appears *literally* in the page (link text, heading,
list/table cell, or schema.org JSON-LD).  Nothing is inferred from URLs, nothing is generated.
The raw page text is kept as evidence next to every record.
"""
from __future__ import annotations

import json
import re
from urllib.parse import urljoin, urldefrag, urlparse

from bs4 import BeautifulSoup

# Qualification patterns anchored at the START of the text.  Level is read from the wording only.
LEVEL_RULES = [
    ("Graduate Certificate", re.compile(r"^(graduate|postgraduate)\s+certificate\b", re.I)),
    ("Graduate Diploma", re.compile(r"^(graduate|postgraduate)\s+diploma\b", re.I)),
    ("Doctorate", re.compile(r"^(doctor\s+of\b|doctorate\s+(of|in)\b|doctoral\s+(degree\s+)?(of|in)\b|ph\.?d\.?\s+(in|of)\b)", re.I)),
    ("Master", re.compile(r"^(masters?(['’]s)?\s+(of|in)\b|mba\b)", re.I)),
    ("Bachelor", re.compile(r"^bachelors?(['’]s)?\s+(of|in)\b", re.I)),
    ("Associate Degree", re.compile(r"^associate\s+(degree\s+(of|in)|of)\b", re.I)),
    ("Diploma", re.compile(r"^(advanced\s+)?diploma\s+(of|in)\b", re.I)),
    ("Certificate", re.compile(r"^certificate(\s+(i{1,3}|iv|[1-4]))?\s+(of|in)\b", re.I)),
    # --- Spanish / Catalan ---
    ("Doctorate", re.compile(r"^(programa de )?doctorado\s+en\b|^doctorat\s+en\b", re.I)),
    ("Master", re.compile(r"^(m[aá]ster|m[aà]ster)(\s+(universitario|oficial|propio|interuniversitario))?\s+(en|de|in|universitari)\b", re.I)),
    ("Bachelor", re.compile(r"^(grado|grau|doble grado|doble grau)\s+(en|de|in)\b|^licenciatura\s+en\b|^ingenier[ií]a\s+(en|de)\b", re.I)),
    # --- German ---
    ("Master", re.compile(r"\((M\.?\s?(Sc|A|Eng|Ed|Mus|F\.?A)|LL\.?M|MBA)\.?\)|^master(studiengang)?\s+\S", re.I)),
    ("Bachelor", re.compile(r"\((B\.?\s?(Sc|A|Eng|Ed|Mus|F\.?A)|LL\.?B)\.?\)|^bachelor(studiengang)?\s+\S|^staatsexamen\b", re.I)),
    # --- French ---
    ("Doctorate", re.compile(r"^doctorat\s+(en|de|d['’])\b", re.I)),
    ("Master", re.compile(r"^master\s+(en|de|d['’]|mention)\b|^mast[eè]re\s+(en|de)\b", re.I)),
    ("Bachelor", re.compile(r"^(licence(\s+professionnelle)?|but|bachelor universitaire de technologie)\s+(en|de|d['’]|mention|g[eé]nie|sciences?)\b", re.I)),
    ("Diploma", re.compile(r"^(dipl[oô]me|dut|bts)\s+(en|de|d['’]|universitaire)\b", re.I)),
    # --- Russian ---
    ("Bachelor", re.compile(r"^бакалавриат\b|^бакалавр\b", re.I)),
    ("Master", re.compile(r"^магистратура\b|^магистр\b|^магистерская\b", re.I)),
    ("Doctorate", re.compile(r"^аспирантура\b", re.I)),
    ("Specialist", re.compile(r"^специалитет\b", re.I)),
]
GENERIC_TAIL = re.compile(r"\b(degrees|programmes|programs|courses|qualifications|pathways|options|overview)\s*$", re.I)
NOISE = re.compile(r"\b(apply|enrol|enrolment|scholarships?|fees?|how to|learn more|read more|find out|open day|"
                   r"solicitar|inscripci[oó]n|matr[ií]cula|becas?|bewerbung|bewerben|anmeldung|studiengeb[uü]hren|candidater|inscription|"
                   r"admission|как поступить|подать заявку|стоимость|"
                   r"requirements?|entry|pathway to|sign up|log ?in|click|download|brochure|compare)\b", re.I)
TRAILING_CTA = re.compile(r"\s*[-–—|:•]\s*(learn more|read more|view (course|programme|program)|find out more|"
                          r"more info(rmation)?|apply( now)?)\s*$", re.I)
ACTION_LINK = re.compile(r"(log-?in|sign-?in|account|apply|enrol|recruit|register|returnurl)", re.I)
SCHEMA_TYPES ={"course", "educationaloccupationalprogram"}
MAX_NAME_CHARS = 160
MAX_NAME_WORDS = 20


def _clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    text = TRAILING_CTA.sub("", text).strip(" -–—|:•")
    return text


def classify_level(name: str) -> str | None:
    for level, rx in LEVEL_RULES:
        if rx.search(name):
            return level
    return None


def _valid_qualification(name: str) -> str | None:
    """Return the level if `name` looks like a real qualification title, else None."""
    if not name or len(name) > MAX_NAME_CHARS or len(name.split()) > MAX_NAME_WORDS:
        return None
    if GENERIC_TAIL.search(name) or NOISE.search(name):
        return None
    return classify_level(name)


def _walk_jsonld(node, out):
    if isinstance(node, list):
        for n in node:
            _walk_jsonld(n, out)
    elif isinstance(node, dict):
        t = node.get("@type")
        types = {x.lower() for x in (t if isinstance(t, list) else [t]) if isinstance(x, str)}
        if types & SCHEMA_TYPES and isinstance(node.get("name"), str):
            out.append(node)
        for v in node.values():
            if isinstance(v, (list, dict)):
                _walk_jsonld(v, out)


def extract_courses(html: str, page_url: str) -> list[dict]:
    """Return [{name, level, course_url, method, evidence}] found on one page (deduplicated)."""
    soup = BeautifulSoup(html, "lxml")
    found: dict[str, dict] = {}

    def add(name_raw: str, level, course_url: str, method: str, evidence: str):
        name = _clean(name_raw)
        key = re.sub(r"\W+", " ", name.lower()).strip()
        if not key:
            return
        rec = {"name": name, "level": level or "Not classified", "course_url": course_url,
               "method": method, "evidence": re.sub(r"\s+", " ", evidence)[:250]}
        old = found.get(key)
        if old is None or (old["course_url"] == page_url and course_url != page_url):
            found[key] = rec

    # 1) schema.org JSON-LD (Course / EducationalOccupationalProgram) - highest confidence
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or s.get_text() or "")
        except (ValueError, TypeError):
            continue
        items: list[dict] = []
        _walk_jsonld(data, items)
        for it in items:
            name = _clean(it["name"])
            if 3 <= len(name) <= MAX_NAME_CHARS and not NOISE.search(name):
                url = it.get("url") if isinstance(it.get("url"), str) else page_url
                add(name, classify_level(name), urldefrag(urljoin(page_url, url))[0], "schema.org JSON-LD", name)

    # 2) anchors whose own text is a qualification title (carries the course URL)
    for a in soup.find_all("a", href=True):
        raw = a.get_text(" ", strip=True)
        name = _clean(raw)
        level = _valid_qualification(name)
        href = a["href"].strip()
        if level and not href.lower().startswith(("mailto:", "tel:", "javascript:")):
            target = urldefrag(urljoin(page_url, href))[0]
            # links that lead to a login / application form are not course pages: keep the page we read instead
            if ACTION_LINK.search(urlparse(target).path + "?" + urlparse(target).query):
                target = page_url
            add(name, level, target, "link text", raw)

    # 3) headings / list items / table cells / options that are a qualification title
    for el in soup.find_all(["h1", "h2", "h3", "h4", "li", "td", "th", "option"]):
        raw = el.get_text(" ", strip=True)
        name = _clean(raw)
        level = _valid_qualification(name)
        if level:
            add(name, level, page_url, "heading/list text", raw)

    return list(found.values())

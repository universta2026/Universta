"""EXTRACT (1/2): read the universities to crawl from the project database."""
from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlparse

from dotenv import dotenv_values
from sqlalchemy import create_engine, text

import config

SOCIAL_HOSTS = ("facebook.com", "twitter.com", "x.com", "instagram.com", "linkedin.com", "youtube.com", "wikipedia.org")


@dataclass
class University:
    id: str
    name: str                 # exactly as stored in the DB
    country_name: str
    country_code: str
    city: str | None
    website_db: str | None    # exactly as stored in the DB
    site_url: str | None      # normalised crawl start URL (None = nothing usable)
    website_source: str = "database"   # "database" or "web search: <evidence url>"


def _normalise_site(raw: str | None) -> str | None:
    if not raw or not raw.strip():
        return None
    url = raw.strip()
    if "://" not in url:
        url = "https://" + url
    host = (urlparse(url).hostname or "").lower()
    if not host or "." not in host or any(host == s or host.endswith("." + s) for s in SOCIAL_HOSTS):
        return None
    return url


def _root_domain(host: str) -> str:
    parts = host.lower().split(".")
    if len(parts) >= 3 and parts[-2] in ("ac", "edu", "co", "com", "org", "gov", "govt", "net"):
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def load_overrides() -> dict:
    """Websites found by web search for universities that have none in the DB.
    {university_id: {"url": ..., "evidence": <page that shows it is the official site>}}  (never written to the DB)"""
    import json
    if config.OVERRIDES_FILE.exists():
        return json.loads(config.OVERRIDES_FILE.read_text(encoding="utf-8"))
    return {}


def fetch_universities(only: list[str] | None = None, limit_total: int | None = None, top_n: int | None = None) -> list[University]:
    """Universities of config.COUNTRY_ORDER from the DB, in that country order (then by name).
    `only` restricts to some country codes (e.g. ["ES"]); the order of the rest never changes."""
    url = dotenv_values(config.ENV_FILE)["DATABASE_URL"]
    engine = create_engine(url, connect_args={"connect_timeout": 15})
    sql = """
        select id::text, name, country_name, country_code, city, website, qs_rank
        from universities
        where continent = :continent
        order by name
    """
    overrides = load_overrides()
    out: list[University] = []
    with engine.connect() as conn:
        rows = list(conn.execute(text(sql), {"continent": config.CONTINENT}))
        parent_roots = {_root_domain(urlparse(s).hostname or "") for s in (_normalise_site(r.website) for r in rows) if s}
        for r in rows:
            if r.country_code not in config.COUNTRY_ORDER or (only and r.country_code not in only):
                continue
            site, source = _normalise_site(r.website), "database"
            if site is None and r.id in overrides:
                site = _normalise_site(overrides[r.id]["url"])
                source = f"web search: {overrides[r.id].get('evidence', '')}"
                if _root_domain(urlparse(site).hostname or "") in parent_roots:
                    source += " | NOTE: page on a parent institution's site (also in DB); courses listed may belong to the whole parent"
            out.append(University(r.id, r.name, r.country_name, r.country_code, r.city, r.website, site, source))
    if top_n:   # per country: QS-ranked first (best rank first), then unranked universities that have a usable website (by name)
        def qkey(r):
            m = re.match(r"\d+", r.qs_rank or "")
            return (0, int(m.group())) if m else (1, 0)
        meta = {r.id: r for r in rows}
        keep = set()
        for cc in config.COUNTRY_ORDER:
            cand = [u for u in out if u.country_code == cc and (meta[u.id].qs_rank or u.site_url)]
            cand.sort(key=lambda u: (qkey(meta[u.id]), u.name))
            keep |= {u.id for u in cand[:top_n]}
        out = [u for u in out if u.id in keep]
    out.sort(key=lambda u: config.COUNTRY_ORDER.index(u.country_code))   # stable: keeps name order inside a country
    return out[:limit_total] if limit_total else out

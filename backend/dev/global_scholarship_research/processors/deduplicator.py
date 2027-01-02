"""Exact duplicates stop the ingest. Possible ones are only reported, for a person to decide: nothing is merged automatically."""
import re
import unicodedata
from difflib import SequenceMatcher
from itertools import combinations

FILLER = re.compile(r"\b(the|of|for|and|in|scholarships?|programm?e?s?|awards?|fellowships?|grants?|20\d\d)\b")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return " ".join(FILLER.sub(" ", re.sub(r"[^a-z0-9]+", " ", s)).split())


def same(a: dict, b: dict) -> str | None:
    """'exact', 'possible' or None."""
    provider = norm(a["provider_name"]) == norm(b["provider_name"])
    country = set(a.get("host_country") or []) == set(b.get("host_country") or [])
    na, nb = norm(a["scholarship_name"]), norm(b["scholarship_name"])
    if a["scholarship_name"].lower() == b["scholarship_name"].lower() and provider and country:
        return "exact"
    url = a.get("application_url") and a.get("application_url") == b.get("application_url")
    close = SequenceMatcher(None, na, nb).ratio()
    if (close > 0.88 and (provider or country)) or (url and provider and close > 0.7):
        return "possible"
    return None


def pairs(rows: list[dict]) -> list[tuple[dict, dict, str]]:
    return [(a, b, s) for a, b in combinations(rows, 2) if (s := same(a, b))]

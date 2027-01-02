"""Turns a researched record into a checked row. The status is worked out here, never typed in by the researcher:

Verified            every quote was found in the saved text of an official page, the quotes cover who can apply AND what is paid, and every number and date
                    of the row appears in them
Partially Verified  read on an official page, but one of these is missing (the reason is added to information_notes)
Unverified          no official page could be read"""
import re
import unicodedata
from datetime import date

from crawler.website_crawler import cached
from processors.schema import COUNTRY_LISTS, NAMES, REQUIRED, TYPE, type_errors

WORDS = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}


def squash(s: str) -> str:
    """Same text for comparing: case, accents, quotes, dashes, spaces and hyphenation at line ends do not matter."""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9%]+", "", s)


def digits_in(text: str) -> set[str]:
    text = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", r"\1 \2 \3", text)  # 22.10.2024
    t = re.sub(r"(?<=\d)[.,\s’'](?=\d{3}(?!\d))", "", text)
    found = {n.rstrip("0").rstrip(".") if "." in n else n for n in re.findall(r"\d+(?:\.\d+)?", t.replace(",", "."))}
    return found | {WORDS[w] for w in re.findall(r"[a-z]+", text.lower()) if w in WORDS}


def unsupported(row: dict, quotes: str) -> list[str]:
    """Numbers and dates of the row that no quote contains."""
    have, out = digits_in(quotes), []
    for name in NAMES:
        v = row.get(name)
        if v in (None, "") or name in ("last_verified_date", "created_at", "updated_at"):
            continue
        if TYPE[name] in ("int", "number") and f"{v:g}" not in have and str(v) not in have:
            out.append(name)
        if TYPE[name] == "date" and re.fullmatch(r"\d{4}-\d\d-\d\d", v):  # other forms are reported by type_errors
            y, _, d = v.split("-")
            if y not in have or not ({d, d.lstrip("0")} & have or re.search(rf"\b{int(d)}(st|nd|rd|th)", quotes)):
                out.append(name)
    return out


def status_today(row: dict, today: str) -> str:
    s, end, start = row.get("application_status") or "Unknown", row.get("application_deadline"), row.get("application_start_date")
    if s in ("Discontinued", "Rolling"):
        return s
    if end and end < today:
        return s if s == "Not Announced" else "Closed"
    if start and start > today:
        return "Upcoming"
    return "Open" if end and start else s


def check(record: dict, countries: set[str]) -> tuple[dict, list[dict]]:
    """(row without IDs, issues). Issues: {type, severity, field, detail}."""
    today = date.today().isoformat()
    evidence, row = record.get("evidence", []), {k: v for k, v in record.items() if k in TYPE}
    issues, doubts = [], []

    def issue(kind, severity, field, detail):
        issues.append({"type": kind, "severity": severity, "field": field, "detail": detail})

    found = []
    for e in evidence:
        page = cached(e["url"])
        if not page:
            issue("Unreadable source", "high", "official_source_url", f"{e['url']} is not in the cache: run `python main.py fetch`")
        elif squash(e["quote"]) not in squash(page["text"]):
            issue("Quote not found", "high", "verification_status", f"{e['url']}: “{e['quote'][:120]}”")
        else:
            found.append({**e, "accessed": page["accessed"]})
    quotes = " | ".join(e["quote"] for e in found)
    official = [e for e in found if e.get("official", True)]

    if record.get("read_by_hand"):  # read on the funder's pages before this pipeline existed, no quotes kept
        row.setdefault("last_verified_date", record["read_by_hand"])
        doubts.append("Read on the official pages without saved quotes")
    else:
        row["last_verified_date"] = max((e["accessed"] for e in found), default=today)
        if len(found) < len(evidence):
            doubts.append("Some quotes were not found on the page")
        covered = {a for e in official for a in e["about"]}
        doubts += [f"No official quote for: {name}" for name, tag in (("who can apply", "eligibility"), ("what is paid", "funding")) if tag not in covered]
        if missing := unsupported(row, quotes):
            doubts.append("Not in the quotes: " + ", ".join(missing))
            issue("Unsupported value", "high", ", ".join(missing), "A number or date has no quote behind it")
    doubts += record.get("doubts", [])

    if row.get("application_status") == "Discontinued":
        row["verification_status"] = "Discontinued"
    elif not official and not record.get("read_by_hand"):
        row["verification_status"] = "Unverified"
    else:
        row["verification_status"] = "Partially Verified" if doubts else "Verified"
    row["data_confidence"] = {"Verified": "High", "Discontinued": "Medium", "Partially Verified": "Medium", "Unverified": "Low"}[row["verification_status"]]
    if doubts:
        row["information_notes"] = ". ".join([*([row["information_notes"].rstrip(".")] if row.get("information_notes") else []), *doubts]) + "."
    row["application_status"] = status_today(row, today)

    for field, why in type_errors(row):
        issue("Invalid value", "high", field, why)
    for name in COUNTRY_LISTS:
        for c in row.get(name) or []:
            if c != "ALL" and c not in countries:
                issue("Country not in our list", "low", name, c)
    for name in REQUIRED:
        if not row.get(name) and name not in ("scholarship_id", "scholarship_slug", "created_at", "updated_at"):
            issue("Missing required field", "high", name, "")
    for name in ("application_url", "official_source_url"):
        if row.get(name) and not re.match(r"https?://[^\s]+\.[^\s]+$", row[name]):
            issue("Invalid URL", "high", name, row[name])
    return row, issues


def quality(row: dict) -> list[dict]:
    """Gaps an editor should know about. Not errors."""
    out = []
    if row["application_status"] == "Closed":
        out.append({"type": "Round closed", "severity": "info", "field": "application_deadline", "detail": row.get("application_deadline") or "closed on the official page"})
    if row["application_status"] == "Open" and not row.get("application_deadline"):
        out.append({"type": "Open without a closing date", "severity": "medium", "field": "application_status", "detail": f"Seen open on {row['last_verified_date']}: check again before publishing"})
    if row["verification_status"] in ("Unverified", "Partially Verified"):
        out.append({"type": row["verification_status"], "severity": "medium" if row["verification_status"] == "Partially Verified" else "high", "field": "verification_status", "detail": row.get("information_notes") or ""})
    if gaps := [n for n in ("funding_type", "education_level", "eligible_countries", "study_destination", "benefits_description", "application_process", "required_documents") if not row.get(n)]:
        out.append({"type": "Not stated by the source", "severity": "low", "field": ", ".join(gaps), "detail": "Left empty on purpose"})
    return out

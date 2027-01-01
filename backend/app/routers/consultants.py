"""Study-abroad consultants: /consultants (finder) and /consultants/<name>-<id> (one consultant).

Reads consultants (one row per office) and consultant_details (what it offers). The JSON has the shape of
frontend/lib/consultants.ts. Phones and email are never returned: the site shows Universta's number. Cards also leave out
the website and map link. Only rows that `visible()` allows are served (published; drafts too in preview).
"""
import math
import re
import unicodedata
from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.visibility import is_visible, visible
from app.models.models import Consultant, ConsultantDetails
from app.schemas import schemas

router = APIRouter(tags=["consultants"])

PAGE_SIZE = 12
NEARBY = 6
OTHER = "Other areas"  # offices with no recorded area


def slug(s: str) -> str:
    """Same as slug() in frontend/lib/consultants.ts."""
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _listings(db: Session) -> list[dict]:
    """Every visible office, with what the finder filters and sorts on. Keys starting with _ are never returned."""
    rows = db.execute(
        select(
            Consultant.id, Consultant.name, Consultant.state, Consultant.city, Consultant.area, Consultant.address,
            Consultant.website, Consultant.phones, Consultant.has_branches, Consultant.study_abroad_confirmed,
            Consultant.found_in, Consultant.latitude, Consultant.longitude, ConsultantDetails.destinations,
            ConsultantDetails.status.label("details_status"),
        )
        .outerjoin(ConsultantDetails, ConsultantDetails.consultant_id == Consultant.id)
        .where(visible(db, Consultant.status))
    ).all()
    out = []
    for r in rows:
        destinations = (r.destinations or []) if is_visible(db, r.details_status) else []
        out.append({
            "id": r.id, "slug": f"{slug(r.name)}-{r.id}", "name": r.name, "state": r.state, "city": r.city,
            "website": "", "multi": r.has_branches, "focus": r.study_abroad_confirmed, "destinations": destinations,
            "offices": [{"area": r.area or "", "address": r.address, "source": r.found_in, "map": ""}],
            "_complete": int(bool(destinations)) + int(bool(r.website)) + int(bool(r.phones)),
            "_point": (r.latitude, r.longitude) if r.latitude is not None and r.longitude is not None else None,
        })
    return out


def _card(c: dict) -> dict:
    return {k: v for k, v in c.items() if not k.startswith("_")}


def _by_completeness(c: dict):
    return (-c["_complete"], c["name"])


def _count(listings: list[dict], labels) -> list[dict]:
    """Options with the number of consultants behind each, biggest first."""
    out: dict[str, dict] = {}
    for c in listings:
        for label in {x for x in labels(c) if x}:
            value = slug(label)
            if value in out:
                out[value]["count"] += 1
            else:
                out[value] = {"value": value, "label": label, "count": 1}
    return sorted(out.values(), key=lambda o: (-o["count"], o["label"]))


def _last_other(options: list[dict]) -> list[dict]:
    return [o for o in options if o["label"] != OTHER] + [o for o in options if o["label"] == OTHER]


def _paged(found: list[dict], page: int) -> tuple[list[dict], int, int]:
    pages = max(1, math.ceil(len(found) / PAGE_SIZE))
    page = min(max(1, page), pages)
    return [_card(c) for c in found[(page - 1) * PAGE_SIZE: page * PAGE_SIZE]], page, pages


@router.get("/consultants", response_model=schemas.ConsultantSearchOut)
def search_consultants(
    state: str | None = None, city: str | None = None, area: str | None = None, destination: str | None = None,
    page: int = 1, db: Session = Depends(get_db),
):
    """The finder: state -> city -> area, filtered by destination. No items until a state is chosen.
    A filter value that matches nothing is dropped from `query`."""
    listings = _listings(db)

    def known(value, options):
        return value if any(o["value"] == value for o in options) else None

    def keep(options, all_options, value):
        """A choice with no match under the other filters stays in the options (count 0), so it can be undone."""
        if not value or any(o["value"] == value for o in options):
            return options
        return options + [{**o, "count": 0} for o in all_options if o["value"] == value]

    all_destinations = _count(listings, lambda c: c["destinations"])
    destination = known(destination, all_destinations)

    def goes_to(c):
        return not destination or any(slug(x) == destination for x in c["destinations"])

    all_states = _count(listings, lambda c: [c["state"]])
    state = known(state, all_states)
    in_state = [c for c in listings if slug(c["state"]) == state] if state else []
    all_cities = _count(in_state, lambda c: [c["city"]])
    city = known(city, all_cities) if len(all_cities) > 1 else None
    in_city = [c for c in in_state if slug(c["city"]) == city] if city else in_state
    area_step = bool(state) and (bool(city) or len(all_cities) == 1)

    def area_names(c):
        return [o["area"] or OTHER for o in c["offices"]]

    has_areas = area_step and any(o["area"] for c in in_city for o in c["offices"])
    all_areas = _last_other(_count(in_city, area_names)) if has_areas else []
    area = known(area, all_areas)
    in_area = [c for c in in_city if any(slug(a) == area for a in area_names(c))] if area else in_city

    found = sorted((c for c in in_area if goes_to(c)), key=_by_completeness)
    items, page, pages = _paged(found, page)
    return {
        "query": {"state": state, "city": city, "area": area, "destination": destination, "page": page},
        "states": keep(_count([c for c in listings if goes_to(c)], lambda c: [c["state"]]), all_states, state),
        "cities": keep(_count([c for c in in_state if goes_to(c)], lambda c: [c["city"]]), all_cities, city) if len(all_cities) > 1 else [],
        "areas": keep(_last_other(_count([c for c in in_city if goes_to(c)], area_names)), all_areas, area) if all_areas else [],
        "destinations": keep(_count(in_area if state else listings, lambda c: c["destinations"]), all_destinations, destination),
        "items": items,
        "total": len(found),
        "page": page,
        "pages": pages,
    }


@router.get("/consultants/search", response_model=schemas.ConsultantNameSearchOut)
def search_by_text(q: str = Query(min_length=2, max_length=80), page: int = 1, db: Session = Depends(get_db)):
    """The search box: every word must appear in the name, area, city, state or address. Name matches come first."""
    words = q.lower().split()

    def has(s: str) -> bool:
        s = s.lower()
        return all(w in s for w in words)

    found = [
        c for c in _listings(db)
        if has(" ".join([c["name"], c["city"], c["state"], *(x for o in c["offices"] for x in (o["area"], o["address"]))]))
    ]
    found.sort(key=lambda c: (not has(c["name"]), *_by_completeness(c)))
    items, page, pages = _paged(found, page)
    return {"items": items, "total": len(found), "page": page, "pages": pages}


@router.get("/consultants/nearby", response_model=schemas.ConsultantNearbyOut)
def nearby(lat: float = Query(ge=-90, le=90), lon: float = Query(ge=-180, le=180), db: Session = Depends(get_db)):
    """Six consultants closest to a position, however far: nearest city first, then the next ones, each with its distance.
    Only confirmed study-abroad offices.
    The position is not stored."""
    listings = [c for c in _listings(db) if c["focus"] and c["_point"]]

    def km(p):
        a, b = math.radians(lat), math.radians(p[0])
        h = math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(math.radians(p[1] - lon) / 2) ** 2
        return 12742 * math.asin(math.sqrt(min(1.0, h)))  # great circle: 2 x the Earth's radius

    by_city: dict[tuple[str, str], list[dict]] = {}
    for c in listings:
        by_city.setdefault((c["state"], c["city"]), []).append(c)
    near = sorted(((km(cs[0]["_point"]), key) for key, cs in by_city.items()), key=lambda x: x[0])

    items: list[dict] = []
    city = ""
    for distance, key in near:
        if len(items) == NEARBY:
            break
        here = sorted(by_city[key], key=_by_completeness)
        city = city or key[1]
        items += [{**_card(c), "km": round(distance)} for c in here[: NEARBY - len(items)]]
    return {"city": city, "items": items}


@router.get("/consultants/stats", response_model=schemas.ConsultantStatsOut)
def stats(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Consultant.state, Consultant.city, Consultant.researched_on).where(visible(db, Consultant.status))
    ).all()
    dates = [r.researched_on for r in rows if r.researched_on]
    return {
        "researched": max(dates).isoformat() if dates else None,
        "consultants": len(rows),
        "states": len({r.state for r in rows}),
        "cities": len({(r.state, r.city) for r in rows}),
    }


@router.get("/consultants/{at}", response_model=schemas.ConsultantOut)
def get_consultant(at: str, db: Session = Depends(get_db)):
    """One consultant by <name>-<id>. Found by the id, so an old slug still works: compare the returned slug and redirect."""
    m = re.search(r"(\d+)$", at)
    c = db.scalar(select(Consultant).where(Consultant.id == int(m[1]), visible(db, Consultant.status))) if m else None
    if c is None:
        raise HTTPException(status_code=404, detail="Consultant not found")
    d = c.details if c.details and is_visible(db, c.details.status) else None
    return {
        "id": c.id, "slug": f"{slug(c.name)}-{c.id}", "name": c.name, "state": c.state, "city": c.city,
        "website": c.website or "", "multi": c.has_branches, "focus": c.study_abroad_confirmed,
        "destinations": (d.destinations or []) if d else [],
        "offices": [{"area": c.area or "", "address": c.address, "source": c.found_in, "map": c.map_url or ""}],
        "about": d.about if d else None,
        "services": (d.services or []) if d else [],
        "partners": (d.partner_universities or []) if d else [],
        "coaching": (d.coaching or []) if d else [],
        "gallery": (d.gallery or []) if d else [],
        "source_url": d.source_url if d else None,
        "checked_on": d.checked_on.isoformat() if d and d.checked_on else None,
    }

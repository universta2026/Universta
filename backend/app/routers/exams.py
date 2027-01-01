"""Study-abroad exams: /exams (cards, groups and search by country) and /exams/<slug> (one exam page).

Reads exam_categories, exam_places, exams, exam_place_map and exam_sections (loaded by backend/dev/scripts/loaders/load_exams.py).
The JSON has the shapes of frontend/lib/exams.ts (Exam) and frontend/lib/exam-guides/build.ts (ExamGuide). Lists are
returned in page order. exams.sources is for checking only and never returned. Only exams that `visible()` allows are
served (published; drafts too in preview). The notes of /exams are page text: GET /api/pages/exams.
"""
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.visibility import visible
from app.models.models import Exam, ExamCategory, ExamPlace, ExamPlaceMap, ExamSection
from app.schemas import schemas

router = APIRouter(tags=["exams"])


def _row(obj) -> dict:
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def _places(db: Session, slugs: list[str]) -> dict[str, list[str]]:
    rows = db.execute(
        select(ExamPlaceMap.exam_slug, ExamPlaceMap.place_name)
        .where(ExamPlaceMap.exam_slug.in_(slugs))
        .order_by(ExamPlaceMap.exam_slug, ExamPlaceMap.sort_order)
    ).all()
    out = defaultdict(list)
    for slug, name in rows:
        out[slug].append(name)
    return out


def texts(rows: list[dict]) -> list[str]:
    """One-column lists are stored as [{"text": ...}] (the Directus list editor needs objects); the page wants strings."""
    return [r["text"] for r in rows]


def card(e: dict, places: list[str]) -> dict:
    return {"slug": e["slug"], "name": e["name"], "use": e["used_for"], "category": e["category_id"],
            "language": e["language"], "more": e["used_in_more_places"], "places": places,
            "duration": e["duration"], "fee": e["fee_usd"]}


def section(s: dict) -> dict:
    example = None
    if s["example_title"]:
        example = {"title": s["example_title"], "text": texts(s["example_text"]), "answer": s["example_answer"]}
    return {
        "id": s["section_id"], "name": s["name"], "time": s["time_text"], "questions": s["questions_text"],
        "summary": s["summary"],
        "parts": [{"part": p["part"], "what": p["what_happens"], "amount": p["amount"]} for p in s["parts"]],
        "types": s["types"], "criteria": s["criteria"], "marking": s["marking"],
        "rules": texts(s["rules"]), "study": texts(s["study"]), "practise": texts(s["practise"]), "example": example,
    }


def page(e: dict, sections: list[dict], places: list[str]) -> dict:
    """The whole exam page from its rows (exam row, its sections in order, its places in order)."""
    details = {"full": e["full_name"], "by": e["run_by"], "about": e["about"], "duration": e["duration"],
               "usd": e["fee_usd"], "validity": e["validity"], "official": e["official_url"],
               "checked": e["details_checked_on"]}
    guide = {
        "intro": texts(e["intro"]),
        "need": e["need"],
        "versions": e["versions"],
        "sections": [section(s) for s in sections],
        "schedule": [{"order": str(i), "section": x["section"], "time": x["time_text"], "work": x["work"]}
                     for i, x in enumerate(e["schedule"], start=1)],
        "scheduleNote": e["schedule_note"],
        "ways": [{"name": w["name"], "where": w["where_text"], "how": w["how"], "results": w["results"]} for w in e["ways"]],
        "waysNote": e["ways_note"],
        "testDay": texts(e["test_day"]),
        "feesIntro": e["fees_intro"],
        "fees": [{"where": f["what"], "local": f["local_price"], "usd": f["usd_price"]} for f in e["fees"]],
        "feesNote": e["fees_note"],
        "extraFees": [{"what": f["what"], "when": f["when_needed"], "price": f["price"]} for f in e["extra_fees"]],
        "extraFeesNote": e["extra_fees_note"],
        "scoreSteps": e["score_steps"],
        "scoreTables": [{"title": t["title"], "text": t["intro"], "head": t["heads"], "rows": t["rows"], "note": t["note"]}
                        for t in e["score_tables"]],
        "levels": e["levels"],
        "targets": [{"where": t["where_text"], "score": t["score"], "detail": t["detail"], "source": t["source_url"]}
                    for t in e["targets"]],
        "after": e["after_result"],
        "steps": e["booking_steps"],
        "faq": [{"q": f["question"], "a": f["answer"]} for f in e["faq"]],
    }
    return {"exam": card(e, places), "details": details, "guide": guide}


@router.get("/exams", response_model=schemas.ExamsOut)
def list_exams(db: Session = Depends(get_db)):
    categories = db.scalars(select(ExamCategory).order_by(ExamCategory.sort_order)).all()
    exams = db.scalars(select(Exam).where(visible(db, Exam.status)).order_by(Exam.sort_order)).all()
    places = db.scalars(select(ExamPlace).order_by(ExamPlace.name)).all()
    by_exam = _places(db, [e.slug for e in exams])
    return {
        "categories": [{"id": c.id, "tab": c.tab_label, "title": c.title, "intro": c.intro} for c in categories],
        "exams": [card(_row(e), by_exam[e.slug]) for e in exams],
        "places": [{"name": p.name, "languages": p.languages, "entrance": p.entrance or ""} for p in places],
    }


@router.get("/exams/{slug}", response_model=schemas.ExamPageOut)
def get_exam(slug: str, db: Session = Depends(get_db)):
    exam = db.scalar(select(Exam).where(Exam.slug == slug, visible(db, Exam.status)))
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")
    sections = db.scalars(select(ExamSection).where(ExamSection.exam_slug == slug).order_by(ExamSection.sort_order)).all()
    return page(_row(exam), [_row(s) for s in sections], _places(db, [slug])[slug])

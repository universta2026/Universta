from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import Country, InternationalStudent, Subject
from app.schemas import schemas

router = APIRouter(tags=["international-student"])


@router.get(
    "/international-student/{destination}/{subject}/{home}",
    response_model=schemas.InternationalStudentOut,
)
def get_international_student(destination: str, subject: str, home: str, db: Session = Depends(get_db)):
    """Content of "Study <subject> in <destination> for students from <home>" (all three are slugs).

    404 when no page was written for that combination: the website then shows its general page.
    """
    dest = select(Country.id).where(Country.slug == destination, Country.status == "published").scalar_subquery()
    frm = select(Country.id).where(Country.slug == home, Country.status == "published").scalar_subquery()
    subj = select(Subject.id).where(Subject.slug == subject, Subject.status == "published").scalar_subquery()
    row = db.scalar(
        select(InternationalStudent).where(
            InternationalStudent.destination_country_id == dest,
            InternationalStudent.home_country_id == frm,
            InternationalStudent.subject_id == subj,
            InternationalStudent.status == "published",
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="No page for this combination")
    return row

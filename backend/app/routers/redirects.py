from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.models import Redirect
from app.schemas import schemas

router = APIRouter(tags=["redirects"])


def safe_target(path: str) -> bool:
    """Editors can type anything: only a path on this site or an https link may leave the API (no //host, no javascript:)."""
    p = path.strip()
    return (p.startswith("/") and not p.startswith("//") and "\\" not in p) or p.lower().startswith("https://")


@router.get("/redirects", response_model=list[schemas.RedirectOut])
def list_redirects(db: Session = Depends(get_db)):
    """Active redirects, for the website's middleware (it caches the list for a minute)."""
    rows = db.scalars(select(Redirect).where(Redirect.is_active.is_(True)).order_by(Redirect.from_path)).all()
    return [r for r in rows if r.from_path.startswith("/") and safe_target(r.to_path)]

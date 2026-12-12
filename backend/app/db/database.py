from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.cors.config import settings
from app.db.visibility import is_preview

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db(request: Request):
    """One database session per request, always closed afterwards. `db.info["preview"]` tells visibility.py whether this
    request may see unpublished content."""
    db = SessionLocal()
    db.info["preview"] = is_preview(request)
    try:
        yield db
    finally:
        db.close()

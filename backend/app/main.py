from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.cors.config import settings
from app.db.visibility import is_preview

from app.routers import (
    consultants,
    countries,
    courses,
    enquireies,
    exams,
    international_student,
    pages,
    redirects,
    specializations,
    studylevels,
    subjects,
    universities,
    visa,
)

app = FastAPI(title="Universta API")

# Lets the Next.js website (and the browser) call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.all_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.middleware("http")
async def no_store_for_previews(request: Request, call_next):
    """Preview responses contain unpublished content: no cache (browser, CDN, proxy) may keep them."""
    response = await call_next(request)
    if is_preview(request):
        response.headers["Cache-Control"] = "no-store"
    return response


for module in (subjects, specializations, studylevels, countries, pages, enquireies, universities, courses, international_student, visa, consultants, exams, redirects):
    app.include_router(module.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}

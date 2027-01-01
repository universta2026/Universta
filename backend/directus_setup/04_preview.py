"""Step 4 - draft preview. Idempotent.

    python directus_setup/04_preview.py          (admin credentials, see common.py)

How drafts work in this project
  * Every content row has a status: draft -> pending_review -> published (-> archived). The website shows `published` only.
  * An editor works on a draft / pending item and sees it on the real site through PREVIEW MODE: the Visual Editor opens
    {SITE_URL}/api/draft, which turns on Next.js draft mode for staff that hold a valid Directus session; from then on the
    site asks FastAPI (secret server-to-server header) for draft and pending_review items too.
  * A reviewer checks the preview, then sets the status to published.

What this script sets
  1. The Visual Editor start URL -> {SITE_URL}/api/draft?redirect=/   (so the editor always opens in preview mode)
  2. A "Preview" link (collection preview URL) on every collection that has a page on the site.

Directus "content versioning" is deliberately NOT switched on: a version lives in directus_versions, outside the item table,
and this site reads the item tables through FastAPI, so a version could not be shown on the site. Status + preview covers
the same need for new content. Changes to PUBLISHED items go live immediately; every change is kept in Revisions and can be
rolled back by a reviewer.
"""
import os

from common import call, login

SITE_URL = os.environ.get("SITE_URL", "http://localhost:3000").rstrip("/")


def draft(path: str) -> str:
    # Directus replaces {{field}} with the value of the item; the path is passed to the site's /api/draft route
    return f"{SITE_URL}/api/draft?redirect={path}"


PREVIEW_URLS = {
    "subjects": draft("/subjects/{{slug}}"),
    "specializations": draft("/specializations/{{slug}}"),
    "countries": draft("/study-abroad/{{slug}}"),
    "universities": draft("/universities/{{slug}}"),
    "subject_sections": draft("/subjects/{{subject_id.slug}}"),
    "country_sections": draft("/study-abroad/{{country_id.slug}}"),
    "international_student": draft("/study-abroad/{{destination_country_id.slug}}/international-students/{{home_country_id.slug}}"),
    "visa_guides": draft("/visa/{{country_id.slug}}"),
    "visa_pairs": draft("/visa/{{destination_country_id.slug}}/{{home_country_id.slug}}"),
    "exams": draft("/exams/{{slug}}"),
    "exam_sections": draft("/exams/{{exam_slug.slug}}#syllabus"),
    "page_content": draft("/{{page_key}}"),
}


def main() -> None:
    token = login()
    call("PATCH", "/settings", {"visual_editor_urls": [{"url": draft("/")}]}, token)
    for collection, url in PREVIEW_URLS.items():
        call("PATCH", f"/collections/{collection}", {"meta": {"preview_url": url}}, token)
    print(f"preview configured for {len(PREVIEW_URLS)} collections; Visual Editor opens {draft('/')}")


if __name__ == "__main__":
    main()

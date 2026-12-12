// Turns on Next.js draft mode (preview of unpublished content) for staff of the CMS.
//   /api/draft?redirect=/subjects/engineering
// There is no secret in the link: the visitor must hold a valid Directus session cookie (the CMS and the site share a host in
// development and a registrable domain in production), and Directus must let that session read content. A leaked link is useless.
// After this, lib/api.ts asks FastAPI for draft and pending_review items too (see API_PREVIEW_TOKEN).
import { cookies, draftMode } from "next/headers";
import { redirect } from "next/navigation";

const DIRECTUS_URL = process.env.DIRECTUS_URL ?? process.env.NEXT_PUBLIC_DIRECTUS_URL ?? "http://localhost:8055";
const SESSION_COOKIE = process.env.DIRECTUS_SESSION_COOKIE ?? "directus_session_token";

export async function GET(request: Request) {
  const to = new URL(request.url).searchParams.get("redirect") || "/";
  // only paths on this site: no open redirect
  if (!to.startsWith("/") || to.startsWith("//") || to.includes("\\")) return new Response("Invalid redirect", { status: 400 });

  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  const allowed =
    !!token &&
    (await fetch(`${DIRECTUS_URL}/items/page_content?limit=1&fields=id`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    })
      .then((r) => r.ok)
      .catch(() => false));
  if (!allowed) {
    return new Response("Preview is for the content team. Sign in to the CMS first, then open this link again.", { status: 401 });
  }

  (await draftMode()).enable();
  redirect(to);
}

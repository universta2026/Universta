// Called by a Directus flow (backend/directus_setup/06_flows.py) whenever content changes, so a published edit shows up at once
// instead of after the 30 s cache of lib/api.ts. Protected by REVALIDATE_SECRET (header x-revalidate-secret); without the
// variable the route refuses everything.
import { timingSafeEqual } from "node:crypto";
import { revalidatePath, revalidateTag } from "next/cache";

export async function POST(request: Request) {
  const secret = process.env.REVALIDATE_SECRET ?? "";
  const given = request.headers.get("x-revalidate-secret") ?? "";
  const ok = secret.length > 0 && given.length === secret.length && timingSafeEqual(Buffer.from(given), Buffer.from(secret));
  if (!ok) return new Response("Forbidden", { status: 403 });

  revalidateTag("content"); // every API response lib/api.ts cached
  revalidatePath("/", "layout"); // and every rendered page
  return Response.json({ revalidated: true, at: new Date().toISOString() });
}

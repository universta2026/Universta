// Leaves preview mode: /api/draft/disable?redirect=/
import { draftMode } from "next/headers";
import { redirect } from "next/navigation";

export async function GET(request: Request) {
  const to = new URL(request.url).searchParams.get("redirect") || "/";
  (await draftMode()).disable();
  redirect(to.startsWith("/") && !to.startsWith("//") && !to.includes("\\") ? to : "/");
}

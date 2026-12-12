// Applies the redirects of the CMS (table `redirects`, edited in Directus; created automatically when a slug changes).
// The list comes from FastAPI GET /redirects and is kept in memory for 30 seconds. If the API is slow or down the site just
// keeps working without redirects: this never blocks a page.
import { NextResponse, type NextRequest } from "next/server";

const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000/api";
const HEADERS: Record<string, string> = API_URL.includes("ngrok") ? { "ngrok-skip-browser-warning": "true" } : {};
const TTL_MS = 30_000;
const FAILED_TTL_MS = 10_000;

type Rule = { from_path: string; to_path: string; permanent: boolean; match_children: boolean };
type Loaded = { at: number; ttl: number; exact: Map<string, Rule>; prefixes: Rule[] };
let loaded: Loaded | null = null;

const clean = (p: string) => (p.length > 1 ? p.replace(/\/+$/, "") : p);

async function rules(): Promise<Loaded> {
  if (loaded && Date.now() - loaded.at < loaded.ttl) return loaded;
  try {
    const res = await fetch(`${API_URL}/redirects`, { headers: HEADERS, cache: "no-store", signal: AbortSignal.timeout(1500) });
    if (!res.ok) throw new Error(String(res.status));
    const list = (await res.json()) as Rule[];
    loaded = {
      at: Date.now(),
      ttl: TTL_MS,
      exact: new Map(list.map((r) => [clean(r.from_path), r])),
      // longest prefix first: /subjects/old-engineering/x wins over /subjects/old
      prefixes: list.filter((r) => r.match_children).sort((a, b) => b.from_path.length - a.from_path.length),
    };
  } catch {
    // keep serving the last good list; try again soon
    loaded = { at: Date.now(), ttl: FAILED_TTL_MS, exact: loaded?.exact ?? new Map(), prefixes: loaded?.prefixes ?? [] };
  }
  return loaded;
}

export async function middleware(request: NextRequest) {
  const path = clean(request.nextUrl.pathname);
  const { exact, prefixes } = await rules();

  let rule = exact.get(path);
  let target = rule?.to_path;
  if (!rule) {
    const hit = prefixes.find((r) => path.startsWith(clean(r.from_path) + "/"));
    if (hit) {
      rule = hit;
      target = clean(hit.to_path) + path.slice(clean(hit.from_path).length);
    }
  }
  if (!rule || !target) return NextResponse.next();

  const url = target.startsWith("/") ? new URL(target, request.url) : new URL(target);
  if (target.startsWith("/")) url.search = request.nextUrl.search; // keep ?from=... and other query strings
  if (url.origin === request.nextUrl.origin && clean(url.pathname) === path) return NextResponse.next(); // never loop
  return NextResponse.redirect(url, rule.permanent ? 308 : 307);
}

// Pages only: not the API routes, Next.js internals or files with an extension (images, fonts, ...)
// ([.] is a literal dot: no backslash needed, and a "\." inside a JS string would silently turn into any character)
export const config = { matcher: ["/((?!api|_next|.*[.].*).*)"] };

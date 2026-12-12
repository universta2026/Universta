// Where an editor can see the page exactly as a visitor sees it (published content, no preview bar).
//
// Preview mode is a cookie, and a browser keeps cookies per host name. The same site under ANOTHER host name therefore has no
// preview cookie and shows only what is published. Production: set NEXT_PUBLIC_LIVE_SITE_URL to such a name (for example
// https://live.example.com, pointing to the same website). Development: localhost and 127.0.0.1 are two host names for one server.
// Pure function (no browser objects) so it can be tested on its own.
export function liveUrl(
  where: { protocol: string; hostname: string; port: string; pathname: string; search: string },
  configured?: string,
): string | null {
  const path = `${where.pathname}${where.search}`;
  if (configured && configured.trim()) return configured.trim().replace(/\/+$/, "") + path;
  const other = where.hostname === "localhost" ? "127.0.0.1" : where.hostname === "127.0.0.1" ? "localhost" : null;
  if (!other) return null; // a real domain without a configured live address: better no button than one that shows drafts
  return `${where.protocol}//${other}${where.port ? `:${where.port}` : ""}${path}`;
}

// Outbound links: tag every link that leaves the site with utm_source=universta, so the destination's analytics can
// tell the visit came from Universta. Only http(s) links are changed; paths, #anchors, mailto: and tel: are returned as they are.
// An existing utm_source on the link is kept, and so is the rest of its query string and #fragment.
export const UTM_SOURCE = "universta";

export function withUtm(url: string): string;
export function withUtm(url: string | null | undefined): string | undefined;
export function withUtm(url: string | null | undefined): string | undefined {
  if (!url) return undefined;
  if (!/^https?:\/\//i.test(url.trim())) return url;
  try {
    const u = new URL(url.trim());
    if (!u.searchParams.has("utm_source")) u.searchParams.set("utm_source", UTM_SOURCE);
    return u.toString();
  } catch {
    return url;
  }
}

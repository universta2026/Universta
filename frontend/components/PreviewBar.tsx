"use client";
// The bar at the bottom left of the site while an editor previews it (inside the Directus Visual Editor).
// "View live site" opens the SAME page in a new tab, exactly as visitors see it: published content only, no preview bar, so
// an editor can compare after saving a change without typing an address (see lib/live-url.ts for how that is possible).
import { useEffect, useState } from "react";
import { usePathname } from "next/navigation";
import { liveUrl } from "@/lib/live-url";

export default function PreviewBar() {
  const pathname = usePathname(); // changes on every client-side navigation inside the editor
  const [href, setHref] = useState<string | null>(null);

  useEffect(() => {
    const { protocol, hostname, port, pathname: path, search } = window.location;
    setHref(liveUrl({ protocol, hostname, port, pathname: path, search }, process.env.NEXT_PUBLIC_LIVE_SITE_URL));
  }, [pathname]);

  const link: React.CSSProperties = { color: "#78350F", textDecoration: "underline" };
  return (
    <div
      style={{
        position: "fixed", left: 12, bottom: 12, zIndex: 2147483000, display: "flex", gap: 12, alignItems: "center",
        background: "#FDE68A", color: "#78350F", border: "1px solid #F59E0B", borderRadius: 8, padding: "6px 12px",
        font: "600 12px/1.2 var(--font-inter), system-ui, sans-serif", boxShadow: "0 2px 8px rgba(0,0,0,.15)",
      }}
    >
      <span>Preview: drafts and items waiting for review are visible</span>
      {href && (
        <a
          href={href}
          target="_blank"
          rel="noopener noreferrer"
          title="Opens this page in a new tab exactly as visitors see it: published content only"
          style={{ background: "#033EFF", color: "#fff", borderRadius: 6, padding: "4px 10px", textDecoration: "none" }}
        >
          View live site ↗
        </a>
      )}
      {/* a plain link on purpose: it must reach the route handler, not the client router */}
      <a href="/api/draft/disable?redirect=/" style={link}>Exit</a>
    </div>
  );
}

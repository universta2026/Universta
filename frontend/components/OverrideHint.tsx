"use client";
// Shown only to editors, i.e. when the site is open inside the Directus Visual Editor (an iframe). Visitors never see it.
// Text built from templates has no database row, so it cannot be clicked: this strip says so and links to where an
// editor writes the real facts for this home country -> destination (international_student in Directus).
import { useEffect, useState } from "react";

const DIRECTUS_URL = process.env.NEXT_PUBLIC_DIRECTUS_URL ?? "http://localhost:8055";

export default function OverrideHint({ destination, home, subject, overridden, reviewed }: { destination: string; home: string; subject: string; overridden: boolean; reviewed: boolean }) {
  const [inEditor, setInEditor] = useState(false);
  useEffect(() => setInEditor(window.self !== window.top), []);
  if (!inEditor) return null;
  return (
    <div style={{ background: "#fff8e1", borderBottom: "1px solid #f0d98a", padding: "10px 16px", fontSize: 14 }}>
      <strong>Editing: {destination} ← {home} · {subject}.</strong>{" "}
      {overridden
        ? `Blocks written by an editor are clickable${reviewed ? "" : " (not marked as reviewed yet)"}. Other text is built automatically from the ${destination} content and templates, so it has no row to click.`
        : `All text on this page is built automatically from the ${destination} content and templates, so nothing here is clickable yet.`}{" "}
      To write real facts for {home} → {destination}:{" "}
      <a href={`${DIRECTUS_URL}/admin/content/international_student/+`} target="_top" style={{ textDecoration: "underline" }}>
        add an item in Directus
      </a>{" "}
      (pick {destination} as destination and {home} as home country; leave subject empty to apply to every subject).
    </div>
  );
}

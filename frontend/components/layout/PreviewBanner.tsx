// Shown only while an editor previews unpublished content (draft mode). Visitors never see it.
import { draftMode } from "next/headers";
import PreviewBar from "@/components/layout/PreviewBar";

export default async function PreviewBanner() {
  if (!(await draftMode()).isEnabled) return null;
  return <PreviewBar />;
}

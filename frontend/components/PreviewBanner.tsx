// Shown only while an editor previews unpublished content (draft mode). Visitors never see it.
import { draftMode } from "next/headers";
import PreviewBar from "@/components/PreviewBar";

export default async function PreviewBanner() {
  if (!(await draftMode()).isEnabled) return null;
  return <PreviewBar />;
}

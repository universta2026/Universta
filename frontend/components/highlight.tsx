import type { ReactNode } from "react";

// "Start with what you {love} to learn" -> the word in { } gets the blue highlight block.
export function withHighlight(text: string): ReactNode {
  return text.split(/\{([^{}]+)\}/g).map((part, i) =>
    i % 2 === 1 ? (
      <span key={i} className="hl">
        {part}
      </span>
    ) : (
      part
    ),
  );
}

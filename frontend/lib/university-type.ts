// The dataset marks unknown university types as "Not specified" / "Not specific" / "N/A". Show a type only when it has a real value.
export function realType(v: string | null | undefined): string | null {
  const t = v?.trim();
  if (!t || /^(not\s+specifi\w*|unspecified|unknown|n\/?a|-)$/i.test(t)) return null;
  return t;
}

"use client";

// Flag SVGs live in public/flags/svg/<2-letter code>.svg. Hidden when the country has no code or the file is missing.
export function Flag({ code, w = 28, h = 20 }: { code?: string | null; w?: number; h?: number }) {
  const c = code?.trim().toLowerCase();
  if (!c || c.length !== 2) return null;
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img
      src={`/flags/svg/${c}.svg`}
      alt=""
      width={w}
      height={h}
      loading="lazy"
      style={{ width: w, height: h, objectFit: "cover", borderRadius: w > 28 ? 6 : 3, flexShrink: 0, boxShadow: "0 0 0 1px rgba(0,0,0,.12)" }}
      onError={(e) => {
        e.currentTarget.style.display = "none";
      }}
    />
  );
}

// Flag + name on one line, for a country given only by name (see lib/flags.ts) or by code.
export function FlagName({ name, code, w = 24, h = 17 }: { name: string; code?: string | null; w?: number; h?: number }) {
  return (
    <span className="row" style={{ gap: 10, display: "inline-flex", alignItems: "center", minWidth: 0 }}>
      <Flag code={code} w={w} h={h} />
      <span>{name}</span>
    </span>
  );
}

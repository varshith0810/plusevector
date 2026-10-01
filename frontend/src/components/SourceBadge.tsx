import { PLATFORM_META } from "../lib/format";
import type { Platform } from "../lib/types";

export function SourceBadge({ platform, small = false }: { platform: Platform; small?: boolean }) {
  const meta = PLATFORM_META[platform];
  return (
    <span
      className={`inline-flex items-center rounded-sm border border-line2 font-mono tracking-[0.1em] ${meta.badgeClass} ${
        small ? "px-1.5 py-0.5 text-[9px]" : "px-2 py-0.5 text-[10px]"
      }`}
    >
      {meta.label.toUpperCase()}
    </span>
  );
}

export function SourceFilterPills({
  active,
  onChange,
}: {
  active: Platform | null;
  onChange: (platform: Platform | null) => void;
}) {
  const options: Array<{ value: Platform | null; label: string }> = [
    { value: null, label: "All Sources" },
    ...(["arxiv", "github", "huggingface", "reddit", "x"] as Platform[]).map((p) => ({
      value: p,
      label: PLATFORM_META[p].label,
    })),
  ];
  return (
    <div role="group" aria-label="Filter by source" className="flex flex-wrap gap-2">
      {options.map(({ value, label }) => {
        const selected = active === value;
        return (
          <button
            key={label}
            type="button"
            data-testid={`source-filter-${value ?? "all"}`}
            aria-pressed={selected}
            onClick={() => onChange(value)}
            className={`rounded-sm border px-2.5 py-1 font-mono text-[10px] tracking-[0.14em] transition-colors ${
              selected
                ? "border-accent/70 bg-[#062C22] text-accent"
                : "border-line2 bg-panel text-ink-dim hover:border-line2 hover:text-ink"
            }`}
          >
            {label.toUpperCase()}
          </button>
        );
      })}
    </div>
  );
}

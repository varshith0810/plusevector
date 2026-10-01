import { Link } from "react-router-dom";
import { TrendingUp } from "lucide-react";

import { ScoreSparkline } from "./ScoreHistoryChart";
import { useAccelerating } from "../lib/pipeline-hooks";

/** "Accelerating now" — trends whose combined score rose most across recent runs. */
export default function AcceleratingPanel() {
  const { data, isPending } = useAccelerating();
  const items = data?.items ?? [];

  return (
    <div className="rounded-md border border-line bg-panel p-4" data-testid="accelerating-panel">
      <h2 className="flex items-center gap-2 font-mono text-[10px] tracking-[0.18em] text-ink-dim">
        <TrendingUp size={12} aria-hidden className="text-accent" />
        ACCELERATING NOW
      </h2>

      {isPending ? (
        <div className="mt-3 space-y-2" aria-hidden>
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="h-10 animate-pulse rounded-sm bg-line" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <p className="mt-2 text-xs leading-relaxed text-ink-dim" data-testid="accelerating-empty">
          No trend has gained score yet. Risers appear once trends have been scored across at
          least two pipeline runs.
        </p>
      ) : (
        <ol className="mt-3 space-y-2">
          {items.map((item) => (
            <li key={item.id} data-testid={`accelerating-item-${item.id}`}>
              <Link
                to={`/trends/${item.id}`}
                className="group flex items-center gap-3 rounded-sm border border-line bg-page/60 px-2.5 py-2 transition-colors hover:border-accent/60"
              >
                <div className="min-w-0 flex-1">
                  <p className="truncate font-mono text-[11px] text-ink group-hover:text-accent">
                    {item.title}
                  </p>
                  <p className="font-mono text-[10px] text-ink-dim">
                    {item.previous_combined.toFixed(1)} → {item.combined_score.toFixed(1)} over{" "}
                    {item.delta_window_hours.toFixed(1)}h
                  </p>
                </div>
                <ScoreSparkline points={item.points} width={56} height={20} />
                <span className="shrink-0 rounded-sm bg-[#062C22] px-1.5 py-0.5 font-mono text-[10px] tabular-nums text-accent">
                  +{item.delta_combined.toFixed(1)}
                </span>
              </Link>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}

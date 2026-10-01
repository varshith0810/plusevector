import { useEffect, useState } from "react";
import { usePipelineStatus, useRefreshPipeline } from "../lib/pipeline-hooks";
import { fmtNum } from "../lib/format";
import { RefreshCw } from "lucide-react";

function useClock() {
  const [now, setNow] = useState(() => new Date());
  useEffect(() => {
    const t = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);
  return now;
}

export default function HeaderBar() {
  const now = useClock();
  const { data: status } = usePipelineStatus();
  const refresh = useRefreshPipeline();

  const interval = status?.auto_interval_seconds ?? 600;
  const nextRunAt = status?.next_run_at ? new Date(status.next_run_at).getTime() : null;
  const progress =
    status?.running
      ? 100
      : nextRunAt
        ? Math.min(100, Math.max(0, 100 * (1 - (nextRunAt - now.getTime()) / (interval * 1000))))
        : 0;
  const secondsLeft = nextRunAt ? Math.max(0, Math.floor((nextRunAt - now.getTime()) / 1000)) : null;

  const badgeState = refresh.isPending || status?.running
    ? { label: refresh.isPending ? "DISPATCHING" : "CRAWLING", cls: "border-accent2/60 text-accent2 bg-[#0A1B2A]" }
    : { label: "SYNCED", cls: "border-accent/50 text-accent bg-[#062C22]" };

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-page/90 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-7xl items-center gap-4 px-4 sm:px-6">
        <a href="/" className="flex items-baseline gap-2" data-testid="brand-link">
          <span className="font-heading text-lg font-bold tracking-tight text-ink">
            PULSE<span className="text-accent">VECTOR</span>
          </span>
          <span className="hidden font-mono text-[10px] tracking-[0.18em] text-ink-dim md:inline">
            // EMERGING AI &amp; TECH SIGNALS RADAR
          </span>
        </a>

        <div className="ml-auto flex items-center gap-3 sm:gap-5">
          <div className="hidden items-center gap-3 font-mono text-[11px] text-ink-dim lg:flex">
            <span data-testid="header-clock">{now.toISOString().replace("T", " ").slice(0, 19)} UTC</span>
            <span aria-hidden className="text-line2">|</span>
            <span data-testid="header-counts">{fmtNum(status?.trend_count ?? 0)} trends · {fmtNum(status?.item_count ?? 0)} signals</span>
          </div>

          <span
            data-testid="pipeline-status-badge"
            role="status"
            aria-live="polite"
            className={`flex items-center gap-2 rounded-sm border px-2.5 py-1 font-mono text-[10px] tracking-[0.18em] ${badgeState.cls}`}
          >
            <span
              aria-hidden
              className={`h-1.5 w-1.5 rounded-full bg-current ${badgeState.label === "SYNCED" ? "" : "animate-pulse-live"}`}
            />
            {badgeState.label}
          </span>

          <div className="hidden w-36 sm:block" aria-hidden>
            <div className="h-1 overflow-hidden rounded-full bg-line">
              <div
                className="h-full rounded-full bg-accent2 transition-[width] duration-1000 ease-linear"
                style={{ width: `${progress}%` }}
                data-testid="refresh-progress"
              />
            </div>
            <p className="mt-1 text-right font-mono text-[10px] text-ink-dim">
              {status?.running
                ? "INGESTING…"
                : secondsLeft != null
                  ? `AUTO IN ${Math.floor(secondsLeft / 60)}:${String(secondsLeft % 60).padStart(2, "0")}`
                  : "AUTO EVERY 10M"}
            </p>
          </div>

          <button
            type="button"
            data-testid="btn-refresh-pipeline"
            onClick={() => refresh.mutate()}
            disabled={refresh.isPending || status?.running}
            className="flex items-center gap-2 rounded-sm border border-line2 bg-card px-3 py-1.5 font-mono text-[11px] tracking-[0.14em] text-ink transition-colors hover:border-accent/60 hover:text-accent disabled:cursor-not-allowed disabled:opacity-50"
          >
            <RefreshCw size={13} className={refresh.isPending || status?.running ? "animate-spin" : undefined} aria-hidden />
            REFRESH NOW
          </button>
        </div>
      </div>
    </header>
  );
}

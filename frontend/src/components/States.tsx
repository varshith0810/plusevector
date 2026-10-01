import { RefreshCw } from "lucide-react";

import { useRefreshPipeline } from "../lib/pipeline-hooks";

export function TrendSkeleton() {
  return (
    <div className="animate-pulse rounded-md border border-line bg-panel p-5" aria-hidden>
      <div className="flex gap-3">
        <div className="h-8 w-8 rounded-sm bg-line" />
        <div className="flex-1 space-y-2">
          <div className="h-3 w-40 rounded-sm bg-line" />
          <div className="h-5 w-3/4 rounded-sm bg-line" />
          <div className="h-3 w-full rounded-sm bg-line" />
          <div className="h-3 w-5/6 rounded-sm bg-line" />
        </div>
      </div>
      <div className="mt-4 space-y-1.5">
        <div className="h-1 w-full rounded-full bg-line" />
        <div className="h-1 w-full rounded-full bg-line" />
      </div>
    </div>
  );
}

export function EmptyState({ message }: { message: string }) {
  const refresh = useRefreshPipeline();
  return (
    <div
      data-testid="empty-state"
      role="status"
      className="flex flex-col items-center gap-3 rounded-md border border-dashed border-line2 bg-panel px-6 py-12 text-center"
    >
      <p className="font-heading text-base font-bold text-ink">{message}</p>
      <p className="max-w-md text-sm text-ink-dim">
        The pipeline may still be ingesting public sources. Trends appear here as soon as the first
        run completes — or trigger one now.
      </p>
      <button
        type="button"
        data-testid="empty-state-refresh-button"
        onClick={() => refresh.mutate()}
        disabled={refresh.isPending}
        className="flex items-center gap-2 rounded-sm border border-accent/50 bg-[#062C22] px-3 py-1.5 font-mono text-[11px] tracking-[0.14em] text-accent transition-colors hover:bg-[#0A3D30] disabled:opacity-50"
      >
        <RefreshCw size={13} className={refresh.isPending ? "animate-spin" : undefined} aria-hidden />
        RUN PIPELINE NOW
      </button>
    </div>
  );
}

export function ErrorState({ message }: { message: string }) {
  return (
    <div
      data-testid="error-state"
      role="alert"
      className="rounded-md border border-danger/40 bg-[#2B171A] px-6 py-8 text-center"
    >
      <p className="font-heading text-base font-bold text-danger">Trend data could not be loaded</p>
      <p className="mt-1 text-sm text-ink-mid">{message}</p>
      <p className="mt-3 font-mono text-[10px] tracking-[0.14em] text-ink-dim">
        ALREADY LOADED TREND DATA IS PRESERVED — TRY REFRESHING SHORTLY
      </p>
    </div>
  );
}

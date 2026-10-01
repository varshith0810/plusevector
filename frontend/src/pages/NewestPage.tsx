import { useState } from "react";

import TrendCard from "../components/TrendCard";
import { SourceFilterPills } from "../components/SourceBadge";
import { EmptyState, ErrorState, TrendSkeleton } from "../components/States";
import { useFeed } from "../lib/pipeline-hooks";
import type { Platform } from "../lib/types";

export default function NewestPage() {
  const [source, setSource] = useState<Platform | null>(null);
  const feedQuery = useFeed(source);

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h1 className="font-heading text-xl font-bold tracking-tight text-ink">
          NEWEST SIGNALS <span className="font-mono text-[11px] tracking-[0.18em] text-ink-dim">// NEWLY DETECTED, NEWEST FIRST</span>
        </h1>
        <SourceFilterPills active={source} onChange={setSource} />
      </div>

      {feedQuery.isPending ? (
        <div className="space-y-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <TrendSkeleton key={i} />
          ))}
        </div>
      ) : feedQuery.isError ? (
        <ErrorState message={(feedQuery.error as Error).message} />
      ) : feedQuery.data?.items.length === 0 ? (
        <EmptyState message="No newly detected trends yet" />
      ) : (
        <div
          className="space-y-4"
          aria-live="polite"
          data-testid="newest-signals-feed"
        >
          {feedQuery.data?.items.map((trend) => (
            <TrendCard key={trend.id} trend={trend} showRank={false} />
          ))}
        </div>
      )}
    </div>
  );
}

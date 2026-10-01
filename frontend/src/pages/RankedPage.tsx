import { useState } from "react";
import { Search } from "lucide-react";

import TrendCard from "../components/TrendCard";
import SourceHealth from "../components/SourceHealth";
import AcceleratingPanel from "../components/AcceleratingPanel";
import SubscribeForm from "../components/SubscribeForm";
import { SourceFilterPills } from "../components/SourceBadge";
import { EmptyState, ErrorState, TrendSkeleton } from "../components/States";
import { usePipelineStatus, useTrends } from "../lib/pipeline-hooks";
import type { Platform } from "../lib/types";

export default function RankedPage() {
  const [source, setSource] = useState<Platform | null>(null);
  const [search, setSearch] = useState("");
  const { data: status } = usePipelineStatus();
  const trendsQuery = useTrends(source);

  const trends = (trendsQuery.data?.items ?? []).filter((t) => {
    if (!search.trim()) return true;
    const q = search.toLowerCase();
    return (
      t.title.toLowerCase().includes(q) ||
      t.summary.toLowerCase().includes(q) ||
      t.keywords.some((k) => k.includes(q))
    );
  });

  return (
    <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
      <section aria-label="Ranked trends" className="space-y-4 lg:col-span-8">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <h1 className="font-heading text-xl font-bold tracking-tight text-ink">
            RANKED RADAR <span className="font-mono text-[11px] tracking-[0.18em] text-ink-dim">// EARLINESS + MOMENTUM</span>
          </h1>
          <div className="relative">
            <Search size={13} aria-hidden className="absolute left-2.5 top-1/2 -translate-y-1/2 text-ink-dim" />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Filter trends…"
              aria-label="Filter trends by keyword"
              data-testid="search-trends-input"
              className="w-full rounded-sm border border-line2 bg-panel py-1.5 pl-8 pr-3 font-mono text-xs text-ink placeholder:text-ink-dim focus:border-accent2 focus:outline-none sm:w-56"
            />
          </div>
        </div>

        <SourceFilterPills active={source} onChange={setSource} />

        {trendsQuery.isPending ? (
          <div className="space-y-4">
            {Array.from({ length: 4 }).map((_, i) => (
              <TrendSkeleton key={i} />
            ))}
          </div>
        ) : trendsQuery.isError ? (
          <ErrorState message={(trendsQuery.error as Error).message} />
        ) : trends.length === 0 ? (
          <EmptyState message={search ? "No trends match your filter" : "No trends detected yet"} />
        ) : (
          <div className="space-y-4" aria-live="polite" data-testid="ranked-trends-list">
            {trends.map((trend, i) => (
              <TrendCard key={trend.id} trend={trend} rank={(i + 1)} />
            ))}
          </div>
        )}
      </section>

      <aside aria-label="Pipeline telemetry" className="space-y-4 lg:col-span-4">
        <AcceleratingPanel />

        <SubscribeForm />

        <div className="rounded-md border border-line bg-panel p-4">
          <h2 className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">SOURCE HEALTH</h2>
          <p className="mt-1 text-xs text-ink-dim">
            Live ingestion status per public source. A failed source never fabricates trend data.
          </p>
          <div className="mt-3">
            <SourceHealth sources={status?.sources ?? []} />
          </div>
        </div>

        <div className="rounded-md border border-line bg-panel p-4" data-testid="rank-formula-card">
          <h2 className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">RANKING FORMULA</h2>
          <p className="mt-2 font-mono text-[11px] leading-relaxed text-ink-mid">
            COMBINED = 0.45·EARLINESS + 0.55·MOMENTUM
          </p>
          <p className="mt-2 text-xs leading-relaxed text-ink-dim">
            Earliness rewards topics whose oldest supporting item is hours old (24h half-life);
            momentum rewards engagement and mention velocity across sources. Deterministic — the
            same input data always yields the same order.{" "}
            <a href="/model" className="text-accent2 hover:text-accent">
              Full scoring model →
            </a>
          </p>
        </div>
      </aside>
    </div>
  );
}

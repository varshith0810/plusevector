import { usePipelineStatus, useRefreshPipeline } from "../lib/pipeline-hooks";
import SourceHealth from "../components/SourceHealth";
import { fmtDateTime, fmtNum } from "../lib/format";
import { RefreshCw, Timer } from "lucide-react";

export default function PipelinePage() {
  const statusQuery = usePipelineStatus();
  const refresh = useRefreshPipeline();
  const status = statusQuery.data;

  return (
    <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
      <section aria-label="Pipeline control" className="space-y-4 lg:col-span-8">
        <h1 className="font-heading text-xl font-bold tracking-tight text-ink">
          PIPELINE &amp; SOURCES <span className="font-mono text-[11px] tracking-[0.18em] text-ink-dim">// INGESTION CONSOLE</span>
        </h1>

        <div className="rounded-md border border-line bg-panel p-5" data-testid="pipeline-controller">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">PIPELINE STATE</p>
              <p className="mt-1 font-heading text-2xl font-bold text-ink" data-testid="pipeline-state">
                {status?.running ? "INGESTING" : status ? "IDLE" : "—"}
                {status?.running && <span className="animate-blink text-accent2">_</span>}
              </p>
              <p className="mt-1 font-mono text-[11px] text-ink-dim">
                LAST RUN {fmtDateTime(status?.last_run_at)} · {fmtNum(status?.trend_count ?? 0)} TRENDS ·{" "}
                {fmtNum(status?.item_count ?? 0)} RAW SIGNALS
              </p>
            </div>
            <button
              type="button"
              data-testid="btn-refresh-pipeline-console"
              onClick={() => refresh.mutate()}
              disabled={refresh.isPending || status?.running}
              className="flex items-center gap-2 rounded-sm border border-accent/50 bg-[#062C22] px-4 py-2 font-mono text-xs tracking-[0.14em] text-accent transition-colors hover:bg-[#0A3D30] disabled:cursor-not-allowed disabled:opacity-50"
            >
              <RefreshCw size={14} className={refresh.isPending || status?.running ? "animate-spin" : undefined} aria-hidden />
              {status?.running ? "PIPELINE RUNNING…" : "REFRESH NOW"}
            </button>
          </div>

          <div className="mt-4 flex items-center gap-2 rounded-sm border border-line2 bg-page/60 px-3 py-2 font-mono text-[10px] text-ink-mid">
            <Timer size={12} aria-hidden className="shrink-0 text-accent2" />
            <span>
              AUTO-REFRESH EVERY {Math.round((status?.auto_interval_seconds ?? 600) / 60)} MINUTES ·
              NEXT RUN {fmtDateTime(status?.next_run_at)} — ALL SOURCES INGESTED, CLUSTERED, SCORED
              AND ENRICHED AUTOMATICALLY.
            </span>
          </div>
        </div>

        <div className="rounded-md border border-line bg-panel p-4">
          <h2 className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">RUN LOG</h2>
          <pre
            data-testid="pipeline-log"
            className="mt-3 max-h-72 overflow-auto whitespace-pre-wrap rounded-sm border border-line bg-page/80 p-3 font-mono text-[11px] leading-relaxed text-ink-mid"
          >
            {(status?.last_log ?? []).join("\n") || "No run recorded yet."}
          </pre>
        </div>

        <div className="rounded-md border border-line bg-panel p-4" data-testid="scoring-formula-card">
          <h2 className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">SCORING FORMULA (V1)</h2>
          <div className="mt-2 space-y-1.5 font-mono text-[11px] leading-relaxed text-ink-mid">
            <p>EARLINESS = 100 · e^(−ln2 · oldest_item_age_h / 24) — 24h half-life</p>
            <p>ENGAGEMENT = min(100, 20 · log10(1 + total_engagement))</p>
            <p>VELOCITY = min(100, 50 · log10(1 + mentions_24h × source_diversity))</p>
            <p>MOMENTUM = 0.6 · ENGAGEMENT + 0.4 · VELOCITY</p>
            <p className="text-accent">COMBINED = 0.45 · EARLINESS + 0.55 · MOMENTUM</p>
          </div>
        </div>
      </section>

      <aside aria-label="Source health" className="lg:col-span-4">
        <div className="rounded-md border border-line bg-panel p-4">
          <h2 className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">SOURCE HEALTH MATRIX</h2>
          <p className="mt-1 text-xs text-ink-dim">
            Public, key-free APIs where possible. A source that fails is reported honestly and never
            becomes fabricated trend evidence.
          </p>
          <div className="mt-3">
            <SourceHealth sources={status?.sources ?? []} detailed />
          </div>
        </div>
      </aside>
    </div>
  );
}

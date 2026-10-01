import { CheckCircle2, XCircle, MinusCircle } from "lucide-react";

import { fmtDateTime, fmtNum, timeAgo } from "../lib/format";
import type { SourceStatus } from "../lib/types";

/** Per-source ingestion health matrix — reused on the ranked sidebar and the
 * pipeline console (single implementation, two densities). */
export default function SourceHealth({
  sources,
  detailed = false,
}: {
  sources: SourceStatus[];
  detailed?: boolean;
}) {
  return (
    <div className="space-y-2" data-testid="source-health">
      {sources.map((s) => (
        <div
          key={s.platform}
          data-testid={`source-health-${s.platform}`}
          className="rounded-sm border border-line bg-panel px-3 py-2.5"
        >
          <div className="flex items-center justify-between gap-2">
            <span className="font-mono text-[11px] tracking-[0.14em] text-ink">{s.label.toUpperCase()}</span>
            {s.ok ? (
              <span className="flex items-center gap-1.5 font-mono text-[10px] text-success">
                <CheckCircle2 size={12} aria-hidden /> ONLINE
              </span>
            ) : s.configured ? (
              <span className="flex items-center gap-1.5 font-mono text-[10px] text-danger">
                <XCircle size={12} aria-hidden /> ERROR
              </span>
            ) : (
              <span className="flex items-center gap-1.5 font-mono text-[10px] text-warning">
                <MinusCircle size={12} aria-hidden /> UNCONFIGURED
              </span>
            )}
          </div>
          <div className="mt-1 flex items-center justify-between font-mono text-[10px] text-ink-dim">
            <span>{fmtNum(s.items_ingested)} ITEMS</span>
            <span>{s.last_ingested_at ? timeAgo(s.last_ingested_at) : "NEVER"}</span>
          </div>
          {detailed && (
            <dl className="mt-2 space-y-1 border-t border-line pt-2 font-mono text-[10px]">
              {s.error && (
                <div className="flex gap-2">
                  <dt className="shrink-0 text-danger">ERROR</dt>
                  <dd className="text-ink-mid">{s.error}</dd>
                </div>
              )}
              <div className="flex gap-2">
                <dt className="shrink-0 text-ink-dim">LAST INGEST</dt>
                <dd className="text-ink-mid">{fmtDateTime(s.last_ingested_at)}</dd>
              </div>
              {!s.configured && (
                <div className="flex gap-2">
                  <dt className="shrink-0 text-warning">HINT</dt>
                  <dd className="text-ink-mid">
                    X ingestion needs an API token — set X_BEARER_TOKEN in the backend env to enable it.
                  </dd>
                </div>
              )}
            </dl>
          )}
        </div>
      ))}
    </div>
  );
}

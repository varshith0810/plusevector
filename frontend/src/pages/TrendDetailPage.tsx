import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { motion } from "motion/react";
import { ArrowLeft, Check, Copy } from "lucide-react";
import { toast } from "sonner";

import ScoreBars from "../components/ScoreBars";
import ScoreHistoryChart from "../components/ScoreHistoryChart";
import { SourceBadge } from "../components/SourceBadge";
import { ErrorState, TrendSkeleton } from "../components/States";
import { apiGet } from "../lib/api";
import { useTrendHistory } from "../lib/pipeline-hooks";
import { engagementLabel, fmtDateTime, fmtNum, timeAgo } from "../lib/format";
import type { Trend } from "../lib/types";

export default function TrendDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [copied, setCopied] = useState(false);
  const query = useQuery({
    queryKey: ["trend", id],
    queryFn: () => apiGet<Trend>(`/trends/${id}`),
    retry: false,
  });
  const history = useTrendHistory(id);

  if (query.isPending) return <TrendSkeleton />;
  if (query.isError || !query.data)
    return (
      <div className="space-y-4">
        <BackLink />
        <ErrorState message={`This trend dossier could not be retrieved (${(query.error as Error)?.message ?? "not found"}).`} />
      </div>
    );

  const trend = query.data;

  const copyMarkdown = async () => {
    const md = [
      `# ${trend.title}`,
      "",
      `**Category:** ${trend.category}`,
      `**Score:** ${trend.combined_score} (earliness ${trend.earliness_score} / momentum ${trend.momentum_score})`,
      "",
      trend.summary,
      "",
      `## Why it's trending`,
      trend.why_trending,
      "",
      "## Sources",
      ...trend.sources.map((s) => `- [${s.platform}] ${s.title} — ${s.url}`),
    ].join("\n");
    await navigator.clipboard.writeText(md);
    setCopied(true);
    toast.success("Markdown summary copied");
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="space-y-6"
      data-testid="trend-detail-view"
    >
      <div className="flex items-center justify-between gap-3">
        <Link
          to="/"
          data-testid="back-to-ranked-link"
          className="flex items-center gap-1.5 font-mono text-[11px] tracking-[0.14em] text-ink-dim hover:text-accent"
        >
          <ArrowLeft size={13} aria-hidden /> BACK TO RANKED RADAR
        </Link>
        <button
          type="button"
          data-testid="copy-markdown-button"
          onClick={copyMarkdown}
          className="flex items-center gap-2 rounded-sm border border-line2 bg-panel px-3 py-1.5 font-mono text-[10px] tracking-[0.14em] text-ink-mid transition-colors hover:border-accent/60 hover:text-accent"
        >
          {copied ? <Check size={12} aria-hidden /> : <Copy size={12} aria-hidden />}
          {copied ? "COPIED" : "COPY MARKDOWN"}
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <aside className="space-y-4 lg:col-span-4">
          <div className="rounded-md border border-line bg-panel p-5">
            <p className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">TELEMETRY</p>
            <div className="mt-3">
              <ScoreBars
                earliness={trend.earliness_score}
                momentum={trend.momentum_score}
                combined={trend.combined_score}
                large
              />
            </div>
            <dl className="mt-4 space-y-2 border-t border-line pt-3 font-mono text-[10px]">
              {[
                ["FIRST DETECTED", fmtDateTime(trend.first_detected_at)],
                ["LAST SEEN", fmtDateTime(trend.last_seen_at)],
                ["LATEST ITEM", fmtDateTime(trend.latest_item_at)],
                ["SIGNALS", `${fmtNum(trend.mention_count)} (${timeAgo(trend.first_detected_at)} on radar)`],
                ["TOTAL ENGAGEMENT", fmtNum(trend.total_engagement)],
              ].map(([k, v]) => (
                <div key={k} className="flex justify-between gap-3">
                  <dt className="text-ink-dim">{k}</dt>
                  <dd className="text-right text-ink-mid">{v}</dd>
                </div>
              ))}
            </dl>
          </div>

          {trend.keywords.length > 0 && (
            <div className="rounded-md border border-line bg-panel p-5">
              <p className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">CLUSTER KEYWORDS</p>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {trend.keywords.map((k) => (
                  <span
                    key={k}
                    className="rounded-sm border border-line2 bg-[#1E2738] px-2 py-0.5 font-mono text-[10px] text-ink-mid"
                  >
                    {k}
                  </span>
                ))}
              </div>
            </div>
          )}
        </aside>

        <div className="space-y-5 lg:col-span-8">
          <header>
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-sm border border-line2 bg-[#1E2738] px-2 py-0.5 font-mono text-[9px] tracking-[0.14em] text-ink-mid">
                {trend.category.toUpperCase()}
              </span>
              {trend.source_platforms.map((p) => (
                <SourceBadge key={p} platform={p} small />
              ))}
            </div>
            <h1 className="mt-3 font-heading text-2xl font-bold leading-tight tracking-tight text-ink sm:text-3xl">
              {trend.title}
            </h1>
            <p className="mt-3 text-base leading-relaxed text-ink-mid">{trend.summary}</p>
          </header>

          <section
            data-testid="why-trending-content"
            className="rounded-md border-l-2 border-accent/70 bg-panel p-5"
            aria-labelledby="why-h"
          >
            <h2 id="why-h" className="font-mono text-[10px] tracking-[0.18em] text-accent">
              WHY IT&apos;S TRENDING
            </h2>
            <p className="mt-2 text-[15px] leading-relaxed text-ink">{trend.why_trending}</p>
          </section>

          <section aria-labelledby="history-h" className="rounded-md border border-line bg-panel p-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 id="history-h" className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">
                SCORE HISTORY — HOW THIS TREND IS MOVING
              </h2>
              {history.data && history.data.points.length > 1 && (
                <span
                  data-testid="history-delta"
                  className={`rounded-sm px-2 py-0.5 font-mono text-[10px] tabular-nums ${
                    history.data.delta_combined >= 0
                      ? "bg-[#062C22] text-accent"
                      : "bg-[#2B171A] text-danger"
                  }`}
                >
                  {history.data.delta_combined >= 0 ? "+" : ""}
                  {history.data.delta_combined.toFixed(1)} over{" "}
                  {history.data.delta_window_hours.toFixed(1)}h
                </span>
              )}
            </div>
            <div className="mt-3">
              {history.isPending ? (
                <div className="h-40 animate-pulse rounded-sm bg-line" aria-hidden />
              ) : (
                <ScoreHistoryChart points={history.data?.points ?? []} />
              )}
            </div>
          </section>

          <section aria-labelledby="sources-h" className="rounded-md border border-line bg-panel p-5">
            <h2 id="sources-h" className="font-mono text-[10px] tracking-[0.18em] text-ink-dim">
              SOURCE EVIDENCE — {trend.sources.length} LINKED ITEMS
            </h2>
            <ul className="mt-3 space-y-3">
              {trend.sources.map((s) => (
                <li key={s.external_id} className="rounded-sm border border-line bg-page/60 p-3">
                  <div className="flex items-center gap-2">
                    <SourceBadge platform={s.platform} small />
                    {s.author && <span className="font-mono text-[10px] text-ink-dim">{s.author}</span>}
                    {s.engagement > 0 && (
                      <span className="ml-auto font-mono text-[10px] tabular-nums text-ink-mid">
                        {fmtNum(s.engagement)} {engagementLabel(s.platform)}
                      </span>
                    )}
                  </div>
                  <a
                    href={s.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    data-testid={`source-link-${s.platform}`}
                    className="mt-1.5 block text-sm font-medium leading-snug text-accent2 hover:text-accent"
                  >
                    {s.title}
                  </a>
                  {s.snippet && <p className="mt-1 line-clamp-2 text-xs leading-relaxed text-ink-dim">{s.snippet}</p>}
                  <p className="mt-1 font-mono text-[10px] text-ink-dim">
                    {fmtDateTime(s.published_at)} · {timeAgo(s.published_at)}
                  </p>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>
    </motion.div>
  );
}

function BackLink() {
  return (
    <Link
      to="/"
      className="flex items-center gap-1.5 font-mono text-[11px] tracking-[0.14em] text-ink-dim hover:text-accent"
    >
      <ArrowLeft size={13} aria-hidden /> BACK TO RANKED RADAR
    </Link>
  );
}

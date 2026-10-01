import { motion } from "motion/react";
import { Link } from "react-router-dom";
import { ChevronRight, ExternalLink } from "lucide-react";

import ScoreBars from "./ScoreBars";
import { SourceBadge } from "./SourceBadge";
import { fmtNum, timeAgo } from "../lib/format";
import type { Trend } from "../lib/types";

export default function TrendCard({
  trend,
  rank,
  showRank = true,
}: {
  trend: Trend;
  rank?: number;
  showRank?: boolean;
}) {
  return (
    <motion.article
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      data-testid={`trend-card-${trend.id}`}
      className="group flex flex-col justify-between rounded-md border border-line bg-panel p-5 transition-colors duration-200 [transition-timing-function:cubic-bezier(0.16,1,0.3,1)] hover:border-accent/60 hover:bg-card"
    >
      <div>
        <div className="flex items-start gap-3">
          {showRank && rank != null && (
            <span className="mt-0.5 font-heading text-2xl font-bold tabular-nums text-line2 group-hover:text-accent/70">
              {String(rank).padStart(2, "0")}
            </span>
          )}
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-sm border border-line2 bg-[#1E2738] px-2 py-0.5 font-mono text-[9px] tracking-[0.14em] text-ink-mid">
                {trend.category.toUpperCase()}
              </span>
              {trend.source_platforms.map((p) => (
                <SourceBadge key={p} platform={p} small />
              ))}
            </div>
            <h3 className="mt-2 font-heading text-base font-bold leading-snug tracking-tight text-ink sm:text-lg">
              <Link
                to={`/trends/${trend.id}`}
                data-testid={`trend-card-title-link-${trend.id}`}
                className="hover:text-accent focus-visible:text-accent focus-visible:outline-none"
              >
                {trend.title}
              </Link>
            </h3>
          </div>
          <ChevronRight
            size={18}
            aria-hidden
            className="mt-1 shrink-0 text-line2 transition-colors group-hover:text-accent"
          />
        </div>

        <p className="mt-3 text-sm leading-relaxed text-ink-mid">{trend.summary}</p>

        <div
          data-testid="why-trending-content"
          className="mt-3 rounded-sm border-l-2 border-accent/70 bg-page/60 py-2 pl-3 pr-2"
        >
          <p className="font-mono text-[9px] tracking-[0.18em] text-accent">WHY IT&apos;S TRENDING</p>
          <p className="mt-1 line-clamp-3 text-[13px] leading-relaxed text-ink-dim">{trend.why_trending}</p>
        </div>
      </div>

      <div className="mt-4">
        <ScoreBars
          earliness={trend.earliness_score}
          momentum={trend.momentum_score}
          combined={trend.combined_score}
        />
        <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-line pt-3 font-mono text-[10px] text-ink-dim">
          <span>
            {fmtNum(trend.mention_count)} SIGNALS · {fmtNum(trend.total_engagement)} ENGAGEMENT ·
            DETECTED {timeAgo(trend.first_detected_at).toUpperCase()}
          </span>
          <Link
            to={`/trends/${trend.id}`}
            data-testid={`trend-card-open-${trend.id}`}
            className="flex items-center gap-1 font-mono text-[10px] tracking-[0.14em] text-accent2 hover:text-accent"
          >
            {trend.sources.length} SOURCES <ExternalLink size={11} aria-hidden />
          </Link>
        </div>
      </div>
    </motion.article>
  );
}

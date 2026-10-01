import type { ScorePoint } from "../lib/types";

/** Hand-rolled SVG line chart — no charting dependency needed for a score series. */

type SeriesKey = "combined_score" | "earliness_score" | "momentum_score";

const SERIES: Array<{ key: SeriesKey; label: string; color: string }> = [
  { key: "combined_score", label: "COMBINED", color: "#00E599" },
  { key: "earliness_score", label: "EARLINESS", color: "#34D399" },
  { key: "momentum_score", label: "MOMENTUM", color: "#A78BFA" },
];

function buildPath(points: ScorePoint[], key: SeriesKey, w: number, h: number, pad: number): string {
  if (points.length === 0) return "";
  const innerW = w - pad * 2;
  const innerH = h - pad * 2;
  const step = points.length > 1 ? innerW / (points.length - 1) : 0;
  return points
    .map((p, i) => {
      const x = pad + i * step;
      const y = pad + innerH - (Math.min(100, Math.max(0, p[key])) / 100) * innerH;
      return `${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
}

/** Compact inline sparkline of the combined score — used on trend cards. */
export function ScoreSparkline({ points, width = 92, height = 26 }: { points: ScorePoint[]; width?: number; height?: number }) {
  if (points.length < 2) return null;
  const path = buildPath(points, "combined_score", width, height, 2);
  const rising = points[points.length - 1].combined_score >= points[0].combined_score;
  const color = rising ? "#00E599" : "#F87171";
  return (
    <svg
      width={width}
      height={height}
      viewBox={`0 0 ${width} ${height}`}
      role="img"
      aria-label={`Combined score trend over the last ${points.length} runs`}
      data-testid="score-sparkline"
      className="overflow-visible"
    >
      <path d={path} fill="none" stroke={color} strokeWidth="1.5" strokeLinejoin="round" strokeLinecap="round" />
    </svg>
  );
}

/** Full multi-series chart with axis labels — used on the trend detail dossier. */
export default function ScoreHistoryChart({ points }: { points: ScorePoint[] }) {
  const width = 640;
  const height = 200;
  const pad = 10;

  if (points.length < 2) {
    return (
      <p data-testid="history-insufficient" className="text-xs leading-relaxed text-ink-dim">
        Not enough history yet — a point is recorded on every pipeline run, so the curve appears
        after this trend has been seen in at least two runs.
      </p>
    );
  }

  const first = new Date(points[0].run_at);
  const last = new Date(points[points.length - 1].run_at);

  return (
    <div data-testid="score-history-chart">
      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="h-auto w-full"
        role="img"
        aria-label={`Score history across ${points.length} pipeline runs`}
        preserveAspectRatio="none"
      >
        {[0, 25, 50, 75, 100].map((tick) => {
          const y = pad + (height - pad * 2) - (tick / 100) * (height - pad * 2);
          return (
            <g key={tick}>
              <line x1={pad} y1={y} x2={width - pad} y2={y} stroke="#1E293B" strokeWidth="1" />
              <text x={0} y={y - 2} fill="#8A99AD" fontSize="8" fontFamily="monospace">
                {tick}
              </text>
            </g>
          );
        })}
        {SERIES.map(({ key, color }) => (
          <path
            key={key}
            d={buildPath(points, key, width, height, pad)}
            fill="none"
            stroke={color}
            strokeWidth="1.8"
            strokeLinejoin="round"
            strokeLinecap="round"
            vectorEffect="non-scaling-stroke"
          />
        ))}
      </svg>

      <div className="mt-2 flex flex-wrap items-center justify-between gap-3">
        <ul className="flex flex-wrap gap-3">
          {SERIES.map(({ key, label, color }) => (
            <li key={key} className="flex items-center gap-1.5 font-mono text-[10px] text-ink-dim">
              <span aria-hidden className="inline-block h-0.5 w-4 rounded" style={{ background: color }} />
              {label} {points[points.length - 1][key].toFixed(1)}
            </li>
          ))}
        </ul>
        <p className="font-mono text-[10px] text-ink-dim">
          {points.length} RUNS · {first.toISOString().slice(5, 16).replace("T", " ")} →{" "}
          {last.toISOString().slice(5, 16).replace("T", " ")} UTC
        </p>
      </div>
    </div>
  );
}

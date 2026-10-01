import { fmtNum } from "../lib/format";

function scoreTone(value: number): string {
  if (value >= 66) return "bg-accent";
  if (value >= 33) return "bg-accent2";
  return "bg-momentum";
}

function Bar({ label, value, valueClass }: { label: string; value: number; valueClass: string }) {
  return (
    <div className="flex items-center gap-2">
      <span className="w-16 font-mono text-[9px] tracking-[0.14em] text-ink-dim">{label}</span>
      <div className="h-1 flex-1 overflow-hidden rounded-full bg-line">
        <div
          className={`h-full rounded-full ${scoreTone(value)} transition-[width] duration-500`}
          style={{ width: `${Math.min(100, value)}%` }}
        />
      </div>
      <span className={`w-11 text-right font-mono text-[11px] tabular-nums ${valueClass}`}>{value.toFixed(1)}</span>
    </div>
  );
}

export default function ScoreBars({
  earliness,
  momentum,
  combined,
  large = false,
}: {
  earliness: number;
  momentum: number;
  combined: number;
  large?: boolean;
}) {
  return (
    <div className={`space-y-1.5 ${large ? "text-sm" : "text-xs"}`} data-testid="score-bars">
      <Bar label="EARLY" value={earliness} valueClass="text-success" />
      <Bar label="MOMENTUM" value={momentum} valueClass="text-momentum" />
      <div className="flex items-center gap-2">
        <span className="w-16 font-mono text-[9px] tracking-[0.14em] text-ink-dim">COMBINED</span>
        <div className="h-1 flex-1 overflow-hidden rounded-full bg-line" aria-hidden />
        <span className={`w-11 text-right font-mono tabular-nums text-accent ${large ? "text-base font-bold" : "text-xs font-bold"}`}>
          {fmtNum(combined)}
        </span>
      </div>
    </div>
  );
}

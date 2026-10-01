import { useState } from "react";
import { Mail } from "lucide-react";

import { useSubscribe } from "../lib/pipeline-hooks";
import type { Cadence } from "../lib/types";

export default function SubscribeForm() {
  const [email, setEmail] = useState("");
  const [cadence, setCadence] = useState<Cadence>("daily");
  const subscribe = useSubscribe();

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim()) return;
    subscribe.mutate(
      { email: email.trim(), cadence },
      { onSuccess: () => setEmail("") }
    );
  };

  return (
    <div className="rounded-md border border-line bg-panel p-4" data-testid="subscribe-panel">
      <h2 className="flex items-center gap-2 font-mono text-[10px] tracking-[0.18em] text-ink-dim">
        <Mail size={12} aria-hidden className="text-accent2" />
        EMAIL DIGEST
      </h2>
      <p className="mt-1 text-xs leading-relaxed text-ink-dim">
        Get the top trends in your inbox — no account needed. Every email has a one-click
        unsubscribe link.
      </p>

      <form onSubmit={submit} className="mt-3 space-y-2.5" data-testid="subscribe-form">
        <div>
          <label htmlFor="digest-email" className="font-mono text-[10px] tracking-[0.14em] text-ink-dim">
            EMAIL ADDRESS
          </label>
          <input
            id="digest-email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            data-testid="subscribe-email-input"
            className="mt-1 w-full rounded-sm border border-line2 bg-page px-2.5 py-1.5 font-mono text-xs text-ink placeholder:text-ink-dim focus:border-accent2 focus:outline-none"
          />
        </div>

        <fieldset>
          <legend className="font-mono text-[10px] tracking-[0.14em] text-ink-dim">CADENCE</legend>
          <div className="mt-1 flex gap-2" role="group">
            {(["daily", "weekly"] as Cadence[]).map((value) => (
              <button
                key={value}
                type="button"
                aria-pressed={cadence === value}
                data-testid={`subscribe-cadence-${value}`}
                onClick={() => setCadence(value)}
                className={`flex-1 rounded-sm border px-2 py-1.5 font-mono text-[10px] tracking-[0.14em] transition-colors ${
                  cadence === value
                    ? "border-accent/70 bg-[#062C22] text-accent"
                    : "border-line2 bg-page text-ink-dim hover:text-ink"
                }`}
              >
                {value.toUpperCase()}
              </button>
            ))}
          </div>
        </fieldset>

        <button
          type="submit"
          disabled={subscribe.isPending}
          data-testid="subscribe-submit-button"
          className="w-full rounded-sm border border-accent/50 bg-[#062C22] px-3 py-2 font-mono text-[11px] tracking-[0.14em] text-accent transition-colors hover:bg-[#0A3D30] disabled:cursor-not-allowed disabled:opacity-50"
        >
          {subscribe.isPending ? "SUBSCRIBING…" : "SUBSCRIBE"}
        </button>
      </form>

      <p className="mt-2 font-mono text-[9px] leading-relaxed text-ink-dim">
        DAILY SENDS 09:00 IST · WEEKLY SENDS MONDAY 09:00 IST
      </p>
    </div>
  );
}

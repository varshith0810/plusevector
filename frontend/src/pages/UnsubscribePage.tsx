import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { CheckCircle2, XCircle } from "lucide-react";

import { apiGet } from "../lib/api";
import type { UnsubscribeResponse } from "../lib/types";

export default function UnsubscribePage() {
  const [params] = useSearchParams();
  const email = params.get("email") ?? "";
  const token = params.get("token") ?? "";
  const [state, setState] = useState<{ status: "pending" | "ok" | "error"; message: string }>({
    status: "pending",
    message: "Processing your request…",
  });

  useEffect(() => {
    if (!email || !token) {
      setState({ status: "error", message: "This unsubscribe link is incomplete." });
      return;
    }
    apiGet<UnsubscribeResponse>(
      `/unsubscribe?email=${encodeURIComponent(email)}&token=${encodeURIComponent(token)}`
    )
      .then((res) => setState({ status: "ok", message: res.message }))
      .catch((err: Error) =>
        setState({ status: "error", message: err.message.replace(/^\d+\s—\s/, "") })
      );
  }, [email, token]);

  return (
    <div
      className="mx-auto max-w-lg rounded-md border border-line bg-panel p-8 text-center"
      data-testid="unsubscribe-page"
    >
      {state.status === "ok" ? (
        <CheckCircle2 size={28} aria-hidden className="mx-auto text-accent" />
      ) : state.status === "error" ? (
        <XCircle size={28} aria-hidden className="mx-auto text-danger" />
      ) : null}
      <h1 className="mt-3 font-heading text-lg font-bold tracking-tight text-ink">
        EMAIL DIGEST
      </h1>
      <p className="mt-2 text-sm leading-relaxed text-ink-mid" data-testid="unsubscribe-message">
        {state.message}
      </p>
      <Link
        to="/"
        data-testid="unsubscribe-back-link"
        className="mt-5 inline-block rounded-sm border border-line2 bg-card px-3 py-1.5 font-mono text-[11px] tracking-[0.14em] text-ink transition-colors hover:border-accent/60 hover:text-accent"
      >
        BACK TO THE RADAR
      </Link>
    </div>
  );
}

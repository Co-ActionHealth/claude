"use client";

import { useState } from "react";
import { ReportView } from "../components/ReportView";
import type { Report } from "../lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function Page() {
  const [niche, setNiche] = useState("Youth basketball explosiveness");
  const [subs, setSubs] = useState("BasketballTips, Hooping, homegym");
  const [useFixtures, setUseFixtures] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<Report | null>(null);

  async function run() {
    setLoading(true);
    setError(null);
    setReport(null);
    try {
      const res = await fetch(`${API_BASE}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          niche,
          subreddits: subs.split(",").map((s) => s.trim()).filter(Boolean),
          post_limit: 80,
          use_fixtures: useFixtures,
        }),
      });
      if (!res.ok) throw new Error(`API ${res.status}: ${await res.text()}`);
      setReport((await res.json()) as Report);
    } catch (e: any) {
      setError(e?.message ?? "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-6xl px-6 py-10">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <div className="text-[10px] uppercase tracking-[0.22em] text-muted">
            Identity Opportunity Intelligence Engine
          </div>
          <h1 className="mt-1 text-2xl font-semibold text-zinc-100">
            Discover monetisable identity markets.
          </h1>
        </div>
        <div className="font-mono text-xs text-muted">v0.1 · vertical slice</div>
      </div>

      <div className="mb-8 rounded-xl border border-edge bg-panel p-5">
        <div className="grid gap-4 md:grid-cols-2">
          <label className="block">
            <span className="text-xs uppercase tracking-wider text-muted">Niche</span>
            <input
              value={niche}
              onChange={(e) => setNiche(e.target.value)}
              className="mt-1 w-full rounded border border-edge bg-ink px-3 py-2 text-zinc-100 outline-none focus:border-accent"
            />
          </label>
          <label className="block">
            <span className="text-xs uppercase tracking-wider text-muted">
              Subreddits (comma-separated)
            </span>
            <input
              value={subs}
              onChange={(e) => setSubs(e.target.value)}
              className="mt-1 w-full rounded border border-edge bg-ink px-3 py-2 text-zinc-100 outline-none focus:border-accent"
            />
          </label>
        </div>
        <div className="mt-4 flex items-center justify-between">
          <label className="flex items-center gap-2 text-sm text-muted">
            <input
              type="checkbox"
              checked={useFixtures}
              onChange={(e) => setUseFixtures(e.target.checked)}
            />
            Use fixture data (no Reddit credentials needed)
          </label>
          <button
            onClick={run}
            disabled={loading}
            className="rounded bg-accent px-5 py-2 font-medium text-ink hover:opacity-90 disabled:opacity-50"
          >
            {loading ? "Analysing..." : "Run intelligence scan"}
          </button>
        </div>
        {error && <div className="mt-4 text-sm text-red-400">{error}</div>}
      </div>

      {report && <ReportView report={report} />}
      {!report && !loading && (
        <div className="rounded-xl border border-dashed border-edge bg-panel p-10 text-center text-muted">
          Run a scan to surface the identity market underneath the conversation.
        </div>
      )}
    </main>
  );
}

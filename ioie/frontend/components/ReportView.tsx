import type { Report, Scores } from "../lib/types";

function ScoreBar({ label, value }: { label: string; value: number }) {
  return (
    <div>
      <div className="flex justify-between text-xs uppercase tracking-wider text-muted">
        <span>{label}</span>
        <span className="font-mono text-zinc-300">{value.toFixed(1)}</span>
      </div>
      <div className="mt-1 h-1.5 rounded-full bg-edge">
        <div
          className="h-full rounded-full bg-accent"
          style={{ width: `${Math.min(100, value)}%` }}
        />
      </div>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-xl border border-edge bg-panel p-6">
      <h2 className="mb-4 text-xs font-semibold uppercase tracking-[0.18em] text-muted">
        {title}
      </h2>
      {children}
    </section>
  );
}

function Pill({ children }: { children: React.ReactNode }) {
  return (
    <span className="inline-block rounded-full border border-edge bg-ink px-3 py-1 text-xs text-zinc-300">
      {children}
    </span>
  );
}

export function ReportView({ report }: { report: Report }) {
  const s: Scores = report.scores;
  return (
    <div className="space-y-6">
      <header className="rounded-xl border border-edge bg-panel p-6">
        <div className="flex items-baseline justify-between gap-6">
          <div>
            <div className="text-xs uppercase tracking-[0.18em] text-muted">Opportunity</div>
            <h1 className="mt-1 text-3xl font-semibold text-zinc-100">{report.niche}</h1>
          </div>
          <div className="text-right">
            <div className="text-xs uppercase tracking-[0.18em] text-muted">Overall</div>
            <div className="font-mono text-4xl text-accent">{s.overall.toFixed(1)}</div>
          </div>
        </div>
        <p className="mt-4 max-w-3xl text-zinc-300">{report.summary}</p>
        <div className="mt-4 flex flex-wrap gap-2 text-xs text-muted">
          <span>Sample: {report.sample_size} posts</span>
          {report.sources.map((s) => (
            <Pill key={s}>{s}</Pill>
          ))}
        </div>
      </header>

      <Section title="Opportunity Scores">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <ScoreBar label="Emotional intensity" value={s.emotional_intensity} />
          <ScoreBar label="Audience obsession" value={s.audience_obsession} />
          <ScoreBar label="Monetisation" value={s.monetisation} />
          <ScoreBar label="Growth trend" value={s.growth_trend} />
          <ScoreBar label="Creator fit" value={s.creator_fit} />
        </div>
      </Section>

      <div className="grid gap-6 lg:grid-cols-2">
        <Section title="Dream Identity">
          <div className="flex flex-wrap gap-2">
            {report.identity.dream_identity.map((d) => (
              <Pill key={d}>{d}</Pill>
            ))}
          </div>
        </Section>
        <Section title="Nightmare Identity">
          <div className="flex flex-wrap gap-2">
            {report.identity.nightmare_identity.map((d) => (
              <Pill key={d}>{d}</Pill>
            ))}
          </div>
        </Section>
        <Section title="Emotional Drivers">
          <div className="flex flex-wrap gap-2">
            {report.identity.emotional_drivers.map((d) => (
              <Pill key={d}>{d}</Pill>
            ))}
          </div>
        </Section>
        <Section title="Emotional Tension">
          <p className="text-zinc-300">{report.identity.emotional_tension}</p>
        </Section>
      </div>

      <Section title="Audience Psychology">
        <p className="text-zinc-300">{report.audience_psychology}</p>
      </Section>

      <Section title="Obsession Signals">
        <div className="flex flex-wrap gap-2">
          {report.obsessions.map((o) => (
            <Pill key={o}>{o}</Pill>
          ))}
        </div>
      </Section>

      <Section title="Product Opportunities">
        <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {report.products.map((p) => (
            <div key={p.name} className="rounded-lg border border-edge bg-ink p-4">
              <div className="text-[10px] uppercase tracking-[0.18em] text-muted">
                {p.category}
              </div>
              <div className="mt-1 font-medium text-zinc-100">{p.name}</div>
              <p className="mt-2 text-sm text-zinc-400">{p.promise}</p>
              <div className="mt-3 font-mono text-xs text-accent">{p.price_band}</div>
            </div>
          ))}
        </div>
      </Section>

      <Section title="Offer Positioning">
        <div className="grid gap-4 md:grid-cols-2">
          {report.offers.map((o) => (
            <div key={o.name} className="rounded-lg border border-edge bg-ink p-5">
              <div className="text-lg font-medium text-zinc-100">{o.name}</div>
              <p className="mt-1 text-sm text-zinc-300">{o.transformation_promise}</p>
              <div className="mt-4 space-y-2 text-sm">
                <div>
                  <span className="text-muted">Enemy: </span>
                  <span className="text-zinc-300">{o.enemy}</span>
                </div>
                <div>
                  <span className="text-muted">Before: </span>
                  <span className="text-zinc-300">{o.before_state}</span>
                </div>
                <div>
                  <span className="text-muted">After: </span>
                  <span className="text-accent">{o.after_state}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </Section>

      <Section title="Hook Bank">
        <ul className="space-y-2">
          {report.hooks.map((h, i) => (
            <li
              key={i}
              className="rounded border border-edge bg-ink px-4 py-2 text-zinc-200"
            >
              {h}
            </li>
          ))}
        </ul>
      </Section>

      <Section title="Athlete / Creator Matches">
        <div className="space-y-3">
          {report.athlete_matches.map((a, i) => (
            <div key={i} className="rounded-lg border border-edge bg-ink p-4">
              <div className="font-medium text-zinc-100">{a.archetype}</div>
              <div className="mt-1 text-sm text-zinc-400">{a.audience_fit}</div>
              <div className="mt-1 text-sm text-accent">{a.why_it_works}</div>
            </div>
          ))}
        </div>
      </Section>

      <div className="grid gap-6 lg:grid-cols-2">
        <Section title="Competition Overview">
          <p className="text-zinc-300">{report.competition_overview}</p>
        </Section>
        <Section title="Monetisation Potential">
          <p className="text-zinc-300">{report.monetisation_potential}</p>
        </Section>
      </div>

      <Section title="Evidence Quotes">
        <ul className="space-y-2">
          {report.evidence_quotes.map((q, i) => (
            <li key={i} className="border-l-2 border-accent pl-4 italic text-zinc-300">
              &ldquo;{q}&rdquo;
            </li>
          ))}
        </ul>
      </Section>
    </div>
  );
}

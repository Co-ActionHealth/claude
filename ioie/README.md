# Identity Opportunity Intelligence Engine

Vertical slice of an identity-market intelligence platform. Ingests Reddit
conversation (real API or fixtures), runs an identity / emotional analysis pass,
scores the opportunity, and returns a full research report rendered in a
Palantir-flavoured Next.js dashboard.

```
ioie/
├── backend/      FastAPI service: ingestion -> analysis -> scoring -> report
└── frontend/     Next.js (App Router) + Tailwind report UI
```

## Pipeline

```
Reddit OAuth ──┐
               ├──► docs ──► analyzer (Claude or heuristic) ──► scoring ──► Report JSON ──► UI
fixtures ──────┘
```

- `backend/app/reddit_client.py` – OAuth client; falls back to
  `backend/fixtures/reddit_sample.json` when no creds are set.
- `backend/app/analyzer.py` – Claude prompt that extracts dream / nightmare
  identity, drivers, obsessions, products, offers, hooks, athlete matches,
  monetisation potential. Deterministic heuristic fallback when
  `ANTHROPIC_API_KEY` is unset.
- `backend/app/scoring.py` – emotional intensity, audience obsession,
  monetisation, growth, creator-fit, overall.
- `backend/app/main.py` – `POST /analyze` returns the full `Report`.
- `frontend/app/page.tsx` + `components/ReportView.tsx` – intelligence
  dashboard.

## Run the backend

```bash
cd ioie/backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Optional environment:

```bash
export ANTHROPIC_API_KEY=...        # turns on real LLM analysis
export REDDIT_CLIENT_ID=...         # turns on real Reddit ingestion
export REDDIT_CLIENT_SECRET=...
```

With neither set, the API still works end-to-end on fixture data + heuristic
analysis. Test it:

```bash
curl -s localhost:8000/health
curl -s -X POST localhost:8000/analyze \
  -H 'content-type: application/json' \
  -d '{"niche":"Youth basketball explosiveness","subreddits":["BasketballTips"],"use_fixtures":true}' \
  | jq .
```

## Run the frontend

```bash
cd ioie/frontend
npm install
npm run dev
```

Open http://localhost:3000. The "Use fixture data" checkbox is on by default so
the demo works with zero credentials.

## What's next

This slice is intentionally narrow — Reddit only, single report, no auth, no
persistence. Natural next steps:

- **Ingestion**: TikTok (Apify), YouTube Data API, Google Trends, search
  autocomplete. Same `Doc` shape, plug into the same analyzer.
- **Persistence**: Supabase / Postgres + pgvector for embeddings, so
  opportunities can be re-scored over time and clustered across niches.
- **Niche scanner**: scheduled job that sweeps a seed list of subreddits /
  hashtags and ranks opportunities by overall score (uses the same pipeline).
- **Athlete matching engine**: separate endpoint that takes a creator profile
  and ranks stored opportunities by emotional / audience fit (embedding
  similarity on the identity vector).
- **Auth + multi-tenant** (Supabase Auth), saved reports, PDF export.

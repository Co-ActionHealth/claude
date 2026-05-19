from __future__ import annotations

import os
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .analyzer import analyze
from .reddit_client import RedditClient
from .schemas import (
    AnalyzeRequest,
    AthleteMatch,
    IdentityMap,
    OfferPositioning,
    ProductIdea,
    Report,
)
from .scoring import score

app = FastAPI(title="Identity Opportunity Intelligence Engine", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_reddit = RedditClient()


@app.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "reddit_credentials": _reddit.has_credentials,
        "llm_enabled": bool(os.getenv("ANTHROPIC_API_KEY")),
    }


@app.post("/analyze", response_model=Report)
def analyze_endpoint(req: AnalyzeRequest) -> Report:
    if req.use_fixtures or not _reddit.has_credentials:
        from .reddit_client import load_fixture

        docs = load_fixture()
    else:
        docs = _reddit.fetch(req.subreddits, req.post_limit)

    if not docs:
        raise HTTPException(status_code=400, detail="No documents available to analyse.")

    raw = analyze(req.niche, docs)
    scores = score(docs, raw)

    try:
        identity = IdentityMap(**raw["identity"])
        products = [ProductIdea(**p) for p in raw.get("products", [])]
        offers = [OfferPositioning(**o) for o in raw.get("offers", [])]
        athletes = [AthleteMatch(**a) for a in raw.get("athlete_matches", [])]
    except Exception as e:  # noqa: BLE001
        raise HTTPException(
            status_code=500, detail=f"Analyzer returned malformed payload: {e}"
        ) from e

    sources = sorted({f"r/{d.subreddit}" for d in docs})

    return Report(
        niche=req.niche,
        summary=raw.get("summary", ""),
        sample_size=len(docs),
        sources=sources,
        identity=identity,
        obsessions=raw.get("obsessions", []),
        audience_psychology=raw.get("audience_psychology", ""),
        scores=scores,
        products=products,
        offers=offers,
        hooks=raw.get("hooks", []),
        athlete_matches=athletes,
        competition_overview=raw.get("competition_overview", ""),
        monetisation_potential=raw.get("monetisation_potential", ""),
        evidence_quotes=raw.get("evidence_quotes", []),
    )

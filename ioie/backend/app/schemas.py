from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    niche: str = Field(..., description="Niche label, e.g. 'youth basketball explosiveness'")
    subreddits: List[str] = Field(default_factory=list)
    post_limit: int = Field(default=80, ge=10, le=400)
    use_fixtures: bool = Field(
        default=False,
        description="Force fixture data even if Reddit credentials are present.",
    )


class RedditDoc(BaseModel):
    id: str
    subreddit: str
    title: str
    body: str = ""
    score: int = 0
    num_comments: int = 0
    url: str = ""
    top_comments: List[str] = Field(default_factory=list)


class Scores(BaseModel):
    emotional_intensity: float
    audience_obsession: float
    monetisation: float
    growth_trend: float
    creator_fit: float
    overall: float


class IdentityMap(BaseModel):
    dream_identity: List[str]
    nightmare_identity: List[str]
    emotional_drivers: List[str]
    emotional_tension: str


class ProductIdea(BaseModel):
    category: str
    name: str
    promise: str
    price_band: str


class OfferPositioning(BaseModel):
    name: str
    transformation_promise: str
    enemy: str
    before_state: str
    after_state: str


class AthleteMatch(BaseModel):
    archetype: str
    audience_fit: str
    why_it_works: str


class Report(BaseModel):
    niche: str
    summary: str
    sample_size: int
    sources: List[str]
    identity: IdentityMap
    obsessions: List[str]
    audience_psychology: str
    scores: Scores
    products: List[ProductIdea]
    offers: List[OfferPositioning]
    hooks: List[str]
    athlete_matches: List[AthleteMatch]
    competition_overview: str
    monetisation_potential: str
    evidence_quotes: List[str]

from __future__ import annotations

from typing import Dict, List

from .schemas import RedditDoc, Scores

EMOTIONAL_WORDS = [
    "humiliat", "overlooked", "respect", "scared", "feared", "cut", "passed by",
    "different", "undeniable", "obsess", "hate", "pain", "weak", "soft", "elite",
    "explosive", "dominate", "destroy", "problem", "discipline", "alone",
]

ASPIRATION_WORDS = [
    "want to", "become", "look like", "play like", "different player",
    "next level", "elite", "pro", "d1", "respected", "feared",
]

TRIBAL_WORDS = ["hooper", "we", "us", "real ones", "those who know", "the kids who"]


def _density(corpus: str, words: List[str]) -> float:
    t = corpus.lower()
    if not t:
        return 0.0
    hits = sum(t.count(w) for w in words)
    # Normalise per 1000 chars then squash into 0-100.
    raw = hits / max(len(t) / 1000.0, 1.0)
    return min(100.0, raw * 18.0)


def _engagement(docs: List[RedditDoc]) -> float:
    if not docs:
        return 0.0
    avg = sum(d.score + 2 * d.num_comments for d in docs) / len(docs)
    # Roughly: 100 score+comments -> ~30, 500 -> ~75, 1000+ -> ~95
    return min(100.0, (avg ** 0.55) * 3.2)


def score(docs: List[RedditDoc], analysis: Dict) -> Scores:
    corpus = "\n".join(d.title + " " + d.body + " " + " ".join(d.top_comments) for d in docs)

    emotional = _density(corpus, EMOTIONAL_WORDS)
    aspiration = _density(corpus, ASPIRATION_WORDS)
    tribal = _density(corpus, TRIBAL_WORDS)
    engagement = _engagement(docs)

    obsession = min(100.0, 0.55 * engagement + 0.45 * tribal)

    # Monetisation: heuristic from product count and breadth of categories.
    products = analysis.get("products", []) if isinstance(analysis, dict) else []
    categories = {p.get("category", "") for p in products}
    monetisation = min(100.0, 50 + 8 * len(categories) + 2 * len(products))

    # Growth trend: proxy from engagement + aspiration density.
    growth = min(100.0, 0.5 * engagement + 0.5 * aspiration)

    # Creator fit: how many athlete archetypes were extracted, plus aspiration.
    matches = analysis.get("athlete_matches", []) if isinstance(analysis, dict) else []
    creator_fit = min(100.0, 40 + 10 * len(matches) + 0.3 * aspiration)

    overall = (
        0.30 * emotional
        + 0.20 * obsession
        + 0.20 * monetisation
        + 0.15 * growth
        + 0.15 * creator_fit
    )

    return Scores(
        emotional_intensity=round(emotional, 1),
        audience_obsession=round(obsession, 1),
        monetisation=round(monetisation, 1),
        growth_trend=round(growth, 1),
        creator_fit=round(creator_fit, 1),
        overall=round(overall, 1),
    )

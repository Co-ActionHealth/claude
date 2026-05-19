from __future__ import annotations

import json
import os
import re
from collections import Counter
from typing import Any, Dict, List

from .schemas import RedditDoc

ANTHROPIC_MODEL = os.getenv("IOIE_MODEL", "claude-opus-4-7")

SYSTEM_PROMPT = """You are an elite identity-opportunity analyst combining the lenses of
behavioural psychology, growth strategy, and creator-economy intelligence.

You analyse raw audience conversations and surface the IDENTITY MARKET underneath them:
- Who do these people want to become? (Dream Identity)
- Who are they afraid of being? (Nightmare Identity)
- What emotional tension sits in the gap?
- What pain is monetisable? What aspiration is monetisable?
- What products / offers / hooks naturally fit?

Speak with psychological sharpness and commercial intent. Never sound corporate.
Never describe surface-level trends ("people like basketball"). Always go one
level deeper into status, fear, belonging, capability, and self-image.

Return STRICT JSON ONLY matching the requested schema. No prose, no markdown fences."""

USER_TEMPLATE = """Niche: {niche}
Sample size: {n} posts (from {sources})

Below is a representative sample of audience conversation. Analyse the IDENTITY
MARKET it reveals.

--- CONVERSATION SAMPLE ---
{sample}
--- END SAMPLE ---

Return JSON with EXACTLY these keys:
{{
  "summary": "2-3 sharp sentences naming the identity market, not the topic.",
  "audience_psychology": "1 paragraph explaining what these people are really buying emotionally.",
  "identity": {{
    "dream_identity": ["3-6 short identity labels they want to become"],
    "nightmare_identity": ["3-6 short identity labels they fear being"],
    "emotional_drivers": ["4-7 drivers: status, capability, belonging, etc."],
    "emotional_tension": "1 sentence describing the gap between current and desired self."
  }},
  "obsessions": ["4-8 recurring obsession signals - things this audience fixates on"],
  "products": [
    {{"category": "digital/physical/membership/coaching/apparel/supplement/event/cert/community",
      "name": "punchy product name",
      "promise": "transformation promise in 1 sentence",
      "price_band": "£X-£Y or £X/mo"}}
  ],
  "offers": [
    {{"name": "offer name",
      "transformation_promise": "before -> after in identity terms",
      "enemy": "named enemy/villain narrative",
      "before_state": "specific identity they are escaping",
      "after_state": "specific identity they are becoming"}}
  ],
  "hooks": ["6-10 short scroll-stopping hooks: TikTok / identity / pain / aspiration / transformation"],
  "athlete_matches": [
    {{"archetype": "creator/athlete archetype (e.g. 'undersized D1 guard who got cut and came back')",
      "audience_fit": "why this audience trusts them",
      "why_it_works": "the emotional resonance in 1 sentence"}}
  ],
  "competition_overview": "1 paragraph on what's saturated vs underserved in this identity market.",
  "monetisation_potential": "1 paragraph on realistic £/year potential and the path to >£100k/yr.",
  "evidence_quotes": ["3-6 short direct quotes from the sample that prove the identity reading"]
}}

Output JSON only.
"""


def _build_sample(docs: List[RedditDoc], max_chars: int = 14000) -> str:
    chunks: List[str] = []
    used = 0
    for d in docs:
        block_lines = [f"[r/{d.subreddit}] {d.title}"]
        if d.body:
            block_lines.append(d.body[:600])
        for c in d.top_comments[:3]:
            block_lines.append(f"  > {c}")
        block = "\n".join(block_lines) + "\n"
        if used + len(block) > max_chars:
            break
        chunks.append(block)
        used += len(block)
    return "\n".join(chunks)


def analyze_with_llm(niche: str, docs: List[RedditDoc]) -> Dict[str, Any]:
    import anthropic

    client = anthropic.Anthropic()
    sources = sorted({d.subreddit for d in docs})
    user = USER_TEMPLATE.format(
        niche=niche,
        n=len(docs),
        sources=", ".join(f"r/{s}" for s in sources),
        sample=_build_sample(docs),
    )
    resp = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user}],
    )
    text = "".join(block.text for block in resp.content if getattr(block, "type", "") == "text")
    return _extract_json(text)


def _extract_json(text: str) -> Dict[str, Any]:
    text = text.strip()
    # Strip fences if model added them.
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            return json.loads(text[start : end + 1])
        raise


# ---------------------------------------------------------------------------
# Heuristic fallback when no LLM key is set. Crude but deterministic, and good
# enough to demo the full pipeline end-to-end.
# ---------------------------------------------------------------------------

DREAM_LEXICON = {
    "elite": ["elite", "d1", "pro", "next level", "undeniable"],
    "explosive": ["explosive", "explosiveness", "vert", "dunk", "first step", "jumping"],
    "dangerous / a problem": ["problem", "scared", "feared", "dangerous", "respected"],
    "disciplined": ["discipline", "every day", "consistent", "intent", "off-season"],
    "athletic-aesthetic": ["athletic", "sprinter", "lean", "look like an athlete"],
    "respected": ["respect", "demand", "talk back", "won't be liked"],
}

NIGHTMARE_LEXICON = {
    "average": ["average", "generic", "ordinary"],
    "overlooked": ["overlooked", "cut", "benched", "barely plays", "humiliat"],
    "slow / weak": ["slow", "soft", "weak", "stiff", "skinny"],
    "left behind": ["passing me by", "behind", "everyone else", "still can't"],
    "nice / a pushover": ["nice player", "deferred", "smiled", "pushover"],
}

DRIVERS_LEXICON = {
    "status": ["respect", "feared", "disrespect", "demand"],
    "capability": ["explosive", "vert", "strong", "first step", "finish through"],
    "belonging": ["teammates", "varsity", "team", "tryout"],
    "self-image": ["look like", "feel like", "different player", "different human"],
    "fear of failure": ["cut", "humiliat", "overlooked", "behind"],
    "discipline / control": ["every day", "intent", "track every", "system"],
}


def _hits(text: str, lex: Dict[str, List[str]]) -> Counter:
    t = text.lower()
    c: Counter = Counter()
    for label, keywords in lex.items():
        for kw in keywords:
            if kw in t:
                c[label] += t.count(kw)
    return c


def analyze_heuristic(niche: str, docs: List[RedditDoc]) -> Dict[str, Any]:
    corpus = "\n".join(
        [d.title + "\n" + d.body + "\n" + "\n".join(d.top_comments) for d in docs]
    )
    dream = _hits(corpus, DREAM_LEXICON)
    nightmare = _hits(corpus, NIGHTMARE_LEXICON)
    drivers = _hits(corpus, DRIVERS_LEXICON)

    dream_top = [k for k, _ in dream.most_common(5)] or ["elite", "explosive", "respected"]
    nightmare_top = [k for k, _ in nightmare.most_common(5)] or ["average", "overlooked", "slow / weak"]
    drivers_top = [k for k, _ in drivers.most_common(5)] or ["status", "capability", "self-image"]

    quotes: List[str] = []
    for d in docs:
        for c in d.top_comments:
            if any(w in c.lower() for w in ["respect", "explosive", "cut", "different", "scared", "discipline"]):
                quotes.append(c.strip())
                if len(quotes) >= 5:
                    break
        if len(quotes) >= 5:
            break

    obsessions = []
    for kw in ["vertical", "first step", "dunk", "off-season", "respect", "discipline", "force plate", "nutrition"]:
        if kw in corpus.lower():
            obsessions.append(kw)
    obsessions = obsessions or ["transformation", "explosiveness", "respect"]

    return {
        "summary": (
            f"The {niche} market is not a sports market — it's an identity market for young "
            "men (and a growing female cohort) escaping the identity of 'average / overlooked' "
            "and buying their way into the identity of 'elite, explosive, respected'."
        ),
        "audience_psychology": (
            "They are not buying training programs. They are buying a future self that walks "
            "into a tryout, a team, or a gym and is impossible to ignore. The pain isn't a low "
            "vertical — it's the social pain of being passed by people they consider equals. "
            "Discipline, data, and visible transformation are the currencies of belief."
        ),
        "identity": {
            "dream_identity": dream_top,
            "nightmare_identity": nightmare_top,
            "emotional_drivers": drivers_top,
            "emotional_tension": (
                "The gap between being the player coaches overlook and being the player coaches "
                "build the offense around."
            ),
        },
        "obsessions": obsessions,
        "products": [
            {
                "category": "coaching",
                "name": "Undeniable Off-Season",
                "promise": "12 weeks to becoming the player who got cut last year — and is unrecognisable this year.",
                "price_band": "£399-£899",
            },
            {
                "category": "membership",
                "name": "The Problem Club",
                "promise": "Daily training, accountability, and identity work for hoopers who refuse to be overlooked.",
                "price_band": "£39/mo",
            },
            {
                "category": "digital",
                "name": "First Step Protocol",
                "promise": "8-week explosiveness program built around hips, ankles, and intent.",
                "price_band": "£79",
            },
            {
                "category": "physical",
                "name": "Hooper Force Plate (consumer)",
                "promise": "See your vert, your asymmetry, your progress. Data that makes training addictive.",
                "price_band": "£249-£499",
            },
            {
                "category": "apparel",
                "name": "Problem Kit",
                "promise": "Training apparel for players who walk in to be feared, not liked.",
                "price_band": "£35-£85",
            },
        ],
        "offers": [
            {
                "name": "From Cut to Captain",
                "transformation_promise": "Walk into next tryout as a player coaches cannot ignore.",
                "enemy": "The version of you that smiled and got cut.",
                "before_state": "Overlooked, nice, average vert, told you're 'too soft'.",
                "after_state": "Explosive, undeniable, talked about before you even play.",
            },
            {
                "name": "The Problem Off-Season",
                "transformation_promise": "12 weeks of becoming the player nobody wants to guard.",
                "enemy": "TikTok workouts and random influencer programming.",
                "before_state": "Random training, no data, no plan, no edge.",
                "after_state": "Tracked, programmed, dangerous, measurably explosive.",
            },
        ],
        "hooks": [
            "If you got cut this year, this is the only video you need to watch.",
            "Stop training to be liked. Train to be a problem.",
            "Your vertical isn't low because you're not working hard. It's low because you're working wrong.",
            "I was 5'11, skinny, and benched. Here's what the off-season actually looked like.",
            "Average players train. Undeniable players track.",
            "Three things every D1 guard does that you don't.",
            "The identity shift that took my vert from 24 to 36.",
            "If you're the nice guy on the court, you're already losing.",
        ],
        "athlete_matches": [
            {
                "archetype": "Undersized guard who got cut, came back, and now plays college / overseas.",
                "audience_fit": "Direct mirror — they trust the story before they trust the science.",
                "why_it_works": "The transformation IS the credential.",
            },
            {
                "archetype": "Hooper-specific S&C coach with a data-first brand.",
                "audience_fit": "Speaks to the obsessive, measurement-driven sub-segment.",
                "why_it_works": "Turns identity aspiration into a trackable system.",
            },
            {
                "archetype": "Female athletic-aesthetic creator (sprinter / hooper hybrid).",
                "audience_fit": "Captures the fast-growing women's 'look like an athlete' segment.",
                "why_it_works": "Identity is 'athlete' first, 'fit' second — premium positioning.",
            },
        ],
        "competition_overview": (
            "Saturated: generic vertical jump programs, faceless TikTok skill accounts, "
            "celebrity-trainer PDFs. Underserved: identity-driven, story-led, data-backed "
            "off-season ecosystems with athlete-creator front people, and the women's "
            "athletic-aesthetic crossover."
        ),
        "monetisation_potential": (
            "A single £39/mo membership at 250 members = £117k/yr. A £499 cohort 4x/yr at 60 "
            "players = £120k/yr. A £79 digital program at 1,500 units/yr = £118k/yr. The "
            "category supports a portfolio (digital + membership + apparel + hardware "
            "affiliate) easily north of £250k/yr per creator with the right identity fit."
        ),
        "evidence_quotes": quotes or [
            "I want to be that guy people are scared to guard.",
            "You're not supposed to be liked, you're supposed to be a problem.",
            "Become a different human by August.",
        ],
    }


def analyze(niche: str, docs: List[RedditDoc]) -> Dict[str, Any]:
    if os.getenv("ANTHROPIC_API_KEY"):
        try:
            return analyze_with_llm(niche, docs)
        except Exception as e:  # noqa: BLE001 - fall back to heuristic
            print(f"[analyzer] LLM call failed, falling back to heuristic: {e}")
    return analyze_heuristic(niche, docs)

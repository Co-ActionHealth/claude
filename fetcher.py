"""
RSS fetcher and story categoriser for the Sports Business Daily Bulletin.
Stdlib-only — no third-party RSS library needed.

Two-gate filtering:
  1. SPORTS RELEVANCE: every story must mention a real sport, league,
     team, or athlete. Stops politics/general business/news bleed-through.
  2. BUSINESS ANGLE: stories landing in 'sports_events' must ALSO contain a
     money/business signal — otherwise they're filtered out entirely.
"""

import html
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

# ── Feed sources (curated for sports business signal-to-noise) ───────────────

FEEDS = [
    # Pure sports business outlets (highest signal)
    dict(url="https://frontofficesports.com/feed/",          source="Front Office Sports", default="sports_business"),
    dict(url="https://www.sportspromedia.com/feed/",         source="SportsPro Media",     default="sports_business"),
    dict(url="https://sportico.com/feed/",                   source="Sportico",            default="sports_business"),
    # Major sports news (filtered hard for business angle)
    dict(url="https://www.espn.com/espn/rss/news",           source="ESPN",                default="sports_events"),
    dict(url="http://feeds.bbci.co.uk/sport/rss.xml",        source="BBC Sport",           default="sports_events"),
    dict(url="https://www.theguardian.com/sport/rss",        source="The Guardian Sport",  default="sports_events"),
    dict(url="https://feeds.reuters.com/reuters/sportsNews", source="Reuters Sports",      default="deals"),
    dict(url="https://theathletic.com/rss-feed/",            source="The Athletic",        default="sports_business"),
]

# ── Sports relevance gate ────────────────────────────────────────────────────
# Story MUST contain at least one of these to be included at all.

SPORTS_TERMS = [
    # Major leagues
    "nfl", "nba", "mlb", "nhl", "mls", "wnba", "ncaa",
    "premier league", "la liga", "bundesliga", "serie a", "ligue 1",
    "champions league", "europa league", "uefa", "fifa", "world cup",
    "formula 1", "formula one", " f1 ", "indycar", "nascar", "motogp",
    "ufc ", "mma ", "boxing", "pga", "lpga", "ryder cup",
    "atp ", "wta ", "wimbledon", "us open", "australian open", "french open",
    "olympics", "olympic", "paralympic",
    # Major events
    "super bowl", "world series", "stanley cup", "nba finals",
    "march madness", "nfl draft", "nba draft", "ipl",
    # Sports / disciplines
    "football", "soccer", "basketball", "baseball", "ice hockey",
    "tennis", "golf", "cricket", "rugby", "motorsport",
    "athletics", "track and field", "esports", "skateboard",
    # Generic athlete & sports business terms
    "athlete", "athletes", " sports ", "sport,", "sports business",
    "sports team", "sports club", "sports league", "sports media",
    "stadium", "arena", "franchise value", "franchise sale",
    "club valuation", "team valuation", "team owner",
]

# ── Disqualifying terms — strip noise ────────────────────────────────────────
# If any of these match, the story is rejected outright.

DISQUALIFY_TERMS = [
    " trump ", " biden ", "white house",
    "shooting", "murder", "homicide", "killed in",
    "earthquake", "hurricane", "wildfire",
    "ukraine war", "gaza", "israel war",
    "election poll", "general election",
    " obituary", "passed away", "dies aged",
    "horoscope", "weather forecast", "recipe",
]

# ── Business angle (events must contain at least one) ────────────────────────

BUSINESS_TERMS = [
    "billion", "million", " £", " $", " €",
    "revenue", "valuation", "valued at",
    "deal", "contract", "extension", "signs", "signed",
    "sponsor", "endorsement", "partnership", "brand",
    "rights", "broadcast", "stream", "media rights", "tv rights",
    "investment", "invest ", "invested", "equity", "stake", "fund ",
    "ipo", "shares", "acquired", "acquires", "acquisition", "merger",
    "buy", "buys", "bought", "sold", "sale", "purchased",
    "earnings", "bonus", "salary", "wages", "money",
    "owner", "ownership", "naming rights",
    "ticket", "gate ", "attendance record", "ratings record",
    "viewership", "audience record", "subscription",
    "prize", "winnings", "payout", "purse",
    "private equity", "venture", "vc ", "startup",
]

# ── Categorisation keyword maps ──────────────────────────────────────────────

_KW = {
    "sports_business": [
        "revenue", "valuation", "broadcast rights", "media rights", "tv deal",
        "streaming deal", "private equity", "franchise value", "stadium deal",
        "naming rights", "jersey sponsor", "sports investment", "league revenue",
        "salary cap", "collective bargaining", "ticket sales", "forbes value",
        "ownership group", "rights deal", "team sale", "sold for", "club valued",
        "viewership", "audience record", "ratings record",
    ],
    "athlete_entrepreneurship": [
        "athlete invest", "player invest", "athlete founder", "athlete brand",
        "athlete entrepreneur", "athlete venture", "athlete equity", "player equity",
        "athlete startup", "athlete business", "athlete backed", "athlete-backed",
        "athlete fund", "athlete vc", "retired athlete", "athlete launches",
        "player launches", "athlete portfolio", "player ownership", "athlete stake",
        "off the field", "beyond the game", "player-owned", "athlete-owned",
        "founded by", "co-founded", "raises $", "raised $", "led series",
    ],
    "deals": [
        "signs contract", "signed deal", "contract extension", "multi-year deal",
        "free agent signing", " traded ", "trade deal", "transfer fee",
        "sponsorship deal", "endorsement deal", "partnership announced",
        "acquisition", "merger", "takeover", "investment round",
        "funding round", "series a", "series b", "raises $", "valued at $",
        "record contract", "record deal", "record transfer", "lifetime deal",
    ],
}

_ATHLETE_NAMES = [
    "lebron", "mahomes", "brady", "messi", "ronaldo", "curry", "durant",
    "shaq", "jordan", "federer", "djokovic", "serena", "tiger woods",
    "mcilroy", "verstappen", "hamilton", "mayweather", "canelo", "fury",
    "beckham", "neymar", "mbappé", "mbappe", "haaland", "bellingham",
    "morant", "jokic", "embiid", "tatum",
]

_LEAGUES = [
    "nfl", "nba", "mlb", "nhl", "premier league", "la liga", "bundesliga",
    "serie a", "formula 1", "f1", "ufc", "pga", "masters", "wimbledon",
    "super bowl", "world cup", "champions league", "march madness", "nfl draft",
]

# ── Content angle templates ──────────────────────────────────────────────────

_ANGLES = {
    "sports_business": "Break down what this means for the business of sport — rights, revenue, and what it signals for the industry.",
    "athlete_entrepreneurship": "Show your audience how athletes are building wealth beyond the game. This is exactly the kind of story that inspires.",
    "deals": "Unpack the deal structure, the money involved, and what it means for athlete earning power and leverage.",
    "sports_events": "Explore the business and money angle behind this story — what's the economic impact, and who profits?",
}

_SPECIFIC_ANGLES = [
    (["nfl draft", "draft pick", "first round pick"],
     "The Draft is a business event as much as a sporting one — break down the signing bonuses, guaranteed money, and how smart rookies set themselves up from Day 1."),
    (["super bowl"],
     "Super Bowl economics: $7M per 30-second ad, record gate receipts, and billion-dollar brand moments. Incredible content opportunity."),
    (["billion", "valuation", "franchise value"],
     "Put the numbers in context — what does a billion-dollar valuation mean for the sport, the athletes, and future investment?"),
    (["stadium", "arena", "naming rights"],
     "Stadium economics is one of the most underreported stories in sport. Break down who really profits from a stadium naming rights deal."),
    (["private equity", "vc ", "venture"],
     "PE and VC money is flooding into sport. Educate your audience on what this means for athlete equity and ownership opportunities."),
    (["retire", "retired"],
     "Retirement is where the real business career begins for elite athletes. Use this story to talk about how athletes transition into entrepreneurship."),
    (["media rights", "broadcast", "streaming", "tv deal"],
     "Media rights are the single biggest revenue driver in sport. This story is a masterclass in the economics of attention."),
    (["endorsement", "sponsorship", "brand deal"],
     "Brand deals have evolved — athletes now demand equity, not just cash. Use this to educate on the new athlete-brand relationship."),
]


def _best_angle(story):
    text = f"{story['title']} {story['summary']}".lower()
    for keywords, angle in _SPECIFIC_ANGLES:
        if any(kw in text for kw in keywords):
            return angle
    return _ANGLES[story["category"]]


# ── Parsing helpers ──────────────────────────────────────────────────────────

def _clean(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 280:
        text = text[:277] + "…"
    return text


def _parse_date(el):
    if el is None:
        return datetime.now(tz=timezone.utc)
    raw = el.text or ""
    try:
        return parsedate_to_datetime(raw).astimezone(timezone.utc)
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            return datetime.strptime(raw, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return datetime.now(tz=timezone.utc)


def _text(el, tag):
    child = el.find(tag)
    return child.text if child is not None and child.text else ""


# ── Relevance gate ───────────────────────────────────────────────────────────

def _is_sports_relevant(text):
    return any(t in text for t in SPORTS_TERMS) or any(n in text for n in _ATHLETE_NAMES)


def _has_business_angle(text):
    return any(t in text for t in BUSINESS_TERMS)


def _is_disqualified(text):
    return any(t in text for t in DISQUALIFY_TERMS)


def passes_filter(title, summary, category):
    """Strict gate: must be sports-relevant, not disqualified, and (for events) have a business angle."""
    text = f" {title} {summary} ".lower()
    if _is_disqualified(text):
        return False
    if not _is_sports_relevant(text):
        return False
    if category == "sports_events" and not _has_business_angle(text):
        return False
    return True


# ── Categorisation & scoring ─────────────────────────────────────────────────

def categorise(title, summary):
    text = f"{title} {summary}".lower()
    scores = {k: sum(1 for kw in v if kw in text) for k, v in _KW.items()}
    best, top = max(scores.items(), key=lambda x: x[1])
    return best if top > 0 else "sports_events"


def content_score(story):
    text = f"{story['title']} {story['summary']}".lower()
    score = sum(3 for n in _ATHLETE_NAMES if n in text)
    score += sum(2 for lg in _LEAGUES if lg in text)
    score += sum(2 for s in BUSINESS_TERMS if s in text)
    if story["category"] in ("sports_business", "athlete_entrepreneurship", "deals"):
        score += 4
    return score


# ── Main fetch function ──────────────────────────────────────────────────────

def fetch_all():
    stories = []
    seen_titles = set()
    rejected = 0

    ua = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
    )

    for cfg in FEEDS:
        try:
            req = urllib.request.Request(
                cfg["url"],
                headers={
                    "User-Agent": ua,
                    "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
                    "Accept-Language": "en-US,en;q=0.9",
                },
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw = resp.read()
            root = ET.fromstring(raw)
            print(f"  [ok]   {cfg['source']}")
        except Exception as e:
            print(f"  [skip] {cfg['source']}: {e}")
            continue

        items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")

        for item in items[:15]:
            title = _clean(_text(item, "title") or _text(item, "{http://www.w3.org/2005/Atom}title"))
            if not title or title in seen_titles:
                continue
            seen_titles.add(title)

            link_el = item.find("link")
            if link_el is not None:
                link = link_el.text or link_el.get("href") or "#"
            else:
                link = "#"

            summary = _clean(
                _text(item, "description")
                or _text(item, "{http://www.w3.org/2005/Atom}summary")
                or _text(item, "{http://www.w3.org/2005/Atom}content")
            )

            category = categorise(title, summary)

            # ── HARD GATE ─────────────────────────────────────
            if not passes_filter(title, summary, category):
                rejected += 1
                continue

            pub_date = _parse_date(
                item.find("pubDate")
                or item.find("{http://www.w3.org/2005/Atom}published")
                or item.find("{http://www.w3.org/2005/Atom}updated")
            )

            stories.append({
                "title":    title,
                "summary":  summary,
                "link":     link,
                "source":   cfg["source"],
                "category": category,
                "date":     pub_date,
                "date_str": pub_date.strftime("%-d %b · %H:%M UTC"),
                "angle":    "",
            })

    print(f"\n  Filter rejected {rejected} off-topic stories.")
    stories.sort(key=lambda s: s["date"], reverse=True)

    scored = sorted(stories, key=content_score, reverse=True)
    top3, seen_cats = [], set()
    for s in scored:
        if s["category"] not in seen_cats or len(top3) < 3:
            s["angle"] = _best_angle(s)
            top3.append(s)
            seen_cats.add(s["category"])
        if len(top3) == 3:
            break

    return stories, top3

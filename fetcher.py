"""
RSS fetcher and story categoriser for the Sports Business Daily Bulletin.
Uses stdlib only (urllib + xml) — no third-party RSS library needed.
"""

import html
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

# ── Feed sources ──────────────────────────────────────────────────────────────

FEEDS = [
    # Sports events / general
    dict(url="https://www.espn.com/espn/rss/news",               source="ESPN",                 default="sports_events"),
    dict(url="http://feeds.bbci.co.uk/sport/rss.xml",            source="BBC Sport",            default="sports_events"),
    dict(url="https://www.theguardian.com/sport/rss",            source="The Guardian",         default="sports_events"),
    dict(url="https://rss.nytimes.com/services/xml/rss/nyt/Sports.xml", source="NY Times",     default="sports_events"),
    dict(url="https://www.si.com/rss/si_topstories.rss",         source="Sports Illustrated",  default="sports_events"),
    # Sports business
    dict(url="https://frontofficesports.com/feed/",              source="Front Office Sports",  default="sports_business"),
    dict(url="https://www.sportspromedia.com/feed/",             source="SportsPro Media",      default="sports_business"),
    dict(url="https://sportico.com/feed/",                       source="Sportico",             default="sports_business"),
    dict(url="https://theathletic.com/rss-feed/",                source="The Athletic",         default="sports_business"),
    # Deals / finance / athlete business
    dict(url="https://feeds.reuters.com/reuters/sportsNews",     source="Reuters Sports",       default="deals"),
    dict(url="https://www.forbes.com/rss/",                      source="Forbes",               default="athlete_entrepreneurship"),
    dict(url="https://www.cnbc.com/id/100003114/device/rss/rss.html", source="CNBC Sports",    default="sports_business"),
]

# ── Keyword maps for categorisation ──────────────────────────────────────────

_KW = {
    "sports_business": [
        "revenue", "valuation", "broadcast rights", "media rights", "tv deal",
        "streaming deal", "private equity", "franchise value", "stadium deal",
        "naming rights", "jersey sponsor", "sports investment", "league revenue",
        "salary cap", "collective bargaining", "cba", "nbc sports", "amazon prime",
        "apple tv sports", "netflix sport", "ticket sales", "forbes value",
        "ownership group", "sports media", "rights deal", "apparel deal",
        "sports finance", "league deal", "team sale", "sold for",
    ],
    "athlete_entrepreneurship": [
        "athlete invest", "player invest", "athlete founder", "athlete brand",
        "athlete entrepreneur", "athlete venture", "athlete equity", "player equity",
        "athlete startup", "athlete business", "athlete backed", "athlete-backed",
        "athlete fund", "athlete vc", "retired athlete business", "athlete launches",
        "athlete partner", "athlete portfolio", "player ownership", "athlete stake",
        "off the field", "beyond the game", "player-owned", "athlete-owned",
    ],
    "deals": [
        "signs contract", "signed deal", "contract extension", "multi-year deal",
        "free agent signing", " traded ", "trade deal", "transfer fee",
        "sponsorship deal", "endorsement deal", "partnership announced",
        "acquisition", "merger", "takeover", "investment round",
        "funding round", "series a", "series b", "raises $", "valued at $",
        "record contract", "record deal", "record transfer",
    ],
}

_BUSINESS_SIGNALS = [
    "billion", "million", "deal", "invest", "fund", "equity", "stake",
    "revenue", "valuation", "rights", "sponsor", "partner", "launch", "brand",
]

_ATHLETE_NAMES = [
    "lebron", "mahomes", "brady", "messi", "ronaldo", "curry", "durant",
    "shaq", "jordan", "federer", "djokovic", "serena", "tiger woods",
    "mcilroy", "verstappen", "hamilton", "mayweather", "canelo", "fury",
    "beckham", "neymar", "mbappé", "mbappe",
]

_LEAGUES = [
    "nfl", "nba", "mlb", "nhl", "premier league", "la liga", "bundesliga",
    "serie a", "formula 1", "f1", "ufc", "pga", "masters", "wimbledon",
    "super bowl", "world cup", "champions league", "march madness", "nfl draft",
]

# ── Content angle templates (used for top-3 picks) ───────────────────────────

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
    (["private equity", "investment fund", "vc", "venture"],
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


# ── Parsing helpers ───────────────────────────────────────────────────────────

_NS = {
    "content": "http://purl.org/rss/1.0/modules/content/",
    "atom":    "http://www.w3.org/2005/Atom",
    "media":   "http://search.yahoo.com/mrss/",
}


def _clean(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 300:
        text = text[:297] + "…"
    return text


def _parse_date(el_published):
    if el_published is None:
        return datetime.now(tz=timezone.utc)
    raw = el_published.text or ""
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


# ── Categorisation & scoring ──────────────────────────────────────────────────

def categorise(title, summary):
    text = f"{title} {summary}".lower()
    scores = {k: sum(1 for kw in v if kw in text) for k, v in _KW.items()}
    best, top = max(scores.items(), key=lambda x: x[1])
    return best if top > 0 else "sports_events"


def content_score(story):
    text = f"{story['title']} {story['summary']}".lower()
    score = sum(3 for n in _ATHLETE_NAMES if n in text)
    score += sum(2 for lg in _LEAGUES if lg in text)
    score += sum(2 for s in _BUSINESS_SIGNALS if s in text)
    if story["category"] in ("sports_business", "athlete_entrepreneurship", "deals"):
        score += 4
    return score


# ── Main fetch function ───────────────────────────────────────────────────────

def fetch_all():
    stories = []
    seen_titles = set()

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

        # Support both RSS 2.0 (<channel><item>) and Atom (<entry>)
        items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")

        for item in items[:12]:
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

            pub_date = _parse_date(
                item.find("pubDate")
                or item.find("{http://www.w3.org/2005/Atom}published")
                or item.find("{http://www.w3.org/2005/Atom}updated")
            )

            category = categorise(title, summary)

            stories.append({
                "title":    title,
                "summary":  summary,
                "link":     link,
                "source":   cfg["source"],
                "category": category,
                "date":     pub_date,
                "date_str": pub_date.strftime("%-d %b · %H:%M UTC"),
                "angle":    "",   # filled in for top-3 only
            })

    stories.sort(key=lambda s: s["date"], reverse=True)

    # Attach content angles to top-3 picks (selected after scoring)
    scored = sorted(stories, key=content_score, reverse=True)

    # Try to pick from different categories for variety
    top3, seen_cats = [], set()
    for s in scored:
        if s["category"] not in seen_cats or len(top3) < 3:
            s["angle"] = _best_angle(s)
            top3.append(s)
            seen_cats.add(s["category"])
        if len(top3) == 3:
            break

    return stories, top3

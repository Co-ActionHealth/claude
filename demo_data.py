"""
Sample stories for demo/preview mode.
Replace with real fetch when running locally with internet access.
"""

from datetime import datetime, timezone, timedelta

_NOW = datetime.now(tz=timezone.utc)


def _ago(hours=0, minutes=0):
    dt = _NOW - timedelta(hours=hours, minutes=minutes)
    return dt, dt.strftime("%-d %b · %H:%M UTC")


def get_demo_stories():
    stories = []

    def add(title, summary, source, category, link, hours=0, minutes=0):
        dt, ds = _ago(hours, minutes)
        stories.append(dict(
            title=title, summary=summary, source=source,
            category=category, link=link,
            date=dt, date_str=ds, angle=""
        ))

    # ── Sports Events & Updates ───────────────────────────────────────────────
    add(
        "NFL Draft 2025: Record $47M Signing Bonus Headlines Night One",
        "The first overall pick commanded the largest signing bonus in NFL Draft history as quarterback class dominates Night One in Green Bay. Four QBs went in the top 10 for the first time since 1999.",
        "Front Office Sports", "sports_events",
        "https://frontofficesports.com/nfl-draft-2025-record-signing-bonus",
        hours=3,
    )
    add(
        "Champions League Semi-Final: Real Madrid vs Arsenal Set for Record Viewership",
        "Tuesday's tie is forecast to draw 280M global viewers — a UCL semi-final record. UK broadcaster TNT Sports confirmed a sell-out of hospitality packages at £8,500 per head.",
        "SportsPro Media", "sports_events",
        "https://www.sportspromedia.com/champions-league-semi-viewership",
        hours=5,
    )
    add(
        "NBA Playoffs: Golden State Warriors Eliminate Denver in 7-Game Thriller",
        "Stephen Curry's 42-point performance ends Denver's title defence. Series averaged 9.3M US viewers — up 18% year-on-year, making it the most-watched second-round series since 2019.",
        "ESPN", "sports_events",
        "https://www.espn.com/nba/playoffs-warriors-nuggets",
        hours=8,
    )
    add(
        "Formula 1 Miami Grand Prix: $75M Local Economic Impact Projected",
        "The fifth annual Miami Grand Prix is expected to generate a record $75M economic impact for South Florida, with 270,000 fans over the weekend. Corporate hospitality packages sold out in 48 hours.",
        "Reuters Sports", "sports_events",
        "https://www.reuters.com/sports/formula1/miami-gp-economic-impact",
        hours=10,
    )
    add(
        "PGA Championship: LIV-PGA Merger Talks Resurface Ahead of Major",
        "Ahead of this week's PGA Championship at Quail Hollow, senior officials from both tours confirmed merger talks are active, with a framework deal reportedly targeting completion by Q3.",
        "The Guardian", "sports_events",
        "https://www.theguardian.com/sport/pga-liv-merger-talks",
        hours=12,
    )
    add(
        "Wimbledon 2025 Prize Money Increased to Record £50M Total Purse",
        "The All England Club has confirmed a 15% increase in prize money, taking the total purse to £50M. Singles champions will each take home £3.1M — up from £2.7M in 2024.",
        "BBC Sport", "sports_events",
        "https://www.bbc.co.uk/sport/tennis/wimbledon-prize-money-2025",
        hours=14,
    )

    # ── Sports Business ───────────────────────────────────────────────────────
    add(
        "Netflix Acquires Exclusive Formula 1 Rights in $3B Blockbuster Deal",
        "Netflix has landed a five-year exclusive streaming deal for Formula 1 in North America worth an estimated $3 billion — a landmark moment that signals the streaming giant's aggressive pivot to live sport.",
        "Sportico", "sports_business",
        "https://sportico.com/business/media/netflix-formula1-rights-deal",
        hours=2,
    )
    add(
        "Premier League Clubs' Combined Revenue Hits £7.4B for First Time",
        "Deloitte's Annual Review of Football Finance reveals Premier League clubs generated a combined £7.4B in revenue in 2023-24, driven by a £3.1B domestic broadcast deal and record £1.1B international media rights.",
        "SportsPro Media", "sports_business",
        "https://www.sportspromedia.com/premier-league-revenue-deloitte",
        hours=6,
    )
    add(
        "Silver Lake Acquires 20% Stake in UFC Parent TKO Group for $2.8B",
        "Private equity giant Silver Lake has deepened its sports investment, acquiring a 20% stake in TKO Group Holdings — parent of UFC and WWE — valuing the entity at $14B.",
        "Front Office Sports", "sports_business",
        "https://frontofficesports.com/silver-lake-tko-group-stake",
        hours=9,
    )
    add(
        "NBA's New $76B Media Rights Deal: What It Means for Franchises and Athletes",
        "The NBA's landmark $76B, 11-year deal with NBC, Amazon and ESPN takes effect from 2025-26. Analysts estimate the deal will push average franchise values past $5B by 2027 and increase salary cap by ~40%.",
        "Sportico", "sports_business",
        "https://sportico.com/business/nba-media-rights-76-billion-impact",
        hours=11,
    )
    add(
        "Tiger Woods' TGL Golf League Signs $100M Title Sponsorship with SoFi",
        "Tomorrow's Golf League (TGL), the tech-driven indoor golf concept co-founded by Tiger Woods and Rory McIlroy, has signed SoFi Technologies as title sponsor in a reported $100M deal over five years.",
        "Forbes", "sports_business",
        "https://www.forbes.com/sites/sports/tgl-sofi-sponsorship",
        hours=16,
    )
    add(
        "Women's Sport Investment Reaches Record $1B in Q1 2025",
        "Investment in women's sport hit $1 billion in the first quarter of 2025 alone, according to Deloitte — already matching the full-year 2023 total. NWSL, WNBA and WSL clubs attracted the bulk of capital.",
        "Front Office Sports", "sports_business",
        "https://frontofficesports.com/womens-sport-investment-record-q1-2025",
        hours=20,
    )

    # ── Athlete Entrepreneurship ──────────────────────────────────────────────
    add(
        "LeBron James' SpringHill Company Valued at $1B After New Investment Round",
        "SpringHill Company, the media and entertainment firm co-founded by LeBron James and Maverick Carter, has raised a new round valuing the business at $1 billion. The round was led by RedBird Capital Partners.",
        "Forbes", "athlete_entrepreneurship",
        "https://www.forbes.com/sites/lebronjames-springhill-valuation",
        hours=4,
    )
    add(
        "Patrick Mahomes and Travis Kelce Back Kansas City Soccer Club Ownership Group",
        "Chiefs quarterback Patrick Mahomes and tight end Travis Kelce have joined an ownership consortium for a new Kansas City-based MLS expansion franchise, acquiring a reported 5% equity stake each.",
        "Front Office Sports", "athlete_entrepreneurship",
        "https://frontofficesports.com/mahomes-kelce-mls-ownership",
        hours=7,
    )
    add(
        "Naomi Osaka Launches Venture Fund Backing Minority-Owned Consumer Brands",
        "Tennis star Naomi Osaka has launched Hana Kuma Capital, a $30M venture fund focused on consumer brands founded by people of colour. First investments include three health-tech and two food-and-beverage startups.",
        "Forbes", "athlete_entrepreneurship",
        "https://www.forbes.com/sites/naomi-osaka-hana-kuma-capital",
        hours=13,
    )
    add(
        "Former NFL Stars Launch $200M Sports-Focused Private Equity Fund",
        "A group of retired NFL players including Larry Fitzgerald and Anquan Boldin have raised $200M for a private equity fund targeting sports technology, athlete health, and fan engagement businesses.",
        "Sportico", "athlete_entrepreneurship",
        "https://sportico.com/business/finance/nfl-players-pe-fund",
        hours=18,
    )
    add(
        "Serena Williams' Serena Ventures Achieves $2B Portfolio Valuation",
        "Serena Williams' venture capital firm Serena Ventures has seen its portfolio surpass $2 billion in combined company valuations. The fund's 80+ investments include Impossible Foods, Bumble, and MasterClass.",
        "Forbes", "athlete_entrepreneurship",
        "https://www.forbes.com/sites/serena-ventures-portfolio-milestone",
        hours=22,
    )

    # ── Deals ─────────────────────────────────────────────────────────────────
    add(
        "Kylian Mbappé Signs Record $400M Nike Boot Deal — Largest in Football History",
        "Nike has locked in Kylian Mbappé on a lifetime boot deal reported to be worth $400M — surpassing Cristiano Ronaldo's Nike deal to become the largest footwear endorsement in football history.",
        "The Guardian", "deals",
        "https://www.theguardian.com/football/mbappe-nike-lifetime-deal",
        hours=1,
    )
    add(
        "Ja Morant Signs $231M Supermax Extension with Memphis Grizzlies",
        "Memphis Grizzlies guard Ja Morant has signed a five-year, $231M supermax contract extension, fully guaranteed. The deal includes equity participation in the Grizzlies' new arena naming rights revenue.",
        "ESPN", "deals",
        "https://www.espn.com/nba/ja-morant-supermax-grizzlies",
        hours=5,
    )
    add(
        "Apple Watch Lands $300M Official Wearable Partnership with the NFL",
        "Apple has secured a five-year, $300M deal to become the NFL's official wearable technology partner. Apple Watch will be worn by all 32 clubs' coaching staffs on the sideline starting in 2025.",
        "CNBC Sports", "deals",
        "https://www.cnbc.com/sports/apple-nfl-wearable-partnership",
        hours=8,
    )
    add(
        "Saudi Arabia's PIF Acquires 25% Stake in Fenway Sports Group for $1.6B",
        "Saudi Arabia's Public Investment Fund has acquired a 25% stake in Fenway Sports Group — owners of Liverpool FC, Boston Red Sox and Pittsburgh Penguins — in a deal that values FSG at $6.4 billion.",
        "Reuters Sports", "deals",
        "https://www.reuters.com/sports/saudi-pif-fenway-sports-group-deal",
        hours=15,
    )
    add(
        "Cristiano Ronaldo Extends Al-Nassr Deal on €300M-Per-Year Terms",
        "Cristiano Ronaldo has extended his Al-Nassr contract by two further years on reported terms of €300M per year — keeping him in Saudi Arabia through to 2027 and extending his status as the world's highest-paid athlete.",
        "BBC Sport", "deals",
        "https://www.bbc.co.uk/sport/football/cristiano-ronaldo-al-nassr-extension",
        hours=19,
    )
    add(
        "Fanatics Acquires Topps for $500M in Trading Card Market Consolidation Play",
        "Fanatics has acquired iconic trading card brand Topps for $500M, completing its vertical integration of the sports memorabilia market. The deal gives Fanatics exclusive MLB, MLS and UFC card licenses.",
        "Sportico", "deals",
        "https://sportico.com/business/commerce/fanatics-topps-acquisition",
        hours=23,
    )

    stories.sort(key=lambda s: s["date"], reverse=True)
    return stories

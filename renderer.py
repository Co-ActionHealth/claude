"""
Renders the daily bulletin as a self-contained HTML file.
"""

from datetime import datetime, timezone

# ── Category metadata ─────────────────────────────────────────────────────────

CATS = {
    "sports_events": {
        "label": "Sports Events & Updates",
        "tag":   "EVENTS",
        "color": "#00b4d8",
        "bg":    "#00b4d81a",
        "icon":  "🏆",
    },
    "sports_business": {
        "label": "Sports Business",
        "tag":   "BUSINESS",
        "color": "#f4d03f",
        "bg":    "#f4d03f1a",
        "icon":  "💼",
    },
    "athlete_entrepreneurship": {
        "label": "Athlete Entrepreneurship",
        "tag":   "ENTREPRENEUR",
        "color": "#2ecc71",
        "bg":    "#2ecc711a",
        "icon":  "🚀",
    },
    "deals": {
        "label": "Deals & Contracts",
        "tag":   "DEALS",
        "color": "#e74c3c",
        "bg":    "#e74c3c1a",
        "icon":  "🤝",
    },
}

CAT_ORDER = ["sports_events", "sports_business", "athlete_entrepreneurship", "deals"]


# ── HTML helpers ──────────────────────────────────────────────────────────────

def _esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _pill(cat_key):
    c = CATS[cat_key]
    return (
        f'<span class="pill" style="background:{c["bg"]};color:{c["color"]};'
        f'border:1px solid {c["color"]}33">{c["tag"]}</span>'
    )


def _story_card(story, featured=False):
    c = CATS[story["category"]]
    cls = "story-card featured" if featured else "story-card"
    angle_block = ""
    if featured and story.get("angle"):
        angle_block = (
            f'<div class="angle-block">'
            f'<span class="angle-label">✏️ CONTENT ANGLE</span>'
            f'<p class="angle-text">{_esc(story["angle"])}</p>'
            f'</div>'
        )
    return f"""
<div class="{cls}" style="border-left:3px solid {c['color']}">
  <div class="card-meta">
    {_pill(story['category'])}
    <span class="source">{_esc(story['source'])}</span>
    <span class="date">{_esc(story['date_str'])}</span>
  </div>
  <a class="headline" href="{_esc(story['link'])}" target="_blank" rel="noopener">
    {_esc(story['title'])}
  </a>
  <p class="summary">{_esc(story['summary'])}</p>
  {angle_block}
  {'<a class="read-more" href="' + _esc(story['link']) + '" target="_blank" rel="noopener">Read full story →</a>' if featured else ''}
</div>"""


def _section(cat_key, stories):
    c = CATS[cat_key]
    items = [s for s in stories if s["category"] == cat_key]
    if not items:
        empty = '<p class="empty">No stories fetched for this category yet. Re-run to refresh.</p>'
        cards_html = empty
    else:
        cards_html = "\n".join(_story_card(s) for s in items)

    return f"""
<section class="cat-section">
  <div class="cat-header" style="border-bottom:2px solid {c['color']}">
    <span class="cat-icon">{c['icon']}</span>
    <h2 class="cat-title" style="color:{c['color']}">{c['label'].upper()}</h2>
    <span class="cat-count" style="color:{c['color']}">{len(items)}</span>
  </div>
  <div class="cards">
    {cards_html}
  </div>
</section>"""


# ── Full page ─────────────────────────────────────────────────────────────────

_CSS = """
:root {
  --bg:       #080c10;
  --surface:  #0f1419;
  --surface2: #161d26;
  --border:   #1e2d3d;
  --text:     #e8edf2;
  --muted:    #6b7f94;
  --accent:   #00b4d8;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  background: var(--bg);
  color: var(--text);
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  font-size: 14px;
  line-height: 1.6;
}
a { color: inherit; text-decoration: none; }

/* ── Header ── */
.site-header {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  padding: 20px 32px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: sticky; top: 0; z-index: 100;
}
.brand { display: flex; flex-direction: column; gap: 2px; }
.brand-name {
  font-size: 18px; font-weight: 800; letter-spacing: 2px;
  background: linear-gradient(90deg, #00b4d8, #2ecc71);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text;
}
.brand-sub { font-size: 10px; letter-spacing: 3px; color: var(--muted); text-transform: uppercase; }
.header-right { text-align: right; }
.header-date { font-size: 13px; font-weight: 600; color: var(--text); }
.header-time { font-size: 11px; color: var(--muted); margin-top: 2px; }
.live-dot {
  display: inline-block; width: 7px; height: 7px;
  background: #2ecc71; border-radius: 50%;
  margin-right: 6px; animation: pulse 2s infinite;
}
@keyframes pulse {
  0%, 100% { opacity: 1; } 50% { opacity: 0.3; }
}

/* ── Layout ── */
.container { max-width: 1200px; margin: 0 auto; padding: 0 24px 48px; }

/* ── Top 3 picks (the hero) ── */
.picks-section { padding: 36px 0 28px; }
.section-label {
  font-size: 10px; letter-spacing: 3px; color: var(--muted);
  text-transform: uppercase; margin-bottom: 6px; font-weight: 700;
}
.picks-title {
  font-size: 26px; font-weight: 800; letter-spacing: -0.5px;
  margin-bottom: 6px;
}
.picks-subtitle { font-size: 13px; color: var(--muted); margin-bottom: 22px; max-width: 720px; }
.picks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 14px;
}

/* ── Category sections (denser, list-style) ── */
.categories { display: flex; flex-direction: column; gap: 32px; padding-top: 8px; }
.divider {
  height: 1px; background: var(--border); margin: 8px 0 28px;
}
.cat-header {
  display: flex; align-items: center; gap: 10px;
  padding-bottom: 10px; margin-bottom: 12px;
}
.cat-icon { font-size: 16px; }
.cat-title { font-size: 11px; font-weight: 800; letter-spacing: 2px; }
.cat-count {
  margin-left: auto; font-size: 10px; font-weight: 700;
  letter-spacing: 1px; opacity: 0.7;
}
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
  gap: 10px;
}

/* ── Story card (compact list-card) ── */
.story-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 12px 14px;
  display: flex; flex-direction: column; gap: 6px;
  transition: background 0.15s, transform 0.15s;
}
.story-card:hover {
  background: var(--surface2);
  transform: translateY(-1px);
}
.story-card.featured {
  background: var(--surface2);
  border-color: #1e3a4a;
  padding: 18px 20px;
  gap: 10px;
}
.card-meta { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.pill {
  font-size: 9px; font-weight: 800; letter-spacing: 1.5px;
  padding: 2px 7px; border-radius: 3px; text-transform: uppercase;
  white-space: nowrap;
}
.source { font-size: 11px; font-weight: 600; color: var(--muted); }
.date { font-size: 11px; color: var(--muted); margin-left: auto; white-space: nowrap; }
.headline {
  font-size: 14px; font-weight: 700; line-height: 1.35;
  color: var(--text); display: block;
  transition: color 0.15s;
}
.story-card.featured .headline { font-size: 16px; line-height: 1.4; }
.headline:hover { color: var(--accent); }
.summary {
  font-size: 12.5px; color: var(--muted); line-height: 1.55;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
  overflow: hidden;
}
.story-card.featured .summary { -webkit-line-clamp: 3; font-size: 13px; }
.read-more {
  font-size: 11px; font-weight: 600; color: var(--accent);
  margin-top: 2px; letter-spacing: 0.3px;
}
.read-more:hover { text-decoration: underline; }
.empty { font-size: 13px; color: var(--muted); font-style: italic; padding: 12px 0; }

/* ── Content angle block ── */
.angle-block {
  background: #0d1f2d;
  border: 1px solid #1a3a52;
  border-radius: 6px;
  padding: 12px 14px;
  display: flex; flex-direction: column; gap: 6px;
}
.angle-label {
  font-size: 9px; font-weight: 800; letter-spacing: 2px;
  color: #f4d03f; text-transform: uppercase;
}
.angle-text { font-size: 12px; color: #a0bcd0; line-height: 1.6; }

/* ── Footer ── */
.footer {
  border-top: 1px solid var(--border);
  margin-top: 48px; padding: 24px 32px;
  font-size: 11px; color: var(--muted);
  display: flex; justify-content: space-between; align-items: center;
}

/* ── Responsive ── */
@media (max-width: 700px) {
  .site-header { flex-direction: column; gap: 12px; text-align: center; }
  .header-right { text-align: center; }
  .container { padding: 0 16px 48px; }
  .date { display: none; }
}
"""


def render(stories, top3, output_path="bulletin.html"):
    now = datetime.now(tz=timezone.utc)
    date_long = now.strftime("%A, %B %-d %Y")
    generated = now.strftime("%H:%M UTC")

    # Top 3 picks HTML
    picks_html = "\n".join(_story_card(s, featured=True) for s in top3)
    if not picks_html:
        picks_html = '<p class="empty">Run again once feeds are reachable.</p>'

    # Category sections
    cats_html = "\n".join(_section(k, stories) for k in CAT_ORDER)

    total = len(stories)

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Athlete Venture Studio — Daily Sports Business Intelligence Brief">
  <title>AVS Daily Brief · {date_long}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
  <style>{_CSS}</style>
</head>
<body>

<header class="site-header">
  <div class="brand">
    <div class="brand-name">ATHLETE VENTURE STUDIO</div>
    <div class="brand-sub">Daily Sports Business Intelligence Brief</div>
  </div>
  <div class="header-right">
    <div class="header-date">{date_long}</div>
    <div class="header-time">
      <span class="live-dot"></span>Updated {generated} · {total} stories
    </div>
  </div>
</header>

<div class="container">

  <!-- ── Top 3 Content Picks ── -->
  <div class="picks-section">
    <div class="section-label">Morning Brief</div>
    <div class="picks-title">3 STORIES TO CREATE CONTENT AROUND TODAY</div>
    <div class="picks-subtitle">Highest-impact stories for your channels — ranked by audience relevance and sports business angle.</div>
    <div class="picks-grid">
      {picks_html}
    </div>
  </div>

  <div class="divider"></div>

  <!-- ── Full Feed by Category ── -->
  <div class="section-label">Full Daily Feed</div>
  <div class="categories">
    {cats_html}
  </div>

</div>

<footer class="footer">
  <span>Athlete Venture Studio · Sports Business Intelligence</span>
  <span>Generated {now.strftime("%-d %b %Y · %H:%M UTC")} · {total} stories across 4 categories</span>
</footer>

</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(page)

    return output_path

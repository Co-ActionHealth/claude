#!/usr/bin/env python3
"""
Athlete Venture Studio — Daily Sports Business Bulletin
Usage:
  python3 bulletin.py            # live fetch
  python3 bulletin.py --demo     # demo/preview mode with sample data
  python3 bulletin.py out.html   # custom output path
"""

import sys
from renderer import render

# Hard cap per category so the dashboard stays scannable
MAX_PER_CATEGORY = 5

OUTPUT = "bulletin.html"
DEMO = False

for arg in sys.argv[1:]:
    if arg == "--demo":
        DEMO = True
    elif not arg.startswith("-"):
        OUTPUT = arg

print("Athlete Venture Studio — Daily Sports Business Bulletin")
print("=" * 54)

if DEMO:
    print("Running in demo mode (sample data)…\n")
    from demo_data import get_demo_stories
    stories = get_demo_stories()
else:
    print("Fetching live stories from all sources…\n")
    from fetcher import fetch_all
    stories, _live_top3 = fetch_all()
    if len(stories) < 4:
        print(f"\n⚠  Only {len(stories)} live stories passed the filter — falling back to demo data so the page isn't empty.")
        from demo_data import get_demo_stories
        stories = get_demo_stories()

from fetcher import content_score, _best_angle

# Sort by content score within each category, then trim
by_cat: dict = {}
for s in stories:
    by_cat.setdefault(s["category"], []).append(s)

trimmed = []
for cat, items in by_cat.items():
    items.sort(key=content_score, reverse=True)
    trimmed.extend(items[:MAX_PER_CATEGORY])

# Resort the trimmed set by date for the final feed
trimmed.sort(key=lambda s: s["date"], reverse=True)

# Pick top 3 (highest content score, one per category if possible)
scored = sorted(trimmed, key=content_score, reverse=True)
top3, seen_cats = [], set()
for s in scored:
    if s["category"] not in seen_cats or len(top3) < 3:
        s["angle"] = _best_angle(s)
        top3.append(s)
        seen_cats.add(s["category"])
    if len(top3) == 3:
        break

print(f"\n✓ {len(trimmed)} stories selected (capped at {MAX_PER_CATEGORY} per category)")
for cat in sorted(by_cat):
    kept = sum(1 for s in trimmed if s["category"] == cat)
    print(f"  · {cat}: {kept}")

print(f"\nRendering → {OUTPUT}")
render(trimmed, top3, OUTPUT)
print(f"✓ Done. Open {OUTPUT} in your browser.\n")

if DEMO:
    print("Tip: run without --demo flag for live news (requires internet access).")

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
        print(f"\n⚠  Only {len(stories)} live stories — falling back to demo data so the page isn't empty.")
        from demo_data import get_demo_stories
        stories = get_demo_stories()

# Score and pick top 3 with category variety
from fetcher import content_score, _best_angle

scored = sorted(stories, key=content_score, reverse=True)
top3, seen_cats = [], set()
for s in scored:
    if s["category"] not in seen_cats or len(top3) < 3:
        s["angle"] = _best_angle(s)
        top3.append(s)
        seen_cats.add(s["category"])
    if len(top3) == 3:
        break

# Stats
cats: dict = {}
for s in stories:
    cats.setdefault(s["category"], []).append(s)

print(f"✓ {len(stories)} stories ready")
for cat, items in sorted(cats.items()):
    print(f"  · {cat}: {len(items)}")

print(f"\nRendering → {OUTPUT}")
render(stories, top3, OUTPUT)
print(f"✓ Done. Open {OUTPUT} in your browser.\n")

if DEMO:
    print("Tip: run without --demo flag for live news (requires internet access).")

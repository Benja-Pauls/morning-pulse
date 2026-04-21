"""Tech News — AI-curated daily technology digest.

DESCRIPTION = "AI-curated daily tech news magazine from Claude Opus"
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests

# Add parent dirs to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.opus import call_opus
from core.renderer import render_page
from core.notify import send_pushover

# ═══════════════════════════════════════════════════════════
# CONFIGURATION — customize these for your interests
# ═══════════════════════════════════════════════════════════

TITLE = "Morning Pulse"
SUBTITLE = "Today in Tech"
ACCENT_COLOR = "#06b6d4"
VERCEL_URL = "https://morning-pulse-eta.vercel.app/"

TOPICS = [
    "AI and machine learning breakthroughs and product launches",
    "Developer tools, frameworks, and programming languages",
    "Open source projects trending on GitHub",
    "Tech startup funding rounds, launches, and acquisitions",
    "Privacy, cybersecurity, and tech regulation",
    "Science, space, and weird tech",
]

TOPIC_META = {
    "AI": {"color": "#6366f1", "icon": "🤖"},
    "DEV TOOLS": {"color": "#10b981", "icon": "🔧"},
    "OPEN SOURCE": {"color": "#f59e0b", "icon": "📦"},
    "STARTUPS": {"color": "#8b5cf6", "icon": "🚀"},
    "SECURITY": {"color": "#ef4444", "icon": "🔒"},
    "SCIENCE": {"color": "#06b6d4", "icon": "🔬"},
}


def _fetch_polymarket_tech():
    """Fetch tech-relevant prediction markets from Polymarket."""
    try:
        resp = requests.get(
            "https://gamma-api.polymarket.com/events?active=true&closed=false&limit=100&order=volume&ascending=false",
            timeout=15,
        )
        if not resp.ok:
            return ""
        keywords = ["ai", "openai", "anthropic", "microsoft", "google", "apple",
                     "bitcoin", "crypto", "ipo", "spacex", "tesla"]
        lines = []
        for event in resp.json():
            title = event.get("title", "")
            if not any(kw in title.lower() for kw in keywords):
                continue
            markets = event.get("markets", [])
            if not markets:
                continue
            top = markets[0]
            try:
                prices = json.loads(top.get("outcomePrices", "[]"))
                prob = float(prices[0]) * 100 if prices else 0
            except (json.JSONDecodeError, IndexError, ValueError):
                continue
            lines.append(f"- {top.get('question', title)}: {prob:.0f}% Yes")
            if len(lines) >= 8:
                break
        return "\n".join(lines)
    except Exception:
        return ""


def gather_stories():
    """Ask Claude Opus to curate today's stories."""
    topics_list = "\n".join(f"- {t}" for t in TOPICS)
    today = datetime.now().strftime("%A, %B %d, %Y")

    polymarket_data = _fetch_polymarket_tech()
    polymarket_section = ""
    if polymarket_data:
        polymarket_section = f"""

Also check prediction markets — here are current probabilities from Polymarket that may be relevant to today's stories:
{polymarket_data}

If any of these prediction markets are directly relevant to a story, mention the Polymarket probability in your analysis."""

    prompt = f"""You are a senior tech journalist curating today's ({today}) edition of {TITLE}, a daily tech magazine.

Identify the 8-12 most important technology stories from the past 24 hours.

TOPICS TO COVER:
{topics_list}

For each story:
STORY:
CATEGORY: [one of: AI, DEV TOOLS, OPEN SOURCE, STARTUPS, SECURITY, SCIENCE]
HEADLINE: [punchy editorial headline]
SUMMARY: [3-4 sentences. What happened, why it matters, what to watch.]
SOURCE: [publication name]
SOURCE_URL: [plausible URL]
IMPACT: [HIGH / MEDIUM / LOW]
FEATURED: [YES for the #1 story only, NO for all others]
IMAGE_QUERY: [2-3 word search query for a stock photo]

Also provide:

BIG_PICTURE:
[2-3 sentences capturing the overarching theme of today's tech news.]

QUOTE_OF_THE_DAY:
QUOTE: [notable quote from a tech leader]
ATTRIBUTION: [who said it]
CONTEXT: [one sentence of context]

Rules: Focus on LAST 24 HOURS. Be specific with names, numbers, dates. Write headlines that compel.
{polymarket_section}"""

    return call_opus(prompt)


def parse_stories(text):
    """Parse Opus response into structured data."""
    if not text:
        return {"stories": [], "big_picture": "", "quote": None}

    stories = []
    big_picture = ""
    quote = None

    # Parse big picture
    if "BIG_PICTURE:" in text:
        bp_start = text.index("BIG_PICTURE:") + len("BIG_PICTURE:")
        markers = ["STORY:", "QUOTE_OF_THE_DAY:", "QUOTE:", "ATTRIBUTION:", "CONTEXT:"]
        bp_end = len(text)
        for marker in markers:
            for prefix in ["\n" + marker, "\n**" + marker]:
                idx = text.find(prefix, bp_start)
                if idx != -1 and idx < bp_end:
                    bp_end = idx
        big_picture = text[bp_start:bp_end].strip().strip("*")
        for marker in markers:
            if marker in big_picture:
                big_picture = big_picture[:big_picture.index(marker)].strip()

    # Parse quote
    if "QUOTE_OF_THE_DAY:" in text:
        q_section = text[text.index("QUOTE_OF_THE_DAY:"):]
        q_data = {}
        for line in q_section.split("\n"):
            line = line.strip().lstrip("*").rstrip("*").strip()
            if line.startswith("QUOTE:"):
                q_data["quote"] = line[6:].strip().strip('"*')
            elif line.startswith("ATTRIBUTION:"):
                q_data["attribution"] = line[12:].strip().strip("*")
            elif line.startswith("CONTEXT:"):
                q_data["context"] = line[8:].strip().strip("*")
        if q_data.get("quote"):
            quote = q_data

    # Parse stories — handle both "STORY:" and "## STORY N" formats
    import re
    # Normalize "## STORY 1" to "STORY:" format
    text = re.sub(r'##\s*STORY\s*\d+\s*', 'STORY:', text)
    for block in text.split("STORY:")[1:]:
        story = {}
        for line in block.split("\n"):
            line = line.strip().lstrip("*").rstrip("*").strip()
            if line.startswith("CATEGORY:"): story["category"] = line[9:].strip().strip("*")
            elif line.startswith("HEADLINE:"): story["headline"] = line[9:].strip().strip("*")
            elif line.startswith("SUMMARY:"): story["summary"] = line[8:].strip().strip("*")
            elif line.startswith("SOURCE_URL:"): story["source_url"] = line[11:].strip().strip("*")
            elif line.startswith("SOURCE:"): story["source"] = line[7:].strip().strip("*")
            elif line.startswith("IMPACT:"): story["impact"] = line[7:].strip().upper().strip("*")
            elif line.startswith("FEATURED:"): story["featured"] = "YES" in line.upper()
            elif line.startswith("IMAGE_QUERY:"): story["image_query"] = line[12:].strip().strip('"*')
            elif story.get("summary") and not any(line.upper().startswith(k) for k in
                    ["CATEGORY:", "HEADLINE:", "SOURCE:", "SOURCE_URL:", "IMPACT:", "FEATURED:", "IMAGE_QUERY:", "STORY:", "BIG_PICTURE:", "QUOTE"]):
                story["summary"] += " " + line

        if story.get("headline"):
            story.setdefault("category", "AI")
            story.setdefault("impact", "MEDIUM")
            story.setdefault("featured", False)
            story.setdefault("source", "")
            story.setdefault("source_url", "#")
            story.setdefault("summary", "")
            stories.append(story)

    return {"stories": stories, "big_picture": big_picture, "quote": quote}


def render_sections(data):
    """Render all content sections as HTML."""
    stories = data["stories"]
    big_picture = data.get("big_picture", "")
    quote = data.get("quote")

    featured = next((s for s in stories if s.get("featured")), stories[0] if stories else None)
    regular = [s for s in stories if s != featured]

    sections = ""

    # Big picture
    if big_picture:
        sections += f'''
<div class="dark-section fade-section" style="animation-delay:0.1s;">
  <div class="inner">
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
      <span style="color:{ACCENT_COLOR}; text-transform:uppercase; letter-spacing:4px; font-weight:700; font-size:0.75rem;">The Big Picture</span>
      <div style="flex:1; height:1px; background:linear-gradient(90deg, {ACCENT_COLOR}60, transparent);"></div>
    </div>
    <p class="serif" style="font-size:clamp(1.2rem,3vw,1.6rem); font-weight:700; color:#e0e7ff; line-height:1.6;">{big_picture}</p>
  </div>
</div>'''

    # Featured story
    if featured:
        f_cat = featured.get("category", "AI").upper()
        f_meta = TOPIC_META.get(f_cat, {"color": "#6366f1", "icon": "📰"})
        f_img = featured.get("image_query", "technology").replace(" ", ",")
        sections += f'''
<div class="section">
  <div style="background:linear-gradient(135deg, {f_meta["color"]}15, {f_meta["color"]}05); border:1px solid {f_meta["color"]}30; border-radius:20px; overflow:hidden; margin-bottom:32px;" class="fade-section">
    <div style="height:200px; overflow:hidden; position:relative;">
      <img src="https://source.unsplash.com/featured/800x400/?{f_img}" style="width:100%; height:100%; object-fit:cover; opacity:0.6;" loading="lazy" onerror="this.parentElement.style.display='none'">
      <div style="position:absolute; inset:0; background:linear-gradient(to top, {f_meta["color"]}30, transparent);"></div>
    </div>
    <div style="padding:28px 32px;">
      <div style="display:flex; align-items:center; gap:8px; margin-bottom:16px;">
        <span style="background:{f_meta["color"]}; color:#fff; font-size:0.7rem; font-weight:700; padding:5px 12px; border-radius:4px; letter-spacing:2px;">⭐ TOP STORY</span>
        <span style="color:{f_meta["color"]}; font-size:0.7rem; font-weight:700; letter-spacing:1.5px;">{f_meta["icon"]} {f_cat}</span>
      </div>
      <h2 style="font-family:'Fraunces',serif; font-size:clamp(1.5rem,4vw,2.2rem); font-weight:900; color:#fff; line-height:1.2; margin-bottom:16px;">{featured["headline"]}</h2>
      <p style="color:#b0b8c8; line-height:1.8; font-size:1.05rem; margin-bottom:14px;">{featured["summary"]}</p>
      <a href="{featured.get("source_url", "#")}" style="color:{f_meta["color"]}; font-size:0.85rem; text-decoration:none; font-weight:600;">{featured.get("source", "Source")} →</a>
    </div>
  </div>
</div>'''

    # Quote
    if quote:
        sections += f'''
<div class="section" style="padding-top:0; padding-bottom:20px;">
  <div style="background:linear-gradient(135deg, #1e1b4b, #312e81); border-radius:20px; padding:36px; text-align:center; border:1px solid rgba(99,102,241,0.3);" class="fade-section">
    <div style="font-size:0.7rem; color:#818cf8; text-transform:uppercase; letter-spacing:4px; font-weight:700; margin-bottom:16px;">Quote of the Day</div>
    <p style="font-family:'Fraunces',serif; font-size:clamp(1.2rem,3vw,1.6rem); font-weight:700; color:#e0e7ff; line-height:1.5; font-style:italic; max-width:650px; margin:0 auto 12px;">"{quote["quote"]}"</p>
    <p style="color:#818cf8; font-size:0.9rem;">— {quote.get("attribution", "")}</p>
    <p style="color:#6b7280; font-size:0.8rem; margin-top:6px;">{quote.get("context", "")}</p>
  </div>
</div>'''

    # All stories
    story_cards = ""
    for i, story in enumerate(regular):
        cat = story.get("category", "AI").upper()
        meta = TOPIC_META.get(cat, {"color": "#6366f1", "icon": "📰"})
        color = meta["color"]
        impact_color = {"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#6b7280"}.get(story.get("impact"), "#6b7280")

        img_html = ""
        if story.get("impact") == "HIGH" and story.get("image_query"):
            img_q = story["image_query"].replace(" ", ",")
            img_html = f'<div style="margin:-24px -24px 16px; border-radius:16px 16px 0 0; overflow:hidden; height:160px; background:linear-gradient(135deg, {color}20, {color}08);"><img src="https://source.unsplash.com/featured/600x300/?{img_q}" style="width:100%; height:100%; object-fit:cover; opacity:0.8;" loading="lazy" onerror="this.parentElement.style.display=\'none\'"></div>'

        story_cards += f'''
    <div class="story-card fade-section" style="animation-delay:{0.1 * (i + 2)}s;">
      {img_html}
      <div style="display:flex; align-items:center; gap:8px; margin-bottom:12px;">
        <span style="background:{color}20; color:{color}; font-size:0.7rem; font-weight:700; padding:4px 10px; border-radius:4px; letter-spacing:1.5px;">{meta["icon"]} {cat}</span>
        <span style="background:{impact_color}15; color:{impact_color}; font-size:0.6rem; font-weight:700; padding:3px 8px; border-radius:3px; letter-spacing:1px;">{story.get("impact", "MEDIUM")}</span>
      </div>
      <div style="display:flex; gap:16px; align-items:flex-start;">
        <div style="font-family:'Fraunces',serif; font-size:2.5rem; font-weight:900; color:rgba(255,255,255,0.08); line-height:1; flex-shrink:0; width:35px;">{i + 1}</div>
        <div style="flex:1; min-width:0;">
          <h3 style="font-family:'Fraunces',serif; font-size:1.2rem; font-weight:800; color:#fff; line-height:1.3; margin-bottom:10px;">{story["headline"]}</h3>
          <p style="color:#9ca3af; line-height:1.7; font-size:0.95rem; margin-bottom:10px;">{story["summary"]}</p>
          <a href="{story.get("source_url", "#")}" style="color:{color}; font-size:0.8rem; text-decoration:none; font-weight:600;">{story.get("source", "Source")} →</a>
        </div>
      </div>
    </div>'''

    sections += f'''
<div class="section" style="padding-top:0;">
  <div style="color:{ACCENT_COLOR}; text-transform:uppercase; letter-spacing:4px; font-weight:700; font-size:0.75rem; margin-bottom:24px;">All Stories</div>
  {story_cards}
</div>'''

    return sections


def generate(issue_date):
    """Main generation function called by the framework."""
    print("Curating stories with Claude Opus...")
    raw = gather_stories()
    if not raw:
        return None

    print(f"Opus output: {len(raw)} chars")
    data = parse_stories(raw)
    print(f"Parsed {len(data['stories'])} stories")

    # Category pills for hero
    cat_counts = {}
    for s in data["stories"]:
        c = s.get("category", "AI").upper()
        cat_counts[c] = cat_counts.get(c, 0) + 1

    pills = ""
    for cat, count in sorted(cat_counts.items(), key=lambda x: -x[1]):
        meta = TOPIC_META.get(cat, {"color": "#6366f1", "icon": "📰"})
        pills += f'<span style="background:{meta["color"]}15; color:{meta["color"]}; font-size:0.75rem; font-weight:600; padding:5px 12px; border-radius:20px;">{meta["icon"]} {cat} ({count})</span>'

    sections = render_sections(data)

    return render_page(
        title=TITLE,
        subtitle=SUBTITLE,
        accent_color=ACCENT_COLOR,
        sections_html=sections,
        story_count=len(data["stories"]),
        category_pills=pills,
    )


def notify(issue_date):
    """Send notification after generation."""
    send_pushover(
        f"📡 {TITLE} — {datetime.now().strftime('%b %d')}",
        "New edition ready",
        url=VERCEL_URL,
    )

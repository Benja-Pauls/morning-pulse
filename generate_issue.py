#!/usr/bin/env python3
"""Generate a Morning Pulse issue — AI-curated daily tech magazine.

Claude Opus reads the latest tech news, curates the top stories,
writes editorial summaries, and renders a beautiful magazine-style HTML page.

Usage:
  python generate_issue.py
  python generate_issue.py --date 2026-04-17
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Load env from sibling Stock_Portfolio dir or local
STOCK_DIR = Path(__file__).parent.parent / "Stock_Portfolio"
from dotenv import load_dotenv
if (STOCK_DIR / ".env").exists():
    load_dotenv(STOCK_DIR / ".env")
elif Path(".env").exists():
    load_dotenv()

import requests as req
import re

# ═══════════════════════════════════════════════════════════════
# CONFIGURATION — customize these for your interests
# ═══════════════════════════════════════════════════════════════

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

# Auth script — outside f-strings to avoid brace issues
AUTH_SCRIPT = r"""
function getCookie(n) {
  var m = document.cookie.match(new RegExp("(?:^|;\s*)" + n + "=([^;]*)"));
  return m ? m[1] : null;
}
if (getCookie("mp_auth") === "1") {
  document.addEventListener("DOMContentLoaded", function() {
    document.getElementById("login").style.display = "none";
    document.getElementById("content").style.display = "block";
  });
}
async function unlock() {
  var p = document.getElementById("pin").value;
  try {
    var r = await fetch("/api/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({pin: p})
    });
    if (r.ok) {
      document.getElementById("login").style.display = "none";
      document.getElementById("content").style.display = "block";
    } else {
      document.getElementById("err").style.display = "block";
      document.getElementById("pin").value = "";
      document.getElementById("pin").focus();
    }
  } catch(e) {
    document.getElementById("login").style.display = "none";
    document.getElementById("content").style.display = "block";
  }
}
"""


def generate_stories():
    """Call Claude Opus to curate today's top tech stories."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY not set")
        return None

    import anthropic
    client = anthropic.Anthropic(api_key=api_key)

    topics_list = "\n".join(f"- {t}" for t in TOPICS)
    today = datetime.now().strftime("%A, %B %d, %Y")

    prompt = f"""You are a senior tech journalist curating today's ({today}) edition of Morning Pulse, a daily tech magazine.

Your job: identify the 8-12 most important, interesting, or surprising technology stories from the past 24 hours.

TOPICS TO COVER (aim for at least one story per category):
{topics_list}

For each story, provide ALL of these fields in this exact format:

STORY:
CATEGORY: [one of: AI, DEV TOOLS, OPEN SOURCE, STARTUPS, SECURITY, SCIENCE]
HEADLINE: [punchy editorial headline — think Wired or The Verge, not a press release]
SUMMARY: [3-4 sentences. What happened, why it matters, and what to watch next. Be specific with names, numbers, and dates.]
SOURCE: [the publication or website name, e.g. "TechCrunch", "The Verge", "Reuters"]
SOURCE_URL: [a plausible URL for the story — must be a real domain like techcrunch.com, theverge.com, etc.]
IMPACT: [HIGH / MEDIUM / LOW — how much this affects the tech industry]
FEATURED: [YES if this is the #1 story of the day, NO for all others. Only ONE story should be YES.]
IMAGE_QUERY: [2-3 word search query for a relevant stock photo, e.g. "robot arm", "server room", "rocket launch", "cybersecurity lock", "DNA strand", "startup office"]

Also provide these two special sections:

BIG_PICTURE:
[2-3 sentences capturing the overarching theme or mood of today's tech news. What's the narrative thread connecting the biggest stories? Write this like the opening paragraph of a magazine editor's letter.]

QUOTE_OF_THE_DAY:
QUOTE: [a notable quote from a tech leader, researcher, or founder from today's news]
ATTRIBUTION: [who said it and their title]
CONTEXT: [one sentence of context]

RULES:
- Focus on stories from the LAST 24 HOURS — not evergreen content
- Prioritize stories that affect developers, founders, and tech workers
- Include at least one story most people will have missed (the "hidden gem")
- Be specific: names, version numbers, funding amounts, user counts
- Write headlines that make people want to read — not clickbait, but compelling
- The FEATURED story should be the single most important thing that happened today"""

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=5000,
        messages=[{"role": "user", "content": prompt}],
    )

    return response.content[0].text


def parse_stories(text):
    """Parse Claude's response into structured data."""
    if not text:
        return {"stories": [], "big_picture": "", "quote": None}

    stories = []
    big_picture = ""
    quote = None

    # Parse big picture — stop at any known section marker
    if "BIG_PICTURE:" in text:
        bp_start = text.index("BIG_PICTURE:") + len("BIG_PICTURE:")
        # Find the earliest next section
        markers = ["STORY:", "QUOTE_OF_THE_DAY:", "QUOTE:", "ATTRIBUTION:", "CONTEXT:"]
        bp_end = len(text)
        for marker in markers:
            idx = text.find("\n" + marker, bp_start)
            if idx == -1:
                idx = text.find("\n**" + marker, bp_start)  # handle **MARKER: format
            if idx != -1 and idx < bp_end:
                bp_end = idx
        big_picture = text[bp_start:bp_end].strip().strip("*").strip()
        # Remove any stray field labels that leaked in
        for marker in markers:
            if marker in big_picture:
                big_picture = big_picture[:big_picture.index(marker)].strip()

    # Parse quote
    if "QUOTE_OF_THE_DAY:" in text:
        q_section = text[text.index("QUOTE_OF_THE_DAY:"):]
        q_lines = q_section.split("\n")
        q_data = {}
        for line in q_lines:
            line = line.strip().lstrip("*").rstrip("*").strip()
            if line.startswith("QUOTE:"):
                q_data["quote"] = line[6:].strip().strip('"').strip("*")
            elif line.startswith("ATTRIBUTION:"):
                q_data["attribution"] = line[12:].strip().strip("*")
            elif line.startswith("CONTEXT:"):
                q_data["context"] = line[8:].strip().strip("*")
        if q_data.get("quote"):
            quote = q_data

    # Parse stories
    story_blocks = text.split("STORY:")
    for block in story_blocks[1:]:  # skip first (before first STORY:)
        story = {}
        for line in block.split("\n"):
            line = line.strip().lstrip("*").rstrip("*").strip()
            if line.startswith("CATEGORY:"):
                story["category"] = line[9:].strip().strip("*")
            elif line.startswith("HEADLINE:"):
                story["headline"] = line[9:].strip().strip("*")
            elif line.startswith("SUMMARY:"):
                story["summary"] = line[8:].strip().strip("*")
            elif line.startswith("SOURCE:"):
                story["source"] = line[7:].strip().strip("*")
            elif line.startswith("SOURCE_URL:"):
                story["source_url"] = line[11:].strip().strip("*")
            elif line.startswith("IMPACT:"):
                story["impact"] = line[7:].strip().upper().strip("*")
            elif line.startswith("FEATURED:"):
                story["featured"] = "YES" in line.upper()
            elif line.startswith("IMAGE_QUERY:"):
                story["image_query"] = line[12:].strip().strip('"').strip("*")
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


def render_html(data):
    """Render stories into editorial magazine HTML."""
    now = datetime.now()
    stories = data["stories"]
    big_picture = data.get("big_picture", "")
    quote = data.get("quote")

    # Featured story
    featured = next((s for s in stories if s.get("featured")), stories[0] if stories else None)
    regular = [s for s in stories if s != featured]

    # Build story cards
    story_cards = ""
    for i, story in enumerate(regular):
        cat = story.get("category", "AI").upper()
        meta = TOPIC_META.get(cat, {"color": "#6366f1", "icon": "📰"})
        color = meta["color"]
        icon = meta["icon"]
        impact_color = {"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#6b7280"}.get(story.get("impact", "MEDIUM"), "#6b7280")

        # Image for HIGH impact stories
        img_query = story.get("image_query", "technology").replace(" ", ",")
        img_html = ""
        if story.get("impact") == "HIGH" and img_query:
            img_url = f"https://source.unsplash.com/featured/600x300/?{img_query}"
            img_html = f'<div style="margin:-24px -24px 16px; border-radius:16px 16px 0 0; overflow:hidden; height:160px; background:linear-gradient(135deg, {color}20, {color}08);"><img src="{img_url}" style="width:100%; height:100%; object-fit:cover; opacity:0.8;" loading="lazy" onerror="this.parentElement.style.display=\'none\'"></div>'

        story_cards += f'''
    <div class="story-card fade-section" style="animation-delay: {0.1 * (i + 2)}s;">
      {img_html}
      <div style="display:flex; align-items:center; gap:8px; margin-bottom:12px;">
        <span style="background:{color}20; color:{color}; font-size:0.7rem; font-weight:700; padding:4px 10px; border-radius:4px; letter-spacing:1.5px;">{icon} {cat}</span>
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

    # Featured card
    featured_html = ""
    if featured:
        f_cat = featured.get("category", "AI").upper()
        f_meta = TOPIC_META.get(f_cat, {"color": "#6366f1", "icon": "📰"})
        f_img_query = featured.get("image_query", "technology").replace(" ", ",")
        f_img_url = f"https://source.unsplash.com/featured/800x400/?{f_img_query}"
        featured_html = f'''
    <div style="background:linear-gradient(135deg, {f_meta["color"]}15, {f_meta["color"]}05); border:1px solid {f_meta["color"]}30; border-radius:20px; overflow:hidden; margin-bottom:32px;" class="fade-section" style="animation-delay:0.2s;">
      <div style="height:200px; overflow:hidden; position:relative;">
        <img src="{f_img_url}" style="width:100%; height:100%; object-fit:cover; opacity:0.6;" loading="lazy" onerror="this.parentElement.style.display='none'">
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
    </div>'''

    # Quote card
    quote_html = ""
    if quote:
        quote_html = f'''
    <div style="background:linear-gradient(135deg, #1e1b4b, #312e81); border-radius:20px; padding:36px; margin:40px 0; text-align:center; border:1px solid rgba(99,102,241,0.3);" class="fade-section">
      <div style="font-size:0.7rem; color:#818cf8; text-transform:uppercase; letter-spacing:4px; font-weight:700; margin-bottom:16px;">Quote of the Day</div>
      <p style="font-family:'Fraunces',serif; font-size:clamp(1.2rem,3vw,1.6rem); font-weight:700; color:#e0e7ff; line-height:1.5; font-style:italic; max-width:650px; margin:0 auto 12px;">"{quote["quote"]}"</p>
      <p style="color:#818cf8; font-size:0.9rem;">— {quote.get("attribution", "")}</p>
      <p style="color:#6b7280; font-size:0.8rem; margin-top:6px;">{quote.get("context", "")}</p>
    </div>'''

    # Count categories
    cat_counts = {}
    for s in stories:
        c = s.get("category", "AI").upper()
        cat_counts[c] = cat_counts.get(c, 0) + 1

    cat_pills = ""
    for cat, count in sorted(cat_counts.items(), key=lambda x: -x[1]):
        meta = TOPIC_META.get(cat, {"color": "#6366f1", "icon": "📰"})
        cat_pills += f'<span style="background:{meta["color"]}15; color:{meta["color"]}; font-size:0.75rem; font-weight:600; padding:5px 12px; border-radius:20px;">{meta["icon"]} {cat} ({count})</span>'

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
<title>Morning Pulse — {now.strftime("%B %d, %Y")}</title>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,100..900;1,9..144,100..900&family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ font-family:'Inter',sans-serif; background:#0a0a0f; color:#e5e5e5; }}
  .serif {{ font-family:'Fraunces',serif; }}
  @keyframes fadeInUp {{ from {{ opacity:0; transform:translateY(20px); }} to {{ opacity:1; transform:translateY(0); }} }}
  .fade-section {{ animation: fadeInUp 0.6s ease-out both; }}

  .hero {{
    min-height:80vh; display:flex; flex-direction:column; justify-content:center;
    align-items:center; text-align:center; padding:40px 20px;
    background:linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 50%, #16213e 100%);
    position:relative; overflow:hidden;
  }}
  .hero::before {{
    content:''; position:absolute; top:-50%; left:-50%; width:200%; height:200%;
    background:radial-gradient(circle at 30% 50%, rgba(99,102,241,0.08) 0%, transparent 50%),
               radial-gradient(circle at 70% 30%, rgba(6,182,212,0.06) 0%, transparent 50%);
  }}
  .hero * {{ position:relative; z-index:1; }}

  .section {{ max-width:800px; margin:0 auto; padding:60px 20px; }}
  .dark-section {{ background:#111118; padding:60px 20px; }}
  .dark-section .inner {{ max-width:800px; margin:0 auto; }}

  .story-card {{
    background:rgba(26,26,46,0.5); border-radius:16px; padding:24px;
    margin-bottom:16px; border:1px solid rgba(255,255,255,0.04);
    transition:border-color 0.2s, background 0.2s;
  }}
  .story-card:hover {{ border-color:rgba(99,102,241,0.2); background:rgba(26,26,46,0.8); }}

  .footer {{ text-align:center; padding:60px 20px; color:#4b5563; font-size:0.85rem; }}
  .footer a {{ color:#6366f1; text-decoration:none; }}

  @media (max-width:640px) {{
    .hero {{ min-height:60vh; padding:32px 16px; }}
    .section {{ padding:40px 16px; }}
    .dark-section {{ padding:40px 16px; }}
  }}
</style>
</head>
<body>

<div id="login" style="display:flex; min-height:100vh; align-items:center; justify-content:center; background:linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 50%, #16213e 100%);">
  <div style="text-align:center; max-width:380px; padding:48px 32px; background:rgba(26,26,46,0.8); border-radius:20px; border:1px solid rgba(6,182,212,0.2); backdrop-filter:blur(20px);">
    <div style="font-family:Fraunces,serif; font-size:1.8rem; font-weight:900; margin-bottom:8px;">📡 Morning Pulse</div>
    <p style="color:#6b7280; margin-bottom:32px; font-size:0.9rem;">Enter PIN to read today's edition</p>
    <input id="pin" type="password" maxlength="6" placeholder="••••" autofocus
      style="width:100%; padding:14px 18px; border-radius:10px; border:1px solid #2a2a3e; background:#0a0a0f; color:#fff; font-size:1.4rem; text-align:center; letter-spacing:8px; outline:none; margin-bottom:16px;"
      onkeydown="if(event.key==='Enter')unlock()">
    <button onclick="unlock()"
      style="width:100%; padding:14px; border-radius:10px; border:none; background:linear-gradient(135deg,#06b6d4,#6366f1); color:#fff; font-weight:700; font-size:1rem; cursor:pointer;">
      Unlock
    </button>
    <p id="err" style="color:#ef4444; margin-top:12px; display:none; font-size:0.9rem;">Incorrect PIN</p>
  </div>
</div>

<div id="content" style="display:none;">

<!-- HERO -->
<div class="hero fade-section">
  <div style="color:#06b6d4; text-transform:uppercase; letter-spacing:6px; font-weight:700; font-size:0.85rem; margin-bottom:16px;">Morning Pulse · {now.strftime("%B %d, %Y")}</div>
  <h1 class="serif" style="font-size:clamp(2.5rem,8vw,4.5rem); font-weight:900; line-height:1.05; margin-bottom:12px; background:linear-gradient(135deg, #fff, #a5f3fc); -webkit-background-clip:text; -webkit-text-fill-color:transparent;">Today in Tech</h1>
  <p style="color:#6b7280; font-size:1rem; margin-bottom:32px;">{now.strftime("%A · %I:%M %p")} · {len(stories)} stories curated by Claude Opus</p>
  <div style="display:flex; flex-wrap:wrap; gap:8px; justify-content:center;">{cat_pills}</div>
</div>

<!-- BIG PICTURE -->
<div class="dark-section fade-section" style="animation-delay:0.1s;">
  <div class="inner">
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
      <span style="color:#06b6d4; text-transform:uppercase; letter-spacing:4px; font-weight:700; font-size:0.75rem;">The Big Picture</span>
      <div style="flex:1; height:1px; background:linear-gradient(90deg, rgba(6,182,212,0.4), transparent);"></div>
    </div>
    <p class="serif" style="font-size:clamp(1.2rem,3vw,1.6rem); font-weight:700; color:#e0e7ff; line-height:1.6;">{big_picture}</p>
  </div>
</div>

<!-- FEATURED STORY -->
<div class="section">
  {featured_html}
</div>

<!-- QUOTE -->
{quote_html if quote_html else ""}

<!-- ALL STORIES -->
<div class="section" style="padding-top:0;">
  <div style="color:#06b6d4; text-transform:uppercase; letter-spacing:4px; font-weight:700; font-size:0.75rem; margin-bottom:24px;">All Stories</div>
  {story_cards}
</div>

<!-- FOOTER -->
<div class="footer fade-section">
  <div style="display:inline-flex; align-items:center; gap:6px; background:rgba(139,92,246,0.1); color:#b578ff; font-size:0.75rem; font-weight:600; padding:6px 14px; border-radius:20px; margin-bottom:12px;">
    Powered by Claude Opus
  </div>
  <p style="margin-top:8px;"><strong style="color:#9ca3af;">Morning Pulse</strong> — AI-curated tech digest</p>
  <p style="margin-top:4px;">Generated by <a href="https://github.com/Benja-Pauls/morning-pulse">morning-pulse</a> · {now.strftime("%B %d, %Y %I:%M %p")}</p>
</div>

</div><!-- end content -->

<script>
''' + AUTH_SCRIPT + '''
</script>
</body>
</html>'''

    return html


def send_pushover(title, message, url=None):
    """Send a Pushover notification."""
    token = os.environ.get("PUSHOVER_API_TOKEN")
    user = os.environ.get("PUSHOVER_USER_KEY")
    if not token or not user:
        return
    data = {"token": token, "user": user, "title": title, "message": message}
    if url:
        data["url"] = url
        data["url_title"] = "Read Full Edition"
    req.post("https://api.pushover.net/1/messages.json", data=data)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=None)
    args = parser.parse_args()

    issue_date = args.date or datetime.now().strftime("%Y-%m-%d")

    for d in ["issues", "public"]:
        Path(d).mkdir(exist_ok=True)

    print("Curating stories with Claude Opus...")
    raw = generate_stories()
    if not raw:
        print("Failed to generate stories")
        return

    print(f"Opus output: {len(raw)} chars")
    data = parse_stories(raw)
    print(f"Parsed {len(data['stories'])} stories")

    print("Rendering HTML...")
    html = render_html(data)

    # Save everywhere
    for path in [f"issues/{issue_date}.html", "public/index.html",
                 f"public/{issue_date}.html", "index.html", f"{issue_date}.html"]:
        Path(path).write_text(html)

    print(f"Generated: issues/{issue_date}.html")

    # Pushover
    top = data["stories"][0]["headline"] if data["stories"] else "New edition ready"
    send_pushover(
        f"📡 Morning Pulse — {datetime.now().strftime('%b %d')}",
        f"{len(data['stories'])} stories: {top}",
        url="https://morning-pulse-eta.vercel.app/",
    )
    print("Pushover sent!")


if __name__ == "__main__":
    main()

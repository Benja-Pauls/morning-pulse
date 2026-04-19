"""Crypto — AI-curated daily cryptocurrency and Web3 digest.

DESCRIPTION = "Daily crypto market digest with AI analysis"
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from core.opus import call_opus
from core.renderer import render_page
from core.notify import send_pushover

TITLE = "Crypto Pulse"
SUBTITLE = "Today in Web3"
ACCENT_COLOR = "#f59e0b"
VERCEL_URL = ""

TOPICS = [
    "Bitcoin and Ethereum price movements, whale activity, and on-chain metrics",
    "DeFi protocol launches, TVL changes, and yield farming opportunities",
    "NFT marketplace trends and notable sales",
    "Layer 2 scaling, bridges, and infrastructure developments",
    "Crypto regulation, legal actions, and policy changes",
    "New token launches, airdrops, and community governance votes",
]

TOPIC_META = {
    "BITCOIN": {"color": "#f59e0b", "icon": "₿"},
    "DEFI": {"color": "#8b5cf6", "icon": "🔄"},
    "NFT": {"color": "#ec4899", "icon": "🎨"},
    "INFRASTRUCTURE": {"color": "#06b6d4", "icon": "⛓"},
    "REGULATION": {"color": "#ef4444", "icon": "⚖️"},
    "TOKENS": {"color": "#10b981", "icon": "🪙"},
}


def generate(issue_date):
    topics_list = "\n".join(f"- {t}" for t in TOPICS)
    today = datetime.now().strftime("%A, %B %d, %Y")

    raw = call_opus(f"""Curate 8-10 crypto/Web3 stories for {today}.
Topics: {topics_list}

For each: STORY: / CATEGORY: [BITCOIN/DEFI/NFT/INFRASTRUCTURE/REGULATION/TOKENS] / HEADLINE: / SUMMARY: [3 sentences] / SOURCE: / SOURCE_URL: / IMPACT: [HIGH/MEDIUM/LOW] / FEATURED: [YES for #1 only]

Also: BIG_PICTURE: [2 sentences on today's crypto mood]
QUOTE_OF_THE_DAY: / QUOTE: / ATTRIBUTION: / CONTEXT:""")

    if not raw:
        return None

    # Reuse tech-news parser (same format)
    from templates import tech_news_parser
    # ... simplified for template example
    return render_page(TITLE, SUBTITLE, ACCENT_COLOR, f"<div class='section'><p style='color:#6b7280;'>Template ready — implement parse + render like tech-news/config.py</p></div>")

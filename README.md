<p align="center">
  <img src="./assets/logo.png" alt="Morning Pulse" width="400">
</p>

<p align="center">
  <strong>AI-curated daily tech magazine from Twitter/X — delivered to your phone every morning.</strong><br>
  Claude Opus reads the internet, curates the top stories, writes editorial summaries, and renders a beautiful magazine.
</p>

<p align="center">
  <a href="https://github.com/Benja-Pauls/morning-pulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge" alt="MIT License"></a>
  <a href="https://github.com/Benja-Pauls/morning-pulse/stargazers"><img src="https://img.shields.io/github/stars/Benja-Pauls/morning-pulse?style=for-the-badge&color=yellow" alt="Stars"></a>
  <a href="https://vercel.com"><img src="https://img.shields.io/badge/deployed%20on-Vercel-black?style=for-the-badge&logo=vercel" alt="Vercel"></a>
  <a href="https://claude.ai/code"><img src="https://img.shields.io/badge/powered%20by-Claude%20Opus-blueviolet?style=for-the-badge" alt="Claude Opus"></a>
</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> · 
  <a href="#-customize-your-feed">Customize</a> · 
  <a href="#-how-it-works">How It Works</a> · 
  <a href="#-deploy">Deploy</a> · 
  <a href="#-contributing">Contributing</a>
</p>

---

## What is Morning Pulse?

Morning Pulse generates a daily editorial-style tech magazine powered by Claude Opus. It curates 8-12 stories across your chosen topics, writes editorial summaries, pulls in relevant images, and renders everything as a beautiful dark-themed HTML magazine — then deploys it to Vercel and sends you a push notification.

Think of it as your personal **Techmeme + Morning Brew**, generated fresh 3x per day, covering exactly what you care about.

---

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/Benja-Pauls/morning-pulse.git
cd morning-pulse

# Install (only 3 dependencies)
pip install anthropic requests python-dotenv

# Configure
cp .env.example .env
# Edit .env — add your Anthropic API key (required)
# Optionally add Pushover keys for phone notifications

# Generate your first issue
python generate_issue.py

# Open it
open issues/$(date +%Y-%m-%d).html
```

That's it. Your first magazine is ready.

---

## 🎯 Customize Your Feed

Morning Pulse is designed to cover **your** interests. Open `generate_issue.py` and edit the `TOPICS` list at the top:

```python
# ═══════════════════════════════════════════════════════════
# CONFIGURATION — customize these for your interests
# ═══════════════════════════════════════════════════════════

TOPICS = [
    "AI and machine learning breakthroughs and product launches",
    "Developer tools, frameworks, and programming languages",
    "Open source projects trending on GitHub",
    "Tech startup funding rounds, launches, and acquisitions",
    "Privacy, cybersecurity, and tech regulation",
    "Science, space, and weird tech",
]
```

**Change these to anything:**

```python
# Example: Crypto-focused feed
TOPICS = [
    "Bitcoin and cryptocurrency price movements and regulation",
    "DeFi protocol launches and exploits",
    "NFT and digital art marketplace news",
    "Blockchain infrastructure and L2 scaling",
]

# Example: Startup founder feed  
TOPICS = [
    "Y Combinator and accelerator news",
    "Series A and B funding rounds",
    "Product Hunt top launches",
    "Founder interviews and startup postmortems",
    "SaaS metrics and growth strategies",
]

# Example: Science and research
TOPICS = [
    "Physics and astronomy breakthroughs",
    "Biotech and gene therapy advances",
    "Climate tech and renewable energy",
    "Neuroscience and brain-computer interfaces",
    "Space exploration missions and launches",
]
```

### Category Colors & Icons

You can also customize the visual treatment per category:

```python
TOPIC_META = {
    "AI": {"color": "#6366f1", "icon": "🤖"},
    "DEV TOOLS": {"color": "#10b981", "icon": "🔧"},
    "OPEN SOURCE": {"color": "#f59e0b", "icon": "📦"},
    "STARTUPS": {"color": "#8b5cf6", "icon": "🚀"},
    "SECURITY": {"color": "#ef4444", "icon": "🔒"},
    "SCIENCE": {"color": "#06b6d4", "icon": "🔬"},
}
```

Just make sure the category names in `TOPIC_META` match what the AI returns in its `CATEGORY:` field. The AI is instructed to use these categories, and you can add/remove as needed.

---

## ⚙️ How It Works

```
generate_issue.py
  │
  ├── 1. Send TOPICS to Claude Opus API
  │      "Curate 8-12 stories across these categories..."
  │
  ├── 2. Opus returns structured stories
  │      Each with: category, headline, summary, source, impact, image query
  │
  ├── 3. Parse into structured data
  │      Featured story, regular stories, quote of the day, big picture
  │
  ├── 4. Fetch images from Unsplash
  │      Keyword-matched stock photos for featured + high-impact stories
  │
  ├── 5. Render editorial HTML
  │      Fraunces + Inter typography, dark theme, fade animations
  │
  └── 6. Deploy + notify
       Save to Vercel, send Pushover notification
```

### What the magazine includes:

| Section | Description |
|---------|-------------|
| **The Big Picture** | Editor's thesis — what's the narrative thread today? |
| **Top Story** | Featured card with hero image and extended summary |
| **Quote of the Day** | Notable quote from a tech leader with context |
| **Story Cards** | 8-12 stories with category badges, impact levels, images, source links |
| **Category Pills** | Visual breakdown of today's story mix |

---

## 🚢 Deploy

### Vercel (recommended)

```bash
npm i -g vercel
vercel login
vercel deploy --prod

# Add PIN protection
vercel env add PORTFOLIO_PIN production
# Enter your desired PIN when prompted
```

Your magazine is now at `https://your-project.vercel.app/` with PIN auth.

### Automated delivery (macOS cron)

```bash
# Generate + deploy 3x/day (8:30am, 12pm, 5pm Central)
crontab -e
# Add:
30 13 * * 1-5 cd /path/to/morning-pulse && python generate_issue.py && vercel deploy --prod
0  17 * * 1-5 cd /path/to/morning-pulse && python generate_issue.py && vercel deploy --prod
0  22 * * 1-5 cd /path/to/morning-pulse && python generate_issue.py && vercel deploy --prod
```

### Pushover notifications

1. Get [Pushover](https://pushover.net/) ($5 one-time app purchase)
2. Create an application at pushover.net
3. Add to `.env`:
   ```
   PUSHOVER_USER_KEY=your_user_key
   PUSHOVER_API_TOKEN=your_app_token
   ```

You'll get a push notification with a "Read Full Edition" button linking to your Vercel deployment.

---

## 🏗 Architecture

```
morning-pulse/
├── generate_issue.py    # Story curation + HTML rendering (the entire app)
├── api/login.js         # Vercel serverless PIN auth
├── vercel.json          # Vercel config
├── .env.example         # Environment variable template
├── issues/              # Generated HTML (local archive, gitignored)
├── public/              # Vercel deploy target (gitignored)
├── assets/              # Logo and static images
└── README.md
```

### Requirements

| Dependency | Purpose |
|------------|---------|
| `anthropic` | Claude Opus API for story curation |
| `requests` | Pushover notifications |
| `python-dotenv` | Environment variable loading |

That's it — 3 pip packages. No database, no framework, no build step.

---

## 🤝 Contributing

Contributions welcome! Some ideas:

- **Twitter/X API integration** — pull from actual tweet data instead of AI knowledge
- **RSS feed support** — aggregate from Hacker News, TechCrunch, etc.
- **Multiple editions** — morning, midday, evening with different focus
- **Theme customization** — light mode, accent color picker
- **Email delivery** — SMTP/SendGrid alternative to Pushover
- **Archive browser** — navigate past issues with prev/next

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines.

---

## 📄 License

MIT — use it, fork it, make money with it.

Built with [Claude Code](https://claude.ai/code). Powered by [Claude Opus](https://anthropic.com).

<p align="center">
  <img src="./assets/logo.png" alt="Daily Pulse" width="400">
</p>

<p align="center">
  <strong>A framework for AI-powered daily magazines — pick a template or build your own in 20 lines.</strong><br>
  Claude Opus curates, writes, and renders editorial-style HTML briefings delivered to your phone.
</p>

<p align="center">
  <a href="https://github.com/Benja-Pauls/daily-pulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge" alt="MIT License"></a>
  <a href="https://github.com/Benja-Pauls/daily-pulse/stargazers"><img src="https://img.shields.io/github/stars/Benja-Pauls/daily-pulse?style=for-the-badge&color=yellow" alt="Stars"></a>
  <a href="https://vercel.com"><img src="https://img.shields.io/badge/deployed%20on-Vercel-black?style=for-the-badge&logo=vercel" alt="Vercel"></a>
  <a href="https://claude.ai/code"><img src="https://img.shields.io/badge/powered%20by-Claude%20Opus-blueviolet?style=for-the-badge" alt="Claude Opus"></a>
</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> · 
  <a href="#-templates">Templates</a> · 
  <a href="#-build-your-own">Build Your Own</a> · 
  <a href="#-deploy">Deploy</a> · 
  <a href="#-contributing">Contributing</a>
</p>

---

## What is Daily Pulse?

Daily Pulse is a framework for generating beautiful, editorial-style daily magazines powered by Claude Opus. Pick from built-in templates or create your own — each one curates content, writes editorial analysis, and renders a magazine-quality HTML page.

**Ships with templates for:**

| Template | What it covers | Command |
|----------|---------------|---------|
| 📡 **Tech News** | AI, dev tools, open source, startups, security, science | `python generate.py tech-news` |
| 📊 **Portfolio** | Investment analysis, SEC filings, whale tracking, tax planning | [Portfolio Pulse](https://github.com/Benja-Pauls/portfolio-pulse) |
| 🪙 **Crypto** | Bitcoin, DeFi, NFTs, L2s, regulation, token launches | `python generate.py crypto` |

Each template is ~200 lines of Python that defines what to curate and how to render it. The framework handles everything else: Opus API calls, HTML rendering, PIN auth, Vercel deploy, and push notifications.

---

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/Benja-Pauls/daily-pulse.git
cd daily-pulse

# Install (only 3 dependencies)
pip install anthropic requests python-dotenv

# Configure
cp .env.example .env
# Add your ANTHROPIC_API_KEY

# List available templates
python generate.py --list

# Generate a tech news magazine
python generate.py tech-news

# Open it
open issues/$(date +%Y-%m-%d).html
```

---

## 📰 Templates

### Tech News (`tech-news`)

AI-curated daily tech digest with 8-12 stories across configurable topics.

```bash
python generate.py tech-news
```

**Customize topics** — edit `templates/tech-news/config.py`:

```python
TOPICS = [
    "AI and machine learning breakthroughs",
    "Developer tools and frameworks",
    "Open source projects trending on GitHub",
    "Tech startup funding and launches",
    "Privacy, cybersecurity, and regulation",
    "Science, space, and weird tech",
]
```

**Change it to anything:**

```python
# Startup founder feed
TOPICS = [
    "Y Combinator and accelerator news",
    "Series A and B funding rounds",
    "Product Hunt top launches",
    "SaaS metrics and growth strategies",
]

# Science-only feed
TOPICS = [
    "Physics and astronomy breakthroughs",
    "Biotech and gene therapy advances",
    "Climate tech and renewable energy",
    "Space exploration missions",
]
```

### Portfolio (`portfolio`)

Daily investment analysis with SEC EDGAR filings, whale tracking, recession probability, and tax-aware recommendations. Full version at [Portfolio Pulse](https://github.com/Benja-Pauls/portfolio-pulse) with 60+ CLI commands.

### Crypto (`crypto`)

Bitcoin, DeFi, NFTs, L2 infrastructure, regulation, and token launches.

---

## 🛠 Build Your Own

Create a new template in ~20 lines:

```bash
mkdir templates/my-topic
```

Create `templates/my-topic/config.py`:

```python
"""My Topic — one-line description.
DESCRIPTION = "My custom daily digest"
"""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from core.opus import call_opus
from core.renderer import render_page

TITLE = "My Pulse"
SUBTITLE = "Today's Briefing"
ACCENT_COLOR = "#10b981"

TOPICS = [
    "Topic 1 you care about",
    "Topic 2 you care about",
]

def generate(issue_date):
    topics = "\n".join(f"- {t}" for t in TOPICS)
    raw = call_opus(
        f"Curate 8 stories for today across: {topics}. "
        f"Format: STORY: / HEADLINE: / SUMMARY: / SOURCE: / IMPACT:"
    )

    # Parse + render (copy full parse logic from tech-news/config.py)
    sections = f"<div class='section'><p style='color:#e5e5e5;'>{raw}</p></div>"
    return render_page(TITLE, SUBTITLE, ACCENT_COLOR, sections)
```

Run it:

```bash
python generate.py my-topic
```

---

## 🚢 Deploy

### Vercel

```bash
npm i -g vercel && vercel login
vercel deploy --prod

# Add PIN protection
vercel env add PORTFOLIO_PIN production
```

### Automated delivery (cron)

```bash
# 3x/day on weekdays (times in UTC — adjust for your timezone)
30 13 * * 1-5 cd /path/to/daily-pulse && python generate.py tech-news && vercel deploy --prod
0  17 * * 1-5 cd /path/to/daily-pulse && python generate.py tech-news && vercel deploy --prod
0  22 * * 1-5 cd /path/to/daily-pulse && python generate.py tech-news && vercel deploy --prod
```

### Push notifications

[Pushover](https://pushover.net/) ($5 one-time) — add to `.env`:
```
PUSHOVER_USER_KEY=your_key
PUSHOVER_API_TOKEN=your_token
```

---

## 🏗 Architecture

```
daily-pulse/
├── generate.py              # Entry point — picks template, runs generation
├── core/
│   ├── renderer.py          # Shared HTML magazine template
│   ├── opus.py              # Claude Opus API wrapper
│   └── notify.py            # Pushover + iMessage notifications
├── templates/
│   ├── tech-news/config.py  # 📡 Tech news digest
│   ├── portfolio/config.py  # 📊 Investment analysis
│   └── crypto/config.py     # 🪙 Crypto market digest
├── api/login.js             # Vercel serverless PIN auth
├── vercel.json
└── assets/
```

**Dependencies:** `anthropic`, `requests`, `python-dotenv` — that's it.

---

## 🤝 Contributing

We welcome new templates! See [CONTRIBUTING.md](./CONTRIBUTING.md).

**Template ideas:**
- 🏋️ Fitness & health news
- 🎮 Gaming industry
- 📐 Design & UX trends
- 🏠 Real estate market
- 🌍 Geopolitics
- 🔬 Academic papers (arXiv digest)

---

## 📄 License

MIT — use it, fork it, build your own media empire.

Built with [Claude Code](https://claude.ai/code). Powered by [Claude Opus](https://anthropic.com).

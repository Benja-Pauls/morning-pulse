# Contributing to Morning Pulse

Thanks for your interest in contributing! Here's how to get started.

## Quick Setup

```bash
git clone https://github.com/Benja-Pauls/morning-pulse.git
cd morning-pulse
pip install anthropic requests python-dotenv
cp .env.example .env
# Add your ANTHROPIC_API_KEY
python generate_issue.py
```

## How to Contribute

1. Fork the repo
2. Create a branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Test by running `python generate_issue.py` and checking the HTML output
5. Commit: `git commit -m "Add my feature"`
6. Push: `git push origin feature/my-feature`
7. Open a Pull Request

## Areas for Contribution

- **Data sources** — Twitter API, RSS feeds, Hacker News API, Reddit
- **Visual themes** — light mode, custom accent colors, different layouts
- **Delivery methods** — email, Telegram, Slack, Discord
- **Internationalization** — non-English story curation
- **Archive** — past issue browser with search

## Code Style

- Keep it simple — the entire app is one Python file by design
- No heavy frameworks — vanilla HTML/CSS, minimal dependencies
- Test your HTML output on both desktop and mobile

## Important

- Never commit API keys or credentials
- Generated HTML files are gitignored — don't force-add them
- Keep the `.env.example` updated if you add new env vars

#!/usr/bin/env python3
"""Daily Pulse — generate a magazine issue from any template.

Usage:
  python generate.py tech-news          # Tech news digest
  python generate.py portfolio          # Portfolio analysis
  python generate.py crypto             # Crypto market update
  python generate.py --list             # List available templates
"""

import importlib
import os
import sys
from datetime import datetime
from pathlib import Path

# Load env
from dotenv import load_dotenv
STOCK_DIR = Path(__file__).parent.parent / "Stock_Portfolio"
if (STOCK_DIR / ".env").exists():
    load_dotenv(STOCK_DIR / ".env")
elif Path(".env").exists():
    load_dotenv()


def list_templates():
    """List all available templates."""
    templates_dir = Path(__file__).parent / "templates"
    templates = [d.name for d in templates_dir.iterdir() if d.is_dir() and (d / "config.py").exists()]
    print("Available templates:")
    for t in sorted(templates):
        # Read first line of config for description
        config = (templates_dir / t / "config.py").read_text()
        desc = ""
        for line in config.split("\n"):
            if line.strip().startswith('"""') or line.strip().startswith("DESCRIPTION"):
                desc = line.strip().strip('"').strip("'")
                if desc.startswith("DESCRIPTION"):
                    desc = desc.split("=", 1)[1].strip().strip('"').strip("'")
                break
        print(f"  {t:20s} {desc}")
    return templates


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate a Daily Pulse magazine issue")
    parser.add_argument("template", nargs="?", default=None, help="Template name (e.g. tech-news, portfolio, crypto)")
    parser.add_argument("--list", action="store_true", help="List available templates")
    parser.add_argument("--date", default=None, help="Issue date (YYYY-MM-DD)")
    args = parser.parse_args()

    if args.list or args.template is None:
        templates = list_templates()
        if not args.list:
            print("\nUsage: python generate.py <template>")
        return

    template_name = args.template
    template_dir = Path(__file__).parent / "templates" / template_name
    config_path = template_dir / "config.py"

    if not config_path.exists():
        print(f"Template '{template_name}' not found at {template_dir}")
        print("Available templates:")
        list_templates()
        return

    # Add template dir to path and import
    sys.path.insert(0, str(template_dir))
    sys.path.insert(0, str(Path(__file__).parent))

    config = importlib.import_module("config")

    issue_date = args.date or datetime.now().strftime("%Y-%m-%d")

    # Create output directories
    for d in ["issues", "public"]:
        Path(d).mkdir(exist_ok=True)

    # Run the template's generate function
    print(f"Generating {template_name} issue for {issue_date}...")
    html = config.generate(issue_date)

    if not html:
        print("Generation failed")
        return

    # Save everywhere
    for path in [f"issues/{issue_date}.html", "public/index.html",
                 f"public/{issue_date}.html", "index.html", f"{issue_date}.html"]:
        Path(path).write_text(html)

    print(f"Generated: issues/{issue_date}.html")

    # Notify if configured
    if hasattr(config, "notify"):
        config.notify(issue_date)
    elif os.environ.get("PUSHOVER_API_TOKEN"):
        from core.notify import send_pushover
        title = getattr(config, "TITLE", "Daily Pulse")
        url = getattr(config, "VERCEL_URL", "")
        send_pushover(
            f"{title} — {datetime.now().strftime('%b %d')}",
            f"New edition ready",
            url=url,
        )
        print("Notification sent!")


if __name__ == "__main__":
    main()

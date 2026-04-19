"""Core HTML renderer for Daily Pulse magazines.

Provides the shared editorial magazine template that all pulse templates use.
Handles: typography, dark theme, animations, PIN auth, responsive layout.
"""

from datetime import datetime

# Auth script — outside f-strings to avoid brace issues
AUTH_SCRIPT = r"""
function getCookie(n) {
  var m = document.cookie.match(new RegExp("(?:^|;\s*)" + n + "=([^;]*)"));
  return m ? m[1] : null;
}
if (getCookie("dp_auth") === "1") {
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


def render_page(title, subtitle, accent_color, sections_html, story_count=0, category_pills=""):
    """Render a complete Daily Pulse magazine page.

    Args:
        title: Magazine title (e.g. "Morning Pulse", "Portfolio Pulse")
        subtitle: Edition subtitle (e.g. "Today in Tech", "Market Report")
        accent_color: Primary accent hex color (e.g. "#06b6d4", "#6366f1")
        sections_html: Pre-rendered HTML for all content sections
        story_count: Number of stories/items for the hero
        category_pills: Pre-rendered category pill HTML for hero
    """
    now = datetime.now()

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
<title>{title} — {now.strftime("%B %d, %Y")}</title>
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
    background:radial-gradient(circle at 30% 50%, {accent_color}12 0%, transparent 50%),
               radial-gradient(circle at 70% 30%, {accent_color}08 0%, transparent 50%);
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
  .story-card:hover {{ border-color:{accent_color}30; background:rgba(26,26,46,0.8); }}
  .footer {{ text-align:center; padding:60px 20px; color:#4b5563; font-size:0.85rem; }}
  .footer a {{ color:{accent_color}; text-decoration:none; }}
  @media (max-width:640px) {{
    .hero {{ min-height:60vh; padding:32px 16px; }}
    .section {{ padding:40px 16px; }}
    .dark-section {{ padding:40px 16px; }}
  }}
</style>
</head>
<body>

<div id="login" style="display:flex; min-height:100vh; align-items:center; justify-content:center; background:linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 50%, #16213e 100%);">
  <div style="text-align:center; max-width:380px; padding:48px 32px; background:rgba(26,26,46,0.8); border-radius:20px; border:1px solid {accent_color}30; backdrop-filter:blur(20px);">
    <div style="font-family:Fraunces,serif; font-size:1.8rem; font-weight:900; margin-bottom:8px;">{title}</div>
    <p style="color:#6b7280; margin-bottom:32px; font-size:0.9rem;">Enter PIN to read today's edition</p>
    <input id="pin" type="password" maxlength="6" placeholder="••••" autofocus
      style="width:100%; padding:14px 18px; border-radius:10px; border:1px solid #2a2a3e; background:#0a0a0f; color:#fff; font-size:1.4rem; text-align:center; letter-spacing:8px; outline:none; margin-bottom:16px;"
      onkeydown="if(event.key==='Enter')unlock()">
    <button onclick="unlock()"
      style="width:100%; padding:14px; border-radius:10px; border:none; background:linear-gradient(135deg,{accent_color},{accent_color}cc); color:#fff; font-weight:700; font-size:1rem; cursor:pointer;">
      Unlock
    </button>
    <p id="err" style="color:#ef4444; margin-top:12px; display:none; font-size:0.9rem;">Incorrect PIN</p>
  </div>
</div>

<div id="content" style="display:none;">

<div class="hero fade-section">
  <div style="color:{accent_color}; text-transform:uppercase; letter-spacing:6px; font-weight:700; font-size:0.85rem; margin-bottom:16px;">{title} · {now.strftime("%B %d, %Y")}</div>
  <h1 class="serif" style="font-size:clamp(2.5rem,8vw,4.5rem); font-weight:900; line-height:1.05; margin-bottom:12px; background:linear-gradient(135deg, #fff, {accent_color}80); -webkit-background-clip:text; -webkit-text-fill-color:transparent;">{subtitle}</h1>
  <p style="color:#6b7280; font-size:1rem; margin-bottom:32px;">{now.strftime("%A · %I:%M %p")}{"" if not story_count else f" · {story_count} stories curated by Claude Opus"}</p>
  {f'<div style="display:flex; flex-wrap:wrap; gap:8px; justify-content:center;">{category_pills}</div>' if category_pills else ""}
</div>

{sections_html}

<div class="footer fade-section">
  <div style="display:inline-flex; align-items:center; gap:6px; background:rgba(139,92,246,0.1); color:#b578ff; font-size:0.75rem; font-weight:600; padding:6px 14px; border-radius:20px; margin-bottom:12px;">
    Powered by Claude Opus
  </div>
  <p style="margin-top:8px;"><strong style="color:#9ca3af;">{title}</strong> — a <a href="https://github.com/Benja-Pauls/daily-pulse">Daily Pulse</a> magazine</p>
  <p style="margin-top:4px;">{now.strftime("%B %d, %Y %I:%M %p")}</p>
</div>

</div>

<script>
''' + AUTH_SCRIPT + '''
</script>
</body>
</html>'''

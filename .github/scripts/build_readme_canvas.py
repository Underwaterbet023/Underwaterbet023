#!/usr/bin/env python3
"""
Assemble the ENTIRE portfolio into ONE continuous pure-white (#FFFFFF)
full-portrait SVG canvas: assets/banners/readme-canvas.svg (1200 x 3048).

Namespaces all internal SVG IDs so zero <defs> / clipPath / filter / gradient
collisions occur. Preserves vector sharpness and SMIL animations (Hero banner
+ slow continuous Tech Stack rail).
"""

import os, re, io, base64, xml.etree.ElementTree as ET
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if not os.path.isdir(os.path.join(ROOT, "assets")):
    ROOT = r"c:\1 D drive\Underwaterbet023"

ANIM = os.path.join(ROOT, "assets", "animations")
BANNERS = os.path.join(ROOT, "assets", "banners")
ICON_DIR = os.path.join(ROOT, "assets", "icons")
OUT_SVG = os.path.join(BANNERS, "readme-canvas.svg")
FONT = "Segoe UI, -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"


def extract_and_namespace(path, prefix):
    txt = open(path, encoding="utf-8").read()
    # Strip XML declaration
    txt = re.sub(r'<\?xml[^>]*\?>', '', txt).strip()
    # Extract inner content of outermost <svg ...>...</svg>
    m_open = re.search(r'<svg([^>]*)>', txt, re.S)
    attrs = m_open.group(1) if m_open else ""
    body_start = m_open.end() if m_open else 0
    body_end = txt.rfind("</svg>")
    inner = txt[body_start:body_end]

    # Collect all defined ids
    ids = set(re.findall(r'\bid="([^"]+)"', inner))
    # Sort longest first to avoid substring partial replacements
    for oid in sorted(ids, key=len, reverse=True):
        nid = f"{prefix}_{oid}"
        inner = re.sub(rf'\bid="{re.escape(oid)}"', f'id="{nid}"', inner)
        inner = re.sub(rf'url\(#{re.escape(oid)}\)', f'url(#{nid})', inner)
        inner = re.sub(rf'(xlink:href|href)="#{re.escape(oid)}"', rf'\1="#{nid}"', inner)
        inner = re.sub(rf'aria-labelledby="([^"]*\b){re.escape(oid)}(\b[^"]*)"', rf'aria-labelledby="\1{nid}\2"', inner)

    # Extract viewBox width/height if present
    vb = re.search(r'viewBox="[^"]*?\s([\d.]+)\s([\d.]+)"', attrs)
    vw = float(vb.group(1)) if vb else 1200.0
    vh = float(vb.group(2)) if vb else 100.0
    return inner, vw, vh


def build_tech_rail_inline(prefix="tr"):
    items = [
        ("javascript.gif", "JavaScript"),
        ("Python.gif", "Python"),
        ("Node.js.gif", "Node.js"),
        ("React.gif", "React"),
        ("VS Code.gif", "VS Code"),
        ("GitHub.gif", "GitHub"),
        ("Git.gif", "Git"),
        ("HTML5.gif", "HTML5"),
        ("CSS3.gif", "CSS3"),
        ("Firebase.gif", "Firebase"),
        ("JetBrains.gif", "JetBrains"),
    ]
    slot_w = 112
    total_w = slot_w * len(items)  # 1232px
    sprites = []
    for copy_idx in range(2):
        for i, (fname, label) in enumerate(items):
            x = (copy_idx * len(items) + i) * slot_w + 36
            im = Image.open(os.path.join(ICON_DIR, fname))
            im.seek(0)
            fr = im.convert("RGBA")
            bb = fr.getbbox()
            if bb:
                fr = fr.crop(bb)
            is_wide = (fr.width / max(1, fr.height)) > 1.4
            fr.thumbnail((66, 38) if is_wide else (50, 50), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            fr.save(buf, format="PNG", optimize=True)
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            ix = x + (slot_w - fr.width) / 2
            iy = 18 + (68 - fr.height) / 2
            sprites.append(f'''
      <rect x="{x + 11}" y="12" width="90" height="78" rx="16" fill="#FFFFFF" stroke="#E4D7FA" stroke-width="1.4"/>
      <image href="data:image/png;base64,{b64}" x="{ix:.1f}" y="{iy:.1f}" width="{fr.width}" height="{fr.height}"/>
      <text x="{x + 56}" y="109" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#5E4F78">{label}</text>''')

    cap = "JavaScript  ·  Python  ·  Node.js  ·  React  ·  VS Code  ·  GitHub  ·  Git  ·  HTML5  ·  CSS3  ·  Firebase  ·  JetBrains"
    return f'''
    <defs>
      <linearGradient id="{prefix}_bg" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="#F6F1FF"/><stop offset="50%" stop-color="#FCFAFF"/><stop offset="100%" stop-color="#F6F1FF"/>
      </linearGradient>
      <linearGradient id="{prefix}_fl" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="#F6F1FF" stop-opacity="1"/><stop offset="100%" stop-color="#F6F1FF" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="{prefix}_fr" x1="1" y1="0" x2="0" y2="0">
        <stop offset="0%" stop-color="#F6F1FF" stop-opacity="1"/><stop offset="100%" stop-color="#F6F1FF" stop-opacity="0"/>
      </linearGradient>
      <clipPath id="{prefix}_clip"><rect x="24" y="4" width="1152" height="156" rx="18"/></clipPath>
    </defs>
    <rect width="1200" height="168" fill="#FFFFFF"/>
    <g clip-path="url(#{prefix}_clip)">
      <rect x="24" y="4" width="1152" height="156" fill="url(#{prefix}_bg)"/>
      <g>
        <animateTransform attributeName="transform" type="translate" from="0 0" to="-{total_w} 0" dur="48s" repeatCount="indefinite"/>
        {''.join(sprites)}
      </g>
      <rect x="24" y="4" width="56" height="122" fill="url(#{prefix}_fl)"/>
      <rect x="1120" y="4" width="56" height="122" fill="url(#{prefix}_fr)"/>
      <line x1="48" y1="126" x2="1152" y2="126" stroke="#EDE2FF" stroke-width="1"/>
      <text x="600" y="148" text-anchor="middle" font-family="{FONT}" font-size="11.8" font-weight="600" fill="#6B5B83">{cap}</text>
    </g>
    <rect x="24" y="4" width="1152" height="156" rx="18" fill="none" stroke="#E4D7FA" stroke-width="1.5"/>'''


def build_streak_bar():
    # Crisp matching #FFFFFF horizontal streak summary bar (exact real stats from streak-stats.demolab.com)
    return f'''
    <rect width="1200" height="114" fill="#FFFFFF"/>
    <rect x="24" y="8" width="1152" height="96" rx="18" fill="#FFFFFF" stroke="#E4D7FA" stroke-width="1.5"/>
    <rect x="24" y="8" width="1152" height="5" rx="2.5" fill="#EDE2FF"/>
    <line x1="408" y1="26" x2="408" y2="88" stroke="#EDE2FF" stroke-width="1.5"/>
    <line x1="792" y1="26" x2="792" y2="88" stroke="#EDE2FF" stroke-width="1.5"/>
    <text x="216" y="48" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="800" fill="#4C1D95">208</text>
    <text x="216" y="69" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#241747">Total Contributions</text>
    <text x="216" y="87" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="500" fill="#6B5B83">Mar 9, 2024 – Present</text>
    <circle cx="600" cy="54" r="29" fill="none" stroke="#EDE2FF" stroke-width="4.5"/>
    <circle cx="600" cy="54" r="29" fill="none" stroke="#6D28D9" stroke-width="4.5" stroke-dasharray="182" stroke-dashoffset="42" stroke-linecap="round" transform="rotate(-90 600 54)"/>
    <text x="600" y="61" text-anchor="middle" font-family="{FONT}" font-size="24" font-weight="800" fill="#4C1D95">0</text>
    <text x="688" y="51" font-family="{FONT}" font-size="13" font-weight="700" fill="#241747">Current Streak</text>
    <text x="688" y="69" font-family="{FONT}" font-size="10.8" font-weight="500" fill="#6B5B83">Live GitHub streak</text>
    <text x="984" y="48" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="800" fill="#4C1D95">4</text>
    <text x="984" y="69" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#241747">Longest Streak</text>
    <text x="984" y="87" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="500" fill="#6B5B83">Aug 1, 2025 – Aug 4, 2025</text>'''


def build_snake_box():
    """Fetch the live contribution snake SVG, recolor to lavender/purple,
    and frame it inside a crisp #FFFFFF rounded box (zero black gaps!)."""
    import urllib.request
    snake_url = "https://raw.githubusercontent.com/Underwaterbet023/Underwaterbet023/output/github-contribution-grid-snake.svg"
    cache_path = os.path.join(ANIM, "contribution-snake-raw.svg")
    raw = ""
    try:
        req = urllib.request.Request(snake_url, headers={"User-Agent": "Underwaterbet023-canvas-builder"})
        raw = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
        with open(cache_path, "w", encoding="utf-8") as cf:
            cf.write(raw)
    except Exception as e:
        print(f"Snake fetch fallback ({e})")
        if os.path.isfile(cache_path):
            raw = open(cache_path, encoding="utf-8").read()

    if not raw:
        return f'''
    <rect width="1200" height="80" fill="#FFFFFF"/>
    <rect x="24" y="8" width="1152" height="64" rx="18" fill="#FFFFFF" stroke="#E4D7FA" stroke-width="1.5"/>
    <text x="600" y="45" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="600" fill="#6B5B83">Contribution Snake updating via GitHub Actions</text>''', 80

    # Recolor to cohesive lavender & purple palette; swap :root -> .snkroot so it scopes cleanly inside nested <svg>!
    snake_inner = re.sub(r'<\?xml[^>]*\?>', '', raw).strip()
    m_open = re.search(r'<svg([^>]*)>', snake_inner, re.S)
    vb_m = re.search(r'viewBox="([^"]+)"', m_open.group(1))
    vb = vb_m.group(1) if vb_m else "-16 -32 880 192"
    inner_body = snake_inner[m_open.end():snake_inner.rfind("</svg>")]

    # Replace :root vars with crisp lavender/purple theme scoped to .snkroot
    inner_body = re.sub(
        r':root\s*\{[^}]*\}',
        '.snkroot{--cb:#e4d7fa66;--cs:#6d28d9;--ce:#f3edff;--c0:#f3edff;--c1:#ddd6fe;--c2:#c4b5fd;--c3:#9333ea;--c4:#4c1d95}',
        inner_body,
    )
    # Remove desc tag noise if any and ensure valid XML entities
    inner_body = inner_body.replace('animation:none ', 'animation:none ')

    box_h = 278
    return f'''
    <rect width="1200" height="{box_h}" fill="#FFFFFF"/>
    <rect x="24" y="10" width="1152" height="256" rx="18" fill="#FFFFFF" stroke="#E4D7FA" stroke-width="1.5"/>
    <rect x="24" y="10" width="1152" height="5" rx="2.5" fill="#EDE2FF"/>
    <text x="48" y="40" font-family="{FONT}" font-size="15.5" font-weight="800" fill="#4C1D95">Contribution Snake</text>
    <text x="1152" y="40" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="600" fill="#6B5B83">Animated from real GitHub contributions · Purple theme</text>
    <line x1="48" y1="50" x2="1152" y2="50" stroke="#F3EDFF" stroke-width="1.2"/>
    <svg class="snkroot" x="56" y="50" width="1088" height="210" viewBox="{vb}" preserveAspectRatio="xMidYMid meet">
{inner_body}
    </svg>''', box_h


def build():
    # Gather every section in exact order
    hero_in, hero_w, hero_h = extract_and_namespace(os.path.join(BANNERS, "sanskar-animated-banner.svg"), "s01")
    hero_scale = 1200.0 / hero_w
    hero_dh = round(hero_h * hero_scale)

    h_about, _, _   = extract_and_namespace(os.path.join(ANIM, "header-about.svg"), "s02h")
    about_p, _, _   = extract_and_namespace(os.path.join(ANIM, "about-me-panel.svg"), "s02p")
    h_tech, _, _    = extract_and_namespace(os.path.join(ANIM, "tech-stack-background.svg"), "s03h")
    tech_rail       = build_tech_rail_inline("s03r")
    h_proj, _, _    = extract_and_namespace(os.path.join(ANIM, "header-projects.svg"), "s04h")
    c_crcl, _, _    = extract_and_namespace(os.path.join(ANIM, "card-crclnet.svg"), "s04a")
    c_hig, _, _     = extract_and_namespace(os.path.join(ANIM, "card-higdss.svg"), "s04b")
    c_geo, _, _     = extract_and_namespace(os.path.join(ANIM, "card-geoai.svg"), "s04c")
    h_world, _, _   = extract_and_namespace(os.path.join(ANIM, "header-world.svg"), "s05h")
    world_p, _, _   = extract_and_namespace(os.path.join(ANIM, "developer-world-scene.svg"), "s05p")
    h_stats, _, _   = extract_and_namespace(os.path.join(ANIM, "header-stats.svg"), "s06h")
    stats_r, _, _   = extract_and_namespace(os.path.join(ANIM, "stats-row.svg"), "s06r")
    streak_b        = build_streak_bar()
    city_p, _, _    = extract_and_namespace(os.path.join(ANIM, "contribution-city.svg"), "s06c")
    snake_b, snake_h = build_snake_box()
    h_conn, _, _    = extract_and_namespace(os.path.join(ANIM, "header-connect.svg"), "s07h")
    so_gh, _, _     = extract_and_namespace(os.path.join(ANIM, "social-github.svg"), "s07a")
    so_li, _, _     = extract_and_namespace(os.path.join(ANIM, "social-linkedin.svg"), "s07b")
    so_ig, _, _     = extract_and_namespace(os.path.join(ANIM, "social-instagram.svg"), "s07c")
    so_em, _, _     = extract_and_namespace(os.path.join(ANIM, "social-email.svg"), "s07d")
    footer_p, _, _  = extract_and_namespace(os.path.join(ANIM, "footer-banner.svg"), "s08f")

    # Compute seamless vertical stack offsets
    y = 0
    sections = []

    def place(y_val, content, x=0, scale=1.0):
        tf = f"translate({x}, {y_val})" + (f" scale({scale:.6f})" if scale != 1.0 else "")
        sections.append(f'  <g transform="{tf}">\n{content}\n  </g>')

    # Clip hero cleanly to 1200 x hero_dh with top rounded corners
    hero_clip = f'<clipPath id="heroPageClip"><path d="M0 24 Q0 0 24 0 L1176 0 Q1200 0 1200 24 L1200 {hero_dh} L0 {hero_dh} Z"/></clipPath>'
    sections.append(f'  <defs>{hero_clip}</defs>')
    sections.append(f'  <g clip-path="url(#heroPageClip)"><g transform="scale({hero_scale:.6f})">\n{hero_in}\n  </g></g>')
    y += hero_dh + 4

    # 02 About Me
    place(y, h_about); y += 78
    place(y, about_p); y += 304 + 4

    # 03 Tech Stack
    place(y, h_tech); y += 82
    place(y, tech_rail); y += 168 + 4

    # 04 Research & Projects
    place(y, h_proj); y += 78
    place(y, c_crcl, 0)
    place(y, c_hig, 400)
    place(y, c_geo, 800)
    y += 248 + 4

    # 05 Developer World
    place(y, h_world); y += 78
    place(y, world_p); y += 264 + 4

    # 06 GitHub Stats & Contributions
    place(y, h_stats); y += 78
    place(y, stats_r); y += 244
    place(y, streak_b); y += 114
    place(y, city_p); y += 356
    place(y, snake_b); y += snake_h + 4

    # 07 Connect with Me
    place(y, h_conn); y += 78
    place(y, so_gh, 0)
    place(y, so_li, 300)
    place(y, so_ig, 600)
    place(y, so_em, 900)
    y += 132 + 6

    # 08 CODE FOR IMPACT Footer
    place(y, footer_p); y += 292 + 12

    total_h = y
    canvas = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     width="1200" height="{total_h}" viewBox="0 0 1200 {total_h}"
     role="img" aria-label="Sanskar Kumar — Continuous White &amp; Lavender Developer Portfolio">
  <defs>
    <clipPath id="fullWhitePage">
      <rect x="0" y="0" width="1200" height="{total_h}" rx="24"/>
    </clipPath>
  </defs>
  <g clip-path="url(#fullWhitePage)">
    <!-- ONE continuous pure white (#FFFFFF) portrait canvas -->
    <rect x="0" y="0" width="1200" height="{total_h}" fill="#FFFFFF"/>
{chr(10).join(sections)}
  </g>
  <!-- Crisp outer portrait page frame -->
  <rect x="0.75" y="0.75" width="1198.5" height="{total_h - 1.5}" rx="24" fill="none" stroke="#E4D7FA" stroke-width="1.5"/>
</svg>
'''
    with open(OUT_SVG, "w", encoding="utf-8") as f:
        f.write(canvas)
    # Validate XML strictly immediately!
    ET.parse(OUT_SVG)
    print(f"Wrote & XML-validated {OUT_SVG}: 1200x{total_h} ({os.path.getsize(OUT_SVG)/1024:.1f} KB)")

    # Also write seamless bottom slice (Projects -> World -> Stats -> Streak -> City -> Connect -> Footer)
    # used in README.md directly underneath the live animated About Me GIF & Tech Stack GIF!
    by = 4
    bsecs = []
    def bplace(yv, c, x=0):
        bsecs.append(f'  <g transform="translate({x}, {yv})">{c}</g>')
    bplace(by, h_proj); by += 78
    bplace(by, c_crcl, 0); bplace(by, c_hig, 400); bplace(by, c_geo, 800); by += 248 + 4
    bplace(by, h_world); by += 78
    bplace(by, world_p); by += 264 + 4
    bplace(by, h_stats); by += 78
    bplace(by, stats_r); by += 244
    bplace(by, streak_b); by += 114
    bplace(by, city_p); by += 356
    bplace(by, snake_b); by += snake_h + 4
    bplace(by, h_conn); by += 78
    bplace(by, so_gh, 0); bplace(by, so_li, 300); bplace(by, so_ig, 600); bplace(by, so_em, 900); by += 132 + 6
    bplace(by, footer_p); by += 292 + 12

    bot_out = os.path.join(BANNERS, "readme-canvas-bottom.svg")
    bot_svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     width="1200" height="{by}" viewBox="0 0 1200 {by}" role="img"
     aria-label="Research &amp; Projects, Developer World, GitHub Stats &amp; Contribution City, Connect with Me, and CODE FOR IMPACT Footer">
  <defs>
    <clipPath id="botRound"><path d="M0 0 L1200 0 L1200 {by - 24} Q1200 {by} 1176 {by} L24 {by} Q0 {by} 0 {by - 24} Z"/></clipPath>
  </defs>
  <g clip-path="url(#botRound)">
    <rect width="1200" height="{by}" fill="#FFFFFF"/>
{chr(10).join(bsecs)}
  </g>
  <path d="M0.75 0 L0.75 {by - 24} Q0.75 {by - 0.75} 24 {by - 0.75} L1176 {by - 0.75} Q1199.25 {by - 0.75} 1199.25 {by - 24} L1199.25 0" fill="none" stroke="#E4D7FA" stroke-width="1.5"/>
</svg>'''
    with open(bot_out, "w", encoding="utf-8") as f:
        f.write(bot_svg)
    ET.parse(bot_out)
    print(f"Wrote & XML-validated {bot_out}: 1200x{by} ({os.path.getsize(bot_out)/1024:.1f} KB)")


if __name__ == "__main__":
    build()

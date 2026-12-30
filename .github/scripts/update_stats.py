#!/usr/bin/env python3
"""
Generate light-lavender GitHub Stats and Top Languages SVG cards
from REAL public GitHub API data for Underwaterbet023.

- Uses GITHUB_TOKEN from environment if present (provided automatically
  by GitHub Actions secrets.GITHUB_TOKEN). Never hardcode a token!
- Clearly distinguishes public repository metrics from private data.
- Computes language shares from actual GitHub byte counts (not file counts).
"""

import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USER", "Underwaterbet023")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "animations")
os.makedirs(OUT_DIR, exist_ok=True)

# Light Lavender + White Design Tokens
CARD_BG = "#FFFFFF"
SEC_BG = "#F1EAFE"
LIGHT_LAV = "#EDE2FF"
PRIMARY = "#7C3AED"
DEEP_PURPLE = "#4C1D95"
TEXT = "#241747"
MUTED = "#6B5B83"
BORDER = "#E0D2F8"
FONT = "Segoe UI, -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"

LANG_COLORS = {
    "Python": "#7C3AED",
    "Jupyter Notebook": "#EC4899",
    "HTML": "#8B5CF6",
    "JavaScript": "#F59E0B",
    "TypeScript": "#3B82F6",
    "CSS": "#6366F1",
    "C++": "#0EA5E9",
    "C": "#14B8A6",
    "PHP": "#9333EA",
    "PowerShell": "#64748B",
}


def api_get(url):
    headers = {"User-Agent": f"{USERNAME}-stats-workflow", "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def graphql_contributions():
    if not TOKEN:
        return None
    query = json.dumps({
        "query": """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
              }
            }
          }
        }
        """,
        "variables": {"login": USERNAME},
    }).encode("utf-8")
    headers = {
        "User-Agent": f"{USERNAME}-stats-workflow",
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
    }
    req = urllib.request.Request("https://api.github.com/graphql", data=query, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    except Exception:
        return None


def fetch_stats():
    user = api_get(f"https://api.github.com/users/{USERNAME}")
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    public_repos = [r for r in repos if not r.get("private")]
    total_stars = sum(r.get("stargazers_count", 0) for r in public_repos)
    total_forks = sum(r.get("forks_count", 0) for r in public_repos)

    lang_bytes = {}
    for r in public_repos:
        if r.get("fork"):
            continue
        langs = api_get(r["languages_url"])
        for k, v in langs.items():
            lang_bytes[k] = lang_bytes.get(k, 0) + v

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)

    prs = api_get(f"https://api.github.com/search/issues?q=author:{USERNAME}+type:pr+is:public").get("total_count", 0)
    issues = api_get(f"https://api.github.com/search/issues?q=author:{USERNAME}+type:issue+is:public").get("total_count", 0)
    contribs_yr = graphql_contributions()

    return {
        "public_repos": user.get("public_repos", len(public_repos)),
        "followers": user.get("followers", 0),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "public_prs": prs,
        "public_issues": issues,
        "contribs_yr": contribs_yr,
        "languages": [(k, v, v * 100.0 / total_bytes) for k, v in sorted_langs],
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d UTC"),
    }


def fmt_bytes(b):
    if b >= 1_000_000:
        return f"{b / 1_000_000:.1f} MB"
    if b >= 1_000:
        return f"{b / 1_000:.1f} KB"
    return f"{b} B"


def build_stats_svg(s):
    w, h = 580, 224
    contrib_val = str(s["contribs_yr"]) if s["contribs_yr"] is not None else "—"
    contrib_hint = "Last 365 days" if s["contribs_yr"] is not None else "See city below"
    metrics = [
        ("Public Repositories", str(s["public_repos"]), "Owner repos"),
        ("Total Stars", str(s["total_stars"]), "Public repos"),
        ("Public PRs", str(s["public_prs"]), "Authored"),
        ("Public Issues", str(s["public_issues"]), "Authored"),
        ("Followers", str(s["followers"]), f"{s['total_forks']} forks"),
        ("Contributions (1Y)", contrib_val, contrib_hint),
    ]
    tiles = ""
    for idx, (label, val, hint) in enumerate(metrics):
        col = idx % 3
        row = idx // 3
        tx = 22 + col * 182
        ty = 66 + row * 72
        tiles += f'''
    <rect x="{tx}" y="{ty}" width="170" height="60" rx="12" fill="#FAF7FF" stroke="{BORDER}" stroke-width="1.2"/>
    <text x="{tx + 14}" y="{ty + 22}" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{MUTED}">{label}</text>
    <text x="{tx + 14}" y="{ty + 45}" font-family="{FONT}" font-size="19" font-weight="800" fill="{DEEP_PURPLE}">{val}</text>
    <text x="{tx + 156}" y="{ty + 44}" text-anchor="end" font-family="{FONT}" font-size="10" font-weight="600" fill="#8B7AA8">{hint}</text>'''

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Public GitHub Statistics for {USERNAME}">
  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18" fill="{CARD_BG}" stroke="{BORDER}" stroke-width="1.8"/>
  <rect x="2" y="2" width="{w - 4}" height="5" rx="2.5" fill="{LIGHT_LAV}"/>
  <text x="24" y="38" font-family="{FONT}" font-size="17" font-weight="800" fill="{DEEP_PURPLE}">Public Account Statistics</text>
  <rect x="448" y="20" width="110" height="22" rx="11" fill="{SEC_BG}"/>
  <text x="503" y="35" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PRIMARY}">{USERNAME}</text>
  <line x1="22" y1="52" x2="{w - 22}" y2="52" stroke="{LIGHT_LAV}" stroke-width="1.2"/>
  {tiles}
  <text x="24" y="{h - 14}" font-family="{FONT}" font-size="10" font-weight="500" fill="#8B7AA8">Source: GitHub REST API (public data only) · Updated {s["updated"]}</text>
</svg>'''
    out = os.path.join(OUT_DIR, "github-stats-card.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {out}")


def build_langs_svg(s):
    w, h = 580, 224
    top = s["languages"][:5]
    # Stacked horizontal bar
    bar_x, bar_y, bar_w, bar_h = 24, 66, w - 48, 16
    segs = ""
    cx = bar_x
    for idx, (name, bcount, pct) in enumerate(top):
        sw = max(3 if pct > 0 else 0, bar_w * (pct / 100.0))
        color = LANG_COLORS.get(name, "#A78BFA")
        segs += f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{color}"/>'
        cx += sw

    rows = ""
    for idx, (name, bcount, pct) in enumerate(top):
        col = idx % 2
        row = idx // 2
        lx = 24 + col * 276
        ly = 112 + row * 31
        color = LANG_COLORS.get(name, "#A78BFA")
        rows += f'''
    <circle cx="{lx + 6}" cy="{ly - 4}" r="5.5" fill="{color}"/>
    <text x="{lx + 20}" y="{ly}" font-family="{FONT}" font-size="13" font-weight="700" fill="{TEXT}">{name}</text>
    <text x="{lx + 252}" y="{ly}" text-anchor="end" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{DEEP_PURPLE}">{pct:.2f}%</text>
    <text x="{lx + 190}" y="{ly}" text-anchor="end" font-family="{FONT}" font-size="10.5" font-weight="500" fill="#8B7AA8">{fmt_bytes(bcount)}</text>'''

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Most Used Languages for {USERNAME}">
  <defs>
    <clipPath id="langBarClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8"/>
    </clipPath>
  </defs>
  <rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18" fill="{CARD_BG}" stroke="{BORDER}" stroke-width="1.8"/>
  <rect x="2" y="2" width="{w - 4}" height="5" rx="2.5" fill="{LIGHT_LAV}"/>
  <text x="24" y="38" font-family="{FONT}" font-size="17" font-weight="800" fill="{DEEP_PURPLE}">Top Languages</text>
  <text x="{w - 24}" y="38" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{MUTED}">Public non-fork repos (by bytes)</text>
  <line x1="22" y1="52" x2="{w - 22}" y2="52" stroke="{LIGHT_LAV}" stroke-width="1.2"/>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="8" fill="{SEC_BG}"/>
  <g clip-path="url(#langBarClip)">{segs}</g>
  {rows}
  <text x="24" y="{h - 14}" font-family="{FONT}" font-size="10" font-weight="500" fill="#8B7AA8">Exact GitHub language byte counts (large HTML/notebook artifacts increase share)</text>
</svg>'''
    out = os.path.join(OUT_DIR, "top-langs-card.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {out}")


def build_combined_row(stats_svg_path, langs_svg_path):
    import re
    s_raw = open(stats_svg_path, encoding="utf-8").read()
    l_raw = open(langs_svg_path, encoding="utf-8").read()
    s_in = re.search(r"<svg[^>]*>(.*)</svg>", s_raw, re.S).group(1)
    l_in = re.search(r"<svg[^>]*>(.*)</svg>", l_raw, re.S).group(1)
    # Inset top accent bar cleanly inside rx=18 rounded corners
    s_in = re.sub(r'<rect x="2" y="2" width="576" height="5" rx="2\.5" fill="#EDE2FF"/>',
                  '<rect x="18" y="2.8" width="544" height="3.2" rx="1.6" fill="#EDE2FF"/>', s_in)
    l_in = re.sub(r'<rect x="2" y="2" width="576" height="5" rx="2\.5" fill="#EDE2FF"/>',
                  '<rect x="18" y="2.8" width="544" height="3.2" rx="1.6" fill="#EDE2FF"/>', l_in)
    combined = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="244" viewBox="0 0 1200 244" role="img" aria-label="Public GitHub Statistics and Top Languages for {USERNAME}">
  <rect width="1200" height="244" fill="#FFFFFF"/>
  <g transform="translate(24, 10) scale(0.975)">{s_in}</g>
  <g transform="translate(610, 10) scale(0.975)">{l_in}</g>
  <line data-outer="1" x1="0.75" y1="0" x2="0.75" y2="244" stroke="#E4D7FA" stroke-width="1.5"/>
  <line data-outer="1" x1="1199.25" y1="0" x2="1199.25" y2="244" stroke="#E4D7FA" stroke-width="1.5"/>
</svg>'''
    out = os.path.join(OUT_DIR, "stats-row.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write(combined)
    print(f"Wrote {out}")


def build_streak_bar_svg(contribs):
    """Build real dynamic Contribution Streak bar from 365-day data."""
    if not contribs:
        return
    days = sorted(contribs, key=lambda x: x["date"])
    total_1y = sum(d["count"] for d in days)
    best_len = cur_len = 0
    best_start = best_end = cur_start = ""
    for d in days:
        if d["count"] > 0:
            if cur_len == 0:
                cur_start = d["date"]
            cur_len += 1
            if cur_len >= best_len:
                best_len, best_start, best_end = cur_len, cur_start, d["date"]
        else:
            cur_len = 0
    rev = list(reversed(days))
    live_streak = 0
    start_idx = 1 if (rev and rev[0]["count"] == 0) else 0
    for d in rev[start_idx:]:
        if d["count"] > 0:
            live_streak += 1
        else:
            break
    circ = 182.2
    dash_off = circ * (1.0 - max(0.08 if live_streak == 0 else 0.15, min(1.0, live_streak / max(1, best_len))))
    best_range = f"{best_start} – {best_end}" if best_len > 0 else "No active streak"
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="114" viewBox="0 0 1200 114" role="img" aria-label="Contribution Streak (Last 365 Days)">
  <rect width="1200" height="114" fill="#FFFFFF"/>
  <rect x="24" y="8" width="1152" height="96" rx="18" fill="#FFFFFF" stroke="#E4D7FA" stroke-width="1.5"/>
  <rect x="38" y="8.8" width="1124" height="3.2" rx="1.6" fill="#EDE2FF"/>
  <line x1="408" y1="26" x2="408" y2="88" stroke="#EDE2FF" stroke-width="1.5"/>
  <line x1="792" y1="26" x2="792" y2="88" stroke="#EDE2FF" stroke-width="1.5"/>
  <text x="216" y="48" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="800" fill="#4C1D95">{total_1y}</text>
  <text x="216" y="69" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#241747">Contributions (Last 365d)</text>
  <text x="216" y="87" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="500" fill="#6B5B83">{days[0]["date"]} – {days[-1]["date"]}</text>
  <circle cx="576" cy="54" r="29" fill="none" stroke="#EDE2FF" stroke-width="4.5"/>
  <circle cx="576" cy="54" r="29" fill="none" stroke="#6D28D9" stroke-width="4.5" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{dash_off:.1f}" stroke-linecap="round" transform="rotate(-90 576 54)"/>
  <text x="576" y="61" text-anchor="middle" font-family="{FONT}" font-size="24" font-weight="800" fill="#4C1D95">{live_streak}</text>
  <text x="626" y="51" font-family="{FONT}" font-size="13" font-weight="700" fill="#241747">Current Streak</text>
  <text x="626" y="69" font-family="{FONT}" font-size="10.8" font-weight="500" fill="#6B5B83">Days in a row</text>
  <text x="984" y="48" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="800" fill="#4C1D95">{best_len}</text>
  <text x="984" y="69" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#241747">Longest Streak (1Y)</text>
  <text x="984" y="87" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="500" fill="#6B5B83">{best_range}</text>
  <line data-outer="1" x1="0.75" y1="0" x2="0.75" y2="114" stroke="#E4D7FA" stroke-width="1.5"/>
  <line data-outer="1" x1="1199.25" y1="0" x2="1199.25" y2="114" stroke="#E4D7FA" stroke-width="1.5"/>
</svg>'''
    out = os.path.join(OUT_DIR, "streak-bar.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {out}")


def build_snake_box_svg():
    """Fetch live contribution snake SVG, recolor to purple/lavender, and wrap in white box."""
    import re
    snake_url = f"https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/output/github-contribution-grid-snake.svg"
    cache_path = os.path.join(OUT_DIR, "contribution-snake-raw.svg")
    raw = ""
    try:
        req = urllib.request.Request(snake_url, headers={"User-Agent": f"{USERNAME}-stats-workflow"})
        raw = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
        with open(cache_path, "w", encoding="utf-8") as cf:
            cf.write(raw)
    except Exception as e:
        print(f"Snake fetch fallback ({e})")
        if os.path.isfile(cache_path):
            raw = open(cache_path, encoding="utf-8").read()
    if not raw:
        return
    m_open = re.search(r"<svg([^>]*)>", raw, re.S)
    vb_m = re.search(r'viewBox="([^"]+)"', m_open.group(1))
    vb = vb_m.group(1) if vb_m else "-16 -32 880 192"
    s_body = raw[m_open.end():raw.rfind("</svg>")]
    s_body = re.sub(
        r":root\s*\{[^}]*\}",
        ".snkroot{--cb:#e4d7fa66;--cs:#6d28d9;--ce:#f3edff;--c0:#f3edff;--c1:#ddd6fe;--c2:#c4b5fd;--c3:#9333ea;--c4:#4c1d95}",
        s_body,
    )
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="278" viewBox="0 0 1200 278" role="img" aria-label="Animated Purple Contribution Snake for {USERNAME}">
  <rect width="1200" height="278" fill="#FFFFFF"/>
  <rect x="24" y="10" width="1152" height="256" rx="18" fill="#FFFFFF" stroke="#E4D7FA" stroke-width="1.5"/>
  <rect x="38" y="10.8" width="1124" height="3.2" rx="1.6" fill="#EDE2FF"/>
  <text x="48" y="40" font-family="{FONT}" font-size="15.5" font-weight="800" fill="#4C1D95">Contribution Snake</text>
  <text x="1152" y="40" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="600" fill="#6B5B83">Animated from real GitHub contributions · Purple theme</text>
  <line x1="48" y1="50" x2="1152" y2="50" stroke="#F3EDFF" stroke-width="1.2"/>
  <svg class="snkroot" x="56" y="50" width="1088" height="210" viewBox="{vb}" preserveAspectRatio="xMidYMid meet">
{s_body}
  </svg>
  <line data-outer="1" x1="0.75" y1="0" x2="0.75" y2="278" stroke="#E4D7FA" stroke-width="1.5"/>
  <line data-outer="1" x1="1199.25" y1="0" x2="1199.25" y2="278" stroke="#E4D7FA" stroke-width="1.5"/>
</svg>'''
    out = os.path.join(OUT_DIR, "contribution-snake-box.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {out}")


def fetch_365d_contributions():
    """Fetch exact daily contribution counts for the last 365 days.
    Prefers live GitHub GraphQL API when GITHUB_TOKEN is available so newly
    pushed/created repos show up right away; falls back to jogruber.de."""
    if TOKEN:
        query = json.dumps({
            "query": """
            query($login: String!) {
              user(login: $login) {
                contributionsCollection {
                  contributionCalendar {
                    weeks {
                      contributionDays {
                        date
                        contributionCount
                        contributionLevel
                      }
                    }
                  }
                }
              }
            }
            """,
            "variables": {"login": USERNAME},
        }).encode("utf-8")
        headers = {
            "User-Agent": f"{USERNAME}-stats-workflow",
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
        }
        level_map = {
            "NONE": 0,
            "FIRST_QUARTILE": 1,
            "SECOND_QUARTILE": 2,
            "THIRD_QUARTILE": 3,
            "FOURTH_QUARTILE": 4,
        }
        try:
            req = urllib.request.Request("https://api.github.com/graphql", data=query, headers=headers)
            data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
            weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
            out = []
            for w in weeks:
                for d in w["contributionDays"]:
                    out.append({
                        "date": d["date"],
                        "count": d["contributionCount"],
                        "level": level_map.get(d["contributionLevel"], 0),
                    })
            if out:
                return sorted(out, key=lambda x: x["date"])
        except Exception as e:
            print(f"GraphQL contribution calendar fallback ({e})")

    url = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{USERNAME}-stats-workflow"})
        data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
        return sorted(data.get("contributions", []), key=lambda x: x["date"])
    except Exception as e:
        print(f"Skipping contribution-city.svg update ({e})")
        return []


def build_city_svg():
    """Build purple 3D isometric Contribution City SVG from real 365-day data."""
    contribs = fetch_365d_contributions()
    if not contribs:
        return
    total_c = sum(c["count"] for c in contribs)
    active_days = sum(1 for c in contribs if c["count"] > 0)
    busiest = max(contribs, key=lambda x: x["count"])
    max_c = max(1, busiest["count"])

    first_dow = (datetime.strptime(contribs[0]["date"], "%Y-%m-%d").weekday() + 1) % 7
    cells = [((first_dow + i) // 7, (first_dow + i) % 7, c["count"], c.get("level", 0)) for i, c in enumerate(contribs)]
    n_weeks = max(w for w, _, _, _ in cells) + 1

    def iso(wk, dy, z=0):
        return 114 + wk * 16.6 + dy * 10.6, 228 - wk * 2.0 + dy * 10.2 - z

    def poly(pts, fill, stroke="none", sw=0):
        return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'

    pal = {
        1: ("#9333EA", "#6D28D9", "#C4B5FD"),
        2: ("#7C3AED", "#5B21B6", "#DDD6FE"),
        3: ("#6D28D9", "#4C1D95", "#E9D5FF"),
        4: ("#5B21B6", "#3B0764", "#F5D0FE"),
    }

    towers = []
    dx_w, dy_w, dx_d, dy_d = 11.2, -1.35, 7.4, 7.1
    for wk, dy, cnt, lvl in sorted(cells, key=lambda item: (-item[0] * 2.0 + item[1] * 10.2)):
        x0, y0 = iso(wk, dy, 0)
        b0, b1, b2, b3 = (x0, y0), (x0 + dx_w, y0 + dy_w), (x0 + dx_w + dx_d, y0 + dy_w + dy_d), (x0 + dx_d, y0 + dy_d)
        if cnt <= 0:
            towers.append(poly([b0, b1, b2, b3], "#EDE4FC", "#DDD0F7", 0.5))
            continue
        h = 12 + (cnt / max_c) ** 0.72 * 86
        lv = max(1, min(4, lvl or (1 if cnt <= 2 else 2 if cnt <= 5 else 3 if cnt <= 10 else 4)))
        cf, cs, ct = pal[lv]
        t0, t1, t2, t3 = (b0[0], b0[1]-h), (b1[0], b1[1]-h), (b2[0], b2[1]-h), (b3[0], b3[1]-h)
        p = [poly([b0, b3, t3, t0], cf, "#3B0764", 0.35),
             poly([b3, b2, t2, t3], cs, "#2E1065", 0.35),
             poly([t0, t1, t2, t3], ct, "#FFFFFF", 0.35)]
        for fl in range(1, int(h // 7.5)):
            fz = fl * 7.2
            for col in (0.28, 0.72):
                if ((wk * 7 + dy * 13 + fl * 5 + int(col * 10)) % 3) != 0:
                    p.append(f'<rect x="{b0[0]+(b3[0]-b0[0])*col-1:.1f}" y="{b0[1]+(b3[1]-b0[1])*col-fz-1.6:.1f}" width="2.1" height="2.8" fill="#FAF5FF" opacity="0.9"/>')
            for col in (0.3, 0.7):
                if ((wk * 11 + dy * 3 + fl * 7 + int(col * 10)) % 4) != 0:
                    p.append(f'<rect x="{b3[0]+(b2[0]-b3[0])*col-1.1:.1f}" y="{b3[1]+(b2[1]-b3[1])*col-fz-1.6:.1f}" width="2.3" height="2.6" fill="#FDE68A" opacity="0.82"/>')
        if cnt == max_c:
            rx, ry = (t0[0] + t2[0]) / 2, (t0[1] + t2[1]) / 2
            p.append(f'<line x1="{rx:.1f}" y1="{ry:.1f}" x2="{rx:.1f}" y2="{ry-10:.1f}" stroke="#EC4899" stroke-width="1.6"/>')
            p.append(f'<circle cx="{rx:.1f}" cy="{ry-11:.1f}" r="2.6" fill="#EC4899"/>')
        towers.append("".join(p))

    c_tl, c_tr, c_br, c_bl = iso(-0.5, -0.5), iso(n_weeks + 0.1, -0.5), iso(n_weeks + 0.1, 7.1), iso(-0.5, 7.1)
    deck_edge = (poly([c_bl, c_br, (c_br[0], c_br[1]+9), (c_bl[0], c_bl[1]+9)], "#DDD0F7", "#C4B5FD", 0.6) +
                 poly([c_br, c_tr, (c_tr[0], c_tr[1]+9), (c_br[0], c_br[1]+9)], "#C4B5FD", "#A78BFA", 0.6))
    deck = poly([c_tl, c_tr, c_br, c_bl], "#F3EDFF", "#D8C2FA", 1.2)

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="356" viewBox="0 0 1200 356" role="img" aria-label="Purple 3D Isometric GitHub Contribution City for {USERNAME}">
  <defs>
    <linearGradient id="citySky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FAF8FF"/><stop offset="62%" stop-color="#F3EDFF"/><stop offset="100%" stop-color="#EDE2FF"/>
    </linearGradient>
    <clipPath id="cityClip"><rect x="24" y="10" width="1152" height="334" rx="18"/></clipPath>
  </defs>
  <rect width="1200" height="356" fill="#FFFFFF"/>
  <g clip-path="url(#cityClip)">
    <rect x="24" y="10" width="1152" height="334" fill="url(#citySky)"/>
    <g stroke="#E4D7FA" stroke-width="0.6" opacity="0.55">
      <line x1="24" y1="68" x2="1176" y2="68"/><line x1="24" y1="122" x2="1176" y2="122"/>
      <line x1="24" y1="176" x2="1176" y2="176"/><line x1="24" y1="230" x2="1176" y2="230"/>
      <line x1="24" y1="284" x2="1176" y2="284"/>
    </g>
    <text x="48" y="42" font-family="Consolas, 'Courier New', monospace" font-size="16" font-weight="700" fill="#4C1D95">contribution-city</text>
    <text x="232" y="42" font-family="Consolas, 'Courier New', monospace" font-size="12" font-weight="500" fill="#6B5B83">--last 365d  # one purple tower per active day</text>
    <line x1="48" y1="53" x2="1152" y2="53" stroke="#DDD0F7" stroke-width="1"/>
    <text x="1152" y="42" text-anchor="end" font-family="{FONT}" font-size="12.5" font-weight="600" fill="#5E4F78">
      <tspan fill="#6D28D9" font-weight="800">{total_c}</tspan> contributions  ·  <tspan fill="#6D28D9" font-weight="800">{active_days}</tspan> active days  ·  busiest <tspan fill="#EC4899" font-weight="800">{busiest["count"]}</tspan> ({busiest["date"]})
    </text>
    {deck_edge}{deck}{"".join(towers)}
    <g transform="translate(48, 318)">
      <rect x="0" y="2" width="8" height="9" rx="1.5" fill="#EDE4FC" stroke="#C4B5FD" stroke-width="0.6"/>
      <text x="13" y="10" font-family="{FONT}" font-size="10.5" font-weight="600" fill="#6B5B83">0</text>
      <rect x="30" y="0" width="8" height="11" rx="1.5" fill="#9333EA"/>
      <rect x="42" y="-3" width="8" height="14" rx="1.5" fill="#7C3AED"/>
      <rect x="54" y="-7" width="8" height="18" rx="1.5" fill="#6D28D9"/>
      <rect x="66" y="-11" width="8" height="22" rx="1.5" fill="#5B21B6"/>
      <text x="80" y="10" font-family="{FONT}" font-size="10.5" font-weight="600" fill="#5E4F78">low → skyscraper (height = daily GitHub commits)</text>
    </g>
    <text x="1152" y="328" text-anchor="end" font-family="{FONT}" font-size="10.5" font-weight="600" fill="#8B7AA8">{USERNAME} · Real GitHub data</text>
  </g>
  <rect x="24" y="10" width="1152" height="334" rx="18" fill="none" stroke="#E4D7FA" stroke-width="1.5"/>
  <line data-outer="1" x1="0.75" y1="0" x2="0.75" y2="356" stroke="#E4D7FA" stroke-width="1.5"/>
  <line data-outer="1" x1="1199.25" y1="0" x2="1199.25" y2="356" stroke="#E4D7FA" stroke-width="1.5"/>
</svg>'''
    out = os.path.join(OUT_DIR, "contribution-city.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {out}")


if __name__ == "__main__":
    stats = fetch_stats()
    contribs = fetch_365d_contributions()
    if stats["contribs_yr"] is None and contribs:
        stats["contribs_yr"] = sum(d["count"] for d in contribs)
    build_stats_svg(stats)
    build_langs_svg(stats)
    build_combined_row(
        os.path.join(OUT_DIR, "github-stats-card.svg"),
        os.path.join(OUT_DIR, "top-langs-card.svg"),
    )
    build_streak_bar_svg(contribs)
    build_city_svg()
    build_snake_box_svg()

import os
import json
import base64
import urllib.request
import urllib.parse

user = os.environ.get("GH_USER", "mubashirsidiki")
token = os.environ["GH_TOKEN"]
min_s = int(os.environ.get("MIN_STARS", "1"))
exclude_owners = {"vikrambhat2"}
exclude_repos = {"sudarshan-koirala/youtube-stuffs"}


def gh(url):
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{user}-contributions-card",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())


def fetch_b64(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = r.read()
            ct = r.headers.get_content_type() or "image/png"
            return f"data:{ct};base64,{base64.b64encode(data).decode()}"
    except Exception:
        return ""


q = f"type:pr author:{user} is:merged -user:{user}"
data = gh(
    f"https://api.github.com/search/issues?q={urllib.parse.quote(q)}&per_page=100&sort=updated"
)

repo_map = {}
for item in data.get("items", []):
    u = item["repository_url"]
    repo_map[u] = repo_map.get(u, 0) + 1

rows = []
for repo_url, pr_count in repo_map.items():
    try:
        rd = gh(repo_url)
    except Exception:
        continue
    if rd.get("owner", {}).get("login", "").lower() in exclude_owners:
        continue
    if rd.get("full_name", "").lower() in exclude_repos:
        continue
    if rd.get("stargazers_count", 0) < min_s:
        continue
    rows.append((rd["stargazers_count"], pr_count, rd))

rows.sort(reverse=True)
rows = rows[:10]

for _, _, rd in rows:
    rd["_avatar_b64"] = fetch_b64(rd["owner"]["avatar_url"] + "&s=64")

LANG_COLORS = {
    "Python": "#8BE9FD",
    "JavaScript": "#F1FA8C",
    "TypeScript": "#6272A4",
    "C": "#94A3B8",
    "C++": "#FF79C6",
    "Java": "#FFB86C",
    "Go": "#8BE9FD",
    "Rust": "#FFB86C",
    "Shell": "#50FA7B",
    "HTML": "#FF5555",
    "CSS": "#BD93F9",
    "Jupyter Notebook": "#FFB86C",
}

RANK_COLORS = [
    "#BD93F9", "#8BE9FD", "#50FA7B",
    "#6272A4", "#6272A4", "#6272A4",
    "#6272A4", "#6272A4", "#6272A4", "#6272A4",
]


def lang_color(lang):
    return LANG_COLORS.get(lang, "#94A3B8")


def esc(s):
    return (
        (s or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fmt_stars(n):
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def trim(s, m=56):
    s = (s or "Open-source repository").strip()
    return s[: m - 1] + "..." if len(s) > m else s


W = 800
PAD_X = 22
ROW_H = 58
HEADER_H = 56
FOOTER_H = 34
n = max(len(rows), 1)
total_h = HEADER_H + n * ROW_H + FOOTER_H

L = [
    f'<svg width="{W}" height="{total_h}" viewBox="0 0 {W} {total_h}" '
    f'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">',
    f'<rect width="{W}" height="{total_h}" rx="12" fill="#1E2029" stroke="#383A4A" stroke-width="1"/>',
    f'<text x="{PAD_X}" y="35" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" '
    f'font-size="14" font-weight="700" fill="#BD93F9" letter-spacing="1.5">TOP CONTRIBUTED REPOS</text>',
    f'<text x="{W - PAD_X}" y="35" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" '
    f'font-size="11" fill="#6272A4" text-anchor="end">@{esc(user)}</text>',
    f'<line x1="{PAD_X}" y1="{HEADER_H}" x2="{W - PAD_X}" y2="{HEADER_H}" stroke="#383A4A" stroke-width="1"/>',
]

if not rows:
    L.append(
        f'<text x="{W // 2}" y="{HEADER_H + 34}" font-family="ui-monospace, monospace" '
        f'font-size="12" fill="#94A3B8" text-anchor="middle">No merged external PRs found yet.</text>'
    )

for i, (stars, prs, rd) in enumerate(rows):
    y = HEADER_H + i * ROW_H
    is_last = i == len(rows) - 1
    owner = esc(rd["owner"]["login"])
    name = esc(rd["name"])
    desc = esc(trim(rd.get("description") or ""))
    lang = rd.get("language") or ""
    star_s = fmt_stars(stars)
    pr_s = f"{prs} PR{'s' if prs > 1 else ''} merged"
    repo_url = esc(rd["html_url"])
    avatar = rd.get("_avatar_b64", "")
    cx = PAD_X
    cy = y + ROW_H // 2

    L.append(f'<a href="{repo_url}" target="_blank">')
    L.append(f'<rect x="1" y="{y}" width="{W - 2}" height="{ROW_H}" fill="#232530"/>')
    if not is_last:
        L.append(
            f'<line x1="{PAD_X}" y1="{y + ROW_H}" x2="{W - PAD_X}" y2="{y + ROW_H}" '
            f'stroke="#313444" stroke-width="1"/>'
        )

    L.append(
        f'<text x="{cx + 10}" y="{cy + 5}" font-family="ui-monospace, monospace" '
        f'font-size="13" font-weight="700" fill="{RANK_COLORS[i]}" text-anchor="middle">{i + 1}</text>'
    )

    av_x = cx + 28
    av_y = cy - 16
    L.append(f'<clipPath id="av{i}"><rect x="{av_x}" y="{av_y}" width="32" height="32" rx="7"/></clipPath>')
    L.append(f'<rect x="{av_x}" y="{av_y}" width="32" height="32" rx="7" fill="#383A4A"/>')
    if avatar:
        L.append(
            f'<image href="{avatar}" x="{av_x}" y="{av_y}" width="32" height="32" clip-path="url(#av{i})"/>'
        )

    tx = av_x + 44
    owner_w = len(rd["owner"]["login"]) * 6.9 + 14
    L.append(
        f'<text x="{tx}" y="{cy - 4}" font-family="ui-monospace, monospace" '
        f'font-size="11.5" fill="#94A3B8">{owner} /</text>'
    )
    L.append(
        f'<text x="{tx + owner_w:.1f}" y="{cy - 4}" font-family="ui-monospace, monospace" '
        f'font-size="11.5" font-weight="700" fill="#F8F8F2">{name}</text>'
    )
    L.append(
        f'<text x="{tx}" y="{cy + 13}" font-family="ui-monospace, monospace" '
        f'font-size="10" fill="#8E96A8">{desc}</text>'
    )

    rx_edge = W - PAD_X
    L.append(
        f'<text x="{rx_edge}" y="{cy + 4}" font-family="ui-monospace, monospace" '
        f'font-size="11" fill="#F1FA8C" text-anchor="end">&#9733; {star_s}</text>'
    )
    star_left = rx_edge - (len(star_s) + 2) * 7.0

    if lang:
        lang_x = star_left - len(lang) * 6.4 - 26
        L.append(f'<circle cx="{lang_x:.1f}" cy="{cy}" r="4.5" fill="{lang_color(lang)}"/>')
        L.append(
            f'<text x="{lang_x + 10:.1f}" y="{cy + 4}" font-family="ui-monospace, monospace" '
            f'font-size="10" fill="#B0B7C3">{esc(lang)}</text>'
        )
        pr_right = lang_x - 16
    else:
        pr_right = star_left - 16

    pr_w = len(pr_s) * 6.1 + 18
    pr_x = pr_right - pr_w
    L.append(
        f'<rect x="{pr_x:.1f}" y="{cy - 10}" width="{pr_w:.1f}" height="18" rx="9" '
        f'fill="rgba(80,250,123,0.12)" stroke="rgba(80,250,123,0.45)" stroke-width="1"/>'
    )
    L.append(
        f'<text x="{pr_x + pr_w / 2:.1f}" y="{cy + 3}" font-family="ui-monospace, monospace" '
        f'font-size="9.2" font-weight="600" fill="#50FA7B" text-anchor="middle">{pr_s}</text>'
    )
    L.append("</a>")

fy = total_h - FOOTER_H + 2
L.append(f'<line x1="{PAD_X}" y1="{fy}" x2="{W - PAD_X}" y2="{fy}" stroke="#383A4A" stroke-width="1"/>')
L.append(
    f'<text x="{PAD_X}" y="{fy + 20}" font-family="ui-monospace, monospace" '
    f'font-size="9.5" fill="#6272A4">// merged external PRs · sorted by stars · auto-updated weekly</text>'
)
L.append(
    f'<text x="{W - PAD_X}" y="{fy + 20}" font-family="ui-monospace, monospace" '
    f'font-size="9.5" fill="#8BE9FD" text-anchor="end">{esc(user)}.github.io/portfolio</text>'
)
L.append("</svg>")

with open("contributions.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(L))

print(f"Generated contributions.svg with {len(rows)} repos.")

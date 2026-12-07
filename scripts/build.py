"""Build assets/card.svg: the profile card (name in dotted 3D type, ASCII portrait, live stats).
Fonts (DM Serif Display, IBM Plex Mono; SIL OFL, see fonts/) are embedded and subset, because GitHub images
cannot load web fonts. Numbers come from GitHub; run daily by .github/workflows/refresh.yml.
    python scripts/build.py [--offline]"""
import base64
import html
import io
import json
import logging
import os
import pathlib
import re
import sys
import urllib.request

from fontTools import subset
from PIL import Image, ImageOps

logging.getLogger("fontTools.subset").setLevel(logging.ERROR)  # 'FFTM/meta NOT subset' noise

USER = "N0t-Harshil"
NAME = ("Harshil", "Gorasiya")
STACK = "Python / PyTorch / TypeScript"
PLACE = "Heilbronn, Germany"
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS, FONTS = ROOT / "assets", ROOT / "fonts"
SERIF, MONO = "DMSerifDisplay-Regular.ttf", "IBMPlexMono-Medium.ttf"

BG, BG2, EDGE = "#0a1322", "#0e1a2f", "#1d2b45"
TEXT, DIM, FAINT = "#e6ecf5", "#8193ad", "#55667f"
DOTS, DEPTH = "#eef2f8", "#22355a"
BLUE = ["#2a4068", "#3b5888", "#5075ab", "#6890c8", "#86aada", "#a6c3ea", "#c8daf6", "#eaf1fd"]


def get(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 profile-card", "Accept": accept})
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    return urllib.request.urlopen(req, timeout=30).read().decode()


def stats(offline):
    if offline:
        return {"repos": 14, "stars": 5, "contrib": 201, "followers": 0}
    u = json.loads(get(f"https://api.github.com/users/{USER}"))
    repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100"))
    page = get(f"https://github.com/users/{USER}/contributions", "text/html")
    contrib = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    return {"repos": u["public_repos"], "stars": sum(r["stargazers_count"] for r in repos if not r["fork"]),
            "contrib": contrib.group(1) if contrib else "-", "followers": u["followers"]}


def face(font, family, text):
    opts = subset.Options()
    opts.flavor, opts.layout_features, opts.name_IDs = "woff2", ["*"], []
    f = subset.load_font(str(FONTS / font), opts)
    s = subset.Subsetter(opts)
    s.populate(text=text + " ")
    s.subset(f)
    buf = io.BytesIO()
    subset.save_font(f, buf, opts)
    return f"@font-face{{font-family:{family};src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}"


def ascii_portrait(x0, y0, cols=78, rows=50, lh=7.4):
    """The avatar as ASCII in shades of blue: bright areas get dense, light characters."""
    img = Image.open(ASSETS / "avatar.jpg").convert("L").crop((70, 52, 362, 344))  # face, without the watermark
    px = ImageOps.autocontrast(img, cutoff=1).resize((cols, rows), Image.LANCZOS).load()
    ramp = " .:-=+*#%@"
    out = []
    for y in range(rows):
        runs = []
        for x in range(cols):
            v = px[x, y]
            ch, col = ramp[v * (len(ramp) - 1) // 255], BLUE[v * (len(BLUE) - 1) // 255]
            if runs and (runs[-1][1] == col or ch == " "):
                runs[-1][0] += ch
            else:
                runs.append([ch, col])
        out.append(f'<text x="{x0}" y="{y0 + y * lh:.1f}" class="m art">'
                   + "".join(f'<tspan fill="{c}">{html.escape(s)}</tspan>' for s, c in runs) + "</text>")
    return "".join(out)


def card(s):
    W, H = 1200, 680
    cx, cy = 880, 268
    name_text = "".join(NAME)
    mono_text = (f"{USER.upper()} / BUILDING FROM SCRATCH @{USER.lower()} HELLO, WORLD. I'M {STACK} {PLACE} "
                 f"REPOSITORIES STARS CONTRIBUTIONS FOLLOWERS {s['repos']} {s['stars']} {s['contrib']} {s['followers']}"
                 " .:-=+*#%@ github.com/" + USER.lower())

    def name(word, y):
        depth = "".join(f'<text x="{78 + i}" y="{y + i}" class="nm" fill="{DEPTH}">{word}</text>' for i in range(8, 0, -1))
        return depth + f'<text x="78" y="{y}" class="nm" fill="url(#dots)">{word}</text>'

    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{EDGE}" stroke-opacity="{o}"/>'
                    for r, o in [(196, .9), (226, .6), (256, .35)])
    cols = [("REPOSITORIES", s["repos"]), ("STARS", s["stars"]), ("CONTRIBUTIONS", s["contrib"]),
            ("FOLLOWERS", s["followers"])]
    row = ""
    for i, (k, v) in enumerate(cols):
        x = 78 + i * 270
        row += (f'<text x="{x}" y="582" class="m lbl">{k}</text>'
                f'<text x="{x}" y="624" class="m num">{v}</text>')
        if i:
            row += f'<circle cx="{x - 36}" cy="578" r="2.5" fill="{BLUE[2]}"/>'
    body = f'''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
  <pattern id="dots" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="1.9" fill="{DOTS}"/></pattern>
  <radialGradient id="glow"><stop offset="0" stop-color="{BLUE[2]}" stop-opacity=".28"/><stop offset="1" stop-color="{BLUE[2]}" stop-opacity="0"/></radialGradient>
  <clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="194"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="20" fill="url(#bg)"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{EDGE}"/>
<text x="78" y="72" class="m tag">{USER.upper()}  /  BUILDING FROM SCRATCH</text>
<text x="{W - 78}" y="72" class="m tag" text-anchor="end">@{USER.lower()}</text>
<text x="80" y="156" class="m tag" fill="{DIM}">HELLO, WORLD. I'M<tspan class="cur"> _</tspan></text>
{name(NAME[0], 262)}
{name(NAME[1], 370)}
<text x="80" y="434" class="m" font-size="17" fill="{TEXT}">{STACK}</text>
<text x="80" y="464" class="m" font-size="14" fill="{FAINT}">{PLACE}</text>
<circle cx="{cx}" cy="{cy}" r="270" fill="url(#glow)"/>
{rings}
<g clip-path="url(#disc)">{ascii_portrait(cx - 196, cy - 184)}<rect class="scan" x="{cx - 200}" y="{cy - 200}" width="400" height="3" fill="{BLUE[5]}" opacity=".35"/></g>
<line x1="78" y1="530" x2="{W - 78}" y2="530" stroke="{EDGE}"/>
{row}
<text x="{W - 78}" y="652" class="m tag" text-anchor="end" font-size="11">github.com/{USER.lower()}</text>'''
    css = (face(SERIF, "S", name_text) + face(MONO, "M", mono_text)
           + f".m{{font-family:M,Consolas,monospace}} .tag{{font-size:13px;letter-spacing:.3em;fill:{FAINT}}}"
           f".nm{{font-family:S,Georgia,serif;font-size:118px}} .lbl{{font-size:12px;letter-spacing:.3em;fill:{FAINT}}}"
           f".num{{font-size:30px;fill:{TEXT}}} .art{{font-size:8.4px;white-space:pre}}"
           f".cur{{animation:b 1.1s steps(1) infinite}} @keyframes b{{50%{{opacity:0}}}}"
           f".scan{{animation:sc 6s linear infinite}} @keyframes sc{{from{{transform:translateY(0)}}to{{transform:translateY(400px)}}}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{NAME[0]} {NAME[1]}: {STACK}, {PLACE}">\n<style>{css}</style>\n{body}\n</svg>\n')


def main():
    (ASSETS / "card.svg").write_text(card(stats("--offline" in sys.argv)), encoding="utf-8")
    print("built assets/card.svg")


if __name__ == "__main__":
    main()

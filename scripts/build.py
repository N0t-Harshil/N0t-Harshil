"""Build assets/card.svg: the profile card (engineering drawing sheet style).

Fonts (DM Serif Display, IBM Plex Mono; SIL OFL, see fonts/) are embedded and
subset, because GitHub images cannot load web fonts. Numbers come from GitHub;
run daily by .github/workflows/refresh.yml.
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
STACK = "Python · PyTorch · LLM · RAG · Computer Vision"
TAGLINE = "I build AI systems from scratch, so you don't have to."
TAGLINE2 = "Inventing better AI experiences — solving the problems that hold them back."
ROLE = "AI / ML Engineer"
PLACE = "Heilbronn, Germany · Open to work"
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS, FONTS = ROOT / "assets", ROOT / "fonts"
SERIF, MONO = "DMSerifDisplay-Regular.ttf", "IBMPlexMono-Medium.ttf"

# Engineering drawing sheet palette (matches harshil-0011.github.io/My-Portfolio)
PAPER, PAPER_HI, PAPER_LO = "#f6f4ee", "#fcfbf7", "#ece8dc"
INK, INK_SOFT, GRAPHITE = "#16130e", "#453f33", "#7c766a"
STAMP = "#b3291e"

# All glyphs the SVG can render (kept broad so nothing ever falls back to a system font)
ASCII = "".join(chr(c) for c in range(32, 127))
MONO_CHARS = ASCII + "üÜ·–—°é×"

def get(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 profile-card", "Accept": accept})
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    return urllib.request.urlopen(req, timeout=30).read().decode()


def stats(offline):
    if offline:
        return {"repos": 14, "stars": 5, "contrib": 218, "followers": 0}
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


def portrait_data_uri(size=420):
    """Soft duotone photo used as a blurred underlayer for depth."""
    img = Image.open(ASSETS / "avatar.jpg").convert("L").crop((70, 52, 362, 344))
    img = ImageOps.autocontrast(img, cutoff=2).resize((size, size), Image.LANCZOS)
    tones = [
        (0, (22, 19, 14)),      # ink
        (110, (58, 54, 46)),    # deep ink-soft
        (185, (124, 118, 106)), # graphite
        (255, (236, 232, 220)), # paper-lo highlight
    ]
    px = img.load()
    out = Image.new("RGB", (size, size))
    o = out.load()
    for y in range(size):
        for x in range(size):
            v = px[x, y]
            for i in range(len(tones) - 1):
                v0, c0 = tones[i]
                v1, c1 = tones[i + 1]
                if v <= v1 or i == len(tones) - 2:
                    t = 0 if v1 == v0 else max(0, min(1, (v - v0) / (v1 - v0)))
                    o[x, y] = tuple(int(c0[j] + (c1[j] - c0[j]) * t) for j in range(3))
                    break
    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def portrait_shapes(cx, cy, r, step=5):
    """Geometric halftone portrait: dense 3-tone dots with an offset shadow for 3D depth."""
    img = Image.open(ASSETS / "avatar.jpg").convert("L").crop((70, 52, 362, 344))
    img = ImageOps.autocontrast(img, cutoff=2).resize((120, 120), Image.LANCZOS)
    px = img.load()
    w, h = img.size

    main = {INK: [], INK_SOFT: [], GRAPHITE: []}
    shadow = []  # offset depth layer
    n = int((r * 2) / step)
    for j in range(n + 1):
        for i in range(n + 1):
            x = cx - r + i * step
            y = cy - r + j * step
            if (x - cx) ** 2 + (y - cy) ** 2 > (r - 4) ** 2:
                continue
            sx = min(w - 1, max(0, int((i / n) * (w - 1))))
            sy = min(h - 1, max(0, int((j / n) * (h - 1))))
            v = (px[sx, sy] / 255) ** 0.78  # 0 dark .. 1 light

            # denser dots + more size steps for 3D volume
            if v < 0.18:
                main[INK].append((x, y, 2.8)); shadow.append((x + 1.6, y + 1.6, 2.8))
            elif v < 0.32:
                main[INK].append((x, y, 2.3)); shadow.append((x + 1.5, y + 1.5, 2.3))
            elif v < 0.46:
                main[INK_SOFT].append((x, y, 2.0)); shadow.append((x + 1.3, y + 1.3, 2.0))
            elif v < 0.60:
                main[INK_SOFT].append((x, y, 1.6))
            elif v < 0.72:
                main[GRAPHITE].append((x, y, 1.4))
            elif v < 0.82:
                main[GRAPHITE].append((x, y, 1.0))
            elif v < 0.90:
                main[GRAPHITE].append((x, y, 0.7))
            # else highlight = paper shows through

    def circle_path(points):
        parts = []
        for x, y, rr in points:
            parts.append(f"M{x - rr:.1f},{y:.1f}a{rr:.1f},{rr:.1f} 0 1,0 {rr * 2:.1f},0a{rr:.1f},{rr:.1f} 0 1,0 {-rr * 2:.1f},0")
        return "".join(parts)

    out = []
    # construction lines for engineering-drawing feel
    for rr in (r * 0.35, r * 0.68):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="{GRAPHITE}" stroke-width="0.35" opacity="0.16"/>')
    out.append(f'<line x1="{cx - r + 6}" y1="{cy}" x2="{cx + r - 6}" y2="{cy}" stroke="{GRAPHITE}" stroke-width="0.35" opacity="0.10"/>')
    out.append(f'<line x1="{cx}" y1="{cy - r + 6}" x2="{cx}" y2="{cy + r - 6}" stroke="{GRAPHITE}" stroke-width="0.35" opacity="0.10"/>')

    # 3D shadow pass (offset dots)
    if shadow:
        out.append(f'<path d="{circle_path(shadow)}" fill="{STAMP}" opacity="0.14"/>')
    # main halftone passes (light -> dark)
    for color, alpha in ((GRAPHITE, 0.70), (INK_SOFT, 0.86), (INK, 0.94)):
        pts = main[color]
        if pts:
            out.append(f'<path d="{circle_path(pts)}" fill="{color}" opacity="{alpha}"/>')
    return "".join(out)


def crop_marks(x, y, w, h, s=10):
    """Single crisp registration ticks just outside the four frame corners."""
    return "".join([
        f'<path d="M{x} {y - 3} L{x} {y - s} M{x - 3} {y} L{x - s} {y}"/>',
        f'<path d="M{x + w} {y - 3} L{x + w} {y - s} M{x + w + 3} {y} L{x + w + s} {y}"/>',
        f'<path d="M{x} {y + h + 3} L{x} {y + h + s} M{x - 3} {y + h} L{x - s} {y + h}"/>',
        f'<path d="M{x + w} {y + h + 3} L{x + w} {y + h + s} M{x + w + 3} {y + h} L{x + w + s} {y + h}"/>',
    ])


def card(s):
    W, H = 1200, 680
    fx, fy, fw, fh = 18, 18, W - 36, H - 36
    m = 48  # content margin
    right = W - m

    # portrait disc, right side of the main band
    cx, cy, r = 990, 286, 150

    # GEPRÜFT approval stamp, overlapping the lower-left of the disc for depth
    sx, sy, sr = cx - 126, cy + 110, 46
    stamp = (f'<g transform="translate({sx}, {sy}) rotate(-12)">'
             f'<circle cx="5" cy="5" r="{sr}" fill="{INK}" opacity="0.08"/>'
             f'<circle cx="0" cy="0" r="{sr}" fill="{PAPER}" fill-opacity="0.90" stroke="{STAMP}" stroke-width="2.5"/>'
             f'<circle cx="0" cy="0" r="{sr - 4.5}" fill="none" stroke="{STAMP}" stroke-width="0.9" stroke-dasharray="2.5,2.5"/>'
             f'<text x="0" y="-4" class="m stamp-text" text-anchor="middle">GEPRÜFT</text>'
             f'<text x="0" y="14" class="m stamp-date" text-anchor="middle">05.11.2026</text>'
             f'</g>')

    # registration ticks around the portrait
    ticks = "".join([
        f'<line x1="{cx - r - 12}" y1="{cy}" x2="{cx - r - 4}" y2="{cy}" stroke="{STAMP}" stroke-width="1.5"/>',
        f'<line x1="{cx + r + 4}" y1="{cy}" x2="{cx + r + 12}" y2="{cy}" stroke="{STAMP}" stroke-width="1.5"/>',
        f'<line x1="{cx}" y1="{cy - r - 12}" x2="{cx}" y2="{cy - r - 4}" stroke="{STAMP}" stroke-width="1.5"/>',
        f'<line x1="{cx}" y1="{cy + r + 4}" x2="{cx}" y2="{cy + r + 12}" stroke="{STAMP}" stroke-width="1.5"/>',
    ])

    body = f'''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PAPER_HI}"/><stop offset="1" stop-color="{PAPER}"/></linearGradient>
  <pattern id="grain" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="0.7" fill="{INK}" opacity="0.05"/></pattern>
  <clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="{r - 2}"/></clipPath>
  <filter id="photo-blur" x="-10%" y="-10%" width="130%" height="130%">
    <feGaussianBlur stdDeviation="6"/>
  </filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#grain)" pointer-events="none"/>

<!-- sheet frame -->
<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="none" stroke="{INK}" stroke-width="1.5"/>
<rect x="{fx + 8}" y="{fy + 8}" width="{fw - 16}" height="{fh - 16}" fill="none" stroke="{GRAPHITE}" stroke-width="0.5" opacity="0.45"/>
<g stroke="{INK}" stroke-width="1.2" fill="none">{crop_marks(fx, fy, fw, fh)}</g>

<!-- top sheet bar -->
<rect x="{fx + 8}" y="{fy + 8}" width="{fw - 16}" height="38" fill="{PAPER_LO}" opacity="0.6"/>
<line x1="{fx + 8}" y1="64" x2="{fx + fw - 8}" y2="64" stroke="{INK}" stroke-width="0.8" opacity="0.55"/>
<text x="{m}" y="47" class="m top-id">{USER.upper()}</text>
<text x="{W // 2}" y="47" class="m top-mid" text-anchor="middle">PROFILE SHEET · 01 / 01</text>
<text x="{right}" y="47" class="m top-id" text-anchor="end">@{USER.lower()}</text>

<!-- identity block -->
<rect x="{m}" y="104" width="10" height="10" fill="{STAMP}"/>
<text x="{m + 22}" y="113" class="m eyebrow">{ROLE.upper()} · {PLACE.upper()}</text>
<text x="{m - 4}" y="222" class="name">{NAME[0]}</text>
<text x="{m - 4}" y="312" class="name">{NAME[1]}</text>
<line x1="{m}" y1="344" x2="{m + 64}" y2="344" stroke="{STAMP}" stroke-width="2.5"/>
<text x="{m}" y="378" class="m tagline">{TAGLINE}</text>
<text x="{m}" y="400" class="m tagline">{TAGLINE2}</text>
<text x="{m}" y="436" class="m stack">{STACK}</text>

<!-- portrait (blurred photo underlayer + dense 3-tone halftone dots for 3D depth) -->
{ticks}
<circle cx="{cx + 5}" cy="{cy + 6}" r="{r + 1}" fill="{INK}" opacity="0.10"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER_LO}"/>
<g clip-path="url(#disc)">
  <image href="{portrait_data_uri()}" x="{cx - r}" y="{cy - r}" width="{r * 2}" height="{r * 2}" preserveAspectRatio="xMidYMid slice" filter="url(#photo-blur)" opacity="0.72"/>
  {portrait_shapes(cx, cy, r)}
</g>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK}" stroke-width="1.5"/>
<circle cx="{cx}" cy="{cy}" r="{r - 5}" fill="none" stroke="{GRAPHITE}" stroke-width="0.5" opacity="0.6"/>
{stamp}

<!-- stats band -->
<line x1="{fx + 8}" y1="500" x2="{fx + fw - 8}" y2="500" stroke="{INK}" stroke-width="2"/>
<line x1="{fx + 8}" y1="505" x2="{fx + fw - 8}" y2="505" stroke="{INK}" stroke-width="0.5" opacity="0.5"/>'''

    cols = [("REPOSITORIES", s["repos"]), ("STARS", s["stars"]),
            ("CONTRIBUTIONS", s["contrib"]), ("FOLLOWERS", s["followers"])]
    band_x, band_w = fx + 8, fw - 16
    col_w = band_w / len(cols)
    for i, (k, v) in enumerate(cols):
        x = band_x + i * col_w
        mid = x + col_w / 2
        if i:
            body += f'<line x1="{x:.1f}" y1="518" x2="{x:.1f}" y2="604" stroke="{GRAPHITE}" stroke-width="0.6" opacity="0.55"/>'
        body += (f'<text x="{mid:.1f}" y="536" class="m kpi-label" text-anchor="middle">{k}</text>'
                 f'<text x="{mid:.1f}" y="584" class="m kpi-value" text-anchor="middle">{v}</text>')

    body += f'''
<line x1="{fx + 8}" y1="616" x2="{fx + fw - 8}" y2="616" stroke="{INK}" stroke-width="1.2" opacity="0.75"/>
<text x="{m}" y="644" class="m footer">GITHUB.COM/{USER.upper()}</text>
<text x="{right}" y="644" class="m footer" text-anchor="end">UPDATED DAILY · SHEET 01/01</text>'''

    css = (face(SERIF, "S", " ".join(NAME)) + face(MONO, "M", MONO_CHARS)
           + f".m{{font-family:M,Consolas,monospace}}"
           f".top-id{{font-size:11px;letter-spacing:0.18em;fill:{INK}}}"
           f".top-mid{{font-size:9px;letter-spacing:0.2em;fill:{GRAPHITE}}}"
           f".eyebrow{{font-size:10px;letter-spacing:0.20em;fill:{STAMP}}}"
           f".name{{font-family:S,Georgia,serif;font-size:90px;fill:{INK}}}"
           f".tagline{{font-size:13px;letter-spacing:0.03em;fill:{INK_SOFT}}}"
           f".stack{{font-size:11px;letter-spacing:0.13em;fill:{STAMP}}}"
           f".stamp-text{{font-size:11px;letter-spacing:0.18em;fill:{STAMP}}}"
           f".stamp-date{{font-size:8px;letter-spacing:0.14em;fill:{STAMP}}}"
           f".kpi-label{{font-size:9px;letter-spacing:0.18em;fill:{GRAPHITE}}}"
           f".kpi-value{{font-size:34px;fill:{INK};font-variant-numeric:tabular-nums}}"
           f".footer{{font-size:9px;letter-spacing:0.16em;fill:{GRAPHITE}}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{NAME[0]} {NAME[1]}: {STACK}, {PLACE}">\n<style>{css}</style>\n{body}\n</svg>\n')


def project_card():
    """Build the companion projects card shown below the profile card in README."""
    W, H = 1200, 480
    fx, fy, fw, fh = 18, 18, W - 36, H - 36
    m, right = 48, W - 48
    css = (face(SERIF, "S", " ".join(NAME) + " BHOLE ARDAN-CLI") + face(MONO, "M", MONO_CHARS)
           + f".m{{font-family:M,Consolas,monospace}}"
           + f".top-id{{font-size:11px;letter-spacing:0.18em;fill:{INK}}}"
           + f".top-mid{{font-size:9px;letter-spacing:0.2em;fill:{GRAPHITE}}}"
           + f".eyebrow{{font-size:10px;letter-spacing:0.2em;fill:{STAMP}}}"
           + f".headline{{font-family:S,Georgia,serif;font-size:32px;fill:{INK}}}"
           + f".tagline{{font-size:12px;letter-spacing:0.03em;fill:{INK_SOFT}}}"
           + f".project-title{{font-family:S,Georgia,serif;font-size:23px;fill:{INK}}}"
           + f".project-copy{{font-size:10px;letter-spacing:0.08em;fill:{INK_SOFT}}}"
           + f".project-detail{{font-size:9px;letter-spacing:0.07em;fill:{GRAPHITE}}}"
           + f".link-label{{font-size:9px;letter-spacing:0.08em;fill:{PAPER_HI}}}"
           + f".footer{{font-size:9px;letter-spacing:0.16em;fill:{GRAPHITE}}}")
    body = f'''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PAPER_HI}"/><stop offset="1" stop-color="{PAPER}"/></linearGradient>
  <pattern id="grain" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="0.7" fill="{INK}" opacity="0.05"/></pattern>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grain)" pointer-events="none"/>
<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="none" stroke="{INK}" stroke-width="1.5"/>
<rect x="{fx + 8}" y="{fy + 8}" width="{fw - 16}" height="{fh - 16}" fill="none" stroke="{GRAPHITE}" stroke-width="0.5" opacity="0.45"/>
<g stroke="{INK}" stroke-width="1.2" fill="none">{crop_marks(fx, fy, fw, fh)}</g>
<rect x="{fx + 8}" y="{fy + 8}" width="{fw - 16}" height="38" fill="{PAPER_LO}" opacity="0.6"/>
<line x1="{fx + 8}" y1="64" x2="{fx + fw - 8}" y2="64" stroke="{INK}" stroke-width="0.8" opacity="0.55"/>
<text x="{m}" y="47" class="m top-id">N0T-HARSHIL</text>
<text x="{W // 2}" y="47" class="m top-mid" text-anchor="middle">SELECTED PROJECTS · 02 / 02</text>
<text x="{right}" y="47" class="m top-id" text-anchor="end">@N0T-HARSHIL</text>
<rect x="{m}" y="82" width="8" height="8" fill="{STAMP}"/>
<text x="{m + 20}" y="91" class="m eyebrow">AI / ML ENGINEER · HEILBRONN, GERMANY</text>
<text x="{m}" y="133" class="headline">I build AI systems from scratch, so you don’t have to.</text>
<text x="{m}" y="158" class="m tagline">Inventing better AI experiences — solving the problems that hold them back.</text>
<line x1="{m}" y1="178" x2="{right}" y2="178" stroke="{INK}" stroke-width="1.6"/>
<rect x="{m}" y="199" width="5" height="5" fill="{STAMP}"/>
<text x="{m + 16}" y="209" class="project-title">BHOLE</text>
<text x="{m + 170}" y="207" class="m project-copy">5M TEXT-TO-SPEECH · 10M SPEECH-TO-TEXT</text>
<text x="{m + 170}" y="226" class="m project-detail">TRAINED FROM SCRATCH ON ONE LAPTOP · CPU TTS UP TO 49× REAL TIME</text>
<a href="https://github.com/N0t-Harshil/Bhole"><rect x="{right - 190}" y="239" width="190" height="26" rx="2" fill="{STAMP}"/><text x="{right - 95}" y="256" text-anchor="middle" class="m link-label">VIEW BHOLE ON GITHUB</text></a>
<line x1="{m}" y1="277" x2="{right}" y2="277" stroke="{GRAPHITE}" stroke-width="0.55" opacity="0.55"/>
<rect x="{m}" y="298" width="5" height="5" fill="{STAMP}"/>
<text x="{m + 16}" y="308" class="project-title">ARDAN-CLI</text>
<text x="{m + 170}" y="306" class="m project-copy">TERMINAL CODING AGENT · 35 TOOLS · 8 LLM PROVIDERS</text>
<text x="{m + 170}" y="325" class="m project-detail">MCP + LSP BUILT FROM SCRATCH · 8.1 ms AGENT-STEP OVERHEAD</text>
<a href="https://github.com/N0t-Harshil/Ardan-CLI"><rect x="{right - 190}" y="338" width="190" height="26" rx="2" fill="{INK_SOFT}"/><text x="{right - 95}" y="355" text-anchor="middle" class="m link-label">VIEW ARDAN-CLI ON GITHUB</text></a>
<a href="https://harshil-0011.github.io/My-Portfolio/"><rect x="{m}" y="382" width="320" height="29" rx="2" fill="{STAMP}"/><text x="{m + 160}" y="401" text-anchor="middle" class="m link-label">STEP INSIDE THE WORKSHOP · PORTFOLIO</text></a>
<a href="https://www.linkedin.com/in/harshil-gorasiya-054a58319"><rect x="440" y="382" width="320" height="29" rx="2" fill="{INK_SOFT}"/><text x="600" y="401" text-anchor="middle" class="m link-label">FOLLOW THE SIGNAL · LINKEDIN</text></a>
<a href="https://github.com/N0t-Harshil"><rect x="780" y="382" width="{right - 780}" height="29" rx="2" fill="{GRAPHITE}"/><text x="{(780 + right) / 2}" y="401" text-anchor="middle" class="m link-label">TRACE THE BLUEPRINTS · GITHUB</text></a>
<line x1="{fx + 8}" y1="428" x2="{fx + fw - 8}" y2="428" stroke="{INK}" stroke-width="1.1" opacity="0.75"/>
<text x="{m}" y="455" class="m footer">N0T-HARSHIL · BUILT IN HEILBRONN</text>
<text x="{right}" y="455" class="m footer" text-anchor="end">OPEN SOURCE · 2026</text>'''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="Selected projects: BHOLE and Ardan-CLI">\n<style>{css}</style>\n{body}\n</svg>\n')


def main():
    (ASSETS / "card.svg").write_text(card(stats("--offline" in sys.argv)), encoding="utf-8")
    (ASSETS / "projects.svg").write_text(project_card(), encoding="utf-8")
    print("built assets/card.svg and assets/projects.svg")


if __name__ == "__main__":
    main()

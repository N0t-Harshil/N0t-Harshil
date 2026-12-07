"""Build every graphic of the profile README into assets/: hero card, diya countdown, section titles,
project cards, toolkit and link buttons. Theme "Peacock & Parchment": every colour is sampled from the
profile picture, and the fonts (Rozha One, Spectral, IBM Plex Mono; SIL OFL, see fonts/) are embedded in
each SVG, subset to the letters it uses, because GitHub images cannot load web fonts.
Live numbers (repositories, stars) come from the GitHub API. Run daily by .github/workflows/refresh.yml.
    python scripts/build.py [--today YYYY-MM-DD] [--offline]"""
import base64
import datetime as dt
import html
import io
import json
import logging
import math
import os
import pathlib
import re
import sys
import textwrap
import urllib.request

from fontTools import subset
from PIL import Image, ImageEnhance, ImageOps

USER = "N0t-Harshil"
NAME, NAME_DEVA = ("Harshil", "Gorasiya"), "हर्षिल गोरसिया"
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS, FONTS = ROOT / "assets", ROOT / "fonts"

# palette sampled from assets/avatar.jpg
PAPER, PAPER2 = "#f4ecda", "#e8dabd"  # parchment background of the painting
INK, INK_SOFT = "#12232b", "#3e5157"  # hair
TEAL, PEACOCK, LAPIS = "#1d6b78", "#1a8c8f", "#1f5f8b"  # turban and feathers
SAGE = "#6d8c84"
GOLD, GOLD_LT = "#b8862b", "#e2b552"  # earrings
CORAL = "#cf6748"  # lips, tilak

FONT_FILES = {"rozha": "RozhaOne-Regular.ttf", "spectral": "Spectral-Regular.ttf",
              "spectral-i": "Spectral-Italic.ttf", "plex": "IBMPlexMono-Medium.ttf"}
FAMILY = {"rozha": ("Rozha", "normal"), "spectral": ("Spectral", "normal"),
          "spectral-i": ("Spectral", "italic"), "plex": ("Plex", "normal")}

# releases with a fixed date: (project, work started, release)
RELEASES = [("BHOLE", dt.date(2026, 11, 22), dt.date(2026, 12, 23))]

PROJECTS = [  # (repo, title, tag, stack, description, three highlights)
    ("Bhole", "BHOLE", "speech AI", "Python · PyTorch",
     "Tiny speech-to-text and text-to-speech models, designed and trained from scratch on a laptop CPU. "
     "No GPU, no cloud, no borrowed weights.",
     [("12.3%", "word error rate"), ("105x", "real time"), ("7.4M", "parameters")]),
    ("Ardan-CLI", "Ardan", "coding agent", "TypeScript · Node",
     "An autonomous coding agent for the terminal. It reads your code, edits files, runs the tests and "
     "keeps going until the task is done.",
     [("8.1 ms", "per agent step"), ("35", "built-in tools"), ("0", "dependencies")]),
    ("Local-Perplex", "Local Perplex", "research assistant", "Python · FastAPI",
     "A private, local-first research assistant. Searches the web and your own documents, ranks the "
     "evidence and writes cited answers.",
     [("17x", "better retrieval"), ("26", "LLM providers"), ("18 ms", "memory recall")]),
    ("Anvitha-RAG", "Anvitha", "grounded RAG", "Python · Ollama",
     "Turns your documents into a vault of linked notes and answers only from it. Every answer cites "
     "the page, every sentence is checked before you see it.",
     [("page", "level citations"), ("every", "sentence verified"), ("local", "runs on Ollama")]),
    ("Ekdant-LLM", "Ekdant", "MSc thesis", "PyTorch",
     "Does a parallel debate-sandbox layer help a language model reason? Tested on medical QA on top "
     "of SmolLM2-135M, against the plain backbone.",
     [("346", "tests"), ("66", "papers cited"), ("A/B", "controlled study")]),
    ("Raslila-LLM", "Raslila & Dhara", "new architectures", "PyTorch · CUDA",
     "Raslila: a brain-inspired 3D grid of transformer blocks in a matched scaling study. Dhara: a "
     "non-transformer LLM with constant memory in sequence length.",
     [("1B", "largest model"), ("O(1)", "memory"), ("4×A100", "training")]),
]
EARLIER = [
    ("AI-Powered-Video-Upscaling-Windows-Application", "Video Upscaler", "AI upscaling, Windows app"),
    ("MNIST-MLOps--Incremental-Model-Training-and-Web-Monitoring-System", "MNIST MLOps", "incremental training + monitoring"),
    ("Vehical-Detection-and-counting-app", "Vehicle Counter", "detects and counts vehicles"),
    ("Age-and-Gender-Prediction", "Age & Gender", "prediction from a face"),
    ("Ai-Chatbot-using-prompt-engineering", "AI Chatbot", "built with prompt engineering"),
    ("Online-voting-system-using-self-made-blockchain-in-python", "Chain Vote", "voting on a home-made blockchain"),
]
TOOLS = ["Python", "PyTorch", "TypeScript", "Node.js", "FastAPI", "NumPy", "ONNX", "Hugging Face",
         "Ollama", "CUDA", "Jupyter", "Git"]
LINKS = [("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("repos", "All repositories")]


# ---------------------------------------------------------------- plumbing
def api(path):
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={"User-Agent": "profile-card"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    return json.load(urllib.request.urlopen(req, timeout=30))


def github(offline):
    if offline:
        return {"repos": 14, "followers": 0, "since": 2026, "stars": {}}
    u, repos = api(f"users/{USER}"), api(f"users/{USER}/repos?per_page=100")
    return {"repos": u["public_repos"], "followers": u["followers"], "since": int(u["created_at"][:4]),
            "stars": {r["name"]: r["stargazers_count"] for r in repos if not r["fork"]}}


def esc(s):
    return html.escape(str(s))


def text_width(key, text, size):
    from fontTools.ttLib import TTFont
    f = _fonts.setdefault(key, TTFont(str(FONTS / FONT_FILES[key])))
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in text if ord(c) in cmap) * size / f["head"].unitsPerEm


_fonts = {}
logging.getLogger("fontTools.subset").setLevel(logging.ERROR)  # 'FFTM/meta NOT subset' noise


def font_face(key, text):
    opts = subset.Options()
    opts.flavor, opts.layout_features, opts.name_IDs = "woff2", ["*"], []
    font = subset.load_font(str(FONTS / FONT_FILES[key]), opts)
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " ")
    sub.subset(font)
    buf = io.BytesIO()
    subset.save_font(font, buf, opts)
    fam, style = FAMILY[key]
    return (f"@font-face{{font-family:{fam};font-style:{style};"
            f"src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")


CLASSES = {"rozha": ".r", "spectral": ".p", "spectral-i": ".i", "plex": ".m"}


def svg(w, h, body, label, style=""):
    """Wrap a body; embed each font used, subset to the text of the elements that use it."""
    faces = []
    for key, cls in CLASSES.items():
        tag = cls[1:]
        chunks = re.findall(rf'class="(?:[^"]* )?{tag}(?: [^"]*)?"[^>]*>(.*?)</text>', body, flags=re.S)
        text = html.unescape(re.sub(r"<[^>]+>", "", "".join(chunks)))
        if text.strip():
            faces.append(font_face(key, text))
    base = (".r{font-family:Rozha,Georgia,serif} .p{font-family:Spectral,Georgia,serif} "
            ".i{font-family:Spectral,Georgia,serif;font-style:italic} "
            ".m{font-family:Plex,Consolas,monospace;font-weight:500}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(label)}">\n<style>{"".join(faces)} {base} {style}</style>\n{body}\n</svg>\n')


# ---------------------------------------------------------------- ornaments
def paper(w, h, r=20, inset=10):
    """Parchment with grain, and a double gold frame like a manuscript page."""
    return (f'<defs><linearGradient id="pp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PAPER}"/>'
            f'<stop offset="1" stop-color="{PAPER2}"/></linearGradient>'
            f'<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>'
            f'<feColorMatrix values="0 0 0 0 .45  0 0 0 0 .36  0 0 0 0 .2  0 0 0 .09 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>'
            f'<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#8a6a30" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#8a6a30" stop-opacity=".18"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#pp)"/>'
            f'<rect width="{w}" height="{h}" rx="{r}" fill="#000" filter="url(#grain)"/>'
            f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#vig)"/>'
            f'<rect x="{inset}" y="{inset}" width="{w - 2 * inset}" height="{h - 2 * inset}" rx="{r - 6}" fill="none" stroke="{GOLD}" stroke-width="1.6"/>'
            f'<rect x="{inset + 5}" y="{inset + 5}" width="{w - 2 * inset - 10}" height="{h - 2 * inset - 10}" rx="{r - 9}" fill="none" stroke="{GOLD}" stroke-opacity=".45"/>')


def feather(cx, cy, s=1.0, rot=0):
    """A peacock-feather eye, as in the painting."""
    barbs = "".join(f'<path d="M0 {y} q {d} -14 {d * 1.6} -28 M0 {y} q {-d} -14 {-d * 1.6} -28" stroke="{PEACOCK}" '
                    f'stroke-width="1.1" fill="none" opacity=".55"/>' for y, d in [(56, 12), (42, 16), (28, 20), (14, 23), (0, 25)])
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({s})">'
            f'<path d="M0 74 C -5 20 -3 -20 0 -76" stroke="{SAGE}" stroke-width="1.6" fill="none"/>{barbs}'
            f'<ellipse cx="0" cy="-48" rx="26" ry="33" fill="{PEACOCK}" opacity=".9"/>'
            f'<ellipse cx="0" cy="-46" rx="18" ry="23" fill="{GOLD_LT}"/>'
            f'<ellipse cx="0" cy="-44" rx="11" ry="14" fill="{LAPIS}"/>'
            f'<ellipse cx="0" cy="-43" rx="5.5" ry="7.5" fill="{INK}"/></g>')


def diamond(x, y, s=5, fill=GOLD):
    return f'<path d="M{x} {y - s} L{x + s} {y} L{x} {y + s} L{x - s} {y} Z" fill="{fill}"/>'


def star(x, y, r=7, fill=GOLD):
    pts = " ".join(f"{x + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5):.1f},"
                   f"{y - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
    return f'<polygon points="{pts}" fill="{fill}"/>'


def mandala(cx, cy, r, n=28):
    petals = "".join(f'<ellipse cx="{cx}" cy="{cy - r}" rx="7" ry="15" fill="{PEACOCK if i % 2 else GOLD_LT}" '
                     f'opacity="{.85 if i % 2 else .9}" transform="rotate({i * 360 / n:.2f} {cx} {cy})"/>' for i in range(n))
    dots = "".join(f'<circle cx="{cx}" cy="{cy - r - 24}" r="2.2" fill="{GOLD}" transform="rotate({(i + .5) * 360 / n:.2f} {cx} {cy})"/>'
                   for i in range(n))
    return f'<g class="spin" style="transform-origin:{cx}px {cy}px">{petals}{dots}</g>'


def diya(x, y, lit, today=False):
    bowl = (f'<path d="M{x - 10} {y} Q{x} {y + 14} {x + 10} {y} Z" fill="{GOLD if lit else "none"}" '
            f'stroke="{GOLD}" stroke-width="1.4"/>')
    if not lit:
        return bowl
    cls = "flk now" if today else "flk"
    return (bowl + f'<path class="{cls}" style="transform-origin:{x}px {y}px" d="M{x} {y - 1} C{x - 7} {y - 9} {x - 3} {y - 20} {x} {y - 30} '
                   f'C{x + 3} {y - 20} {x + 7} {y - 9} {x} {y - 1} Z" fill="url(#flame)"/>')


FLAME = (f'<linearGradient id="flame" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{CORAL}"/>'
         f'<stop offset=".5" stop-color="{GOLD_LT}"/><stop offset="1" stop-color="#fff3c4"/></linearGradient>')
PEACOCK_INK = (f'<linearGradient id="pk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{TEAL}"/>'
               f'<stop offset=".55" stop-color="{LAPIS}"/><stop offset="1" stop-color="{PEACOCK}"/></linearGradient>')
FLICKER = (".flk{animation:fl 1.6s ease-in-out infinite alternate} .now{animation-duration:.7s} "
           "@keyframes fl{0%{transform:scale(1,1)}50%{transform:scale(.88,1.08)}100%{transform:scale(1.05,.94)}}")


# ---------------------------------------------------------------- hero card
def ascii_portrait(x0, y0, cols=86, rows=56, lh=6.95):
    """Coloured ASCII of the avatar; on parchment, dark areas get the dense characters."""
    img = Image.open(ASSETS / "avatar.jpg").convert("RGB").crop((70, 52, 362, 344))  # face, no watermark
    img = ImageOps.autocontrast(img, cutoff=1).resize((cols, rows), Image.LANCZOS)
    gray = img.convert("L").load()  # brightness of the painting decides the character
    ink = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.5)).enhance(1.3)
    px = ImageEnhance.Brightness(ink).enhance(.62).quantize(40).convert("RGB").load()  # darker ink for paper
    ramp = "@%#*+=-:. "
    lines = []
    for y in range(rows):
        runs = []
        for x in range(cols):
            g = gray[x, y]
            ch = " " if g > 200 else ramp[min(len(ramp) - 2, g * (len(ramp) - 1) // 200)]
            col = "#%02x%02x%02x" % px[x, y]
            if runs and (runs[-1][1] == col or ch == " "):
                runs[-1][0] += ch
            else:
                runs.append([ch, col])
        lines.append(f'<text x="{x0}" y="{y0 + y * lh:.1f}" class="m art">'
                     + "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in runs) + "</text>")
    return "".join(lines)


def hero(gh, today):
    W, H = 1200, 600
    cx, cy, r = 912, 262, 176
    project, _, release = RELEASES[0]
    d = (release - today).days
    rel = f"{d} days" if d > 1 else ("tomorrow" if d == 1 else ("today" if d == 0 else "out now"))
    stats = [("repositories", gh["repos"]), ("stars earned", sum(gh["stars"].values()) if gh["stars"] else "-"),
             ("followers", gh["followers"]) if gh["followers"] else ("on github since", gh["since"]),
             (f"{project} release", rel)]
    row = ""
    for i, (k, v) in enumerate(stats):
        x = 78 + i * 272
        row += (f'<text x="{x}" y="512" class="m lbl">{esc(k.upper())}</text>'
                f'<text x="{x}" y="556" class="r num" fill="{CORAL if i == 3 else INK}">{esc(v)}</text>')
        if i:
            row += diamond(x - 30, 530, 4)
    body = f'''{paper(W, H, 24, 12)}
<defs>{PEACOCK_INK}
  <clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
  <radialGradient id="glow"><stop offset=".55" stop-color="{GOLD_LT}" stop-opacity=".35"/><stop offset="1" stop-color="{GOLD_LT}" stop-opacity="0"/></radialGradient>
  <linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_LT}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD_LT}" stop-opacity=".35"/><stop offset="1" stop-color="{GOLD_LT}" stop-opacity="0"/></linearGradient>
</defs>
{feather(1150, 560, .62, 24)}
{feather(52, 560, .5, -20)}
<text x="78" y="86" class="m tiny">@{USER.upper()}<tspan fill="{GOLD}">  /  </tspan>BUILDING AI FROM SCRATCH</text>
<text x="78" y="138" class="r" font-size="30" fill="{GOLD}">{NAME_DEVA}</text>
<text x="80" y="246" class="r nm" fill="{GOLD_LT}" opacity=".55">{NAME[0]}</text>
<text x="76" y="242" class="r nm" fill="url(#pk)">{NAME[0]}</text>
<text x="80" y="346" class="r nm" fill="{GOLD_LT}" opacity=".55">{NAME[1]}</text>
<text x="76" y="342" class="r nm" fill="url(#pk)">{NAME[1]}</text>
<text x="80" y="398" class="i" font-size="25" fill="{INK}">I build AI from scratch: small models that run anywhere.<tspan class="cur" fill="{CORAL}">|</tspan></text>
<text x="80" y="436" class="m" font-size="14" letter-spacing="3" fill="{TEAL}">AI / ML ENGINEER<tspan fill="{GOLD}">  ·  </tspan>MSC STUDENT<tspan fill="{GOLD}">  ·  </tspan>HEILBRONN, DE</text>
<circle cx="{cx}" cy="{cy}" r="{r + 70}" fill="url(#glow)"/>
{mandala(cx, cy, r + 20)}
<circle cx="{cx}" cy="{cy}" r="{r + 4}" fill="{PAPER}" stroke="{GOLD}" stroke-width="2.5"/>
<g clip-path="url(#disc)">{ascii_portrait(cx - 198, cy - 192)}<rect class="scan" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="80" fill="url(#sweep)"/></g>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TEAL}" stroke-opacity=".5"/>
<line x1="78" y1="474" x2="{W - 78}" y2="474" stroke="{GOLD}" stroke-opacity=".6"/>
{diamond(W // 2, 474, 6)}
{row}'''
    style = (f".tiny{{font-size:13px;letter-spacing:4px;fill:{SAGE}}} .nm{{font-size:112px}} "
             f".lbl{{font-size:12px;letter-spacing:3px;fill:{SAGE}}} .num{{font-size:40px}} "
             f".art{{font-size:7.6px;font-weight:700;white-space:pre}} "
             f".cur{{animation:b 1.1s steps(1) infinite}} @keyframes b{{50%{{opacity:0}}}} "
             f".scan{{animation:sc 6s linear infinite}} @keyframes sc{{from{{transform:translateY(-90px)}}to{{transform:translateY({2 * r + 10}px)}}}} "
             f".spin{{animation:sp 90s linear infinite}} @keyframes sp{{to{{transform:rotate(360deg)}}}}")
    return svg(W, H, body, f"{NAME[0]} {NAME[1]}: AI / ML engineer, building AI from scratch", style)


# ---------------------------------------------------------------- diya countdown
def countdown(today):
    W, H = 1200, 310
    project, start, release = RELEASES[0]
    d = (release - today).days
    total = (release - start).days
    passed = max(0, min(total, (today - start).days))
    big = str(d) if d > 0 else ("today" if d == 0 else "out now")
    unit = "days to go" if d > 1 else ("day to go" if d == 1 else ("it's release day" if d == 0 else "go try it"))
    lamps, x0, step = "", 82, 23
    for i in range(total + 1):
        lamps += diya(x0 + i * step, 240, i <= passed, i == passed)
    body = f'''{paper(W, H, 22, 10)}
<defs>{FLAME}{PEACOCK_INK}</defs>
{feather(1146, 272, .55, 18)}
<text x="80" y="70" class="m" font-size="13" letter-spacing="4" fill="{TEAL}">COMING SOON<tspan fill="{GOLD}">  ·  </tspan>ONE LAMP PER DAY</text>
<text x="78" y="138" class="r" font-size="64" fill="{INK}">{project}</text>
<text x="{78 + text_width("rozha", project, 64) + 16:.0f}" y="138" class="i" font-size="28" fill="{INK_SOFT}">full release, {release.day} December {release.year}</text>
<text x="80" y="172" class="p" font-size="18" fill="{INK_SOFT}">Tiny speech-to-text and text-to-speech, built from scratch. Speech recognition is done; the voice is training.</text>
{lamps}
<text x="80" y="276" class="m" font-size="11" letter-spacing="2" fill="{SAGE}">{start.day} NOV</text>
<text x="{x0 + total * step}" y="276" text-anchor="middle" class="m" font-size="11" letter-spacing="2" fill="{CORAL}">{release.day} DEC</text>
<text x="{W - 96}" y="186" text-anchor="end" class="r big" fill="url(#pk)">{big}</text>
<text x="{W - 98}" y="232" text-anchor="end" class="i" font-size="26" fill="{CORAL}">{unit}</text>'''
    style = FLICKER + " .big{font-size:150px}"
    return svg(W, H, body, f"{project} full release on {release}: {big} {unit}", style)


# ---------------------------------------------------------------- section titles
def title(text, sub, deva):
    W, H = 1200, 116
    tw = text_width("rozha", text, 44)
    body = (paper(W, H, 16, 7)
            + f'<text x="40" y="62" class="r" font-size="44" fill="{INK}">{esc(text)}</text>'
            + f'<text x="42" y="92" class="i" font-size="19" fill="{TEAL}">{esc(sub)}</text>'
            + f'<line x1="{tw + 64:.0f}" y1="46" x2="{W - 150}" y2="46" stroke="{GOLD}" stroke-width="1.4"/>'
            + f'<line x1="{tw + 64:.0f}" y1="52" x2="{W - 150}" y2="52" stroke="{GOLD}" stroke-opacity=".4"/>'
            + diamond(W - 134, 49, 7, GOLD_LT) + diamond(W - 134, 49, 3, TEAL)
            + f'<text x="{W - 40}" y="58" text-anchor="end" class="r" font-size="26" fill="{GOLD}">{deva}</text>')
    return svg(W, H, body, text)


# ---------------------------------------------------------------- project cards
def project_card(p, stars):
    repo, name, tag, stack, desc, hi = p
    W, H = 600, 360
    lines = textwrap.wrap(desc, 58)[:4]
    star_svg = "" if stars is None else (star(W - 72, 64, 8) + f'<text x="{W - 58}" y="70" class="m" font-size="17" fill="{GOLD}">{stars}</text>')
    stats = ""
    for i, (v, k) in enumerate(hi):
        x = 48 + i * 180
        stats += (f'<text x="{x}" y="308" class="r" font-size="38" fill="{CORAL if i == 0 else LAPIS}">{esc(v)}</text>'
                  f'<text x="{x}" y="332" class="m" font-size="11" letter-spacing="1" fill="{SAGE}">{esc(k.upper())}</text>')
        if i:
            stats += f'<line x1="{x - 22}" y1="276" x2="{x - 22}" y2="330" stroke="{GOLD}" stroke-opacity=".5"/>'
    body = (paper(W, H, 18, 8)
            + feather(W - 26, 346, .34, 22)
            + f'<text x="46" y="78" class="r" font-size="40" fill="{INK}">{esc(name)}</text>'
            + f'<text x="48" y="108" class="m" font-size="12" letter-spacing="2" fill="{TEAL}">{esc(tag.upper())}<tspan fill="{GOLD}">  ·  </tspan>{esc(stack.upper())}</text>'
            + star_svg
            + "".join(f'<text x="48" y="{150 + i * 26}" class="p" font-size="18" fill="{INK_SOFT}">{esc(t)}</text>' for i, t in enumerate(lines))
            + f'<line x1="48" y1="256" x2="{W - 48}" y2="256" stroke="{GOLD}" stroke-opacity=".4"/>'
            + stats)
    return svg(W, H, body, f"{name}: {desc}")


def earlier_card(name, desc):
    W, H = 390, 118
    body = (paper(W, H, 14, 6) + diamond(34, 50, 6, PEACOCK) + diamond(34, 50, 2.5, GOLD_LT)
            + f'<text x="54" y="60" class="r" font-size="27" fill="{INK}">{esc(name)}</text>'
            + f'<text x="54" y="88" class="i" font-size="16" fill="{INK_SOFT}">{esc(desc)}</text>')
    return svg(W, H, body, f"{name}: {desc}")


def toolkit():
    W, H, x, y = 1200, 170, 44, 66
    pills = paper(W, H, 18, 8)
    for t in TOOLS:
        w = 34 + len(t) * 12
        if x + w > W - 44:
            x, y = 44, y + 60
        pills += (f'<rect x="{x}" y="{y - 30}" width="{w}" height="44" rx="22" fill="{PAPER}" stroke="{GOLD}" stroke-width="1.4"/>'
                  + diamond(x + 17, y - 8, 3.5, PEACOCK)
                  + f'<text x="{x + 28}" y="{y - 1}" class="m" font-size="17" fill="{INK}">{esc(t)}</text>')
        x += w + 14
    return svg(W, H, pills, "Toolkit: " + ", ".join(TOOLS))


def button(text):
    W, H = 24 + len(text) * 13 + 40, 52
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="{PAPER}" stroke="{GOLD}" stroke-width="2"/>'
            + diamond(26, 26, 5, CORAL)
            + f'<text x="42" y="33" class="m" font-size="18" fill="{TEAL}">{esc(text)}</text>')
    return svg(W, H, body, text)


def main():
    args = sys.argv[1:]
    today = (dt.date.fromisoformat(args[args.index("--today") + 1]) if "--today" in args
             else dt.datetime.now(dt.timezone.utc).date())
    gh = github("--offline" in args)
    files = {"card.svg": hero(gh, today), "countdown.svg": countdown(today), "toolkit.svg": toolkit(),
             "t-soon.svg": title("Coming soon", "a countdown that lights one lamp a day", "आगामी"),
             "t-work.svg": title("Featured work", "designed, built and measured by me", "कार्य"),
             "t-more.svg": title("Earlier work", "where it started", "आरंभ"),
             "t-tools.svg": title("Toolkit", "what I build with", "साधन")}
    for p in PROJECTS:
        files[f"cards/{p[0].lower()}.svg"] = project_card(p, gh["stars"].get(p[0]))
    for repo, name, desc in EARLIER:
        files[f"earlier/{name.lower().replace(' & ', '-').replace(' ', '-')}.svg"] = earlier_card(name, desc)
    for key, text in LINKS:
        files[f"links/{key}.svg"] = button(text)
    for name, text in files.items():
        (ASSETS / name).parent.mkdir(parents=True, exist_ok=True)
        (ASSETS / name).write_text(text, encoding="utf-8")
    print(f"built {len(files)} graphics for {today}")


if __name__ == "__main__":
    main()

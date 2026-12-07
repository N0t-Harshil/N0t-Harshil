"""Build the graphics of the profile README into assets/{dark,light}/.
Swiss-style: big type, thin rules, one accent colour, transparent backgrounds so each graphic sits on the
GitHub page itself. One signature detail: a speech waveform with a moving playhead.
Fonts (Space Grotesk, IBM Plex Mono; SIL OFL, see fonts/) are embedded and subset per SVG, because
GitHub images cannot load web fonts. Live numbers come from the GitHub API; run daily by
.github/workflows/refresh.yml.        python scripts/build.py [--today YYYY-MM-DD] [--offline]"""
import base64
import datetime as dt
import html
import io
import json
import logging
import math
import os
import pathlib
import random
import re
import sys
import textwrap
import urllib.request

from fontTools import subset
from fontTools.ttLib import TTFont

logging.getLogger("fontTools.subset").setLevel(logging.ERROR)  # 'FFTM/meta NOT subset' noise

USER = "N0t-Harshil"
NAME = ("Harshil", "Gorasiya")
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS, FONTS = ROOT / "assets", ROOT / "fonts"
W = 1200

THEMES = {
    "dark": {"fg": "#f2f1ec", "mid": "#c9c8c1", "mute": "#8b8f96", "rule": "#30363d", "accent": "#ff5b24"},
    "light": {"fg": "#111214", "mid": "#3b3d42", "mute": "#6e737a", "rule": "#d0d7de", "accent": "#e5480e"},
}
SANS, MONO = "SpaceGrotesk.ttf", "IBMPlexMono-Medium.ttf"

# releases with a fixed date: (project, work started, release)
RELEASES = [("BHOLE", dt.date(2026, 11, 22), dt.date(2026, 12, 23))]

PROJECTS = [  # (repo, title, tag, description, three metrics)
    ("Bhole", "BHOLE", "Speech AI · Python · PyTorch",
     "Tiny speech-to-text and text-to-speech models, designed and trained from scratch on a laptop CPU.",
     [("12.3%", "word error rate"), ("105×", "real time on CPU"), ("7.4M", "parameters")]),
    ("Ardan-CLI", "Ardan", "Coding agent · TypeScript",
     "An autonomous coding agent for the terminal, built on Node's standard library alone.",
     [("8.1 ms", "per agent step"), ("35", "built-in tools"), ("0", "dependencies")]),
    ("Local-Perplex", "Local Perplex", "Research assistant · Python",
     "A private, local-first research assistant that searches the web and your files and cites its answers.",
     [("17×", "better retrieval"), ("26", "LLM providers"), ("18 ms", "memory recall")]),
    ("Anvitha-RAG", "Anvitha", "Grounded RAG · Python",
     "Answers only from a vault built from your documents; every sentence is checked and cites its page.",
     [("page", "level citations"), ("every", "sentence verified"), ("local", "on Ollama")]),
    ("Ekdant-LLM", "Ekdant", "MSc thesis · PyTorch",
     "Does a parallel debate-sandbox layer help a language model reason? A controlled study on medical QA.",
     [("346", "tests"), ("66", "papers cited"), ("A/B", "controlled study")]),
    ("Raslila-LLM", "Raslila & Dhara", "New architectures · PyTorch",
     "A brain-inspired grid of transformer blocks, and a non-transformer LLM with constant memory.",
     [("1B", "largest model"), ("O(1)", "memory"), ("4×A100", "training")]),
]
TOOLS = ["Python", "PyTorch", "TypeScript", "Node.js", "FastAPI", "NumPy", "ONNX", "Hugging Face",
         "Ollama", "CUDA", "Jupyter", "Git"]


# ---------------------------------------------------------------- data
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


# ---------------------------------------------------------------- fonts and svg
_metrics = {}


def width(text, size, font=SANS):
    f = _metrics.setdefault(font, TTFont(str(FONTS / font)))
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in text if ord(c) in cmap) * size / f["head"].unitsPerEm


def face(font, family, text, weight):
    opts = subset.Options()
    opts.flavor, opts.layout_features, opts.name_IDs = "woff2", ["*"], []
    f = subset.load_font(str(FONTS / font), opts)
    s = subset.Subsetter(opts)
    s.populate(text=text + " ")
    s.subset(f)
    buf = io.BytesIO()
    subset.save_font(f, buf, opts)
    return (f"@font-face{{font-family:{family};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")


def esc(s):
    return html.escape(str(s))


def svg(h, body, label, style=""):
    text = html.unescape(re.sub(r"<[^>]+>", "", " ".join(re.findall(r"<text[^>]*>.*?</text>", body, flags=re.S))))
    mono = html.unescape(re.sub(r"<[^>]+>", "", " ".join(re.findall(r'<text[^>]*class="m[^"]*"[^>]*>.*?</text>', body, flags=re.S))))
    css = (face(SANS, "G", text, "300 700") + face(MONO, "M", mono or "0", "500")
           + "text{font-family:G,Helvetica,Arial,sans-serif} .m{font-family:M,Consolas,monospace;letter-spacing:.12em}"
           + style)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" '
            f'aria-label="{esc(label)}">\n<style>{css}</style>\n{body}\n</svg>\n')


def t(x, y, s, size, fill, weight=400, cls="", anchor="start", extra=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{c}{extra}>{s}</text>')


def rule(y, c, x1=0, x2=W):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{c["rule"]}"/>'


# ---------------------------------------------------------------- the waveform
def voice_bars(cy, max_h=72, gap=7):
    """Bars of a voice note: syllable bursts grouped into words, with pauses between them."""
    rnd = random.Random(23)
    words, x = [], 20
    while x < W - 40:
        n = rnd.randint(5, 16)
        words.append((x, n, rnd.uniform(.45, 1)))
        x += n * gap + rnd.randint(2, 5) * gap
    bars = []
    for x0, n, loud in words:
        for k in range(n):
            env = math.sin(math.pi * (k + .5) / n) ** .6 * loud
            h = max(4, max_h * env * rnd.uniform(.35, 1))
            bars.append((x0 + k * gap, h))
    return [f'<rect x="{x}" y="{cy - h / 2:.1f}" width="3" height="{h:.1f}" rx="1.5"/>' for x, h in bars if x < W - 3]


# ---------------------------------------------------------------- graphics
def hero(c, gh, today):
    H = 560
    project, _, release = RELEASES[0]
    d = (release - today).days
    rel = f"{d} days" if d > 1 else ("tomorrow" if d == 1 else ("today" if d == 0 else "out now"))
    stats = [("Repositories", gh["repos"]), ("Stars", sum(gh["stars"].values()) if gh["stars"] else "-"),
             ("Followers", gh["followers"]) if gh["followers"] else ("On GitHub since", gh["since"]),
             (f"{project} in", rel)]
    bars = "".join(voice_bars(412))
    statement = ["I build AI from scratch:", "new architectures,", "my own training pipelines,",
                 "small models that run", "anywhere."]
    body = [t(0, 30, f"{USER.upper()}", 13, c["mute"], cls="m"),
            t(W, 30, "AI / ML ENGINEER — HEILBRONN, DE", 13, c["mute"], cls="m", anchor="end"),
            rule(50, c),
            t(-6, 190, NAME[0], 150, c["fg"], 700, extra=' letter-spacing="-6"'),
            t(-6, 330, NAME[1] + f'<tspan fill="{c["accent"]}">.</tspan>', 150, c["fg"], 700, extra=' letter-spacing="-6"')]
    body += [t(W, 128 + i * 34, s, 25, c["mid"] if i < 4 else c["fg"], 400 if i < 4 else 600, anchor="end")
             for i, s in enumerate(statement)]
    body += [f'<defs><clipPath id="played"><rect class="play" x="-{W}" y="350" width="{W}" height="120"/></clipPath></defs>',
             f'<g fill="{c["rule"]}">{bars}</g>',
             f'<g fill="{c["accent"]}" clip-path="url(#played)">{bars}</g>',
             f'<line class="play" x1="0" y1="364" x2="0" y2="460" stroke="{c["fg"]}" stroke-width="1.5"/>',
             rule(476, c)]
    for i, (k, v) in enumerate(stats):
        x = i * 300
        body += [t(x, 506, k.upper(), 12, c["mute"], cls="m"),
                 t(x, 548, esc(v), 36, c["accent"] if i == 3 else c["fg"], 500)]
    style = (f".play{{animation:pl 9s linear infinite}} @keyframes pl{{from{{transform:translateX(0)}}to{{transform:translateX({W}px)}}}}")
    return svg(H, "\n".join(body), f"{NAME[0]} {NAME[1]}: AI / ML engineer. I build AI from scratch.", style)


def section(c, num, title, note):
    H = 92
    tw = width(title, 40, SANS) * 1.04
    body = [t(0, 60, f"{num:02d}", 14, c["accent"], cls="m"),
            t(48, 64, esc(title), 40, c["fg"], 700, extra=' letter-spacing="-1"'),
            f'<line x1="{48 + tw + 24:.0f}" y1="50" x2="{W}" y2="50" stroke="{c["rule"]}"/>',
            t(W, 82, esc(note.upper()), 12, c["mute"], cls="m", anchor="end")]
    return svg(H, "\n".join(body), title)


def countdown(c, today):
    H = 250
    project, start, release = RELEASES[0]
    d = (release - today).days
    total = (release - start).days
    done = max(0, min(total, (today - start).days))
    big = str(d) if d > 0 else ("Today" if d == 0 else "Out")
    unit = "days to go" if d > 1 else ("day to go" if d == 1 else ("release day" if d == 0 else "now"))
    body = [t(0, 36, "NEXT RELEASE", 12, c["mute"], cls="m"),
            t(-3, 104, project, 72, c["fg"], 700, extra=' letter-spacing="-2"'),
            t(0, 142, "Tiny speech-to-text and text-to-speech, trained from scratch on a laptop CPU.", 20, c["mid"]),
            t(W, 112, big, 112, c["accent"], 700, anchor="end", extra=' letter-spacing="-4"'),
            t(W, 142, unit.upper(), 12, c["mute"], cls="m", anchor="end")]
    step = W / total
    for i in range(total + 1):
        x = min(W - 1, i * step + .5)
        h, col = (22, c["fg"]) if i < done else ((40, c["accent"]) if i == done else (12, c["rule"]))
        cls = ' class="now"' if i == done else ""
        body.append(f'<rect{cls} x="{x - 1:.1f}" y="{210 - h}" width="2" height="{h}" fill="{col}"/>')
    body += [t(0, 238, f"{start.strftime('%d %b').upper()} — WORK STARTED", 11, c["mute"], cls="m"),
             t(W, 238, f"RELEASE — {release.strftime('%d %b %Y').upper()}", 11, c["accent"], cls="m", anchor="end")]
    style = ".now{animation:p 1.2s ease-in-out infinite} @keyframes p{50%{opacity:.25}}"
    return svg(H, "\n".join(body), f"{project}: {big} {unit}, release {release}", style)


def project_row(c, i, p, stars):
    repo, name, tag, desc, metrics = p
    H = 176
    lines = textwrap.wrap(desc, 58)[:2]
    star = f"  ·  {stars} STAR{'S' if stars != 1 else ''}" if stars else ""  # hide 0 and unknown
    body = [t(0, 40, f"{i:02d}", 13, c["accent"], cls="m"),
            t(46, 46, esc(name), 42, c["fg"], 700, extra=' letter-spacing="-1"'),
            t(46 + width(name, 42) - len(name) + 14, 46, "↗", 26, c["mute"]),
            t(48, 76, esc(tag.upper()) + esc(star), 11, c["mute"], cls="m")]
    body += [t(48, 112 + k * 28, esc(s), 19, c["mid"]) for k, s in enumerate(lines)]
    for k, (v, lbl) in enumerate(metrics):
        x = 700 + k * 172
        body += [t(x, 98, esc(v), 34, c["accent"] if k == 0 else c["fg"], 500),
                 t(x, 124, esc(lbl.upper()), 10, c["mute"], cls="m")]
    body.append(rule(H - 1, c))
    return svg(H, "\n".join(body), f"{name}: {desc}")


def toolkit(c):
    lines, cur, x = [[]], 0, 0
    for tool in TOOLS:
        w = width(tool, 24) * 1.03 + (34 if lines[-1] else 0)
        if x + w > W:
            lines.append([])
            x, w = 0, width(tool, 24) * 1.03
        lines[-1].append((x + (34 if lines[-1] else 0), tool))
        x += w
    parts = []
    for r, line in enumerate(lines):
        y = 40 + r * 46
        for k, (tx, tool) in enumerate(line):
            if k:
                parts.append(t(tx - 24, y, "/", 24, c["accent"]))
            parts.append(t(tx, y, esc(tool), 24, c["fg"], 500))
    return svg(20 + 46 * len(lines), "\n".join(parts), "Toolkit: " + ", ".join(TOOLS))


def main():
    args = sys.argv[1:]
    today = (dt.date.fromisoformat(args[args.index("--today") + 1]) if "--today" in args
             else dt.datetime.now(dt.timezone.utc).date())
    gh = github("--offline" in args)
    n = 0
    for theme, c in THEMES.items():
        files = {"hero": hero(c, gh, today), "countdown": countdown(c, today), "tools": toolkit(c),
                 "s-next": section(c, 1, "Next", "one tick per day"),
                 "s-work": section(c, 2, "Selected work", "designed, built and measured by me"),
                 "s-more": section(c, 3, "Earlier", "where it started"),
                 "s-tools": section(c, 4, "Toolkit", "what I build with")}
        for i, p in enumerate(PROJECTS, 1):
            files[f"p-{p[0].lower()}"] = project_row(c, i, p, gh["stars"].get(p[0]))
        (ASSETS / theme).mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            (ASSETS / theme / f"{name}.svg").write_text(text, encoding="utf-8")
            n += 1
    print(f"built {n} graphics for {today}")


if __name__ == "__main__":
    main()

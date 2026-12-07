"""Build the graphics of the profile README into assets/: hero card (coloured ASCII portrait), release
countdown, section titles, project cards, toolkit. Dark teal and gold, sampled from the profile picture.
Fonts (DM Serif Display, Space Grotesk, IBM Plex Mono; SIL OFL, see fonts/) are embedded and subset per
SVG, because GitHub images cannot load web fonts. Live numbers come from the GitHub API; run daily by
.github/workflows/refresh.yml.        python scripts/build.py [--today YYYY-MM-DD] [--offline]"""
import base64
import datetime as dt
import html
import io
import json
import logging
import os
import pathlib
import re
import sys
import textwrap
import urllib.request

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageEnhance, ImageOps

logging.getLogger("fontTools.subset").setLevel(logging.ERROR)  # 'FFTM/meta NOT subset' noise

USER = "N0t-Harshil"
NAME = ("Harshil", "Gorasiya")
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS, FONTS = ROOT / "assets", ROOT / "fonts"
SERIF, SANS, MONO = "DMSerifDisplay-Regular.ttf", "SpaceGrotesk.ttf", "IBMPlexMono-Medium.ttf"

# palette sampled from assets/avatar.jpg
INK, INK2 = "#0f1c23", "#15303a"      # hair, deep shadow
CREAM, CREAM2 = "#efe6d2", "#d4c7ae"  # background of the painting
TEAL, TURQ = "#296f7e", "#4fb3bf"     # turban, feathers
SAGE = "#9eb7ac"
GOLD = "#e3b453"                      # earrings

# releases with a fixed date: (project, work started, release)
RELEASES = [("BHOLE", dt.date(2026, 11, 22), dt.date(2026, 12, 23))]

PROJECTS = [  # (repo, title, tag, description, three metrics)
    ("Bhole", "BHOLE", "Speech AI · Python · PyTorch",
     "Tiny speech-to-text and text-to-speech models, designed and trained from scratch on a laptop CPU. "
     "No GPU, no cloud, no borrowed weights.",
     [("12.3%", "word error rate"), ("105×", "real time, CPU"), ("7.4M", "parameters")]),
    ("Ardan-CLI", "Ardan CLI", "Coding agent · TypeScript",
     "An autonomous coding agent for the terminal. It reads your code, edits files, runs the tests and "
     "keeps going until the task is done.",
     [("8.1 ms", "per agent step"), ("35", "built-in tools"), ("0", "dependencies")]),
    ("Local-Perplex", "Local Perplex", "Research assistant · Python",
     "A private, local-first research assistant. Searches the web and your own documents, ranks the "
     "evidence and writes cited answers.",
     [("17×", "better retrieval"), ("26", "LLM providers"), ("18 ms", "memory recall")]),
    ("Anvitha-RAG", "Anvitha", "Grounded RAG · Python",
     "Turns your documents into a vault of linked notes and answers only from it. Every answer cites "
     "the page, every sentence is checked.",
     [("page", "level citations"), ("every", "sentence verified"), ("local", "on Ollama")]),
    ("Ekdant-LLM", "Ekdant", "MSc thesis · PyTorch",
     "Does a parallel debate-sandbox layer help a language model reason? Tested on medical QA on top of "
     "SmolLM2-135M, against the plain backbone.",
     [("346", "tests"), ("66", "papers cited"), ("A/B", "controlled study")]),
    ("Raslila-LLM", "Raslila & Dhara", "New architectures · PyTorch",
     "Raslila: a brain-inspired 3D grid of transformer blocks. Dhara: a non-transformer LLM with constant "
     "memory in sequence length.",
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


def _text_of(body, pattern):
    return html.unescape(re.sub(r"<[^>]+>", "", " ".join(re.findall(pattern, body, flags=re.S))))


def svg(w, h, body, label, style=""):
    serif = _text_of(body, r'<text[^>]*class="s[ "][^>]*>.*?</text>')
    mono = _text_of(body, r'<text[^>]*class="m[ "][^>]*>.*?</text>')
    sans = _text_of(body, r'<text(?![^>]*class="[sm][ "])[^>]*>.*?</text>')
    css = "".join(face(f, fam, txt, wt) for f, fam, txt, wt in
                  [(SERIF, "S", serif, "400"), (SANS, "G", sans, "300 700"), (MONO, "M", mono, "500")] if txt.strip())
    css += ("text{font-family:G,Helvetica,Arial,sans-serif} .s{font-family:S,Georgia,serif} "
            ".m{font-family:M,Consolas,monospace;letter-spacing:.14em}" + style)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(label)}">\n<style>{css}</style>\n{body}\n</svg>\n')


def t(x, y, s, size, fill, weight=400, cls="", anchor="start", extra=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{c}{extra}>{s}</text>')


def card(w, h, r=22):
    return (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK}"/>'
            f'<stop offset="1" stop-color="{INK2}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#bg)"/>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="{GOLD}" stroke-opacity=".35"/>')


# ---------------------------------------------------------------- hero card
def ascii_portrait(x0, y0, cols=86, rows=56, lh=6.95):
    """ASCII of the avatar: brightness picks the character, the painting itself gives the colour."""
    img = Image.open(ASSETS / "avatar.jpg").convert("RGB").crop((70, 52, 362, 344))  # face, without the watermark
    img = ImageOps.autocontrast(img, cutoff=1).resize((cols, rows), Image.LANCZOS)
    gray = img.convert("L").load()
    col = ImageEnhance.Brightness(ImageEnhance.Color(img).enhance(1.3)).enhance(1.15).quantize(40).convert("RGB").load()
    ramp = " .:-=+*#%@"
    lines = []
    for y in range(rows):
        runs = []
        for x in range(cols):
            ch, c = ramp[gray[x, y] * (len(ramp) - 1) // 255], "#%02x%02x%02x" % col[x, y]
            if runs and (runs[-1][1] == c or ch == " "):
                runs[-1][0] += ch
            else:
                runs.append([ch, c])
        lines.append(f'<text x="{x0}" y="{y0 + y * lh:.1f}" class="m art">'
                     + "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in runs) + "</text>")
    return "".join(lines)


def hero(gh, today):
    W, H = 1200, 540
    cx, cy, r = 930, 236, 182
    project, _, release = RELEASES[0]
    d = (release - today).days
    rel = f"{d} days" if d > 1 else ("tomorrow" if d == 1 else ("today" if d == 0 else "out now"))
    stats = [("REPOSITORIES", gh["repos"]), ("STARS", sum(gh["stars"].values()) if gh["stars"] else "-"),
             ("FOLLOWERS", gh["followers"]) if gh["followers"] else ("ON GITHUB SINCE", gh["since"]),
             (f"{project} RELEASE", rel)]

    def extruded(s, x, y):
        layers = "".join(t(x + i, y + i, s, 100, TEAL, cls="s", extra=f' opacity="{.35 + i * .08:.2f}"')
                         for i in range(7, 0, -1))
        return layers + t(x, y, s, 100, "url(#gold)", cls="s")

    body = [card(W, H),
            f'''<defs>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4d6"/><stop offset=".55" stop-color="{CREAM}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
  <radialGradient id="halo"><stop offset=".6" stop-color="{TURQ}" stop-opacity=".18"/><stop offset="1" stop-color="{TURQ}" stop-opacity="0"/></radialGradient>
  <clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
  <linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TURQ}" stop-opacity="0"/><stop offset=".5" stop-color="{TURQ}" stop-opacity=".22"/><stop offset="1" stop-color="{TURQ}" stop-opacity="0"/></linearGradient>
</defs>''',
            t(70, 70, f'@{USER.upper()}<tspan fill="{GOLD}">  ·  </tspan>BUILDING AI FROM SCRATCH', 13, SAGE, cls="m"),
            t(70, 126, f'HELLO, WORLD. I\'M<tspan class="cur" fill="{GOLD}"> _</tspan>', 13, TURQ, cls="m"),
            extruded(NAME[0], 66, 214), extruded(NAME[1], 66, 306),
            t(70, 360, "AI / ML engineer · new architectures, small fast models", 22, CREAM, 500),
            t(70, 392, "MSC STUDENT · HEILBRONN, GERMANY", 13, SAGE, cls="m"),
            f'<circle cx="{cx}" cy="{cy}" r="{r + 30}" fill="url(#halo)"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/>',
            f'<g clip-path="url(#disc)">{ascii_portrait(cx - 198, cy - 192)}'
            f'<rect class="scan" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="70" fill="url(#sweep)"/></g>',
            f'<circle cx="{cx}" cy="{cy}" r="{r + 1}" fill="none" stroke="{GOLD}" stroke-width="2" opacity=".85"/>',
            f'<circle class="spin" cx="{cx}" cy="{cy}" r="{r + 13}" fill="none" stroke="{TURQ}" stroke-width="1.5" '
            f'stroke-dasharray="3 9" opacity=".7" style="transform-origin:{cx}px {cy}px"/>',
            f'<line x1="70" y1="432" x2="{W - 70}" y2="432" stroke="{GOLD}" stroke-opacity=".25"/>']
    for i, (k, v) in enumerate(stats):
        x = 70 + i * 275
        body += [t(x, 466, k, 12, SAGE, cls="m"), t(x, 508, esc(v), 36, GOLD if i == 3 else CREAM, 600)]
        if i:
            body.append(f'<rect x="{x - 28}" y="452" width="1" height="58" fill="{GOLD}" opacity=".3"/>')
    style = (".art{font-size:7.7px;white-space:pre;letter-spacing:0;font-weight:500}"
             ".cur{animation:b 1.1s steps(1) infinite} @keyframes b{50%{opacity:0}}"
             f".scan{{animation:sc 5s linear infinite}} @keyframes sc{{from{{transform:translateY(-80px)}}to{{transform:translateY({2 * r + 10}px)}}}}"
             ".spin{animation:sp 40s linear infinite} @keyframes sp{to{transform:rotate(360deg)}}")
    return svg(W, H, "\n".join(body), f"{NAME[0]} {NAME[1]}: AI / ML engineer, building AI from scratch", style)


# ---------------------------------------------------------------- countdown
def countdown(today):
    W, H = 1200, 240
    project, start, release = RELEASES[0]
    d = (release - today).days
    frac = min(1.0, max(0.0, (today - start).days / (release - start).days))
    big = str(d) if d > 0 else ("Today" if d == 0 else "Out")
    unit = "DAYS TO GO" if d > 1 else ("DAY TO GO" if d == 1 else ("RELEASE DAY" if d == 0 else "NOW"))
    bar = 640
    body = [card(W, H),
            f'''<defs><linearGradient id="fill" x1="0" x2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="barclip"><rect x="70" y="170" width="{bar * frac:.0f}" height="10" rx="5"/></clipPath></defs>''',
            t(70, 62, "COMING SOON", 13, TURQ, cls="m"),
            t(68, 118, project, 54, CREAM, cls="s"),
            t(68 + width(project, 54, SERIF) + 16, 118, "full release", 24, SAGE, cls="s"),
            t(70, 152, f"Tiny speech-to-text + text-to-speech  ·  {release.day} {release.strftime('%B %Y')}", 17, SAGE),
            f'<rect x="70" y="170" width="{bar}" height="10" rx="5" fill="{CREAM}" opacity=".12"/>',
            f'<rect x="70" y="170" width="{bar * frac:.0f}" height="10" rx="5" fill="url(#fill)"/>',
            f'<g clip-path="url(#barclip)"><rect class="sh" x="-60" y="170" width="60" height="10" fill="url(#shine)"/></g>',
            t(70, 208, f"{int(frac * 100)}% OF THE WAY  ·  STT DONE  ·  TTS TRAINING", 12, SAGE, cls="m"),
            t(W - 80, 140, big, 120, GOLD, cls="s glow", anchor="end"),
            t(W - 82, 178, unit, 14, CREAM, cls="m", anchor="end")]
    style = (f".sh{{animation:sh 3s ease-in-out infinite}} @keyframes sh{{to{{transform:translateX({bar + 120}px)}}}}"
             ".glow{animation:g 3s ease-in-out infinite} @keyframes g{50%{opacity:.75}}")
    return svg(W, H, "\n".join(body), f"{project} full release on {release}: {big} {unit.lower()}", style)


# ---------------------------------------------------------------- section titles
def title(text, sub):
    W, H = 1200, 84
    tw = width(text, 34, SERIF)
    body = [t(2, 44, esc(text), 34, TURQ, cls="s"),
            t(2, 72, esc(sub.upper()), 12, SAGE, cls="m"),
            f'<line x1="{tw + 28:.0f}" y1="33" x2="{W - 40}" y2="33" stroke="{GOLD}" stroke-opacity=".5"/>',
            f'<circle cx="{W - 30}" cy="33" r="6" fill="{GOLD}"/><circle cx="{W - 30}" cy="33" r="2.5" fill="{TEAL}"/>']
    return svg(W, H, "\n".join(body), text)


# ---------------------------------------------------------------- project cards
def project_card(p, stars):
    repo, name, tag, desc, metrics = p
    W, H = 600, 330
    lines = textwrap.wrap(desc, 60)[:3]
    body = [card(W, H, 18), f'<rect x="32" y="0" width="80" height="4" rx="2" fill="{GOLD}"/>',
            t(32, 68, esc(name), 36, CREAM, cls="s"),
            t(34, 96, esc(tag.upper()), 11, TURQ, cls="m")]
    if stars:
        body.append(t(W - 32, 64, f"★ {stars}", 15, GOLD, cls="m", anchor="end"))
    body += [t(32, 136 + k * 25, esc(s), 17, CREAM2) for k, s in enumerate(lines)]
    for k, (v, lbl) in enumerate(metrics):
        x = 32 + k * 184
        body += [f'<rect x="{x}" y="226" width="168" height="76" rx="12" fill="{CREAM}" fill-opacity=".05" stroke="{TEAL}" stroke-opacity=".8"/>',
                 t(x + 16, 262, esc(v), 26, GOLD if k == 0 else CREAM, 600),
                 t(x + 16, 286, esc(lbl.upper()), 10, SAGE, cls="m")]
    return svg(W, H, "\n".join(body), f"{name}: {desc}")


def toolkit():
    W, x, rows = 1200, 34, [[]]
    for tool in TOOLS:
        w = width(tool, 18) * 1.04 + 52
        if x + w > W - 34:
            x = 34
            rows.append([])
        rows[-1].append((x, w, tool))
        x += w + 12
    H = 40 + 58 * len(rows)
    body = [card(W, H, 18)]
    for r, row in enumerate(rows):
        yy = 28 + r * 58
        for x, w, tool in row:
            body += [f'<rect x="{x:.0f}" y="{yy}" width="{w:.0f}" height="42" rx="21" fill="{CREAM}" fill-opacity=".05" stroke="{TEAL}" stroke-opacity=".8"/>',
                     f'<circle cx="{x + 22:.0f}" cy="{yy + 21}" r="4" fill="{GOLD}"/>',
                     t(x + 36, yy + 27, esc(tool), 18, CREAM, 500)]
    return svg(W, H, "\n".join(body), "Toolkit: " + ", ".join(TOOLS))


def main():
    args = sys.argv[1:]
    today = (dt.date.fromisoformat(args[args.index("--today") + 1]) if "--today" in args
             else dt.datetime.now(dt.timezone.utc).date())
    gh = github("--offline" in args)
    files = {"card.svg": hero(gh, today), "countdown.svg": countdown(today), "toolkit.svg": toolkit(),
             "t-soon.svg": title("Coming soon", "release countdown · updates every day"),
             "t-work.svg": title("Featured work", "designed, built and measured by me"),
             "t-tools.svg": title("Tools I use", "what I build with")}
    for p in PROJECTS:
        files[f"cards/{p[0].lower()}.svg"] = project_card(p, gh["stars"].get(p[0]))
    for name, text in files.items():
        (ASSETS / name).parent.mkdir(parents=True, exist_ok=True)
        (ASSETS / name).write_text(text, encoding="utf-8")
    print(f"built {len(files)} graphics for {today}")


if __name__ == "__main__":
    main()

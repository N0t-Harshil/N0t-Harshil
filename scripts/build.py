"""Build the profile card (assets/card.svg) and refresh the release countdowns in README.md.
Live numbers come from the GitHub API; run daily by .github/workflows/refresh.yml.
    python scripts/build.py [--today YYYY-MM-DD] [--offline]"""
import datetime as dt
import html
import json
import os
import pathlib
import re
import sys
import urllib.request

from PIL import Image, ImageEnhance, ImageOps

USER = "N0t-Harshil"
NAME = ("Harshil", "Gorasiya")
ROOT = pathlib.Path(__file__).resolve().parent.parent
# project releases with a fixed date: (marker id, project, date)
RELEASES = [("bhole", "BHOLE", dt.date(2026, 12, 23))]
RAMP = "x*o#%&@"  # dark -> bright; all dense, so the colour carries the picture


def api(path):
    req = urllib.request.Request(f"https://api.github.com/{path}", headers={"User-Agent": "profile-card"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    return json.load(urllib.request.urlopen(req, timeout=30))


def stats(offline):
    if offline:
        return {"repos": 15, "stars": 5, "followers": 0, "since": 2026}
    u = api(f"users/{USER}")
    repos = api(f"users/{USER}/repos?per_page=100")
    return {"repos": u["public_repos"], "stars": sum(r["stargazers_count"] for r in repos if not r["fork"]),
            "followers": u["followers"], "since": int(u["created_at"][:4])}


def ascii_art(cols=58, rows=36):
    """Rows of (char, colour) runs: the character from brightness, the colour from the avatar itself."""
    img = Image.open(ROOT / "assets" / "avatar.jpg").convert("RGB").crop((85, 95, 315, 375))  # face, no watermark
    img = ImageOps.autocontrast(img, cutoff=1).resize((cols, rows), Image.LANCZOS)
    img = ImageEnhance.Brightness(ImageEnhance.Color(img).enhance(1.3)).enhance(1.15)  # pop on the dark card
    img = img.quantize(48).convert("RGB")  # few colours -> long runs -> small SVG
    px, gray = img.load(), img.convert("L").load()
    out = []
    for y in range(rows):
        runs = []
        for x in range(cols):
            ch = RAMP[gray[x, y] * (len(RAMP) - 1) // 255]
            col = "#%02x%02x%02x" % px[x, y]
            if runs and runs[-1][1] == col:
                runs[-1][0] += ch
            else:
                runs.append([ch, col])
        out.append(runs)
    return out


def days_left(date, today):
    return (date - today).days


def countdown_text(project, date, today):
    d = days_left(date, today)
    when = date.strftime("%d %B %Y").lstrip("0")
    if d > 1:
        return f"{d}%20days", f"**{project}** full release in **{d} days**, on {when}."
    if d == 1:
        return "tomorrow", f"**{project}** full release **tomorrow**, {when}."
    if d == 0:
        return "today", f"**{project}** is released **today**."
    return "out%20now", f"**{project}** is out, released {when}."


def card(s, today):
    W, H = 1200, 520
    AX, AY = 746, 40
    art = ascii_art()
    rid, project, date = RELEASES[0]
    d = days_left(date, today)
    release = f"{d} DAYS" if d > 1 else ("TOMORROW" if d == 1 else ("TODAY" if d == 0 else "OUT NOW"))
    cells = [("REPOSITORIES", s["repos"]), ("STARS", s["stars"]), ("FOLLOWERS", s["followers"]) if s["followers"] else ("ON GITHUB SINCE", s["since"]),
             (f"{project} RELEASE", release)]

    def extruded(text, x, y, size, delay):
        layers = "".join(f'<text x="{x + i}" y="{y + i}" fill="#1d3a6b">{text}</text>' for i in range(6, 0, -1))
        return (f'<g class="in" style="animation-delay:{delay}s" font-size="{size}" font-weight="700">{layers}'
                f'<text x="{x}" y="{y}" fill="url(#ink)">{text}</text></g>')

    art_svg = "".join(f'<text x="{AX}" y="{AY + i * 10.4:.1f}" class="art">'
                      + "".join(f'<tspan fill="{c}">{html.escape(t)}</tspan>' for t, c in row) + "</text>"
                      for i, row in enumerate(art))
    stat_svg = ""
    for i, (label, value) in enumerate(cells):
        x = 70 + i * 270
        stat_svg += (f'<g>'
                     f'<text x="{x}" y="440" class="lbl">{label}</text>'
                     f'<text x="{x}" y="478" class="num">{value}</text></g>')
        if i:
            stat_svg += f'<circle cx="{x - 30}" cy="434" r="2.5" fill="#3b82f6"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{NAME[0]} {NAME[1]}: GitHub profile card">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1220"/><stop offset="1" stop-color="#0d1b33"/></linearGradient>
  <linearGradient id="ink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8fafc"/><stop offset="1" stop-color="#93c5fd"/></linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#1e40af" stop-opacity=".45"/><stop offset="1" stop-color="#1e40af" stop-opacity="0"/></radialGradient>
  <clipPath id="round"><circle cx="920" cy="215" r="178"/></clipPath>
</defs>
<style>
  text {{ font-family: "JetBrains Mono", "Cascadia Code", Consolas, "Courier New", monospace; }}
  .tiny {{ font-size: 13px; letter-spacing: 4px; fill: #64748b; }}
  .sub {{ font-size: 19px; fill: #cbd5e1; }}
  .mut {{ font-size: 15px; fill: #64748b; }}
  .lbl {{ font-size: 12px; letter-spacing: 3px; fill: #64748b; }}
  .num {{ font-size: 30px; font-weight: 700; fill: #e2e8f0; }}
  .art {{ font-size: 10.6px; font-weight: 700; white-space: pre; }}
  .in {{ opacity: 0; animation: up .7s ease-out forwards; }}
  .cur {{ animation: blink 1.1s steps(1) infinite; }}
  .scan {{ animation: scan 4s linear infinite; }}
  @keyframes up {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @keyframes scan {{ from {{ transform: translateY(-200px); }} to {{ transform: translateY(420px); }} }}
</style>
<rect width="{W}" height="{H}" rx="22" fill="url(#bg)"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="#1e293b"/>
<text x="70" y="68" class="tiny">@{USER.upper()} / BUILDING AI FROM SCRATCH</text>
<text x="70" y="128" class="tiny in" style="animation-delay:.1s">HELLO, WORLD. I'M<tspan class="cur" fill="#3b82f6"> _</tspan></text>
{extruded(NAME[0], 66, 210, 84, .25)}
{extruded(NAME[1], 66, 298, 84, .45)}
<text x="70" y="346" class="sub in" style="animation-delay:.7s">AI / ML Engineer · Python · PyTorch · TypeScript</text>
<text x="70" y="374" class="mut in" style="animation-delay:.8s">MSc student · Heilbronn, Germany</text>
<circle cx="920" cy="215" r="200" fill="url(#glow)"/>
<g clip-path="url(#round)">
  {art_svg}
  <rect class="scan" x="730" y="0" width="380" height="3" fill="#7dd3fc" opacity=".25"/>
</g>
<circle cx="920" cy="215" r="180" fill="none" stroke="#1e3a8a" stroke-dasharray="2 6"/>
<line x1="70" y1="402" x2="1130" y2="402" stroke="#1e293b"/>
{stat_svg}
<text x="1130" y="500" class="mut" text-anchor="end" font-size="11">updated {today.isoformat()}</text>
</svg>
'''


def refresh_readme(today):
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    for rid, project, date in RELEASES:
        badge, line = countdown_text(project, date, today)
        new = (f"<!-- {rid}:start -->\n![{project} release](https://img.shields.io/badge/{project}%20release-{badge}"
               f"-C8FF2E?style=for-the-badge&labelColor=0B0B0B)\n\n{line}\n<!-- {rid}:end -->")
        text, n = re.subn(rf"<!-- {rid}:start -->.*?<!-- {rid}:end -->", lambda _: new, text, flags=re.S)
        assert n == 1, f"README.md needs exactly one {rid} countdown block"
    readme.write_text(text, encoding="utf-8")


def main():
    args = sys.argv[1:]
    today = dt.date.fromisoformat(args[args.index("--today") + 1]) if "--today" in args else dt.datetime.now(dt.timezone.utc).date()
    (ROOT / "assets" / "card.svg").write_text(card(stats("--offline" in args), today), encoding="utf-8")
    refresh_readme(today)
    print("card + countdowns updated for", today)


if __name__ == "__main__":
    main()

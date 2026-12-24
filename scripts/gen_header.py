"""Generate assets/header.svg and assets/footer.svg.

Header: aurora ribbons, twinkling stars, a perspective grid floor rushing toward
the viewer, a shimmering title, domains fading in one by one and rotating taglines.
Edit the constants below, then run:  python scripts/gen_header.py
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

TITLE = "Senior Software Engineer"
DOMAINS = [("Full Stack", "#3fb950"), ("AI Engineering", "#bc8cff"),
           ("DevOps & Cloud", "#ff9f43"), ("Cybersecurity", "#ff6b9d")]
TAGLINES = ["Full-stack apps, end to end",
            "Production AI: LLMs, RAG, agents",
            "Cloud-native DevOps & infrastructure as code",
            "Security-first engineering"]
W, H = 960, 330
CX = W / 2
HORIZON = 232
FONT = '"Segoe UI","Helvetica Neue",Helvetica,Arial,sans-serif'
MONO = 'Consolas,"SF Mono",Menlo,monospace'

COMMON_DEFS = '''
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070a14"/><stop offset=".55" stop-color="#0e1224"/><stop offset="1" stop-color="#1b1236"/></linearGradient>
  <linearGradient id="aur1" x1="0" x2="1"><stop offset="0" stop-color="#58a6ff"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#ff6b9d"/></linearGradient>
  <linearGradient id="aur2" x1="0" x2="1"><stop offset="0" stop-color="#3fb950"/><stop offset=".5" stop-color="#58a6ff"/><stop offset="1" stop-color="#bc8cff"/></linearGradient>'''


def wave(y, amp, period, width, sw, grad, op, dur, reverse=False):
    pts = [f"{x} {y + amp * math.sin(2 * math.pi * x / period):.1f}" for x in range(-period, 2 * W + period + 1, 12)]
    d = "M" + " L".join(pts)
    vals = f"0 0;{period} 0" if reverse else f"0 0;-{period} 0"
    return (f'<path d="{d}" fill="none" stroke="url(#{grad})" stroke-width="{sw}" stroke-linecap="round" opacity="{op}">'
            f'<animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" '
            f'repeatCount="indefinite"/></path>')


def stars(n, ymax, seed=1):
    out = []
    for i in range(n):
        x, y = W * ((i * 0.6180339 + seed * 0.37) % 1), 8 + (ymax - 8) * ((i * 0.7548776 + seed * 0.11) % 1)
        r = 0.5 + (i % 4) * 0.35
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.2f}" fill="#fff" opacity=".6">'
                   f'<animate attributeName="opacity" values=".1;.9;.1" dur="{2.5 + i % 5}s" begin="-{i % 7}s" '
                   f'repeatCount="indefinite"/></circle>')
    return "".join(out)


def grid_floor():
    F = H - HORIZON        # depth z=1 lands on the bottom edge
    dz, n, period = 0.55, 14, 1.6
    lines = []
    for k in range(n):
        z0 = 0.6 + k * dz
        ys, ops = [], []
        for s in range(13):
            z = z0 - dz * s / 12
            y = HORIZON + F / max(z, 0.05)
            ys.append(f"{y:.1f}")
            ops.append(f"{min(1, 1.6 / z):.2f}")
        anim = lambda attr, vals: (f'<animate attributeName="{attr}" values="{";".join(vals)}" dur="{period}s" '
                                   f'repeatCount="indefinite"/>')
        lines.append(f'<line x1="0" x2="{W}" y1="{ys[0]}" y2="{ys[0]}">{anim("y1", ys)}{anim("y2", ys)}</line>')
    verticals = "".join(f'<line x1="{CX + i * 6:.1f}" y1="{HORIZON}" x2="{CX + i * 110:.1f}" y2="{H}"/>'
                        for i in range(-16, 17))
    return f'''
<g clip-path="url(#floorClip)" mask="url(#floorFade)" stroke="url(#gridCol)" stroke-width="1.2">
  {verticals}{"".join(lines)}
</g>
<ellipse cx="{CX}" cy="{HORIZON}" rx="520" ry="26" fill="url(#horizonGlow)"><animate attributeName="opacity" values=".7;1;.7" dur="4s" repeatCount="indefinite"/></ellipse>
<line x1="0" x2="{W}" y1="{HORIZON}" y2="{HORIZON}" stroke="url(#horizonLine)" stroke-width="1.5"/>'''


def domains_line(y):
    parts = []
    for i, (name, col) in enumerate(DOMAINS):
        if i:
            parts.append(f'<tspan fill="#6e7681" dx="14">◆</tspan>')
        parts.append(f'<tspan fill="{col}" dx="{14 if i else 0}" fill-opacity="0">{escape(name)}'
                     f'<animate attributeName="fill-opacity" values="0;1" begin="{0.9 + i * 0.35:.2f}s" dur=".6s" fill="freeze"/></tspan>')
    return f'<text x="{CX}" y="{y}" class="dom">{"".join(parts)}</text>'


def taglines(y):
    slot, fade = 3.2, 0.45
    cycle = slot * len(TAGLINES)
    out = []
    for i, line in enumerate(TAGLINES):
        t0 = i * slot
        pts = {0.0: (0, 10), t0: (0, 10), t0 + fade: (1, 0), t0 + slot - fade: (1, 0),
               t0 + slot: (0, -10), cycle: (0, 10) if i < len(TAGLINES) - 1 else (0, -10)}
        keys = sorted(pts)
        kt = ";".join(f"{k / cycle:.4f}" for k in keys)
        op = ";".join(str(pts[k][0]) for k in keys)
        ty = ";".join(f"0 {pts[k][1]}" for k in keys)
        common = f'keyTimes="{kt}" dur="{cycle}s" begin="1.8s" repeatCount="indefinite"'
        out.append(f'<g opacity="0"><animate attributeName="opacity" values="{op}" {common}/>'
                   f'<animateTransform attributeName="transform" type="translate" values="{ty}" {common}/>'
                   f'<text x="{CX}" y="{y}" class="tag"><tspan fill="#bc8cff">❯ </tspan>{escape(line)}</text></g>')
    return "".join(out)


def shooting_star(delay, x0, y0):
    return (f'<line x1="0" y1="0" x2="-70" y2="-22" stroke="url(#meteor)" stroke-width="1.6" stroke-linecap="round" opacity="0">'
            f'<animateTransform attributeName="transform" type="translate" values="{x0} {y0};{x0 + 260} {y0 + 82}" '
            f'keyTimes="0;1" dur="9s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1"/>'
            f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.04;.1;1" dur="9s" begin="{delay}s" '
            f'repeatCount="indefinite"/></line>')


def header():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{COMMON_DEFS}
  <linearGradient id="gridCol" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0"><stop offset="0" stop-color="#58a6ff"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#ff6b9d"/></linearGradient>
  <linearGradient id="fadeGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>
  <mask id="floorFade"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#fadeGrad)"/></mask>
  <clipPath id="floorClip"><rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" rx="18"/></clipPath>
  <radialGradient id="horizonGlow"><stop offset="0" stop-color="#bc8cff" stop-opacity=".55"/><stop offset="1" stop-color="#bc8cff" stop-opacity="0"/></radialGradient>
  <linearGradient id="horizonLine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0"><stop offset="0" stop-color="#bc8cff" stop-opacity="0"/><stop offset=".5" stop-color="#e2d4ff"/><stop offset="1" stop-color="#bc8cff" stop-opacity="0"/></linearGradient>
  <radialGradient id="neb"><stop offset="0" stop-color="#7c5cff" stop-opacity=".35"/><stop offset="1" stop-color="#7c5cff" stop-opacity="0"/></radialGradient>
  <linearGradient id="meteor" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <linearGradient id="titleGrad" gradientUnits="userSpaceOnUse" x1="{CX - 330}" y1="0" x2="{CX + 330}" y2="0" spreadMethod="reflect">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="#d9c8ff"/><stop offset=".55" stop-color="#8ab4ff"/><stop offset=".75" stop-color="#ffb3d1"/><stop offset="1" stop-color="#ffffff"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="0 0;660 0" dur="7s" repeatCount="indefinite"/>
  </linearGradient>
  <filter id="titleGlow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/><feColorMatrix in="b" values="0 0 0 0 .55  0 0 0 0 .45  0 0 0 0 1  0 0 0 .7 0"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>
  .title{{font-family:{FONT};font-size:50px;font-weight:800;text-anchor:middle;letter-spacing:.5px}}
  .dom{{font-family:{FONT};font-size:17px;font-weight:600;text-anchor:middle;letter-spacing:.3px}}
  .tag{{font-family:{MONO};font-size:16px;text-anchor:middle;fill:#c9d1d9}}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<ellipse cx="{CX}" cy="{HORIZON - 30}" rx="420" ry="150" fill="url(#neb)"><animate attributeName="opacity" values=".7;1;.7" dur="8s" repeatCount="indefinite"/></ellipse>
{stars(70, HORIZON - 10)}
{wave(58, 16, 480, 2, 34, "aur1", .13, 16)}
{wave(70, 10, 320, 2, 1.6, "aur1", .55, 16)}
{wave(205, 12, 480, 2, 26, "aur2", .10, 20, reverse=True)}
{wave(198, 8, 240, 2, 1.3, "aur2", .45, 20, reverse=True)}
{shooting_star(2, 80, 20)}{shooting_star(6.5, 560, 10)}
{grid_floor()}
<g opacity="0">
  <animate attributeName="opacity" values="0;1" begin=".2s" dur="1s" fill="freeze"/>
  <animateTransform attributeName="transform" type="translate" values="0 14;0 0" begin=".2s" dur="1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/>
  <text x="{CX}" y="118" class="title" fill="url(#titleGrad)" filter="url(#titleGlow)">{escape(TITLE)}</text>
</g>
{domains_line(160)}
{taglines(201)}
</g>
</svg>
'''


def footer():
    h = 110
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
<defs>{COMMON_DEFS}
  <clipPath id="card"><rect width="{W}" height="{h}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{h}" fill="url(#bg)"/>
{stars(30, h - 6, seed=1.7)}
{wave(44, 12, 480, 2, 28, "aur1", .14, 16)}
{wave(52, 8, 320, 2, 1.5, "aur1", .55, 16)}
{wave(70, 9, 240, 2, 1.2, "aur2", .45, 20, reverse=True)}
</g>
</svg>
'''


if __name__ == "__main__":
    assets = Path(__file__).resolve().parent.parent / "assets"
    for name, svg in (("header.svg", header()), ("footer.svg", footer())):
        (assets / name).write_text(svg, encoding="utf-8")
        print(f"wrote {assets / name} ({(assets / name).stat().st_size // 1024} KB)")

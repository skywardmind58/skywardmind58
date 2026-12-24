"""Generate assets/skills-orbit.svg: a 3D "tech universe".

One tilted orbit per domain, brand-logo chips with depth (scale, blur, fade),
a rotating wireframe globe core, comets, energy flowing along the rings and a
slowly turning starfield. Pure SVG + SMIL: GitHub renders it in a README.

Edit RINGS, then run:  python scripts/gen_orbit.py
Each skill: (label, simple-icons slug or None, brand colour).
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

from icons import get_icons

RINGS = [
    {"name": "Languages", "color": "#58a6ff", "radius": 125, "dur": 26, "skills": [
        ("Python", "python", "#3776AB"), ("TypeScript", "typescript", "#3178C6"),
        ("Go", "go", "#00ADD8"), ("Rust", "rust", "#DEA584"),
        ("Java", "openjdk", "#E76F00"), ("C#", "dotnet", "#9B7BFF"),
        ("C++", "cplusplus", "#4F9FDB"),
    ]},
    {"name": "Full Stack", "color": "#3fb950", "radius": 195, "dur": 34, "skills": [
        ("React", "react", "#61DAFB"), ("Next.js", "nextdotjs", "#FFFFFF"),
        ("Node.js", "nodedotjs", "#5FA04E"), ("FastAPI", "fastapi", "#009688"),
        ("GraphQL", "graphql", "#E10098"), ("PostgreSQL", "postgresql", "#6B9BD8"),
        ("Redis", "redis", "#FF4438"),
    ]},
    {"name": "AI Engineering", "color": "#bc8cff", "radius": 262, "dur": 42, "skills": [
        ("PyTorch", "pytorch", "#EE4C2C"), ("TensorFlow", "tensorflow", "#FF6F00"),
        ("Hugging Face", "huggingface", "#FFD21E"), ("LangChain", "langchain", "#7FC8A9"),
        ("OpenAI", "openai", "#FFFFFF"), ("scikit-learn", "scikitlearn", "#F7931E"),
        ("Ollama", "ollama", "#FFFFFF"),
    ]},
    {"name": "DevOps & Cloud", "color": "#ff9f43", "radius": 328, "dur": 50, "skills": [
        ("Docker", "docker", "#2496ED"), ("Kubernetes", "kubernetes", "#326CE5"),
        ("Terraform", "terraform", "#844FBA"), ("AWS", "amazonwebservices", "#FF9900"),
        ("GitHub Actions", "githubactions", "#2088FF"), ("Ansible", "ansible", "#FF5A5A"),
        ("Prometheus", "prometheus", "#E6522C"), ("Grafana", "grafana", "#F46800"),
    ]},
    {"name": "Cybersecurity", "color": "#ff6b9d", "radius": 392, "dur": 58, "skills": [
        ("Kali Linux", "kalilinux", "#557C94"), ("Burp Suite", "burpsuite", "#FF6633"),
        ("OWASP", "owasp", "#FFFFFF"), ("Metasploit", "metasploit", "#2596CD"),
        ("Wireshark", "wireshark", "#1679A7"), ("Vault", "vault", "#FFD814"),
        ("Snyk", "snyk", "#8C89E8"),
    ]},
]
TITLE = "TECH UNIVERSE"
W, H = 960, 630
CX, CY = W / 2, 312
TILT = 54          # degrees; 90 = edge-on
STEPS = 60         # keyframes per orbit
R_MAX = max(r["radius"] for r in RINGS)


def project(r, spin_deg, a):
    t, s = math.radians(TILT), math.radians(spin_deg)
    x, y, z = r * math.cos(a), r * math.sin(a) * math.cos(t), r * math.sin(a) * math.sin(t)
    return (CX + x * math.cos(s) - y * math.sin(s), CY + x * math.sin(s) + y * math.cos(s), z / R_MAX)


def ring_spin(i):
    return (-7, 6, -4, 5, -3)[i % 5]


def chip_def(cid, label, path_d, brand, ring_color):
    w = 7.0 * len(label) + (46 if path_d else 28)
    out = [f'<g id="{cid}">',
           f'<rect x="{-w/2:.1f}" y="-15" width="{w:.1f}" height="30" rx="15" fill="#0b0f19" fill-opacity=".9" '
           f'stroke="{ring_color}" stroke-opacity=".8" stroke-width="1.3"/>',
           f'<rect x="{-w/2+5:.1f}" y="-13" width="{w-10:.1f}" height="11" rx="5.5" fill="#fff" opacity=".07"/>']
    tx = -w / 2 + 14
    if path_d:
        out.append(f'<path transform="translate({tx:.1f},-8) scale(.667)" d="{path_d}" fill="{brand}"/>')
        tx += 23
    out.append(f'<text x="{tx:.1f}" y="4.3">{escape(label)}</text></g>')
    return "".join(out)


def tracked(ring_i, ring, phase, front, inner, scale=True, lag=0.0, blur=False):
    xs, scs, ops = [], [], []
    direction = 1 if ring_i % 2 == 0 else -1
    for k in range(STEPS + 1):
        a = direction * 2 * math.pi * (k / STEPS + phase)
        x, y, z = project(ring["radius"], ring_spin(ring_i), a)
        xs.append(f"{x:.1f} {y:.1f}")
        scs.append(f"{0.74 + 0.36 * (z + 1) / 2:.3f}")
        visible = (z >= 0) if front else (z < 0)
        ops.append(f"{0.42 + 0.58 * (z + 1) / 2:.2f}" if visible else "0")
    common = f'dur="{ring["dur"]}s" begin="{lag:.2f}s" repeatCount="indefinite"'
    flt = ' filter="url(#dof)"' if blur else ""
    scale_anim = (f'<animateTransform attributeName="transform" type="scale" values="{";".join(scs)}" {common}/>'
                  if scale else "")
    return (f'<g opacity="0"{flt}>'
            f'<animateTransform attributeName="transform" type="translate" values="{";".join(xs)}" {common}/>'
            f'<animate attributeName="opacity" values="{";".join(ops)}" {common}/>'
            f'<g>{scale_anim}{inner}</g></g>')


def arc(ring_i, ring, front):
    a0 = 0 if front else math.pi
    pts = [project(ring["radius"], ring_spin(ring_i), a0 + math.pi * k / 90) for k in range(91)]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts)


def globe():
    R = 56
    meridians = "".join(
        f'<ellipse cx="{CX}" cy="{CY}" ry="{R}" rx="0"><animate attributeName="rx" '
        f'values="{";".join(f"{R * abs(math.cos(math.pi * k / 12)):.1f}" for k in range(13))}" '
        f'dur="12s" begin="-{i * 3}s" repeatCount="indefinite"/></ellipse>' for i in range(4))
    lats = "".join(
        f'<ellipse cx="{CX}" cy="{CY - h * R * 0.9:.1f}" rx="{R * math.sqrt(1 - h * h):.1f}" '
        f'ry="{R * math.sqrt(1 - h * h) * 0.42:.1f}"/>' for h in (-0.55, 0, 0.55))
    return f'''
<circle cx="{CX}" cy="{CY}" r="95" fill="url(#halo)"><animate attributeName="r" values="88;112;88" dur="5s" repeatCount="indefinite"/></circle>
<circle cx="{CX}" cy="{CY}" r="{R}" fill="url(#core)"/>
<g clip-path="url(#globeClip)" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1">{meridians}{lats}</g>
<circle cx="{CX}" cy="{CY}" r="{R}" fill="url(#rim)"/>
<ellipse cx="{CX - 18}" cy="{CY - 24}" rx="18" ry="10" fill="#fff" opacity=".35" transform="rotate(-30 {CX - 18} {CY - 24})"/>
<text x="{CX}" y="{CY + 8}" class="core">&lt;/&gt;</text>'''


def stars():
    out = []
    for i in range(110):
        ang, rad = i * 2.39996, 30 + (i * 97 % 600)
        x, y = CX + rad * math.cos(ang), CY + rad * math.sin(ang)
        r = 0.5 + (i % 4) * 0.35
        tw = (f'<animate attributeName="opacity" values=".15;.9;.15" dur="{3 + i % 5}s" begin="-{i % 7}s" '
              f'repeatCount="indefinite"/>' if i % 3 == 0 else "")
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.2f}" fill="#fff" opacity=".5">{tw}</circle>')
    return (f'<g><animateTransform attributeName="transform" type="rotate" values="0 {CX} {CY};360 {CX} {CY}" '
            f'dur="400s" repeatCount="indefinite"/>{"".join(out)}</g>')


def legend():
    widths = [7.2 * len(r["name"]) + 34 for r in RINGS]
    x = CX - sum(widths) / 2
    out = []
    for ring, w in zip(RINGS, widths):
        out.append(f'<circle cx="{x + 8:.1f}" cy="{H - 26}" r="5" fill="{ring["color"]}" filter="url(#glow)"/>'
                   f'<text x="{x + 20:.1f}" y="{H - 22}" class="legend">{escape(ring["name"])}</text>')
        x += w
    return "".join(out)


def build():
    icons = get_icons([s for r in RINGS for _, s, _ in r["skills"]])
    defs, back, front, arcs_back, arcs_front = [], [], [], [], []
    for ri, ring in enumerate(RINGS):
        c = ring["color"]
        arcs_back.append(f'<path d="{arc(ri, ring, False)}" stroke="{c}" stroke-width="1.1" opacity=".28"/>')
        fd = arc(ri, ring, True)
        arcs_front.append(
            f'<path d="{fd}" stroke="{c}" stroke-width="1.6" opacity=".7" filter="url(#glow)"/>'
            f'<path d="{fd}" stroke="#fff" stroke-width="1.4" stroke-dasharray="2 22" opacity=".55">'
            f'<animate attributeName="stroke-dashoffset" values="0;{48 if ri % 2 else -48}" '
            f'dur="3s" repeatCount="indefinite"/></path>')
        n = len(ring["skills"])
        for si, (label, slug, brand) in enumerate(ring["skills"]):
            cid = f"c{ri}_{si}"
            defs.append(chip_def(cid, label, icons.get(slug), brand, c))
            use = f'<use xlink:href="#{cid}" filter="url(#shadow)"/>'
            back.append((ri, tracked(ri, ring, si / n, False, use, blur=True)))
            front.append((ri, tracked(ri, ring, si / n, True, use)))
        # comet with a fading tail
        for lag, rr, op in ((0, 3.4, 1), (0.25, 2.6, .55), (0.5, 1.8, .3)):
            dot = f'<circle r="{rr}" fill="#fff" fill-opacity="{op}" stroke="{c}" stroke-width="1.5" filter="url(#glow)"/>'
            back.append((ri, tracked(ri, ring, 0.5 / n, False, dot, scale=False, lag=lag)))
            front.append((ri, tracked(ri, ring, 0.5 / n, True, dot, scale=False, lag=lag)))
    back.sort(key=lambda t: -t[0])   # farthest (outer) ring first
    front.sort(key=lambda t: t[0])   # nearest (outer) ring last

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070a14"/><stop offset=".55" stop-color="#0e1224"/><stop offset="1" stop-color="#1b1236"/></linearGradient>
  <radialGradient id="neb1"><stop offset="0" stop-color="#7c5cff" stop-opacity=".35"/><stop offset="1" stop-color="#7c5cff" stop-opacity="0"/></radialGradient>
  <radialGradient id="neb2"><stop offset="0" stop-color="#1f6feb" stop-opacity=".28"/><stop offset="1" stop-color="#1f6feb" stop-opacity="0"/></radialGradient>
  <radialGradient id="neb3"><stop offset="0" stop-color="#ff6b9d" stop-opacity=".18"/><stop offset="1" stop-color="#ff6b9d" stop-opacity="0"/></radialGradient>
  <radialGradient id="core" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#f0e8ff"/><stop offset=".35" stop-color="#9d7bff"/><stop offset=".75" stop-color="#4b2fd1"/><stop offset="1" stop-color="#1c1060"/></radialGradient>
  <radialGradient id="rim" r=".5"><stop offset=".8" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#c9b6ff" stop-opacity=".55"/></radialGradient>
  <radialGradient id="halo"><stop offset="0" stop-color="#8b6cff" stop-opacity=".6"/><stop offset=".6" stop-color="#5b8cff" stop-opacity=".12"/><stop offset="1" stop-color="#5b8cff" stop-opacity="0"/></radialGradient>
  <clipPath id="globeClip"><circle cx="{CX}" cy="{CY}" r="56"/></clipPath>
  <filter id="shadow" x="-50%" y="-80%" width="200%" height="260%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity=".7"/></filter>
  <filter id="dof" x="-50%" y="-80%" width="200%" height="260%"><feGaussianBlur stdDeviation=".9"/></filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  {"".join(defs)}
</defs>
<style>
  text{{font-family:"Segoe UI","Helvetica Neue",Helvetica,Arial,sans-serif;font-size:12px;font-weight:600;fill:#e6edf3}}
  .title{{font-size:13px;letter-spacing:5px;fill:#8b949e}}
  .legend{{font-size:12px;fill:#c9d1d9;font-weight:500}}
  .core{{font-family:Consolas,"SF Mono",Menlo,monospace;font-size:24px;font-weight:700;text-anchor:middle;fill:#fff}}
</style>
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
<ellipse cx="{CX - 220}" cy="{CY - 60}" rx="320" ry="200" fill="url(#neb1)"><animate attributeName="opacity" values=".6;1;.6" dur="9s" repeatCount="indefinite"/></ellipse>
<ellipse cx="{CX + 260}" cy="{CY + 70}" rx="340" ry="220" fill="url(#neb2)"><animate attributeName="opacity" values="1;.55;1" dur="11s" repeatCount="indefinite"/></ellipse>
<ellipse cx="{CX + 120}" cy="{CY - 170}" rx="240" ry="120" fill="url(#neb3)"/>
{stars()}
<text x="30" y="42" class="title">{TITLE}</text>
<g fill="none">{"".join(arcs_back)}</g>
{"".join(t for _, t in back)}
{globe()}
<g fill="none">{"".join(arcs_front)}</g>
{"".join(t for _, t in front)}
{legend()}
</svg>
'''


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "skills-orbit.svg"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")

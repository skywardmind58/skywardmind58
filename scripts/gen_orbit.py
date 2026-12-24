"""Generate assets/skills-orbit.svg: tech-stack chips orbiting a glowing core in 3D.

Edit RINGS below, then run:  python scripts/gen_orbit.py
GitHub renders SVG <animate> (SMIL) animations in READMEs; no JavaScript is used.
"""
import math
from pathlib import Path

# ---- EDIT ME: (label, background colour, text colour) per ring, inner → outer ----
RINGS = [
    # Languages
    {"radius": 95, "tilt": 50, "spin": -18, "dur": 18, "skills": [
        ("Python", "#3776AB", "#fff"), ("TS", "#3178C6", "#fff"),
        ("Go", "#00ADD8", "#fff"), ("Rust", "#CE422B", "#fff"),
        ("Java", "#E76F00", "#fff"), ("C#", "#512BD4", "#fff"),
    ]},
    # Full stack + AI engineering
    {"radius": 165, "tilt": 56, "spin": 12, "dur": 26, "skills": [
        ("React", "#61DAFB", "#111"), ("Node.js", "#339933", "#fff"),
        ("Next.js", "#111111", "#fff"), ("FastAPI", "#009688", "#fff"),
        ("PyTorch", "#EE4C2C", "#fff"), ("LangChain", "#1C3C3C", "#fff"),
        ("Hugging Face", "#FFD21E", "#111"),
    ]},
    # DevOps + cybersecurity
    {"radius": 240, "tilt": 61, "spin": -6, "dur": 36, "skills": [
        ("Docker", "#2496ED", "#fff"), ("Kubernetes", "#326CE5", "#fff"),
        ("Terraform", "#7B42BC", "#fff"), ("AWS", "#FF9900", "#111"),
        ("CI/CD", "#2088FF", "#fff"), ("Kali Linux", "#557C94", "#fff"),
        ("Burp Suite", "#FF6633", "#fff"), ("Vault", "#FFD814", "#111"),
    ]},
]
CORE_LABEL = "</>"
TITLE = "FULL STACK · AI · DEVOPS · SECURITY"
W, H = 640, 460
CX, CY = W / 2, H / 2 + 10
STEPS = 72  # keyframes per orbit


def project(r, tilt_deg, spin_deg, a):
    """Point on a tilted circle → (x, y, depth in -1..1)."""
    t, s = math.radians(tilt_deg), math.radians(spin_deg)
    x, y, z = r * math.cos(a), r * math.sin(a) * math.cos(t), r * math.sin(a) * math.sin(t)
    xr, yr = x * math.cos(s) - y * math.sin(s), x * math.sin(s) + y * math.cos(s)
    return CX + xr, CY + yr, z / r


def chip(label, bg, fg):
    w = 16 + 7.2 * len(label)
    border = ' stroke="#ffffff55" stroke-width="1"' if bg.lower() in ("#111111", "#000000") else ""
    return (f'<rect x="{-w/2:.1f}" y="-14" width="{w:.1f}" height="28" rx="14" fill="{bg}"{border}/>'
            f'<rect x="{-w/2+3:.1f}" y="-12" width="{w-6:.1f}" height="11" rx="6" fill="#fff" opacity=".18"/>'
            f'<text y="4.5" fill="{fg}">{label}</text>')


def orbit_item(ring, idx, n, label, bg, fg, front):
    xs, scales, ops = [], [], []
    for k in range(STEPS + 1):
        a = 2 * math.pi * k / STEPS
        x, y, d = project(ring["radius"], ring["tilt"], ring["spin"], a)
        xs.append(f"{x:.1f} {y:.1f}")
        scales.append(f"{0.72 + 0.38 * (d + 1) / 2:.3f}")
        visible = (d >= 0) if front else (d < 0)
        ops.append(f"{(0.45 + 0.55 * (d + 1) / 2) if visible else 0:.2f}")
    dur = ring["dur"]
    begin = f"-{dur * idx / n:.2f}s"
    common = f'dur="{dur}s" begin="{begin}" repeatCount="indefinite"'
    return (f'<g filter="url(#shadow)">'
            f'<animateTransform attributeName="transform" type="translate" values="{";".join(xs)}" {common}/>'
            f'<animate attributeName="opacity" values="{";".join(ops)}" {common}/>'
            f'<g><animateTransform attributeName="transform" type="scale" values="{";".join(scales)}" {common}/>'
            f'{chip(label, bg, fg)}</g></g>')


def orbit_path(ring):
    pts = [project(ring["radius"], ring["tilt"], ring["spin"], 2 * math.pi * k / 120) for k in range(121)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts) + " Z"
    return f'<path d="{d}" fill="none" stroke="url(#ringGrad)" stroke-width="1.2" opacity=".55"/>'


def build():
    back, front = [], []
    for ring in RINGS:
        n = len(ring["skills"])
        for i, (label, bg, fg) in enumerate(ring["skills"]):
            back.append(orbit_item(ring, i, n, label, bg, fg, front=False))
            front.append(orbit_item(ring, i, n, label, bg, fg, front=True))
    stars = "".join(
        f'<circle cx="{(i * 137.5) % W:.0f}" cy="{(i * 71.3) % H:.0f}" r="{0.6 + (i % 3) * 0.4:.1f}" fill="#fff">'
        f'<animate attributeName="opacity" values=".15;.8;.15" dur="{3 + i % 5}s" begin="-{i % 7}s" repeatCount="indefinite"/></circle>'
        for i in range(60))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Helvetica,Arial,sans-serif">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#1a1f3a"/></linearGradient>
  <radialGradient id="core" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#e0d4ff"/><stop offset=".45" stop-color="#7c5cff"/><stop offset="1" stop-color="#2a1a6e"/></radialGradient>
  <radialGradient id="halo"><stop offset="0" stop-color="#7c5cff" stop-opacity=".55"/><stop offset="1" stop-color="#7c5cff" stop-opacity="0"/></radialGradient>
  <linearGradient id="ringGrad" x1="0" x2="1"><stop offset="0" stop-color="#58a6ff"/><stop offset=".5" stop-color="#bc8cff"/><stop offset="1" stop-color="#ff7eb6"/></linearGradient>
  <filter id="shadow" x="-50%" y="-50%" width="200%" height="200%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#000" flood-opacity=".6"/></filter>
</defs>
<style>text{{font-size:12px;font-weight:700;text-anchor:middle}}</style>
<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>
{stars}
<text x="24" y="32" fill="#8b949e" style="font-size:11px;letter-spacing:3px;text-anchor:start">{TITLE}</text>
{"".join(orbit_path(r) for r in RINGS)}
{"".join(back)}
<circle cx="{CX}" cy="{CY}" r="80" fill="url(#halo)"><animate attributeName="r" values="70;92;70" dur="4s" repeatCount="indefinite"/></circle>
<circle cx="{CX}" cy="{CY}" r="44" fill="url(#core)"/>
<text x="{CX}" y="{CY + 7}" fill="#fff" style="font-size:22px;font-family:Consolas,monospace">{CORE_LABEL.replace("<", "&lt;").replace(">", "&gt;")}</text>
{"".join(front)}
</svg>
'''


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "skills-orbit.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")

"""Generate assets/what-i-do.svg: four floating 3D cards, one per domain.

Each card is an extruded slab that bobs up and down over a shrinking/growing
shadow, with a light sweeping around its border and an animated icon.
Edit CARDS, then run:  python scripts/gen_whatido.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

from icons import get_icons

CARDS = [
    {"title": "Full Stack Development", "color": "#3fb950", "icon": "code",
     "bullets": ["Web apps and APIs, from UI to database",
                 "REST, GraphQL, gRPC, event-driven services",
                 "Performance, caching, scalability"],
     "tools": [("react", "#61DAFB"), ("nextdotjs", "#FFFFFF"), ("nodedotjs", "#5FA04E"),
               ("fastapi", "#009688"), ("postgresql", "#6B9BD8"), ("graphql", "#E10098")]},
    {"title": "AI Engineering", "color": "#bc8cff", "icon": "spark",
     "bullets": ["LLM apps: RAG, agents, tool use, evals",
                 "ML pipelines, fine-tuning, model serving",
                 "Vector search and data pipelines"],
     "tools": [("pytorch", "#EE4C2C"), ("huggingface", "#FFD21E"), ("langchain", "#7FC8A9"),
               ("openai", "#FFFFFF"), ("ollama", "#FFFFFF"), ("tensorflow", "#FF6F00")]},
    {"title": "DevOps & Cloud", "color": "#ff9f43", "icon": "gear",
     "bullets": ["Containers, Kubernetes, infrastructure as code",
                 "CI/CD, GitOps, release automation",
                 "Observability: metrics, logs, tracing"],
     "tools": [("docker", "#2496ED"), ("kubernetes", "#326CE5"), ("terraform", "#844FBA"),
               ("amazonwebservices", "#FF9900"), ("githubactions", "#2088FF"), ("grafana", "#F46800")]},
    {"title": "Cybersecurity", "color": "#ff6b9d", "icon": "shield",
     "bullets": ["Application security and threat modeling",
                 "Pentesting, SAST/DAST, dependency scanning",
                 "Secrets management, IAM, zero trust"],
     "tools": [("kalilinux", "#557C94"), ("burpsuite", "#FF6633"), ("owasp", "#FFFFFF"),
               ("metasploit", "#2596CD"), ("vault", "#FFD814"), ("snyk", "#8C89E8")]},
]
W, H = 960, 430
CW, CH, D = 440, 172, 9          # card width, height, extrusion depth
POS = [(26, 24), (494, 24), (26, 228), (494, 228)]


def icon(kind, c):
    if kind == "code":
        return (f'<text y="6" class="ic" fill="{c}">&lt;/&gt;</text>'
                f'<rect x="13" y="-7" width="2" height="13" fill="{c}"><animate attributeName="opacity" '
                f'values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    if kind == "spark":
        star = "M0,-11 C1,-3 3,-1 11,0 C3,1 1,3 0,11 C-1,3 -3,1 -11,0 C-3,-1 -1,-3 0,-11Z"
        return (f'<path d="{star}" fill="{c}"><animateTransform attributeName="transform" type="scale" '
                f'values="1;.75;1" dur="2.4s" repeatCount="indefinite"/></path>'
                f'<path d="{star}" fill="#fff" transform="translate(9,-8) scale(.35)"><animate attributeName="opacity" '
                f'values="0;1;0" dur="2.4s" begin="-1.2s" repeatCount="indefinite"/></path>')
    if kind == "gear":
        return (f'<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="9s" '
                f'repeatCount="indefinite"/><circle r="9" fill="none" stroke="{c}" stroke-width="5" '
                f'stroke-dasharray="3.53 3.54"/><circle r="7" fill="{c}"/><circle r="3" fill="#0d1117"/></g>')
    # shield
    return (f'<path d="M0,-12 L10,-8 V-1 C10,6 5.5,10 0,12 C-5.5,10 -10,6 -10,-1 V-8Z" fill="{c}" fill-opacity=".18" '
            f'stroke="{c}" stroke-width="2"/><path d="M-4.5,0 L-1,3.5 L5,-3.5" fill="none" stroke="#fff" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="16" '
            f'stroke-dashoffset="16"><animate attributeName="stroke-dashoffset" values="16;0;0;16" '
            f'keyTimes="0;.3;.8;1" dur="3s" repeatCount="indefinite"/></path>')


def card(i, c, icons):
    x, y = POS[i]
    col = c["color"]
    float_anim = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" '
                  f'dur="6s" begin="-{i * 1.5}s" repeatCount="indefinite" calcMode="spline" '
                  f'keySplines=".45 0 .55 1;.45 0 .55 1"/>')
    shadow = (f'<ellipse cx="{x + CW / 2 + D / 2}" cy="{y + CH + D + 6}" rx="{CW * 0.42}" ry="7" fill="#000" opacity=".3">'
              f'<animate attributeName="rx" values="{CW * .42};{CW * .36};{CW * .42}" dur="6s" begin="-{i * 1.5}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values=".3;.14;.3" dur="6s" begin="-{i * 1.5}s" repeatCount="indefinite"/></ellipse>')
    side = (f'<path d="M{x + 12},{y + CH} L{x + 12 + D},{y + CH + D} L{x + CW + D},{y + CH + D} L{x + CW + D},{y + 12 + D} '
            f'L{x + CW},{y + 12} L{x + CW},{y + CH - 12} Q{x + CW},{y + CH} {x + CW - 12},{y + CH} Z"')
    side = side + ' fill="#0b0f19"/>' + side + f' fill="url(#side{i})"/>'
    face = (f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="14" fill="url(#face)" stroke="{col}" stroke-opacity=".35"/>'
            f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="14" fill="url(#tint{i})"/>'
            f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="14" fill="none" stroke="{col}" stroke-width="2.2" '
            f'pathLength="100" stroke-dasharray="14 86" stroke-linecap="round" filter="url(#glow)">'
            f'<animate attributeName="stroke-dashoffset" values="0;-100" dur="7s" begin="-{i * 1.75}s" repeatCount="indefinite"/></rect>')
    badge = (f'<g transform="translate({x + 42},{y + 42})">'
             f'<circle r="23" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".6"/>'
             f'<circle r="23" fill="none" stroke="{col}" stroke-opacity=".5"><animate attributeName="r" values="23;31" dur="2.6s" '
             f'begin="-{i * .6}s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".5;0" dur="2.6s" '
             f'begin="-{i * .6}s" repeatCount="indefinite"/></circle>{icon(c["icon"], col)}</g>')
    title = f'<text x="{x + 80}" y="{y + 49}" class="t">{escape(c["title"])}</text>'
    bullets = "".join(
        f'<circle cx="{x + 32}" cy="{y + 84 + k * 22}" r="3" fill="{col}"/>'
        f'<text x="{x + 44}" y="{y + 88.5 + k * 22}" class="b">{escape(b)}</text>' for k, b in enumerate(c["bullets"]))
    divider = f'<line x1="{x + 80}" y1="{y + 62}" x2="{x + CW - 24}" y2="{y + 62}" stroke="{col}" stroke-opacity=".25"/>'
    return (shadow + f'<g>{float_anim}{side}{face}{badge}{title}{divider}{bullets}'
            f'<g opacity=".85">{tools_row(x, y, c, icons)}</g></g>')


def tools_row(x, y, c, icons):
    out = []
    for k, (slug, brand) in enumerate(c["tools"]):
        d = icons.get(slug)
        if d:
            out.append(f'<path transform="translate({x + CW - 24 - (len(c["tools"]) - k) * 25},{y + CH - 34}) scale(.75)" '
                       f'd="{d}" fill="{brand}"/>')
    return "".join(out)


def build():
    icons = get_icons([s for c in CARDS for s, _ in c["tools"]])
    grads = "".join(
        f'<linearGradient id="side{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["color"]}" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="{c["color"]}" stop-opacity=".15"/></linearGradient>'
        f'<radialGradient id="tint{i}" cx="0" cy="0" r="1"><stop offset="0" stop-color="{c["color"]}" stop-opacity=".18"/>'
        f'<stop offset=".6" stop-color="{c["color"]}" stop-opacity="0"/></radialGradient>' for i, c in enumerate(CARDS))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#161b2e"/><stop offset="1" stop-color="#0b0f19"/></linearGradient>
  <filter id="glow" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  {grads}
</defs>
<style>
  text{{font-family:"Segoe UI","Helvetica Neue",Helvetica,Arial,sans-serif}}
  .t{{font-size:19px;font-weight:700;fill:#f0f6fc}}
  .b{{font-size:13.5px;fill:#c9d1d9}}
  .ic{{font-family:Consolas,"SF Mono",Menlo,monospace;font-size:15px;font-weight:700;text-anchor:middle}}
</style>
{"".join(card(i, c, icons) for i, c in enumerate(CARDS))}
</svg>
'''


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "what-i-do.svg"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")

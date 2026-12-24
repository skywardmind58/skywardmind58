"""Brand-logo path data from Simple Icons (CC0), cached in scripts/icons.json.

Missing slugs are fetched once from jsDelivr and cached, so later builds work offline
and the generated SVGs embed the paths (no external requests when GitHub renders them).
Delete an entry from icons.json to re-fetch it.
"""
import json
import re
import urllib.request
from pathlib import Path

CACHE = Path(__file__).with_name("icons.json")
URL = "https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{}.svg"


def get_icons(slugs):
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    changed = False
    for slug in slugs:
        if slug and slug not in cache:
            try:
                svg = urllib.request.urlopen(URL.format(slug), timeout=15).read().decode("utf-8")
                m = re.search(r'<path d="([^"]+)"', svg)
                cache[slug] = m.group(1) if m else None
            except Exception:
                cache[slug] = None
            changed = True
    if changed:
        CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf-8")
    return cache

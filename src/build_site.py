"""Assemble the local, self-contained copy of the site from the mirrored reference pages."""
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = pathlib.Path(r"C:\Users\ANURUDH\Projects\portfolio\src")
RAW = SRC / "rawpages"
OUT = pathlib.Path(r"C:\Users\ANURUDH\Projects\portfolio")


def strip_analytics(s: str) -> str:
    n = 0
    # consent banner style + markup + GA bootstrap script
    s, k = re.subn(
        r"<style>\s*\.ck\{[^<]*?</style>\s*<div class=\"ck\" id=\"ck\".*?</div>\s*<script>\s*\(\(\) => \{\s*const ID = 'G-12PNLHKGHK'.*?</script>\s*",
        "",
        s,
        flags=re.S,
    )
    n += k
    return s


def strip_netlify(s: str) -> str:
    s, k = re.subn(r'\s*<script[^>]*src="/\.netlify/scripts/hud[^"]*"[^>]*>\s*</script>\s*', "\n", s)
    return s, k


def fix_rel(s: str, prefix: str) -> str:
    """prefix '' for root pages, '../' for pages inside a folder."""
    # root-absolute icons/links -> relative
    for name in ("favicon.ico", "icon-192.png", "apple-touch-icon.png"):
        s = s.replace(f'href="/{name}"', f'href="{prefix}{name}"')
    s = s.replace('href="/legal/"', f'href="{prefix}legal/"')
    s = s.replace('href="https://therishithakor.com/icon-512.png"', f'href="{prefix}icon-512.png"')
    s = s.replace('content="https://therishithakor.com/og.jpg?v=2"', f'content="{prefix}og.jpg?v=2"')
    s = s.replace('content="https://therishithakor.com/og.jpg"', f'content="{prefix}og.jpg"')
    return s


def check_clean(name: str, s: str) -> None:
    problems = []
    for kw in ("G-12PNLHKGHK", "googletagmanager", ".netlify/scripts", "cloudflareinsights", 'id="ck"'):
        if kw in s:
            problems.append(kw)
    print(f"{name}: len={len(s)} problems={problems}")


# ---------------- main page ----------------
s = (SRC / "reference-home.html").read_text(encoding="utf-8")
s = strip_analytics(s)
s, k_hud = strip_netlify(s)
s = fix_rel(s, "/")  # root-absolute: the page pushState()s to /home, /work, /my-story
if "https://therishithakor.com/og.jpg?v=2" in s or 'content="/og.jpg?v=2"' not in s:
    print("WARN: og rewrite check:", s.count("og.jpg"))
(OUT / "index.html").write_text(s, encoding="utf-8")
check_clean("index.html", s)

# ---------------- room pages ----------------
for page in ("web-developer", "app-developer", "ui-ux-designer", "graphic-designer", "photographer", "legal"):
    s = (RAW / f"{page}.html").read_text(encoding="utf-8")
    s = strip_analytics(s)
    s, k_hud = strip_netlify(s)
    s = fix_rel(s, "../")
    dest = OUT / page / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(s, encoding="utf-8")
    check_clean(f"{page}/index.html (hud removed x{k_hud})", s)

# ---------------- ability card ----------------
s = (RAW / "ability-card.html").read_text(encoding="utf-8")
s = strip_analytics(s)
s, k_hud = strip_netlify(s)
(OUT / "ability-card").mkdir(parents=True, exist_ok=True)
(OUT / "ability-card" / "index.html").write_text(s, encoding="utf-8")
check_clean(f"ability-card/index.html (hud removed x{k_hud})", s)

# ---------------- photographer photos.js ----------------
(OUT / "photographer" / "photos.js").write_bytes((RAW / "photographer_photos.js").read_bytes())

# ---------------- live.js local stub (no Supabase calls; baked content only) ----------------
(OUT / "live.js").write_text(
    "// Local mirror: rooms use the copy baked into each page; no remote updates are fetched.\n"
    "window.__room = function (room, baked) { return baked; };\n",
    encoding="utf-8",
)

# ---------------- clean-route fallbacks for plain static servers ----------------
REDIRECT = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Anurudh Singh</title>
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace({target_js} + (location.hash && location.hash !== '#{hash}' ? location.hash : ''));</script>
</head><body><a href="{target}">Continue</a></body></html>
"""
for seg, target, hash_ in (("home", "../", "home"), ("work", "../#works", "works"), ("my-story", "../#about", "about")):
    d = OUT / seg
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(REDIRECT.format(target=target, target_js=repr(target if "#" not in target else target.split("#")[0]), hash=hash_), encoding="utf-8")

print("build done")

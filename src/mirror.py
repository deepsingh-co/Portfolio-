"""Mirror all reachable runtime assets for thermishithakor.com into the local project."""
import concurrent.futures as cf
import json
import pathlib
import re
import sys
import threading
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = pathlib.Path(r"C:\Users\ANURUDH\Projects\portfolio\src")
RAW = SRC / "rawpages"
OUT = pathlib.Path(r"C:\Users\ANURUDH\Projects\portfolio")
BASE = "https://therishithakor.com/"
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "*/*",
}

log_lock = threading.Lock()
log_lines = []


def log(msg):
    with log_lock:
        log_lines.append(msg)
        print(msg, flush=True)


_tls = threading.local()


def session():
    s = getattr(_tls, "s", None)
    if s is None:
        s = requests.Session()
        retry = Retry(total=4, backoff_factor=2.0, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET", "HEAD"])
        s.mount("https://", HTTPAdapter(max_retries=retry, pool_connections=4, pool_maxsize=4))
        s.headers.update(UA)
        _tls.s = s
    return s


def remote_get(rel, tries=4):
    last = None
    for i in range(tries):
        try:
            r = session().get(BASE + rel, timeout=(15, 90))
            return r.status_code, r.content, dict(r.headers)
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5 * (i + 1))
    return "ERR", repr(last).encode(), {}


def download(rel, local, expect_json=False):
    """rel: path relative to site root (no leading slash). local: pathlib path relative to OUT."""
    target = OUT / local
    if target.exists() and target.stat().st_size > 0:
        return {"rel": rel, "local": str(local), "status": "skip"}
    status, content, headers = remote_get(rel)
    if status == 200:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        return {"rel": rel, "local": str(local), "status": 200, "size": len(content), "type": headers.get("content-type", "")}
    return {"rel": rel, "local": str(local), "status": status, "size": len(content), "snippet": (content[:120] if isinstance(content, bytes) else "")}


def parse_imports(text):
    specs = set()
    for m in re.finditer(r"""(?:from|import)\s*["']([^"']+)["']""", text):
        specs.add(m.group(1))
    for m in re.finditer(r"""import\(\s*["']([^"']+)["']\s*\)""", text):
        specs.add(m.group(1))
    return specs


def main():
    jobs = []  # (remote rel, local rel)

    # ---------- shared / root ----------
    root_assets = [
        "fonts/onest-latin.woff2", "fonts/onest-latin-ext.woff2", "fonts/eb-garamond-latin.woff2",
        "vendor/lenis.min.mjs",
        "card/body.webp", "card/sheen.webp", "card/win_bg.webp", "card/win_sub.webp", "card/plate.webp", "card/back.webp",
        "favicon.ico", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "og.jpg",
    ]
    for a in root_assets:
        jobs.append((a, a))

    # ---------- subpages ----------
    pat = re.compile(r"""["']([^"'<>\s]{1,120}?\.(?:webp|png|jpe?g|gif|svg|mp4|webm|mov|woff2?))["']""")
    for page in ["web-developer", "app-developer", "ui-ux-designer", "graphic-designer", "photographer", "legal"]:
        s = (RAW / f"{page}.html").read_text(encoding="utf-8", errors="replace")
        s = re.sub(r"data:[a-z0-9/+.-]+;base64,[A-Za-z0-9+/=]+", "DATA", s)
        names = set()
        for m in pat.finditer(s):
            u = m.group(1)
            if u.startswith(("http", "//", "../", "/", "data:")):
                continue
            names.add(u)
        names.difference_update({"photos.js", "live.js"})
        for n in sorted(names):
            jobs.append((f"{page}/{n}", pathlib.Path(page) / n))
        if page == "photographer":
            ps = (RAW / "photographer_photos.js").read_text(encoding="utf-8")
            arr = json.loads(ps[ps.index("["): ps.rindex("]") + 1])
            for p in arr:
                for k in ("t", "f"):
                    jobs.append((f"photographer/{p[k]}", pathlib.Path("photographer") / p[k]))

    # ---------- ability-card assets ----------
    card_assets = ["background.webp", "subject.webp", "lineart.webp", "frame.webp", "frame_aux.webp", "fx.webp", "type.webp",
                   "back_clean.webp", "back_clean_aux.webp", "rays.webp", "rose.webp", "rose_aux.webp", "lineart_df.webp"]
    for n in card_assets:
        jobs.append((f"ability-card/assets/{n}", pathlib.Path("ability-card/assets") / n))

    # ---------- vendor/three closure ----------
    three_entries = [
        "vendor/three/build/three.module.js",
        "vendor/three/examples/jsm/utils/BufferGeometryUtils.js",
        "vendor/three/examples/jsm/loaders/GLTFLoader.js",
        "vendor/three/examples/jsm/libs/meshopt_decoder.module.js",
        "vendor/three/examples/jsm/postprocessing/EffectComposer.js",
        "vendor/three/examples/jsm/postprocessing/RenderPass.js",
        "vendor/three/examples/jsm/postprocessing/UnrealBloomPass.js",
        "vendor/three/examples/jsm/postprocessing/ShaderPass.js",
    ]
    vendor_three = set()

    def resolve_three(spec, cur_local):
        if spec == "three":
            return "vendor/three/build/three.module.js"
        if spec.startswith("three/addons/"):
            return "vendor/three/examples/jsm/" + spec[len("three/addons/"):]
        if spec.startswith("."):
            # relative to current file dir
            cur_dir = pathlib.PurePosixPath(cur_local).parent
            parts = list(cur_dir.parts)
            for seg in spec.split("/"):
                if seg == "." or seg == "":
                    continue
                if seg == "..":
                    if parts:
                        parts.pop()
                else:
                    parts.append(seg)
            return "/".join(parts)
        return None

    # Do first pass serially-ish in waves for three closure (small number of files)
    def fetch_text(rel):
        if rel in vendor_three:
            return None
        vendor_three.add(rel)
        res = download(rel, rel)
        log(json.dumps(res, ensure_ascii=False))
        if res.get("status") in (200, "skip"):
            try:
                return (OUT / rel).read_text(encoding="utf-8", errors="replace")
            except Exception:
                return None
        return None

    frontier = list(three_entries)
    all_three = []
    while frontier:
        nxt = []
        with cf.ThreadPoolExecutor(6) as ex:
            futs = {ex.submit(fetch_text, rel): rel for rel in frontier}
            for fut in cf.as_completed(futs):
                rel = futs[fut]
                all_three.append(rel)
                try:
                    txt = fut.result()
                except Exception as e:  # noqa: BLE001
                    log(f"three fetch error {rel}: {e!r}")
                    txt = None
                if not txt:
                    continue
                for spec in parse_imports(txt):
                    r = resolve_three(spec, rel)
                    if r and r.startswith("vendor/three/") and r not in vendor_three:
                        vendor_three.add(r)
                        nxt.append(r)
        frontier = nxt
    log(f"three files total: {len(all_three)}")

    # ---------- run the rest ----------
    results = []
    with cf.ThreadPoolExecutor(8) as ex:
        futs = [ex.submit(download, rel, local) for rel, local in jobs]
        for fut in cf.as_completed(futs):
            try:
                res = fut.result()
            except Exception as e:  # noqa: BLE001
                res = {"status": "EXC", "err": repr(e)}
            results.append(res)
            log(json.dumps({k: v for k, v in res.items() if k != "snippet"}, ensure_ascii=False))

    bad = [r for r in results if r.get("status") not in (200, "skip")]
    log(f"DONE jobs={len(results)} ok={sum(1 for r in results if r.get('status') in (200,'skip'))} bad={len(bad)}")
    for b in bad:
        log("BAD " + json.dumps({k: (v.decode('utf-8', 'replace') if isinstance(v, bytes) else v) for k, v in b.items()}, ensure_ascii=False)[:300])
    (SRC / "mirror-log.txt").write_text("\n".join(log_lines), encoding="utf-8")


if __name__ == "__main__":
    main()

"""Fetch any missing vendor/three files by walking ES module imports from the existing files."""
import concurrent.futures as cf
import pathlib
import re
import sys
import threading
import time

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = pathlib.Path(r"C:\Users\ANURUDH\Projects\portfolio")
BASE = "https://therishithakor.com/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}
local_tls = threading.local()


def get(rel):
    last = None
    for i in range(4):
        try:
            r = requests.get(BASE + rel, headers=UA, timeout=(15, 90))
            return r.status_code, r.content
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5 * (i + 1))
    return "ERR", repr(last).encode()


def resolve(spec, cur):
    if spec == "three":
        return "vendor/three/build/three.module.js"
    if spec.startswith("three/addons/"):
        return "vendor/three/examples/jsm/" + spec[len("three/addons/"):]
    if spec.startswith("."):
        parts = list(pathlib.PurePosixPath(cur).parent.parts)
        for seg in spec.split("/"):
            if seg in ("", "."):
                continue
            if seg == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(seg)
        return "/".join(parts)
    return None


def imports_of(text):
    specs = set()
    for m in re.finditer(r"""(?:^|\n)\s*(?:import|export)\s[^;\n]*?from\s*["']([^"']+)["']""", text):
        specs.add(m.group(1))
    for m in re.finditer(r"""^\s*import\s*["']([^"']+)["']""", text, re.M):
        specs.add(m.group(1))
    return specs


def main():
    root = OUT / "vendor" / "three"
    seen = set()
    frontier = [str(p.relative_to(OUT)).replace("\\", "/") for p in root.rglob("*.js")]
    seen.update(frontier)
    # also scan the inline ability-card module for three/addons imports
    mod = (OUT / "src" / "rawpages" / "ability-card.module.js").read_text(encoding="utf-8")
    for spec in re.findall(r'''from\s*["'](three/addons/[^"']+)["']''', mod):
        r = resolve(spec, "x")
        if r and r not in seen:
            seen.add(r)
            if not (OUT / r).exists():
                frontier.append(r)
    while frontier:
        todo = []
        for rel in frontier:
            p = OUT / rel
            if p.exists():
                text = p.read_text(encoding="utf-8", errors="replace")
                for spec in imports_of(text):
                    r = resolve(spec, rel)
                    if r and r.startswith("vendor/three/") and r not in seen:
                        seen.add(r)
                        if not (OUT / r).exists():
                            todo.append(r)
            else:
                todo.append(rel)
        # dedupe, fetch missing
        todo = sorted(set(todo))
        fetched = []

        def work(rel):
            if (OUT / rel).exists():
                return {"rel": rel, "status": "skip"}
            st, content = get(rel)
            if st == 200:
                (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
                (OUT / rel).write_bytes(content)
                return {"rel": rel, "status": 200, "size": len(content)}
            return {"rel": rel, "status": st}

        with cf.ThreadPoolExecutor(6) as ex:
            for res in ex.map(work, todo):
                print(res, flush=True)
                fetched.append(res["rel"])
        # next frontier: newly fetched + existing files scanned whose imports weren't seen (handled by seen)
        frontier = fetched


if __name__ == "__main__":
    main()

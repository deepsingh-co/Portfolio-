# Portfolio — local mirror of therishithakor.com

A self-contained, offline-running copy of **https://therishithakor.com/** (the site `/home` redirects to),
with every page, image, video, font and animation kept intact.

## Run it

```powershell
cd C:\Users\ANURUDH\Projects\portfolio
python serve.py            # -> http://127.0.0.1:4173/
```

`serve.py` is a tiny static server (no dependencies) that also:

- rewrites the clean routes `/home`, `/work`, `/my-story` to the single-page `index.html`
- serves the right MIME types for `.mjs`, `.webp`, `.woff2`, `.mp4`, `.glb`
- disables caching so edits show immediately

Python 3 only; nothing is fetched from the internet.

> A plain static server (e.g. `python -m http.server` in this folder) also works for browsing, but
> refreshing while the address bar reads `/work` or `/my-story` needs `serve.py` (or Netlify-style
> rewrite rules: `/home`, `/work`, `/my-story` -> `/index.html`, status 200).

## What is inside

| Path | What it is |
| --- | --- |
| `index.html` | The main page: loader, hero, flip calendar, pull-cord light/dark, ability card modal, doors wall, story timeline, contact questionnaire + footer |
| `web-developer/`, `app-developer/`, `ui-ux-designer/`, `graphic-designer/`, `photographer/` | The five rooms behind the doors (each also works as a standalone page) |
| `photographer/photos.js` | The 28-photo wall manifest (`photographer/p/*.webp` + `*-full.webp`) |
| `legal/` | Privacy & credits page (+ `licenses.txt`) |
| `ability-card/` | Three.js holographic ability card shown in the "My ability card" modal |
| `card/`, `fonts/`, `vendor/` | CSS fallback card layers, Onest / EB Garamond fonts, Three.js r180 + Lenis |
| `serve.py` | Local server (see above) |
| `src/` | Build scaffolding: raw reference pages, the mirror script (`mirror.py`), the page assembler (`build_site.py`), the Three.js closure fetcher (`fetch_three_extra.py`) |

## Interactions worth trying

- **Pull-cord** (top right): click/tap the wooden knob, or drag the rope, to toggle light/dark mode. Saved under `localStorage["rishi-mode"]`.
- **Hero portrait**: move the mouse over it — the colour photo is revealed under a liquid brush.
- **Flip calendar**: cycles through the five skills every ~3 s.
- **My ability card** / click the portrait: 3D holo card (drag, hover-tilt, double-click to flip, `Esc` to close).
- **Doors** (`See my work` or scroll): hover a door to crack it open, click to walk through. Use the room's own **Menu** to jump to another room, or `← Back to the doors`.
- **Photography room** (secret 5th door): open the footer's *Photography* link, or visit `/#photographer` directly.
- **Hire me**: 5-step questionnaire; step 1 auto-advances when you pick with the mouse. On localhost it finishes with **Write the email** (opens a pre-filled `mailto:`), not a server post.
- **Menu** (top left), **story timeline**, **back-to-top**, **Privacy & credits** in the footer.

## Changes from the live site

Only host-specific / third-party pieces were removed so the copy is self-contained:

- Netlify HUD script injected after `</html>` — removed from every page.
- Google Analytics consent banner + `gtag` bootstrap (`G-12PNLHKGHK`) — removed from every page. (The legal page keeps its original wording about analytics; no analytics code ships here.)
- `live.js` (which fetched live room content from Supabase) — replaced by a local stub that returns the content baked into each page. `photographer/photos.js` is local too.
- Absolute `/favicon.ico`, `/icon-192.png`, `/apple-touch-icon.png`, `/legal/` links on subpages were rewritten to `../…` so the site works at a domain root or in any subfolder. The main page keeps root-absolute icon links because it updates the address bar to `/home`, `/work`, `/my-story`.
- `og.jpg`, `icon-512.png` and canonical/JSON-LD URLs still point at `therishithakor.com` (metadata only, nothing is fetched).
- `/legal/licenses.txt` was mirrored from the live site.
- The contact form keeps `data-netlify="true"` markup; locally `FORM_LIVE` is false (hostname check), so it opens `mailto:rishithakor218@gmail.com` instead of posting.

Everything else — markup, CSS, scripts, animations, copy and media — is kept from the public pages apart from the removals and path rewrites listed above. The contact email (`rishithakor218@gmail.com`) is assembled in JavaScript on the live site and is unchanged here.

## Rebuilding pages (optional)

If you edit `src/build_site.py` or re-run the mirror:

```powershell
python src\mirror.py            # only needed to re-download missing assets from the live site
python src\fetch_three_extra.py # re-walk vendor/three ES-module imports
python src\build_site.py        # regenerate index.html, room pages, live.js stub, route fallbacks
```

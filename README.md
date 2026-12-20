# Anurudh Singh — Portfolio

A self-contained static portfolio for Anurudh Singh, featuring work in web and app development,
UI/UX design, graphic design, and photography. It includes an interactive home page and five
standalone portfolio rooms, with the required images, videos, fonts, and scripts stored locally.

## Run it

```powershell
cd C:\Users\ANURUDH\Projects\portfolio
python serve.py            # -> http://127.0.0.1:4173/
```

`serve.py` is a small Python static server (no dependencies) that also:

- serves the clean routes `/home`, `/work`, and `/my-story` from `index.html`
- serves the right MIME types for `.mjs`, `.webp`, `.woff2`, `.mp4`, `.glb`
- disables caching so edits show immediately

Python 3 is the only requirement. The local site uses its included assets and does not need a
remote backend.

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

## Local behavior and deployment notes

- `live.js` and `photographer/photos.js` use local content; browsing does not require the live site's
  content service.
- On localhost, the contact questionnaire opens a pre-filled email instead of submitting to a
  server. Configure the form integration before deploying if you want server-side submissions.
- Some canonical, Open Graph, and structured-data URLs still refer to `therishithakor.com`.
  Update those metadata URLs if deploying this portfolio under a different domain.
- Third-party library and asset credits are listed in `legal/licenses.txt`.

## Rebuilding pages (optional)

If you edit `src/build_site.py` or need to regenerate the site:

```powershell
python src\mirror.py            # re-download source pages/assets when needed
python src\fetch_three_extra.py # re-walk vendor/three ES-module imports
python src\build_site.py        # regenerate index.html, room pages, live.js stub, route fallbacks
```

The mirror and build scripts are optional; they are not needed to run the portfolio locally.

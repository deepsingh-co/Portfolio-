# Anurudh Singh — Portfolio

A self-contained static portfolio for **Anurudh Singh**, featuring work in web and app development,
UI/UX design, graphic design, and photography. It includes an interactive home page and five
standalone portfolio rooms, with all required images, videos, fonts, and scripts stored locally —
no build step or backend is needed to preview it.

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

> A plain static server (e.g. `python -m http.server` in this folder) also works for browsing:
> `home/`, `work/`, and `my-story/` contain tiny redirect fallbacks for plain static hosts. Use
> `serve.py` (or Netlify-style rewrites: `/home`, `/work`, `/my-story` -> `/index.html`, status 200)
> for clean routes without the extra redirect.

## What is inside

| Path | What it is |
| --- | --- |
| `index.html` | The main page: loader, hero portrait with colour reveal, flip calendar, pull-cord light/dark, ability card modal, doors wall, story timeline, contact questionnaire + footer |
| `web-developer/`, `app-developer/`, `ui-ux-designer/`, `graphic-designer/`, `photographer/` | The five rooms behind the doors (each also works as a standalone page) |
| `photographer/photos.js` | The 28-photo wall manifest (`photographer/p/*.webp` + `*-full.webp`) |
| `legal/` | Privacy & credits page (+ `licenses.txt`) |
| `ability-card/` | Three.js holographic ability card shown in the "My ability card" modal (also standalone); its textures live in `ability-card/assets/` |
| `card/`, `fonts/`, `vendor/` | CSS fallback card layers, Onest / EB Garamond fonts, Three.js r180 + Lenis |
| `og.jpg`, `favicon.ico`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` | Link-preview image and site icons (the "A." mark) |
| `home/`, `work/`, `my-story/` | Static-host redirect fallbacks for the clean routes |
| `serve.py` | Local server (see above) |
| `src/` | Build scaffolding: `reference-home.html` (home-page source), `rawpages/` (room sources), the page assembler (`build_site.py`), the mirror script (`mirror.py`), the Three.js closure fetcher (`fetch_three_extra.py`) |

## Interactions worth trying

- **Pull-cord** (top right): click/tap the wooden knob, or drag the rope, to toggle light/dark mode. Saved under `localStorage["rishi-mode"]`.
- **Hero portrait**: move the mouse over it — the colour photo is revealed under a liquid brush. On touch/narrow screens the black-and-white portrait is shown on its own.
- **Flip calendar**: cycles through the five skills every ~3 s.
- **My ability card** / click the portrait: 3D holo card (drag, hover-tilt, double-click to flip, `Esc` to close); falls back to a lightweight CSS card when WebGL is unavailable.
- **Doors** (`See my work` or scroll): hover a door to crack it open, click to walk through. Use the room's own **Menu** to jump to another room, or `← Back to the doors`.
- **Photography room** (secret 5th door): open the footer's *Photography* link, or visit `/#photographer` directly.
- **Hire me**: 5-step questionnaire; step 1 auto-advances when you pick with the mouse. On localhost it finishes with **Write the email** (opens a pre-filled `mailto:`), not a server post.
- **Menu** (top left), **story timeline**, **back-to-top**, **Privacy & credits** in the footer.

## Branding and assets

- The name, portrait, photography logo (`graphic-designer/logo-rishi-photography.webp`, filename kept for compatibility), OG preview, favicons/app icons, and the ability card's portrait and name textures are customised for Anurudh Singh.
- The hero's black-and-white base and colour-reveal portraits are embedded directly in `index.html` (and `src/reference-home.html`) as WebP data URIs.
- Card art lives in `card/` (CSS fallback card) and `ability-card/assets/` (WebGL card); keep both sets in sync when changing card visuals.

## Local behavior and deployment notes

- `live.js` and `photographer/photos.js` use local content; browsing does not require the live site's
  content service.
- On localhost, the contact questionnaire opens a pre-filled email instead of submitting to a
  server. Configure the form integration before deploying if you want server-side submissions.
- Some canonical, Open Graph, and structured-data URLs still refer to `therishithakor.com`.
  Update those metadata URLs if deploying this portfolio under a different domain.
- The home page's ability card iframe uses `sandbox="allow-scripts allow-same-origin"` so the
  card sizes correctly on mobile; keep that attribute if you edit the modal markup.
- Third-party library and asset credits are listed in `legal/licenses.txt`.

## Rebuilding pages (optional)

If you edit `src/reference-home.html` or `src/rawpages/*.html`, regenerate the built pages:

```powershell
python src\build_site.py        # regenerate index.html, room pages, live.js stub, route fallbacks
```

The build script reads from `src/reference-home.html` and `src/rawpages/` and overwrites the
generated pages. If you edit a built page directly (for example `index.html`), mirror the change in
its `src/` source so the next rebuild keeps it.

`src\mirror.py` and `src\fetch_three_extra.py` are optional maintenance tools. `mirror.py`
re-downloads the original upstream pages/assets into `src/` and can overwrite local customisations,
so only run it when you intend to re-mirror. `fetch_three_extra.py` re-walks the Three.js ES-module
imports in `vendor/three`.

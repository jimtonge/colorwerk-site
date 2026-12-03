# colorwerk● website

Marketing site for colorwerk●, a Kreuzberg (Berlin) studio making Garmin Connect IQ watch faces.
Name: the brand is "colorwerk●" (with the dot) or "colorwerk design" (the domain). Never "Colorwerk Studio" — use this in titles, meta tags, schema and share cards.
Owner: Jim — designer, not a coder. Works fast and iteratively. Keep changes small, explain in a sentence.

## Stack
- Plain static site: `index.html` with all CSS + JS inline, images in `assets/`. No framework, no bundler. One small generator (below) writes the SEO files.
- Hosted on GitHub Pages (serves the repo root; `.nojekyll` stops Jekyll processing).
- Font: Albert Sans (Google Fonts).
- Preview locally: `python3 -m http.server` in this folder → http://localhost:8000

## Page structure (top to bottom)
hero (photo + live wall clock) → intro → Pro faces (4-up) → Kreuzberg photo band → Free faces (scrolling rail) → alerts sign-up → footer

## SEO / sharing files (generated: don't hand-edit)
- `python3 tools/build.py` reads `FACES` + the cards in `index.html` and writes `faces/<id>/index.html` (one static page per face), `sitemap.xml`, `llms.txt`, and the JSON-LD block in `index.html` (between the `build:jsonld` markers). Re-run after adding/editing a face; commit the output.
- `node tools/share-images.js` (site served on :8000) writes `assets/social/*.jpg` (1200×630 link-preview images) and the icons. Re-run when face art changes.
- Cards on the home page link to `faces/<id>/` and carry `data-face="<id>"`; JS opens the popup on a plain click. Keep both when adding a card.
- Hand-written: `robots.txt`, `404.html`, `site.webmanifest`, `favicon.svg`, the head tags in `index.html`.
- Albert Sans is self-hosted (`assets/fonts`); don't re-add Google Fonts.

## Key files
- `assets/hero-day.jpg`, `assets/hero-night.jpg` — hero photo, day and night grade. Wall clock is an SVG drawn over it.
- `assets/watches/*.webp` — transparent device templates (Fenix 9 ×4 for Pro, `free-black` for Free).
  All share one geometry: 600×760 canvas, screen centred at (300,370), r=165. Faces are clipped to `.screen`.
- `assets/faces/*.jpg` — square face art, 600×600. `<name>-light.jpg` = light-mode version.
- `assets/faces/lunar-wake.gif` — LUNAR sleep-to-wake, played once by the "AOD to wake" button.

## Face data
- `FACES` object in the script at the bottom of `index.html`: code, name, pro, accent colour, store URL, desc, spec chips, variants.
- Add a face in two places: a `.face` card in the grid/rail AND an entry in `FACES` (key = card's #hash).
- `variants` = the switcher in the popup (Dark/Light; FOLIO pro = Digital/Analogue; RASTER pro = Dark/Light/Thin).
- `data-night` on a card's face `<img>` = the image shown in night mode.

## Day / night
- `html.night` class flips tokens. Watch rows (`.band-light`) and the popup stay light at night on purpose.
- Page opens at night then fades to day after ~1.4s (unless the visitor chose night).

## Gotchas
- Wall clock geometry is tied to the hero photo size (1567×1004): `--wx/--wy/--wf` on `.wall-face`. New hero photo = re-place the clock.
- Free faces render 6.5% smaller than Pro (`.tpl[data-tpl="free-black"] + .screen`) for a thicker black border.
- Alerts sign-up posts to FormSubmit (`SIGNUP_ENDPOINT` in index.html), which emails each address to hello@colorwerk.design; there is no mailing list/auto-send yet. FormSubmit needs a one-time activation click from that inbox, and the real address is still in the page source (swap for the alias FormSubmit gives). Move to Buttondown/Kit when a real list is wanted.
- Generated light modes (not Jim's exports): radius, versal, versal-pro, fahrplan-pro, raster. Replace with real exports when available.
- Garmin product photos are used for the device templates — check Garmin brand guidelines before launch.

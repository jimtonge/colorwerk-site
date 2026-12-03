# Backlog — colorwerk● website

## Done (Nov 2026)
- Homepage: hero with live wall clock, day/night mode (night intro → day), Pro grid, Kreuzberg band, Free rail, alerts box, footer
- Real face art for all 12 faces; popups with specs from Connect IQ listings + store links + Connect IQ badge
- Dark/Light switcher in popups; LUNAR "AOD to wake" GIF
- Transparent watch templates (no flash on mode switch)

## Open
- [x] Nav links (Pro Faces / Free Faces) unreadable over the door on wide screens: now two separate translucent (~55%) frosted pills matching the day/night toggle (index.html `.nav ul`). Checked 900–2560px, day + night, Chromium + Firefox.
- [x] **Homepage wall clock broken in Chrome / stalled in Firefox.** Cause: hands were rotated by ~1e10 deg (seconds since 1970 × 6). Browsers do transform maths in 32-bit floats, where that has a step of ~1000deg: Chrome's tick transition jumped to random angles, Firefox only moved every few minutes. Fix: running angle that starts at the real time and only adds forward deltas (`nextAngle` in index.html), so values stay small. Verified in Chromium and real Firefox (old build: Firefox seconds hand frozen at 0°; new build ticks and tracks real time) across minute/hour rollover. Not yet tested: desktop Chrome with GPU compositing (the 32-bit float case), Safari/WebKit.
- [x] Popups on phones: the Connect IQ button is now a bar pinned to the bottom of the sheet (`.fm-getw`, sticky), always on screen; it used to start ~140px below the fold. Desktop/tablet popups unchanged. Button has a resting shadow and a pressed state (sinks + shrinks); hover lift is mouse-only. Checked in Chromium + Firefox, long and short popups, night mode.
- [x] **SEO + AI-discoverability pass (done, on branch `seo-ai`).** What shipped:
  - Titles/descriptions: home "colorwerk● — watchfaces designed for Garmin"; each face has its own title + ≤160-char description. Canonical URLs, robots meta, theme-color.
  - A real page per face (`/faces/<id>/`): static specs, store link, breadcrumbs, links to all other faces. Cards on the home page link to them; a plain click still opens the popup, ctrl/cmd-click opens the page, old `#face` links still work.
  - Structured data (JSON-LD): Organization, WebSite, CollectionPage + ItemList on home; SoftwareApplication + BreadcrumbList per face.
  - `sitemap.xml`, `robots.txt` (all crawlers welcome, AI crawlers named; flip the training group to Disallow to opt out of training only), `llms.txt`, `404.html`.
  - Outline fixed: Pro/Free tier labels are real `<h2>`, card names `<h3>`. Image dimensions + lazy loading, hero image preloaded, better alt text.
  - Albert Sans self-hosted (`assets/fonts`, OFL) instead of Google Fonts: faster first paint, no IPs sent to Google.
  - Homepage verified pixel-identical before/after; Chromium + Firefox popup behaviour tested.
- [x] **Social sharing / link previews (done, on branch `seo-ai`).** Open Graph + Twitter card tags on every page; 1200×630 share image for the home page (the real hero) and one per face (watch + name + wordmark) in `assets/social/`. Favicon set: `favicon.svg`/`.ico`, apple-touch-icon, 192/512 icons, `site.webmanifest`.
- [ ] **Impressum** (legal notice) page, linked from the footer on every page. Required for a business site run from Berlin (Germany's DDG §5). Needs Jim's details: full name or company name, a street address people can be served at (not a PO box), an email (hello@colorwerk.design) and, if registered, VAT ID. Not legal advice: have it checked, and look at whether the Garmin line belongs there. Also needed alongside it: a short **Datenschutzerklärung** (privacy notice): the email sign-up stores addresses via FormSubmit, GoatCounter counts visits (cookie-free), and the site no longer calls Google Fonts. Footer links `/impressum/` and `/datenschutz/`, both in `sitemap.xml` or marked noindex.
- [ ] **After `seo-ai` is live (needs Jim, ~10 min):** add the site to Google Search Console and Bing Webmaster Tools and submit `https://www.colorwerk.design/sitemap.xml`; paste a link into the Facebook Sharing Debugger, LinkedIn Post Inspector and Google Rich Results Test (couldn't be run from the build sandbox); check GitHub Pages has "Enforce HTTPS" on.
- [ ] Workflow: after adding or editing a face, run `python3 tools/build.py` (pages, sitemap, llms.txt, JSON-LD) and, with the site served on :8000, `node tools/share-images.js` (share images + icons), then commit the results. See CLAUDE.md.
- [ ] Copy: per-face descriptions currently reuse the popup blurbs + a fixed "A free/Pro Garmin watch face by colorwerk●." ending (VERSAL's is short). Jim to write fuller ones in his voice; edit in `FACES`.
- [ ] Favicon is a placeholder (the brand stripe as a tile). Swap for a drawn mark if wanted (replace `favicon.svg`, rerun `share-images.js`).
- [ ] Pro faces: add price/offers to the structured data once prices are fixed (left out on purpose, not invented).
- [ ] Optional later: German version (`/de/` + hreflang), image sitemap, IndexNow ping on publish.
- [x] Garmin trademark line in the footer (home + face pages) and `llms.txt`: "Garmin and Connect IQ are trademarks of Garmin Ltd. or its subsidiaries." Standard attribution wording; revisit once Garmin's brand guidelines have been read.
- [ ] Alerts sign-up: form works via FormSubmit (emails each sign-up to hello@colorwerk.design). To check: that FormSubmit's one-time activation was clicked and a test sign-up arrives; then swap `SIGNUP_ENDPOINT` to the random alias so the address isn't in page source. Later: a real list (Buttondown/Kit) so sign-ups don't need adding by hand.
- [ ] Real light-mode exports for RADIUS, VERSAL, VERSAL pro, FAHRPLAN pro, RASTER (currently generated)
- [ ] Higher-res exports for faces that came from 500px thumbnails (FUNKHAUS, VERSAL, VOKAB)
- [ ] Studio page / section content
- [ ] Instagram account (link already in footer: instagram.com/colorwerk.design)
- [x] Custom domain (www.colorwerk.design via CNAME)
- [x] Favicon + social share image (placeholder favicon, see above)
- [ ] Check Garmin brand guidelines for product photo + badge use

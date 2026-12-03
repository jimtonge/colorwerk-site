# Backlog — colorwerk● website

## Done (Nov 2026)
- Homepage: hero with live wall clock, day/night mode (night intro → day), Pro grid, Kreuzberg band, Free rail, alerts box, footer
- Real face art for all 12 faces; popups with specs from Connect IQ listings + store links + Connect IQ badge
- Dark/Light switcher in popups; LUNAR "AOD to wake" GIF
- Transparent watch templates (no flash on mode switch)

## Open
- [x] Nav links (Pro Faces / Free Faces) unreadable over the door on wide screens: now a frosted pill matching the day/night toggle (index.html `.nav ul`). Checked 900–2560px, day + night, Chromium + Firefox.
- [x] **Homepage wall clock broken in Chrome / stalled in Firefox.** Cause: hands were rotated by ~1e10 deg (seconds since 1970 × 6). Browsers do transform maths in 32-bit floats, where that has a step of ~1000deg: Chrome's tick transition jumped to random angles, Firefox only moved every few minutes. Fix: running angle that starts at the real time and only adds forward deltas (`nextAngle` in index.html), so values stay small. Verified in Chromium and real Firefox (old build: Firefox seconds hand frozen at 0°; new build ticks and tracks real time) across minute/hour rollover. Not yet tested: desktop Chrome with GPU compositing (the 32-bit float case), Safari/WebKit.
- [ ] **ASAP — SEO + AI-discoverability pass (whole site).** Aim: solid, not token.
  - SEO: unique `<title>` + meta description, canonical, one `<h1>` and sane heading order, `sitemap.xml`, `robots.txt`, Open Graph/Twitter cards (needs the social share image below), JSON-LD (Organization/WebSite, SoftwareApplication per face), alt text on all face/watch images, image dimensions + lazy-loading, Core Web Vitals check, `lang`/hreflang (EN/DE?), real `<a href>` links for each face (popups are currently hash-driven and invisible to crawlers).
  - AI: `llms.txt`, explicit allow rules for AI crawlers in `robots.txt` (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, etc.), face specs/descriptions present in static HTML instead of only in the `FACES` JS object, clear entity facts (studio name, Berlin/Kreuzberg, Garmin Connect IQ, store links).
  - Depends on: custom domain, favicon + social share image (both already below).
  - Naming: site name is "colorwerk●" / "colorwerk design", never "Studio" (browser tab title fixed; keep it in og:site_name, schema `name`, share cards). The tab title is currently just the brand; give it a descriptive suffix in the SEO pass.
  - Tidy: popup image `#fm-img` ships with no `src` until a face opens (empty-src img is invalid markup; set it from JS only, or use a 1×1 placeholder).
- [ ] **ASAP — Social sharing / link previews.** Links to the site (and to individual faces) should unfurl nicely everywhere: iMessage, WhatsApp, Slack, Instagram DMs, X, LinkedIn, Facebook, Bluesky, Mastodon, Discord.
  - Open Graph + Twitter Card tags (`og:title/description/image/url/type/site_name/locale`, `twitter:card=summary_large_image`), with `og:image:width/height/alt`.
  - Share image 1200×630 (hero-based, brand-led), plus per-face share images (face on watch template) so each face link has its own preview.
  - Per-face previews need real URLs: popups are hash-driven (`#name`) and the static host can't vary meta tags per hash, so this needs per-face pages (e.g. `/faces/lunar/`) or a share-specific path. Decide approach.
  - Hand-written descriptions: site-level (~155 chars) and one per face, in Jim's voice. Draft for approval, don't invent specs.
  - Favicon set: `favicon.ico`, SVG, `apple-touch-icon` 180px, `site.webmanifest`, `theme-color` (day/night).
  - Test with Facebook Sharing Debugger, LinkedIn Post Inspector, Bluesky/Slack/WhatsApp paste. Note: platforms cache previews, so get the tags right before launch.
- [ ] Wire alerts sign-up to a mailing service (Buttondown is simplest)
- [ ] Real light-mode exports for RADIUS, VERSAL, VERSAL pro, FAHRPLAN pro, RASTER (currently generated)
- [ ] Higher-res exports for faces that came from 500px thumbnails (FUNKHAUS, VERSAL, VOKAB)
- [ ] Studio page / section content
- [ ] Instagram account (link already in footer: instagram.com/colorwerk.design)
- [ ] Custom domain
- [ ] Favicon + social share image
- [ ] Check Garmin brand guidelines for product photo + badge use

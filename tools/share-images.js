#!/usr/bin/env node
/*
 * Makes the link-preview images and the icons. Needs Playwright (Chromium) and the site served at http://localhost:8000:
 *
 *     python3 -m http.server 8000 &        # in the repo root
 *     node tools/share-images.js
 *
 * Writes assets/social/og-home.jpg + og-<face>.jpg (1200x630, what WhatsApp/iMessage/Slack/LinkedIn/X/Bluesky show),
 * assets/social/logo-512.png, icon-192.png, icon-512.png, apple-touch-icon.png (repo root, favicon.ico is made from icon-512.png with Pillow, see backlog).
 * Face cards are drawn from the same device templates and face art as the site. Re-run when a face is added or its art changes,
 * then run tools/build.py.
 */
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..'), SITE = 'http://localhost:8000';
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const FACES = JSON.parse(html.slice(html.indexOf('const FACES = ') + 14, html.indexOf('\n};', html.indexOf('const FACES = ')) + 2));
const WORDMARK = html.match(/<svg class="wordmark".*?<\/svg>/s)[0];
const CARDS = {};
for (const m of html.matchAll(/<a class="face" href="faces\/([a-z-]+)\/".*?<\/a>/gs)) {
  CARDS[m[1]] = { tpl: m[0].match(/data-tpl="([^"]+)"/)[1], img: m[0].match(/<img src="([^"]+)"/)[1] };
}
const ACCENT = { 'var(--cw-orange)': '#f5a93a', 'var(--cw-cyan)': '#57c0d4', 'var(--cw-pink)': '#ef607e', 'var(--cw-mono)': '#1d1c1a' };
fs.mkdirSync(path.join(ROOT, 'assets/social'), { recursive: true });

const faceCard = (id) => {
  const f = FACES[id], c = CARDS[id];
  const units = f.name.length + (f.pro ? 3.2 : 0), fs = Math.min(80, Math.round(490 / (units * 0.82)));   // fit the name + 'pro' in the text column
  const free = c.tpl === 'free-black';           // free watch renders the face 6.5% smaller, same as the site
  return `<!doctype html><meta charset=utf-8><style>
  @font-face{font-family:"Albert Sans";font-weight:300 800;src:url(${SITE}/assets/fonts/albert-sans-latin-wght-normal.woff2) format("woff2")}
  *{box-sizing:border-box}body{margin:0;width:1200px;height:630px;background:#f2eeea;color:#1d1c1a;font-family:"Albert Sans",sans-serif;position:relative;overflow:hidden}
  .stripe{position:absolute;left:0;top:0;bottom:0;width:20px;background:linear-gradient(#f5a93a 0 25%,#57c0d4 0 50%,#ef607e 0 75%,#0e0e0c 0)}
  .device{position:absolute;left:130px;top:35px;width:442px;height:560px}
  .tpl{position:absolute;inset:0;background:url(${SITE}/assets/watches/${c.tpl}.webp) 0 0/100% 100% no-repeat}
  .screen{position:absolute;left:${free ? 24.28 : 22.5}%;top:${free ? 28.38 : 26.97}%;width:${free ? 51.43 : 55}%;aspect-ratio:1;border-radius:50%;overflow:hidden;background:#060607}
  .screen img{position:absolute;inset:0;width:100%;height:100%}
  .txt{position:absolute;left:650px;top:170px;right:60px}
  .code{font-size:22px;letter-spacing:.14em;color:#3a3835}
  .name{font-weight:500;font-size:${fs}px;letter-spacing:.14em;line-height:1.1;margin-top:8px;white-space:nowrap}
  .name em{font-style:italic;font-weight:300;letter-spacing:0;margin-left:.3em;text-transform:lowercase}
  .bar{display:block;height:8px;width:150px;background:${ACCENT[f.c]};margin:26px 0 30px}
  .sub{font-size:34px;font-weight:300;color:#3a3835}
  .logo{position:absolute;left:650px;bottom:52px;height:30px}.logo svg{height:30px;width:auto;display:block}
  </style><div class=stripe></div>
  <div class=device><span class=tpl></span><div class=screen><img src="${SITE}/${c.img}"></div></div>
  <div class=txt><div class=code>${f.code} · ${f.pro ? 'PRO FACE' : 'FREE FACE'}</div>
  <div class=name>${f.name}${f.pro ? '<em>pro</em>' : ''}</div><span class=bar></span><div class=sub>Watch face for Garmin</div></div>
  <div class=logo>${WORDMARK}</div>`;
};

(async () => {
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 1200, height: 630 } });
  const shot = (name) => page.screenshot({ path: path.join(ROOT, 'assets/social', name), type: 'jpeg', quality: 88 });

  // homepage card = the real hero, nav and toggle hidden so it reads as a poster
  await page.route(/gc\.zgo\.at/, r => r.abort());
  await page.goto(SITE + '/'); await page.waitForTimeout(3000);
  await page.addStyleTag({ content: '.mode,.nav ul{display:none!important}.hero{min-height:630px!important}' });
  await page.evaluate(() => window.scrollTo(0, 0)); await page.waitForTimeout(300);
  await shot('og-home.jpg');

  // one card per face; document.write keeps the localhost origin so the site's assets load
  await page.goto(SITE + '/404.html');
  for (const id of Object.keys(FACES)) {
    await page.evaluate(h => { document.open(); document.write(h); document.close(); }, faceCard(id));
    await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); });
    await page.waitForTimeout(150);
    await shot(`${id}.jpg`);
  }

  // icons from favicon.svg
  const svg = fs.readFileSync(path.join(ROOT, 'favicon.svg'), 'utf8');
  for (const [file, size] of [['assets/social/logo-512.png', 512], ['icon-512.png', 512], ['icon-192.png', 192], ['apple-touch-icon.png', 180], ['tools/.icon-48.png', 48]]) {
    const p = await b.newPage({ viewport: { width: size, height: size } });
    await p.goto(SITE + '/404.html');
    await p.evaluate(([s, n]) => { document.open(); document.write(`<body style="margin:0;background:transparent">${s.replace('<svg ', `<svg width="${n}" height="${n}" `)}</body>`); document.close(); }, [svg, size]);
    // iOS draws apple-touch-icon on its own mask, so it ships full-bleed (no transparent corners)
    if (file === 'apple-touch-icon.png') await p.addStyleTag({ content: 'svg rect[rx]{rx:0!important}' });
    await p.screenshot({ path: path.join(ROOT, file), omitBackground: file !== 'apple-touch-icon.png' });
    await p.close();
  }
  await b.close();
  console.log('done');
})();

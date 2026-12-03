#!/usr/bin/env python3
"""
Generates everything search engines and AI crawlers read, from the FACES data in index.html.

    python3 tools/build.py

Writes:  faces/<id>/index.html (one static page per face), sitemap.xml, llms.txt,
         and the JSON-LD block inside index.html (between the build:jsonld markers).
Run it after adding or editing a face in FACES, then commit the results. Safe to re-run.
No dependencies beyond Python 3.

Why static pages: the popup on the homepage is JS + #hash, which crawlers and link-preview bots can't see
(they never send the #hash, and don't run the script). Each face gets a real URL with its own title,
description, share image and structured data. The homepage cards link to these; a plain click still opens the popup.
"""
import datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://www.colorwerk.design"          # matches CNAME
BRAND = "colorwerk●"
INSTAGRAM = "https://www.instagram.com/colorwerk.design/"
TIKTOK = "https://www.tiktok.com/@colorwerk.design"
TODAY = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()

def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def write(p, s):
    full = os.path.join(ROOT, p); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(s)
esc = lambda s: html.escape(s, quote=True)

index = read("index.html")

# ---- face data: FACES object + per-card device template / image -------------------------------------------------
i = index.index("const FACES = "); j = index.index("\n};", i)
FACES = json.loads(index[i + len("const FACES = "): j + 2])
ORDER = list(FACES)                      # page order = popup prev/next order
CARD = {}
for m in re.finditer(r'<a class="face" href="faces/([a-z-]+)/".*?</a>', index, flags=re.S):
    c = m.group(0)
    CARD[m.group(1)] = dict(
        tpl=re.search(r'data-tpl="([^"]+)"', c).group(1),
        img=re.search(r'<img src="([^"]+)"', c).group(1),
        night=(re.search(r'data-night="([^"]+)"', c) or [None, None])[1])
assert set(CARD) == set(FACES), "cards and FACES are out of step"

ACCENT = {"var(--cw-orange)": "#f5a93a", "var(--cw-cyan)": "#57c0d4", "var(--cw-pink)": "#ef607e", "var(--cw-mono)": "#1d1c1a"}
label = lambda f: f["name"] + (" Pro" if f["pro"] else "")
url_of = lambda fid: f"{BASE}/faces/{fid}/"
og_of = lambda fid: f"{BASE}/assets/social/{fid}.jpg"

def trim(s, n):
    if len(s) <= n: return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(",;:—-")
    return cut + "…"

def meta_desc(f):
    """Face blurb + a fixed tail that says what it is and who made it, kept to 160 chars (the blurb is trimmed, never the tail)."""
    tail = f"A {'Pro' if f['pro'] else 'free'} Garmin watch face by {BRAND}."
    d = f["desc"].strip()
    room = 160 - len(tail) - 1
    return f"{trim(d, room)} {tail}" if len(d) > room else f"{d} {tail}"

# ---- CSS for the face pages, lifted from index.html so they match ------------------------------------------------
def split_rules(css):
    """Top-level CSS rules as (selector, body); @media bodies are kept whole."""
    out, k, n = [], 0, len(css)
    while k < n:
        while k < n and css[k] in " \n\t": k += 1
        if css.startswith("/*", k):
            e = css.find("*/", k); k = n if e < 0 else e + 2; continue
        b = css.find("{", k)
        if b < 0: break
        sel, depth, e = css[k:b].strip(), 1, b + 1
        while e < n and depth:
            if css[e] == "{": depth += 1
            elif css[e] == "}": depth -= 1
            e += 1
        out.append((sel, css[b + 1:e - 1])); k = e
    return out

KEEP = re.compile(r"^(:root|\*|body|img$|\[hidden\]|a$|a:|\.sr$|\.wrap|\.logo|\.wordmark|footer|\.device|\.tpl|\.screen)")
def pick(css):
    kept = []
    for sel, body in split_rules(css):
        if sel.startswith("@media"):
            inner = pick(body)
            if inner.strip(): kept.append(f"{sel}{{{inner}}}")
        elif sel.startswith("@") or sel.startswith("html.night"): continue
        elif any(KEEP.match(s.strip()) for s in sel.split(",")): kept.append(f"{sel}{{{body}}}")
    return "\n".join(kept)

main_css = re.search(r"<style>(.*?)</style>", index, flags=re.S).group(1)
SHARED_CSS = pick(main_css)
WORDMARK = re.search(r'<svg class="wordmark".*?</svg>', index, flags=re.S).group(0)
FOOTER = re.search(r"<footer>.*?</footer>", index, flags=re.S).group(0)
HEAD_ICONS = f'''<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#f2eeea">'''

FACE_CSS = """
.top{display:flex;align-items:center;justify-content:space-between;padding-block:var(--nav-pad);padding-left:calc(var(--stripe-w) + 14px);padding-right:max(24px,env(safe-area-inset-right,0px));position:relative}
.top::before{content:"";position:absolute;top:0;left:0;width:var(--stripe-w);height:calc(2 * var(--nav-pad) + var(--logo-h));background:linear-gradient(var(--cw-orange) 0 25%,var(--cw-cyan) 0 50%,var(--cw-pink) 0 75%,var(--cw-black) 0)}
.top ul{list-style:none;display:flex;gap:8px;margin:0;padding:0;font-size:14px;position:relative;top:0}
.top ul a{display:block;line-height:20px;padding:1px 16px;border:1px solid color-mix(in srgb,var(--ink) 28%,transparent);border-radius:999px;background:color-mix(in srgb,var(--paper) 55%,transparent);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);transition:background-color .25s,border-color .25s}
.top ul a:hover{background:color-mix(in srgb,var(--paper) 82%,transparent);border-color:color-mix(in srgb,var(--ink) 45%,transparent)}
.crumbs{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink-soft);padding-top:28px}
.crumbs a:hover{text-decoration:underline}.crumbs span{opacity:.6;margin:0 .5em}
.fp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(32px,6vw,96px);align-items:center;padding-block:clamp(32px,5vw,72px)}
.fp .device{max-width:min(440px,100%);margin-inline:auto}
.fp .code{font-size:12px;letter-spacing:.14em;color:var(--ink-soft)}
.fp h1{font-weight:500;font-size:clamp(34px,4.6vw,56px);letter-spacing:.14em;line-height:1.1;margin:6px 0 0}
.fp h1 em{font-style:italic;font-weight:300;letter-spacing:0;text-transform:lowercase;margin-left:.35em}
.fp .bar{display:block;height:3px;width:96px;margin:18px 0 26px;background:var(--c)}
.fp .lede{font-size:clamp(18px,1.6vw,21px);max-width:34ch;margin:0 0 26px}
.fp h2{font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--ink-soft);font-weight:500;margin:0 0 12px}
.chips{list-style:none;margin:0 0 26px;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.chips li{border:1px solid var(--hair);border-radius:999px;padding:4px 13px;font-size:13.5px}
.fp .opts{margin:0 0 28px;font-size:15px;color:var(--ink-soft)}
.get{display:inline-flex;align-items:center;gap:14px}.get img{height:46px;width:auto;display:block}
.get small{font-size:13px;color:var(--ink-soft)}
.pn{display:flex;justify-content:space-between;gap:24px;margin-top:40px;padding-top:20px;border-top:1px solid var(--hair);font-size:14px;letter-spacing:.12em;text-transform:uppercase}
.pn a:hover{text-decoration:underline}
.more{padding-block:clamp(32px,5vw,64px);border-top:1px solid var(--hair);margin-bottom:clamp(48px,6vw,88px)}
.more h2{font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--ink-soft);font-weight:500;margin:0 0 18px}
.more ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px 28px}
.more a{display:flex;gap:12px;align-items:baseline;padding:6px 0;border-bottom:1px solid var(--hair)}
.more a small{font-size:12px;letter-spacing:.14em;color:var(--ink-soft)}
.more a:hover{border-color:var(--ink)}
@media (max-width:760px){.fp{grid-template-columns:1fr}.top ul{display:none}}
"""

def sub(fid, n):
    j = ORDER.index(fid) + n
    return ORDER[j] if 0 <= j < len(ORDER) else None

def face_page(fid):
    f, c = FACES[fid], CARD[fid]
    lab, url = label(f), url_of(fid)
    title = f"{lab} — Garmin watch face by {BRAND}"
    desc = meta_desc(f)
    tier = "Pro faces" if f["pro"] else "Free faces"
    tier_anchor = "pro" if f["pro"] else "free"
    accent = f["c"]
    store = f["store"] if f["store"].startswith("http") else None
    variants = [v[0] for v in f.get("variants", [])]
    prev_, next_ = sub(fid, -1), sub(fid, 1)
    graph = [{
        "@type": "SoftwareApplication", "@id": url + "#app", "name": lab,
        "description": f["desc"].strip(), "url": url, "image": og_of(fid),
        "applicationCategory": "LifestyleApplication", "applicationSubCategory": "Watch face",
        "operatingSystem": "Garmin Connect IQ",
        "featureList": f["spec"], "isAccessibleForFree": (not f["pro"]),
        "inLanguage": "en", "author": {"@id": BASE + "/#org"}, "publisher": {"@id": BASE + "/#org"},
        **({"downloadUrl": store, "installUrl": store} if store else {}),
    }, {
        "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": BRAND, "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": tier, "item": f"{BASE}/#{tier_anchor}"},
            {"@type": "ListItem", "position": 3, "name": lab, "item": url}]}]
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    chips = "".join(f"<li>{esc(s)}</li>" for s in f["spec"])
    opts = f'<p class="opts">Colourways: {esc(", ".join(variants))}.</p>' if variants else ""
    get = (f'<a class="get" href="{esc(store)}" target="_blank" rel="noopener">'
           f'<img src="/assets/connect-iq-badge-black.svg" alt="Get {esc(lab)} on Garmin Connect IQ" width="160" height="46"></a>'
           if store else '<p class="opts">Coming soon to Connect IQ.</p>')
    def navlink(x, cls):
        if not x: return "<span></span>"
        g = FACES[x]; t = label(g)
        return f'<a href="/faces/{x}/" rel="{cls}">{"← " if cls=="prev" else ""}{esc(t)}{" →" if cls=="next" else ""}</a>'
    others = "".join(f'<li><a href="/faces/{x}/"><small>{esc(FACES[x]["code"])}</small>{esc(label(FACES[x]))}</a></li>'
                     for x in ORDER if x != fid)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{url}">
{HEAD_ICONS}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_of(fid)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(lab)} Garmin watch face by {BRAND}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{og_of(fid)}">
<meta name="twitter:image:alt" content="{esc(lab)} Garmin watch face by {BRAND}">
<link rel="preload" href="/assets/fonts/albert-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{{font-family:"Albert Sans";font-style:normal;font-weight:300 800;font-display:swap;src:url(/assets/fonts/albert-sans-latin-wght-normal.woff2) format("woff2")}}
{SHARED_CSS.replace("url(assets/", "url(/assets/")}
{FACE_CSS}
</style>
<script type="application/ld+json">
{jsonld}
</script>
</head>
<body>
<!-- GENERATED by tools/build.py from FACES in index.html. Edit the data there, then re-run the script; edits here are overwritten. -->
<header class="top">
  <a class="logo" href="/" aria-label="{BRAND} home">{WORDMARK}</a>
  <ul><li><a href="/#pro">Pro Faces</a></li><li><a href="/#free">Free Faces</a></li></ul>
</header>
<main class="wrap" style="--c:{accent}">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">{BRAND}</a><span>/</span><a href="/#{tier_anchor}">{tier}</a><span>/</span><span aria-current="page" style="opacity:1;margin:0">{esc(lab)}</span></nav>
  <article class="fp">
    <div class="fp-art"><div class="device"><span class="tpl" data-tpl="{c["tpl"]}"></span><div class="screen"><img src="/{c["img"]}" alt="{esc(lab)} Garmin watch face on a watch, by {BRAND}" width="600" height="600"></div></div></div>
    <div class="fp-body">
      <div class="code">{esc(f["code"])} · {"Pro face" if f["pro"] else "Free face"}</div>
      <h1>{esc(f["name"])}{"<em>pro</em>" if f["pro"] else ""}<span class="sr"> — Garmin watch face by {BRAND}</span></h1>
      <span class="bar"></span>
      <p class="lede">{esc(f["desc"].strip())}</p>
      <h2>Features</h2>
      <ul class="chips">{chips}</ul>
      {opts}
      {get}
      <nav class="pn" aria-label="More faces">{navlink(prev_, "prev")}{navlink(next_, "next")}</nav>
    </div>
  </article>
  <section class="more" aria-labelledby="more-h">
    <h2 id="more-h">More {BRAND} watch faces for Garmin</h2>
    <ul>{others}</ul>
  </section>
</main>
{FOOTER.replace('href="#pro"', 'href="/#pro"').replace('href="#free"', 'href="/#free"').replace('<a class="logo" href="#"', '<a class="logo" href="/"')}
<script data-goatcounter="https://colorwerk.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
'''

# ---- home JSON-LD ------------------------------------------------------------------------------------------------
def home_jsonld():
    org = {"@type": "Organization", "@id": BASE + "/#org", "name": BRAND,
           "alternateName": ["colorwerk", "colorwerk design"], "url": BASE + "/",
           "logo": {"@type": "ImageObject", "url": BASE + "/assets/social/logo-512.png", "width": 512, "height": 512},
           "description": "A design studio in Kreuzberg, Berlin, making watch faces for Garmin smartwatches, published on Garmin Connect IQ.",
           "address": {"@type": "PostalAddress", "addressLocality": "Berlin", "addressRegion": "Kreuzberg", "addressCountry": "DE"},
           "sameAs": [INSTAGRAM, TIKTOK]}
    site = {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": BRAND,
            "alternateName": ["colorwerk design"], "inLanguage": "en", "publisher": {"@id": BASE + "/#org"}}
    page = {"@type": "CollectionPage", "@id": BASE + "/#page", "url": BASE + "/", "name": f"{BRAND} — watchfaces designed for Garmin",
            "isPartOf": {"@id": BASE + "/#site"}, "about": {"@id": BASE + "/#org"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": BASE + "/assets/social/og-home.jpg", "width": 1200, "height": 630},
            "mainEntity": {"@id": BASE + "/#faces"}}
    items = {"@type": "ItemList", "@id": BASE + "/#faces", "name": f"{BRAND} watch faces for Garmin",
             "numberOfItems": len(ORDER),
             "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": url_of(fid), "name": label(FACES[fid])}
                                 for n, fid in enumerate(ORDER)]}
    return json.dumps({"@context": "https://schema.org", "@graph": [org, site, page, items]}, ensure_ascii=False, indent=1)

def inject_home():
    global index
    block = f'<!-- build:jsonld (generated by tools/build.py) -->\n<script type="application/ld+json">\n{home_jsonld()}\n</script>\n<!-- /build:jsonld -->'
    pat = re.compile(r"<!-- build:jsonld.*?<!-- /build:jsonld -->", re.S)
    if not pat.search(index): sys.exit("index.html is missing the <!-- build:jsonld --> markers")
    index = pat.sub(lambda m: block, index)
    write("index.html", index)

# ---- sitemap + llms.txt ------------------------------------------------------------------------------------------
def sitemap():
    urls = [(BASE + "/", "1.0")] + [(url_of(f), "0.8") for f in ORDER]
    body = "\n".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>" for u, p in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'

def llms():
    def line(fid):
        f = FACES[fid]
        return f"- [{label(f)}]({url_of(fid)}): {f['desc'].strip()} ({', '.join(f['spec'][:5])})"
    pro = "\n".join(line(x) for x in ORDER if FACES[x]["pro"])
    free = "\n".join(line(x) for x in ORDER if not FACES[x]["pro"])
    return f"""# {BRAND}

> {BRAND} (also written "colorwerk" or "colorwerk design") is a design studio in Kreuzberg, Berlin, making watch faces for Garmin smartwatches. The faces are published on the Garmin Connect IQ store. There are {len(ORDER)} faces: {sum(not FACES[x]["pro"] for x in ORDER)} free and {sum(FACES[x]["pro"] for x in ORDER)} Pro.

Naming: the brand is "{BRAND}" (lower case, with a dot) or "colorwerk design". It is not "Colorwerk Studio". Garmin and Connect IQ are trademarks of Garmin Ltd.

## Pro faces
{pro}

## Free faces
{free}

## Site
- [Home]({BASE}/): overview of all faces, with previews and links to the Connect IQ store
- [Sitemap]({BASE}/sitemap.xml)

## Elsewhere
- [Instagram]({INSTAGRAM})
- [TikTok]({TIKTOK})
"""

if __name__ == "__main__":
    for fid in ORDER: write(f"faces/{fid}/index.html", face_page(fid))
    inject_home()
    write("sitemap.xml", sitemap())
    write("llms.txt", llms())
    print(f"built {len(ORDER)} face pages, sitemap.xml, llms.txt, homepage JSON-LD")
    for fid in ORDER:
        print(f"  {fid:14} desc {len(meta_desc(FACES[fid])):3} chars   title {len(label(FACES[fid])) + 31:3}")

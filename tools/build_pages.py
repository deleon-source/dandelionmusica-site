#!/usr/bin/env python3
"""Builds one page per release (music/<slug>/), sitemap.xml and robots.txt from data/releases.json.
Run after every edit to data/releases.json:  python3 tools/build_pages.py"""
import json, re, html, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://dandelionmusica.com"
MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
LABELS = {"presave":"Pre-save","traxsource":"Traxsource","beatport":"Beatport","spotify":"Spotify","apple":"Apple Music",
          "youtube":"YouTube","soundcloud":"SoundCloud","bandcamp":"Bandcamp","smartlink":"All stores","free":"Free download"}
ORDER = ["presave","smartlink","spotify","apple","traxsource","beatport","youtube","soundcloud","bandcamp","free"]

def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
def e(s): return html.escape(str(s or ""), quote=True)
def title_html(t):
    """"As We Live (Caveman Mix)" shows the mix name on its own smaller line (same rule as app.js)."""
    m = re.match(r"^(.+?)\s*\((.+)\)$", t)
    return f'{e(m[1])} <span class="mix">({e(m[2])})</span>' if m else e(t)
def long_date(iso):
    y, m, d = iso.split("-"); return f"{MONTHS[int(m)-1]} {int(d)}, {y}"

def page(r, today):
    s = slug(r["title"]); url = f"{SITE}/music/{s}/"
    up = r.get("status") == "upcoming" and r.get("date", "") > today
    genre = r.get("genre"); date = r.get("date")
    when = (f"out {long_date(date)}" if up else f"released {long_date(date)}") if date else ""
    desc = f'{r["title"]} by {r["artists"]}' + (f", {"an" if genre[0] in "AEIOU" else "a"} {genre} release" if genre else "") + " on Dandelion Musica" + (f", {when}" if when else "") + "."
    if up and r.get("preorderDate"):
        desc += f' Exclusive pre-order on Traxsource from {long_date(r["preorderDate"])}.'
    L = r.get("links", {})
    def label(k):
        if k == "traxsource": return "Pre-order on Traxsource" if up else "Buy on Traxsource"
        if k == "beatport": return "Buy on Beatport"
        return LABELS[k]
    btns = "".join(
        f'<a class="btn {"btn-main" if i == 0 else "btn-ghost"}" href="{e(L[k])}" target="_blank" rel="noopener">{e(label(k))}<span class="sr-only"> (opens in new tab)</span></a>'
        for i, k in enumerate([k for k in ORDER if L.get(k)]))
    audio = f'<audio class="rp-audio" controls preload="none" src="/{e(r["preview"])}"></audio><p class="rp-small">30-second preview</p>' if r.get("preview") else ""
    ld = {"@context":"https://schema.org","@type":"MusicRecording","name":r["title"],"url":url,
          "byArtist":{"@type":"MusicGroup","name":r["artists"]},"image":f'{SITE}/{r["cover"]}',
          "recordLabel":{"@type":"Organization","name":"Dandelion Musica","url":SITE}}
    if genre: ld["genre"] = genre
    if date: ld["datePublished"] = date
    if L: ld["sameAs"] = [L[k] for k in ORDER if L.get(k)]
    chip = (("Out " + long_date(date)) if up else ("Released " + long_date(date))) if date else "Dandelion Musica"
    if genre: chip += " · " + genre
    title = f'{r["title"]} – {r["artists"]} | Dandelion Musica'
    return s, f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#0E0A07">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="music.song">
<meta property="og:site_name" content="Dandelion Musica">
<meta property="og:title" content="{e(r['title'] + ' – ' + r['artists'])}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{e(r['cover'])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="/assets/lion-disc.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=2">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600;700&display=swap" media="print" onload="this.media='all'">
<link rel="stylesheet" href="/assets/style.css?v=12">
</head>
<body class="rp-body">
<a class="skip" href="#main">Skip to main content</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="/" aria-label="Dandelion Musica home"><img src="/assets/ddm-mark.svg" alt="" width="104" height="38"><span>Dandelion<br>Musica</span></a>
    <nav class="nav" aria-label="Main"><a href="/#releases">Releases</a><a href="/#artists">Artists</a><a href="/#news">News</a><a href="/#about">About</a></nav>
    <a class="btn btn-main btn-sm join-link" href="https://hypeddit.com/dandelionmusica" target="_blank" rel="noopener">Join the list</a>
  </div>
</header>
<main id="main" tabindex="-1">
  <section class="section rp">
    <div class="wrap rp-in">
      <img class="rp-cover" src="/{e(r['cover'])}" alt="{e(r['title'])} by {e(r['artists'])}, cover art" width="600" height="600">
      <div class="rp-copy">
        <p class="chip chip-clay">{e(chip)}</p>
        <h1>{title_html(r['title'])}</h1>
        <p class="hero-artist">{e(r['artists'])}</p>
        <p class="rp-desc">{e(desc)}</p>
        <div class="actions">{btns}</div>
        {audio}
        <p class="rp-small"><a href="/#releases">← All Dandelion Musica releases</a></p>
      </div>
    </div>
  </section>
</main>
<footer class="foot"><div class="wrap foot-in"><div class="foot-brand"><div class="foot-brand-row"><img src="/assets/ddm-logo.svg" alt="" width="150" height="72"><p>© {today[:4]} Dandelion Musica · Danny Deleon LLC</p></div></div></div></footer>
<script>if(location.hostname.indexOf("dandelionmusica.com")>-1){{!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");fbq("init","6256459517799445");fbq("track","PageView");fbq("track","ViewContent",{{content_name:{json.dumps(r['title'])}}});}}</script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "8cfe34632d2b411e863edfeef471873f"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""

def short_date(iso):
    y, m, d = iso.split("-"); return f"{MONTHS[int(m)-1]} {int(d)}"

def hero_pick(rel, today):
    up = sorted([r for r in rel if r.get("status") == "upcoming" and r.get("date", "") > today], key=lambda r: r["date"])
    return up[0] if up else sorted(rel, key=lambda r: r.get("date", ""), reverse=True)[0]

def patch_home(rel, today):
    """Keeps the homepage's static hero and share-preview (og:image) in step with the hero the page script picks,
    so link previews (iMessage, WhatsApp, Facebook) show the next release, not an old one."""
    r = hero_pick(rel, today)
    up = r.get("status") == "upcoming" and r.get("date", "") > today
    L = r.get("links", {}); btns = ""
    def a(href, label, cls): return f'<a class="btn {cls}" href="{e(href)}" target="_blank" rel="noopener">{e(label)}</a>'
    if up:
        if L.get("presave"): btns += a(L["presave"], "Pre-save", "btn-main")
        if L.get("traxsource") and r.get("preorderDate"):
            btns += a(L["traxsource"], ("Pre-order" if r["preorderDate"] <= today else "Pre-order " + short_date(r["preorderDate"])) + " on Traxsource", "btn-cream")
        meta = (f'Traxsource exclusive {short_date(r["preorderDate"])} · Everywhere {short_date(r["date"])}' if r.get("preorderDate") else f'Everywhere {long_date(r["date"])}')
        chip = "Out " + short_date(r["date"])
    else:
        listen = L.get("smartlink") or L.get("spotify") or L.get("presave")
        if listen: btns += a(listen, "Listen now", "btn-main")
        buy = L.get("traxsource") or L.get("beatport")
        if buy: btns += a(buy, "Buy on " + ("Traxsource" if L.get("traxsource") else "Beatport"), "btn-cream")
        meta = f'Released {long_date(r["date"])}' if r.get("date") else "Out now on Dandelion Musica"
        chip = "Out now"
    if r.get("genre"): chip += " · " + r["genre"]
    p = os.path.join(ROOT, "index.html"); h = open(p).read()
    h = re.sub(r'(<meta property="og:image" content=")[^"]*(">)', lambda m: f'{m.group(1)}{SITE}/{e(r["cover"])}{m.group(2)}', h, count=1)
    h = re.sub(r'(<img id="hero-cover" class="cover" src=")[^"]*(" alt=")[^"]*(")', lambda m: f'{m.group(1)}{e(r["cover"])}{m.group(2)}{e(r["title"])} cover art{m.group(3)}', h, count=1)
    h = re.sub(r'(<p class="chip chip-clay" id="hero-chip">)[^<]*(</p>)', lambda m: m.group(1)+e(chip)+m.group(2), h, count=1)
    h = re.sub(r'(<h1 id="hero-title">).*?(</h1>)', lambda m: m.group(1)+title_html(r["title"])+m.group(2), h, count=1)
    h = re.sub(r'(<p class="hero-artist" id="hero-artist">)[^<]*(</p>)', lambda m: m.group(1)+e(r["artists"])+m.group(2), h, count=1)
    h = re.sub(r'(<div class="actions" id="hero-actions">).*?(</div>)', lambda m: m.group(1)+btns+m.group(2), h, count=1, flags=re.S)
    h = re.sub(r'(<p class="meta" id="hero-meta">)[^<]*(</p>)', lambda m: m.group(1)+e(meta)+m.group(2), h, count=1)
    open(p, "w").write(h)
    return r

def main():
    today = datetime.date.today().isoformat()
    rel = json.load(open(os.path.join(ROOT, "data/releases.json")))["releases"]
    urls = [(SITE + "/", today)]
    for r in rel:
        s, doc = page(r, today)
        d = os.path.join(ROOT, "music", s); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(doc)
        urls.append((f"{SITE}/music/{s}/", today))
    hr = patch_home(rel, today)
    print("homepage hero + share preview:", hr["title"])
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"built {len(rel)} release pages + sitemap.xml + robots.txt")

if __name__ == "__main__": main()

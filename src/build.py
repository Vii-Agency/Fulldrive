# -*- coding: utf-8 -*-
"""Genereerib FullDrive.ee staatilise saidi.
Kasutus: python3 build.py <väljundkaust> [--preview]
--preview lisab sisemistele linkidele index.html (eelvaate jaoks); toodangus jäävad puhtad URL-id.
"""
import sys, os, json, shutil, html
from content import *

OUT = sys.argv[1]
PREVIEW = "--preview" in sys.argv
D = SITE["domain"]
LASTMOD = "2026-12-18"
esc = html.escape
PAGES = []  # sitemap
SEARCH = '<meta name="claude:search" content="Eelvaade autotöökoja mitmeleheküljelisest veebilehest, mis keskendub Land Roveri ja Jaguari hooldusele ja remondile Tartus. Tumedas grafiitvärvis premium-kujundus suurte pealkirjade, margikaartide, teenuselehtede, KKK ja hoolduspäringu vormiga. Sarnaneb esindusliku sõltumatu autoteeninduse kodulehega.">\n'

S_MAP = {s["slug"]: s for s in SERVICES}
B_NAME = dict(BRANDS)


def rel(depth, target):
    """target: 'teenused/diagnostika/' või '' (avaleht) või 'assets/x.css'"""
    pre = "../" * depth
    if target.startswith("assets/") or target.endswith((".txt", ".xml", ".svg", ".png")):
        return pre + target
    if "#" in target:
        path, frag = target.split("#", 1)
        frag = "#" + frag
    else:
        path, frag = target, ""
    url = pre + path
    if PREVIEW:
        url += "index.html"
    elif url == "":
        url = "./"
    return url + frag


def svg_icon(name):
    p = {
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
        "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "chip": '<rect x="6" y="6" width="12" height="12" rx="1.5"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
        "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5M8 7h7M8 11h7"/>',
        "manual": '<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5M8 13h8M8 17h5"/>',
        "check": '<path d="m5 12 5 5L20 7"/>',
        "wrench": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.1L3 17.7V21h3.3l6.3-6.3a4 4 0 0 0 5.1-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
    }[name]
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'


def photo(depth, src, alt, cls="", art="suv", eager=False, w=1600, h=1000):
    """Pilt koos tehnilise joonise varupildiga (kui fotofail puudub, kuvatakse joonis)."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<div class="ph ph--{art} {cls}"><img src="{rel(depth, src)}" alt="{esc(alt)}" width="{w}" height="{h}" '
            f'{load} decoding="async" onerror="this.remove()"></div>')


# ------------------------------------------------------------------ layout
NAV = [("teenused/", "Teenused"), ("automargid/land-rover/", "Land Rover"), ("automargid/jaguar/", "Jaguar"),
       ("automargid/", "Automargid"), ("meist/", "Meist"), ("galerii/", "Galerii"), ("kontakt/", "Kontakt")]


def header(depth, current):
    items = []
    for t, label in NAV:
        cls = []
        if t in ("automargid/land-rover/", "automargid/jaguar/"):
            cls.append("nav-marque")
        aria = ' aria-current="page"' if current == t else ""
        items.append(f'<li><a class="{" ".join(cls)}" href="{rel(depth, t)}"{aria}>{label}</a></li>')
    return f'''<a class="skip" href="#sisu">Liigu sisu juurde</a>
<div class="topbar"><div class="wrap topbar__in">
  <span class="topbar__spec"><span class="dot"></span>Land Roveri ja Jaguari spetsialist Tartus</span>
  <span class="topbar__meta"><a href="{SITE["phone_href"]}">{SITE["phone"]}</a><span class="sep">·</span>{SITE["hours"]}<span class="sep">·</span>{SITE["street"]}, {SITE["city"]}</span>
</div></div>
<header class="hdr" id="top"><div class="wrap hdr__in">
  <a class="brand" href="{rel(depth, "")}" aria-label="FullDrive Service avaleht"><img src="{rel(depth, "assets/logo-hele.png")}" alt="FullDrive Service" width="600" height="236"></a>
  <nav class="nav" aria-label="Peamenüü"><ul>{"".join(items)}</ul></nav>
  <a class="btn btn--sm btn--accent hdr__cta" href="{rel(depth, "kontakt/#paring")}">Broneeri aeg</a>
  <button class="burger" aria-expanded="false" aria-controls="mnav" aria-label="Ava menüü">{svg_icon("menu")}</button>
</div>
<nav class="mnav" id="mnav" aria-label="Mobiilimenüü" hidden><ul>{"".join(items)}</ul>
<a class="btn btn--accent" href="{rel(depth, "kontakt/#paring")}">Broneeri hooldus või remont</a></nav>
</header>'''


def footer(depth):
    svc = "".join(f'<li><a href="{rel(depth, "teenused/" + s["slug"] + "/")}">{s["title"]}</a></li>'
                  for s in SERVICES if s.get("key"))
    return f'''<footer class="ftr">
<div class="wrap">
  <div class="ftr__claim">
    <div><p class="eyebrow">FullDrive Service · Tartu</p>
    <p class="ftr__big">Land Rover ja Jaguar on meie <em>põhisuund.</em> <span>Lisaks hooldame ja remondime ka teisi automarke.</span></p></div>
    <a class="btn btn--accent" href="{rel(depth, "kontakt/#paring")}">Broneeri hooldus või remont {svg_icon("arrow")}</a>
  </div>
  <div class="ftr__grid">
    <div>
      <img class="ftr__logo" src="{rel(depth, "assets/logo-hele.png")}" alt="FullDrive Service" width="600" height="236" loading="lazy">
      <p>{SITE["legal"]}<br>Registrikood {SITE["regcode"]}<br>KMKR {SITE["vat"]}</p>
    </div>
    <div>
      <h2 class="ftr__h">Spetsialiseerumine</h2>
      <ul><li><a href="{rel(depth, "automargid/land-rover/")}">Land Roveri hooldus ja remont</a></li>
      <li><a href="{rel(depth, "automargid/jaguar/")}">Jaguari hooldus ja remont</a></li>
      <li><a href="{rel(depth, "automargid/")}">Teised automargid</a></li></ul>
    </div>
    <div>
      <h2 class="ftr__h">Teenused</h2>
      <ul>{svc}<li><a href="{rel(depth, "teenused/")}">Kõik teenused</a></li></ul>
    </div>
    <div>
      <h2 class="ftr__h">Kontakt</h2>
      <ul class="ftr__contact">
        <li>{svg_icon("pin")}<a href="{SITE["maps"]}" rel="noopener" target="_blank">{SITE["street"]}, {SITE["city"]}</a></li>
        <li>{svg_icon("phone")}<a href="{SITE["phone_href"]}">{SITE["phone"]}</a></li>
        <li>{svg_icon("mail")}<a href="mailto:{SITE["email"]}">{SITE["email"]}</a></li>
        <li>{svg_icon("clock")}{SITE["hours"]}</li>
      </ul>
      <img class="ftr__partner" src="{rel(depth, "assets/turvaline-partner.svg")}" alt="Eesti Võlausaldajate Liidu märk „Turvaline partner“" width="160" height="60" loading="lazy" onerror="this.remove()">
    </div>
  </div>
  <div class="ftr__legal">
    <p>FullDrive Service on sõltumatu autoteenindus ega ole Land Roveri ega Jaguari ametlik esindus. Land Rover, Range Rover, Defender, Discovery ja Jaguar on nende omanike kaubamärgid, mida kasutatakse ainult teenindatavate sõidukite kirjeldamiseks. Autofotod on illustreerivad (Unsplash).</p>
    <p>© {LASTMOD[:4]} {SITE["legal"]} · <a href="{rel(depth, "privaatsus/")}">Privaatsus</a></p>
  </div>
</div>
</footer>'''


def page(path, title, desc, body, current=None, schema=None, crumbs=None, og_img="assets/og-fulldrive.jpg"):
    """path: '' avaleht, 'teenused/' jne."""
    depth = path.count("/")
    url = D + "/" + path
    PAGES.append(path)
    ld = []
    if schema:
        ld += schema if isinstance(schema, list) else [schema]
    if crumbs:
        items = [{"@type": "ListItem", "position": 1, "name": "Avaleht", "item": D + "/"}]
        for i, (n, p) in enumerate(crumbs, start=2):
            items.append({"@type": "ListItem", "position": i, "name": n, "item": D + "/" + p})
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
    ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    crumb_html = ""
    if crumbs:
        parts = [f'<a href="{rel(depth, "")}">Avaleht</a>']
        for n, p in crumbs[:-1]:
            parts.append(f'<a href="{rel(depth, p)}">{esc(n)}</a>')
        parts.append(f'<span aria-current="page">{esc(crumbs[-1][0])}</span>')
        crumb_html = f'<nav class="crumbs wrap" aria-label="Asukoht">{"<span>/</span>".join(parts)}</nav>'
    doc = f'''<!doctype html>
<html lang="et">
<head>
<meta charset="utf-8">
<script>document.documentElement.classList.add("js")</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
{SEARCH if PREVIEW else ""}<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="et_EE">
<meta property="og:site_name" content="FullDrive Service">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{D}/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0e1315">
<link rel="icon" href="{rel(depth, "assets/favicon.svg")}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{rel(depth, "assets/apple-touch-icon.png")}">
<link rel="preload" href="{rel(depth, "assets/fonts/archivo-latin-standard-normal.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{rel(depth, "assets/styles.css")}?v=6">
{ld_html}</head>
<body>
{header(depth, current)}
<main id="sisu">
{crumb_html}
{body(depth)}
</main>
{footer(depth)}
<script src="{rel(depth, "assets/main.js")}?v=6" defer></script>
</body>
</html>'''
    fp = os.path.join(OUT, path, "index.html") if path != "404" else os.path.join(OUT, "404.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f:
        f.write(doc)


# ------------------------------------------------------------------ schema
BIZ = {
    "@context": "https://schema.org", "@type": "AutoRepair", "@id": D + "/#ettevote",
    "name": SITE["name"], "legalName": SITE["legal"], "url": D + "/",
    "logo": D + "/assets/logo.png", "image": D + "/assets/og-fulldrive.jpg",
    "description": "Land Roveri ja Jaguari hooldusele, diagnostikale ning remondile spetsialiseerunud autotöökoda Tartus. Hooldame ja remondime ka teisi automarke.",
    "slogan": "Land Rover ja Jaguar on meie põhisuund.",
    "telephone": SITE["phone"], "email": SITE["email"], "foundingDate": SITE["since"],
    "vatID": SITE["vat"], "taxID": SITE["regcode"],
    "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "addressLocality": SITE["city"], "addressCountry": "EE"},
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:30", "closes": "17:00"}],
    "areaServed": {"@type": "City", "name": "Tartu"},
    "knowsAbout": ["Land Rover hooldus", "Land Rover remont", "Range Rover remont", "Jaguar hooldus", "Jaguar remont", "autodiagnostika"],
    "hasMap": SITE["maps"], "sameAs": [SITE["maps"]],
    "employee": [{"@type": "Person", "name": m["name"], "jobTitle": m["role"], "telephone": m["phone"], "email": m["email"]} for m in TEAM],
}


def faq_schema(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


def service_schema(name, url, desc):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "serviceType": name,
            "description": desc, "url": D + "/" + url, "areaServed": {"@type": "City", "name": "Tartu"},
            "provider": {"@id": D + "/#ettevote"}}


# ------------------------------------------------------------------ jagatud blokid
def faq_html(faq, h="Korduma kippuvad küsimused", eyebrow="KKK"):
    items = "".join(f'<details class="faq__item"><summary><span>{esc(q)}</span><i aria-hidden="true"></i></summary><p>{esc(a)}</p></details>' for q, a in faq)
    return f'''<section class="sec" id="kkk"><div class="wrap faq">
<div class="sec__head"><p class="eyebrow">{eyebrow}</p><h2>{h}</h2></div>
<div class="faq__list reveal">{items}</div></div></section>'''


def form_html(depth, preset="", title="Hooldus- ja remondipäring", eyebrow="Päring", lead=None):
    lead = lead or "Kirjeldage, mida Teie auto vajab. Vaatame päringu üle ja võtame Teiega ühendust, et leppida kokku aeg."
    opts = ["Land Rover", "Jaguar", "Muu automark"]
    if preset and preset not in opts:
        opts.insert(2, preset)
    o = "".join(f'<option{" selected" if x == preset else ""}>{x}</option>' for x in opts)
    svc = "".join(f"<option>{s['title']}</option>" for s in SERVICES)
    return f'''<section class="sec sec--form" id="paring"><div class="wrap form-grid">
<div class="form-intro">
  <p class="eyebrow">{eyebrow}</p><h2>{title}</h2>
  <p>{lead}</p>
  <ol class="steps-mini"><li><b>1</b>Saadate päringu või helistate</li><li><b>2</b>Vaatame auto üle ja anname hinnapakkumise</li><li><b>3</b>Teeme kokkulepitud tööd ja selgitame üleandmisel tehtut</li></ol>
  <ul class="contact-list">
    <li>{svg_icon("phone")}<a href="{SITE["phone_href"]}">{SITE["phone"]}</a></li>
    <li>{svg_icon("mail")}<a href="mailto:{SITE["email"]}">{SITE["email"]}</a></li>
    <li>{svg_icon("pin")}<a href="{SITE["maps"]}" rel="noopener" target="_blank">{SITE["street"]}, {SITE["city"]}</a></li>
    <li>{svg_icon("clock")}{SITE["hours"]}</li>
  </ul>
</div>
<form class="form reveal" name="hoolduspaering" method="POST" action="{rel(depth, "kontakt/aitah/")}" data-netlify="true" netlify-honeypot="lisavali">
  <input type="hidden" name="form-name" value="hoolduspaering">
  <p class="hp"><label>Ära täida: <input name="lisavali"></label></p>
  <div class="f2">
    <label>Nimi<input name="nimi" autocomplete="name" required></label>
    <label>Telefon<input name="telefon" type="tel" autocomplete="tel" required></label>
  </div>
  <label>E-post<input name="epost" type="email" autocomplete="email"></label>
  <div class="f3">
    <label>Automark<select name="automark">{o}</select></label>
    <label>Mudel<input name="mudel" placeholder="nt Discovery 5"></label>
    <label>Aasta<input name="aasta" inputmode="numeric" placeholder="nt 2018"></label>
  </div>
  <div class="f2">
    <label>Reg-number või VIN<input name="regnr"></label>
    <label>Läbisõit<input name="labisoit" placeholder="nt 148 000 km"></label>
  </div>
  <label>Teenus<select name="teenus"><option>Hooldus või remont (täpsustan kirjelduses)</option>{svc}</select></label>
  <label>Kirjeldus<textarea name="kirjeldus" rows="4" placeholder="Hoolduse puhul teadaolev hooldusajalugu. Remondi puhul: millal ja kuidas probleem avaldub?"></textarea></label>
  <label class="consent"><input type="checkbox" name="nousolek" required> <span>Nõustun, et FullDrive Service kasutab minu andmeid päringule vastamiseks. <a href="{rel(depth, "privaatsus/")}">Privaatsus</a></span></label>
  <button class="btn btn--accent btn--block" type="submit">Saada päring {svg_icon("arrow")}</button>
</form>
</div></section>'''


def marque_cards(depth, h="h3"):
    return f'''<div class="marques">
  <a class="marque reveal" href="{rel(depth, "automargid/land-rover/")}">
    {photo(depth, LR["img"], LR["img_alt"], art="suv", w=1527, h=789)}
    <div class="marque__body">
      <p class="marque__tag">01 · Põhisuund</p>
      <{h} class="marque__h">Land Roveri hooldus ja remont</{h}>
      <p>Diagnostika, korraline hooldus, tehniliste rikete tuvastamine ja remont. Defender, Discovery, Range Rover ja teised mudelid.</p>
      <span class="btn btn--ghost">Land Roveri teenused {svg_icon("arrow")}</span>
    </div>
  </a>
  <a class="marque reveal" href="{rel(depth, "automargid/jaguar/")}">
    {photo(depth, JAG["img"], JAG["img_alt"], art="coupe", w=1527, h=789)}
    <div class="marque__body">
      <p class="marque__tag">02 · Põhisuund</p>
      <{h} class="marque__h">Jaguari hooldus ja remont</{h}>
      <p>Margile suunatud diagnostika, korraline hooldus ja remont. F-PACE, XF, XE, F-TYPE ja teised mudelid.</p>
      <span class="btn btn--ghost">Jaguari teenused {svg_icon("arrow")}</span>
    </div>
  </a>
</div>'''


def capabilities(depth):
    return f'''<div class="caps">
  <article class="cap reveal">{svg_icon("chip")}<h3>Tehase diagnostikavahendid</h3><p>Loeme Land Roveri ja Jaguari kõiki juhtplokke, teeme tootja ette nähtud teste ja kohandusi ning kalibreerime süsteeme pärast remonti.</p></article>
  <article class="cap reveal">{svg_icon("manual")}<h3>Tehase tehnilised juhendid</h3><p>Töötame tootja juhendite järgi: õiged töövõtted, pingutusmomendid, vedelikud ja hooldusgraafikud konkreetse sõiduki jaoks.</p></article>
  <article class="cap reveal">{svg_icon("book")}<h3>Elektrooniline hooldusraamat</h3><p>Meil on ligipääs elektroonilisele hooldusraamatule, nii et tehtud hoolduse saab kanda sõiduki hooldusajalukku.</p></article>
</div>'''


def readout():
    return '''<div class="readout reveal" aria-hidden="true">
  <div class="readout__bar"><span>DIAG · JLR</span><span class="blink">● LIVE</span></div>
  <ul>
    <li><span>Juhtplokid</span><b>Skaneerimine</b><i style="--w:92%"></i></li>
    <li><span>Õhkvedrustus</span><b>Kõrgusandurid</b><i style="--w:74%"></i></li>
    <li><span>Jõuülekanne</span><b>Jaotuskast</b><i style="--w:58%"></i></li>
    <li><span>Toitepinge</span><b>12,6 V</b><i style="--w:86%"></i></li>
    <li><span>Hooldusraamat</span><b>Sünkroonitud</b><i style="--w:100%"></i></li>
  </ul>
</div>'''


def brand_card(depth, slug, name, h="h3"):
    return (f'<a class="bphoto reveal" href="{rel(depth, "automargid/" + slug + "/")}">'
            f'{photo(depth, "assets/foto/margid/" + slug + ".webp", name, art="shop", w=720, h=480)}'
            f'<span class="bphoto__name">{name}</span>{svg_icon("arrow")}</a>')


FEATURED = ["bmw", "audi", "volkswagen", "mercedes-benz", "tesla", "toyota", "skoda", "volvo"]


def other_brands_chips(depth):
    return "".join(f'<a class="chip" href="{rel(depth, "automargid/" + s + "/")}">{n}</a>' for s, n in BRANDS if s not in PRIMARY)


# ------------------------------------------------------------------ AVALEHT
def home(depth):
    key = [s for s in SERVICES if s.get("key")] + [S_MAP[x] for x in ("piduriremont", "autoelekter", "olivahetus", "sillastend")]
    svc_cards = "".join(f'''<a class="svc reveal" href="{rel(depth, "teenused/" + s["slug"] + "/")}">
<span class="svc__n">{i:02d}</span><h3>{s["title"]}</h3><p>{s["short"]}</p><span class="svc__go">{svg_icon("arrow")}</span></a>''' for i, s in enumerate(key, 1))
    gal = "".join(f'<figure class="g reveal">{photo(depth, src, alt, art="shop", w=w, h=h)}</figure>' for src, alt, w, h in GALLERY[:5])
    return f'''
<section class="hero">
  <div class="hero__media">{photo(depth, "assets/foto/land-rover.webp", "Must Land Rover Defender", cls="hero__one", art="suv", eager=True, w=1527, h=789)}</div>
  <div class="hero__grid" aria-hidden="true"></div>
  <div class="wrap hero__in">
    <p class="eyebrow eyebrow--light"><span class="dot"></span>Sõltumatu spetsialiseeritud töökoda · Tartu · alates {SITE["since"]}</p>
    <h1 class="hero__h">Land Roveri ja Jaguari hooldus ning remont <em>Tartus.</em></h1>
    <p class="hero__sub">Spetsialiseeritud diagnostika, hooldus ja remont. Tehase diagnostikavahendid, tehnilised juhendid ning ligipääs elektroonilisele hooldusraamatule.</p>
    <div class="hero__cta">
      <a class="btn btn--accent btn--lg" href="{rel(depth, "kontakt/#paring")}">Broneeri hooldus või remont {svg_icon("arrow")}</a>
      <a class="btn btn--line btn--lg" href="{rel(depth, "teenused/")}">Tutvu teenustega</a>
    </div>
    <dl class="hero__facts">
      <div><dt>Põhisuund</dt><dd>Land Rover · Jaguar</dd></div>
      <div><dt>Google</dt><dd>{SITE["rating"]} {svg_icon("star")} <small>{SITE["reviews"]} arvustust</small></dd></div>
      <div><dt>Asukoht</dt><dd>{SITE["street"]}, {SITE["city"]}</dd></div>
    </dl>
  </div>
  <div class="hero__scan" aria-hidden="true"></div>
</section>

<section class="sec sec--marques"><div class="wrap">
  <div class="sec__head sec__head--row"><div><p class="eyebrow">Spetsialiseerumine</p><h2>Kaks marki. <em>Üks fookus.</em></h2></div>
  <p class="sec__lead">FullDrive'i töökoja põhitöö on Land Roveri ja Jaguari sõidukite hooldus, diagnostika ja remont.</p></div>
  {marque_cards(depth)}
</div></section>

<section class="sec"><div class="wrap">
  <div class="sec__head"><p class="eyebrow">Miks FullDrive</p><h2>Margi tundmine, mitte <em>oletused.</em></h2></div>
  <div class="why">
    <article class="why__i reveal"><b>01</b><h3>Land Rover ja Jaguar on põhisuund</h3><p>Igapäevane töö nende markidega tähendab, et tunneme nende tehnikat, levinumaid rikkeid ja hooldusvajadusi.</p></article>
    <article class="why__i reveal"><b>02</b><h3>Tehase vahendid ja juhendid</h3><p>Kasutame tehase diagnostikavahendeid ja töötame tootja tehniliste juhendite järgi.</p></article>
    <article class="why__i reveal"><b>03</b><h3>Hind enne tööd</h3><p>Vaatame auto üle, selgitame vajalikud tööd ja anname hinnapakkumise. Tööga alustame pärast Teie nõusolekut.</p></article>
    <article class="why__i reveal"><b>04</b><h3>Selge üleandmine</h3><p>Auto üleandmisel selgitame, mida tehti ja mida tasub edaspidi silmas pidada.</p></article>
  </div>
  <dl class="stats reveal">
    <div><dt>Tegutseme alates</dt><dd>{SITE["since"]}</dd></div>
    <div><dt>Google'i hinnang</dt><dd>{SITE["rating"]}<small>/5</small></dd><dd class="stats__sub">{SITE["reviews"]} arvustuse põhjal</dd></div>
    <div><dt>Põhimarki</dt><dd>2</dd></div>
    <div><dt>Teenindatavaid automarke</dt><dd>30</dd></div>
  </dl>
</div></section>

<section class="sec sec--panel"><div class="wrap">
  <div class="sec__head sec__head--row"><div><p class="eyebrow">Teenused</p><h2>Peamised hooldus- ja <em>remonditeenused</em></h2></div>
  <a class="btn btn--line" href="{rel(depth, "teenused/")}">Kõik teenused {svg_icon("arrow")}</a></div>
  <div class="svcs">{svc_cards}</div>
</div></section>

<section class="sec"><div class="wrap tech">
  <div>
    <p class="eyebrow">Tehnilised võimalused</p>
    <h2>Margipõhine <em>diagnostika.</em></h2>
    <p class="sec__lead">Land Roveri ja Jaguari sõidukites suhtlevad kümned juhtplokid omavahel. Margipõhine diagnostika näitab kõiki süsteeme, aitab eristada rikke algpõhjust kaasnevatest veateadetest ja võimaldab teha pärast remonti vajalikud kalibreerimised.</p>
    {capabilities(depth)}
  </div>
  {readout()}
</div></section>

<section class="sec sec--about"><div class="wrap about">
  {photo(depth, "assets/foto/galerii/range-rover-sport-sillastend.webp", "Range Rover Sporti rataste joondamine FullDrive'i töökojas", cls="about__img", art="shop", w=1080, h=607)}
  <div>
    <p class="eyebrow">Ettevõttest</p>
    <h2>Tartu töökoda, kus <em>Land Rover</em> ja <em>Jaguar</em> on igapäevatöö.</h2>
    <p>FullDrive Service OÜ on tegutsenud Tartus aastast {SITE["since"]}. Hooldame ja remondime sõiduautosid ja kaubikuid ning meie põhisuund on Land Rover ja Jaguar.</p>
    <p>Töö algab alati sõiduki ülevaatusest. Selgitame, mida auto vajab, ja anname hinnapakkumise. Üleandmisel räägime tehtud tööd läbi.</p>
    <a class="btn btn--line" href="{rel(depth, "meist/")}">Loe meist lähemalt {svg_icon("arrow")}</a>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="sec__head sec__head--row"><div><p class="eyebrow">Galerii</p><h2>Töökoda ja <em>tehtud tööd</em></h2></div>
  <a class="btn btn--line" href="{rel(depth, "galerii/")}">Vaata galeriid {svg_icon("arrow")}</a></div>
  <div class="gal gal--home">{gal}</div>
</div></section>

<section class="sec sec--panel"><div class="wrap others">
  <div><p class="eyebrow">Teised automargid</p><h2>Hooldame ja remondime ka teisi automarke</h2>
  <p class="sec__lead">Land Rover ja Jaguar on meie põhisuund, kuid töökojas käivad hoolduses ja remondis ka paljude teiste markide autod.</p>
  <a class="btn btn--line" href="{rel(depth, "automargid/")}">Kõik automargid {svg_icon("arrow")}</a></div>
  <div class="chips reveal">{other_brands_chips(depth)}</div>
</div>
<div class="wrap"><div class="bphotos bphotos--home">{"".join(brand_card(depth, sl, B_NAME[sl]) for sl in FEATURED)}</div></div></section>

{faq_html(HOME_FAQ)}
{form_html(depth, title="Kontakt ja hoolduspäring")}
'''


# ------------------------------------------------------------------ MARGILEHT (LR / JAG)
def marque_page(m):
    other = JAG if m is LR else LR
    is_lr = m is LR
    key_links = lambda depth, slugs: "".join(f'<a href="{rel(depth, "teenused/" + s + "/")}">{S_MAP[s]["title"]}</a>' for s in slugs)

    def body(depth):
        models = "".join(f'<article class="model reveal"><h3>{esc(n)}</h3><p>{esc(t)}</p></article>' for n, t in m["models"])
        common = "".join(f'<li class="reveal"><h3>{esc(n)}</h3><p>{esc(t)}</p></li>' for n, t in m["common"])
        toc = [("hooldus-ja-remont", f"{m['gen']} hooldus ja remont Tartus"), ("diagnostika", "Diagnostika"),
               ("korraline-hooldus", "Korraline hooldus"), ("mootor-ja-jouulekanne", "Mootor ja jõuülekanne"),
               ("veermik-ja-pidurid", "Veermik ja pidurid"), ("elektrisusteemid", "Elektrisüsteemid"),
               ("tehase-diagnostika", "Tehase diagnostikavahendid"), ("hooldusraamat", "Elektrooniline hooldusraamat"),
               ("mudelid", "Mudelid"), ("levinumad", "Levinumad hooldusvajadused"), ("kkk", "KKK"), ("paring", "Päring")]
        toc_html = "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc)
        susp = ("Paljudel Land Roveri mudelitel on õhkvedrustus. Selle rikke põhjus võib olla vedrupadjas, kompressoris, klapiplokis, kõrgusanduris või juhtplokis. Diagnostika aitab leida tegeliku põhjuse, et vahetada ainult vigane osa."
                if is_lr else
                "Jaguari sportlik juhitavus sõltub korras veermikust. Kontrollime esi- ja tagavedrustuse puksid, hoovad, amordid ja kinnitused ning õhkvedrustusega mudelitel ka vedrustussüsteemi töö.")
        drive = ("Land Roveri nelikveosüsteemis töötavad koos jaotuskast, diferentsiaalid ja Terrain Response'i juhtimine. Kontrollime nii mehaanikat kui ka juhtplokkide andmeid."
                 if is_lr else
                 "Jaguari tagaveo- ja nelikveomudelitel kontrollime automaatkäigukasti, diferentsiaalide ja nelikveosõlmede tööd ning arvestame tootja ette nähtud õlide ja hooldusvajadusega.")
        return f'''
<section class="mhero">
  <div class="mhero__media">{photo(depth, m["img"], m["img_alt"], art="suv" if is_lr else "coupe", eager=True, w=1527, h=789)}</div>
  <div class="wrap mhero__in">
    <p class="eyebrow eyebrow--light"><span class="dot"></span>Põhisuund · Sõltumatu spetsialiseeritud töökoda</p>
    <h1>{m["gen"]} hooldus ja remont <em>Tartus</em></h1>
    <p class="hero__sub">{m["lead"]}</p>
    <div class="hero__cta">
      <a class="btn btn--accent btn--lg" href="#paring">Saada {m["gen"]} päring {svg_icon("arrow")}</a>
      <a class="btn btn--line btn--lg" href="{SITE["phone_href"]}">{svg_icon("phone")} {SITE["phone"]}</a>
    </div>
  </div>
</section>

<div class="wrap mlayout">
<aside class="toc" aria-label="Lehe sisukord"><p class="eyebrow">Sisukord</p><ol>{toc_html}</ol></aside>
<div class="mcontent">

<section class="msec" id="hooldus-ja-remont">
  <p class="eyebrow">01</p><h2>{m["gen"]} hooldus ja remont Tartus</h2>
  <p class="big">{m["character"]}</p>
  <p>FullDrive'i töökojas Tähe 118 on {m["name"]} üks kahest põhimargist. Teeme diagnostikat, korralist hooldust, tehniliste rikete tuvastamist ja remonti. Enne tööd vaatame sõiduki üle, selgitame vajalikud tööd ja anname hinnapakkumise.</p>
</section>

<section class="msec" id="diagnostika">
  <p class="eyebrow">02</p><h2>Diagnostika</h2>
  <p>{m["gen"]} rikke põhjuse leidmine algab kõigi juhtplokkide veakoodide ja andmete lugemisest. Tehase diagnostikavahendid näitavad ka neid süsteeme, mida üldotstarbeline lugeja alati ei näe. Tulemust kontrollime vajadusel mõõtmiste ja proovisõiduga, et vahetada ainult seda, mis on tegelikult vigane.</p>
  <p class="links">Vaata ka: {key_links(depth, ["diagnostika", "autoelekter"])}</p>
</section>

<section class="msec" id="korraline-hooldus">
  <p class="eyebrow">03</p><h2>Korraline hooldus</h2>
  <p>Hoolduse ulatuse määrame tootja hooldusgraafiku, läbisõidu ja sõiduki vanuse järgi. Kasutame mootorile ja jõuülekandele ette nähtud õli- ja vedelikuspetsifikatsioone ning vahetame filtrid ja kuluosad tootja juhiste järgi. Hoolduse käigus vaatame üle pidurid, veermiku ja lekked.</p>
  <p class="links">Vaata ka: {key_links(depth, ["auto-hooldus", "olivahetus", "filtrite-vahetus"])}</p>
</section>

<section class="msec" id="mootor-ja-jouulekanne">
  <p class="eyebrow">04</p><h2>Mootori ja jõuülekande remont</h2>
  <p>Mootori rikke korral selgitame esmalt põhjuse: lekked, jahutussüsteem, kütusesüsteem või mootori juhtimine. Remondi teeme tehase tehniliste juhendite järgi, arvestades õigeid töövõtteid ja pingutusmomente. {drive}</p>
  <p class="links">Vaata ka: {key_links(depth, ["mootoriremont", "jouuulekande-remont"])}</p>
</section>

<section class="msec" id="veermik-ja-pidurid">
  <p class="eyebrow">05</p><h2>Veermiku ja pidurite kontroll</h2>
  <p>{susp}</p>
  <p>Pidurite kontrollil vaatame üle klotsid, kettad, sadulad ja pidurivedeliku. Elektrilise seisupiduriga sõidukitel viime seisupiduri enne klotside vahetust diagnostikaseadmega hooldusrežiimi.</p>
  <p class="links">Vaata ka: {key_links(depth, ["veermiku-remont", "piduriremont", "sillastend"])}</p>
</section>

<section class="msec" id="elektrisusteemid">
  <p class="eyebrow">06</p><h2>Elektrisüsteemide kontroll</h2>
  <p>{m["gen"]} elektroonika on tihedalt seotud ja madal toitepinge võib tekitada veateateid mitmes süsteemis korraga. Kontrollime aku ja laadimissüsteemi, voolulekked, juhtmestiku ning juhtplokkide omavahelise suhtluse. Aku vahetamisel arvestame tootja nõuetega.</p>
  <p class="links">Vaata ka: {key_links(depth, ["autoelekter"])}</p>
</section>

<section class="msec msec--cap" id="tehase-diagnostika">
  <p class="eyebrow">07</p><h2>Tehase diagnostikavahendite kasutamine</h2>
  <p>Tehase diagnostikavahendid võimaldavad lugeda {m["gen"]} kõiki juhtplokke, teha tootja ette nähtud teste, kohandusi ja kalibreerimisi ning töötada koos tehase tehniliste juhenditega. See aitab leida rikke põhjuse kiiremini ja vältida asjatut osade vahetamist.</p>
  {capabilities(depth)}
</section>

<section class="msec" id="hooldusraamat">
  <p class="eyebrow">08</p><h2>Elektrooniline hooldusraamat</h2>
  <p>Meil on ligipääs elektroonilisele hooldusraamatule. Tehtud hoolduse saab kanda sõiduki elektroonilisse hooldusajalukku, nii et hooldusajalugu jääb järjepidevaks. See on oluline nii sõiduki igapäevase hooldamise kui ka hilisema müügi jaoks.</p>
</section>

<section class="msec" id="mudelid">
  <p class="eyebrow">09</p><h2>{m["name"]} mudelid, mida teenindame</h2>
  <p>Allpool on {m["gen"]} mudelid, mida meie töökojas sageli teenindatakse. Töö võimalikkus sõltub konkreetsest sõidukist ja tööst, seega täpsustame selle päringu põhjal.</p>
  <div class="models">{models}</div>
</section>

<section class="msec" id="levinumad">
  <p class="eyebrow">10</p><h2>Levinumad hooldusvajadused</h2>
  <p>Need on {m["gen"]} sõidukite puhul sagedasemad põhjused, miks töökotta pöördutakse. Iga auto puhul selgub tegelik vajadus diagnostika ja ülevaatuse käigus.</p>
  <ul class="common">{common}</ul>
</section>

</div></div>

{faq_html(m["faq"], h=f"{m['name']}: korduma kippuvad küsimused", eyebrow="11 · KKK")}
{form_html(depth, preset=m["name"], title=f"{m['gen']} hooldus- ja remondipäring", eyebrow="12 · Päring",
           lead=f"Lisage {m['gen']} mudel, aasta, läbisõit ning registreerimisnumber või VIN-kood. Hoolduse puhul kirjutage teadaolev hooldusajalugu, remondi puhul see, millal ja kuidas probleem avaldub.")}

<section class="sec sec--panel"><div class="wrap xsell">
  <p class="eyebrow">Teine põhimark</p>
  <h2>{other["gen"]} hooldus ja remont</h2>
  <a class="btn btn--line" href="{rel(depth, "automargid/" + other["slug"] + "/")}">{other["gen"]} teenused {svg_icon("arrow")}</a>
</div></section>
'''
    path = f"automargid/{m['slug']}/"
    title = f"{m['name']} remont ja hooldus Tartus | FullDrive"
    desc = (f"{m['gen']} hooldus, diagnostika ja remont Tartus. Tehase diagnostikavahendid, tehnilised juhendid ja elektrooniline hooldusraamat. Saada päring.")
    page(path, title, desc, body, current=path,
         schema=[service_schema(f"{m['gen']} hooldus ja remont", path, desc), faq_schema(m["faq"])],
         crumbs=[("Automargid", "automargid/"), (m["name"], path)])


# ------------------------------------------------------------------ AUTOMARGID koondleht
def brands_index():
    def body(depth):
        cards = "".join(brand_card(depth, s, n) for s, n in BRANDS if s not in PRIMARY)
        return f'''
<section class="phead"><div class="wrap">
  <p class="eyebrow">Automargid</p>
  <h1>Land Rover ja Jaguar on meie <em>põhisuund.</em></h1>
  <p class="sec__lead">FullDrive on Land Roveri ja Jaguari hooldusele, diagnostikale ning remondile spetsialiseerunud töökoda Tartus. Lisaks hooldame ja remondime ka teisi automarke.</p>
</div></section>
<section class="sec sec--tight"><div class="wrap">{marque_cards(depth, h="h2")}</div></section>
<section class="sec"><div class="wrap">
  <div class="sec__head"><p class="eyebrow">Teised automargid</p><h2>Hooldame ja remondime ka teisi automarke</h2>
  <p class="sec__lead">Korraline hooldus, diagnostika, pidurid, veermik, rehvitööd ja muud remonditööd. Töö võimalikkuse täpsustame päringu põhjal.</p></div>
  <div class="bphotos">{cards}</div>
</div></section>
{form_html(depth)}'''
    path = "automargid/"
    page(path, "Automargid: Land Rover, Jaguar ja teised | FullDrive Tartu",
         "FullDrive on Land Roveri ja Jaguari hooldusele ja remondile spetsialiseerunud töökoda Tartus. Hooldame ja remondime ka teisi automarke.",
         body, current=path, crumbs=[("Automargid", path)])


def brand_page(slug, name):
    g = GEN[name]

    def body(depth):
        svc = "".join(f'<li><a href="{rel(depth, "teenused/" + s["slug"] + "/")}">{s["title"]}</a></li>'
                      for s in SERVICES if s["slug"] in ("auto-hooldus", "diagnostika", "piduriremont", "veermiku-remont", "olivahetus", "autoelekter", "sillastend", "kliimahooldus", "rehviteenused"))
        return f'''
<section class="phead"><div class="wrap">
  <p class="eyebrow">Teised automargid</p>
  <h1>{g} hooldus ja remont Tartus</h1>
  <p class="sec__lead">Hooldame ja remondime ka {g} sõidukeid. Teeme korralist hooldust, diagnostikat ja levinumaid remonditöid. Töö võimalikkus sõltub konkreetsest sõidukist ja tööst, seega täpsustame selle päringu põhjal.</p>
</div></section>
<section class="sec sec--tight"><div class="wrap">{photo(depth, "assets/foto/margid/" + slug + ".webp", name, cls="bhero", art="shop", w=720, h=480)}</div></section>
<section class="sec sec--tight"><div class="wrap split">
  <div>
    <h2>{g} teenused</h2>
    <ul class="list-links">{svc}</ul>
    <p class="muted">Kirjutage päringusse mudel, aasta, läbisõit ning registreerimisnumber või VIN-kood. Pärast sõiduki ülevaatust anname hinnapakkumise.</p>
  </div>
  <aside class="note">
    <p class="eyebrow">Meie põhisuund</p>
    <h2>Land Rover ja Jaguar</h2>
    <p>FullDrive on spetsialiseerunud Land Roveri ja Jaguari hooldusele, diagnostikale ning remondile. Lisaks hooldame ja remondime ka teisi automarke.</p>
    <p class="links"><a href="{rel(depth, "automargid/land-rover/")}">Land Roveri teenused</a><a href="{rel(depth, "automargid/jaguar/")}">Jaguari teenused</a></p>
  </aside>
</div></section>
{form_html(depth, preset=name, title=f"{g} hooldus- ja remondipäring")}'''
    path = f"automargid/{slug}/"
    page(path, f"{name} hooldus ja remont Tartus | FullDrive Service",
         f"{g} hooldus, diagnostika ja remont Tartus. FullDrive'i põhisuund on Land Rover ja Jaguar, lisaks hooldame ka teisi automarke. Saada päring.",
         body, current=None, crumbs=[("Automargid", "automargid/"), (name, path)])


# ------------------------------------------------------------------ TEENUSED
def services_index():
    def body(depth):
        groups = ""
        for c in CATEGORIES:
            items = "".join(f'''<a class="svc reveal" href="{rel(depth, "teenused/" + s["slug"] + "/")}"><h3>{s["title"]}</h3><p>{s["short"]}</p><span class="svc__go">{svg_icon("arrow")}</span></a>'''
                            for s in SERVICES if s["cat"] == c)
            groups += f'<div class="sgroup"><h2 class="sgroup__h">{c}</h2><div class="svcs svcs--3">{items}</div></div>'
        return f'''
<section class="phead"><div class="wrap">
  <p class="eyebrow">Teenused</p>
  <h1>Hooldus- ja remonditeenused <em>Tartus</em></h1>
  <p class="sec__lead">FullDrive'i põhisuund on Land Roveri ja Jaguari hooldus, diagnostika ja remont. Samu teenuseid pakume ka teiste automarkide sõidukitele.</p>
</div></section>
<section class="sec sec--tight"><div class="wrap">
  <div class="spec-band reveal">
    <div><p class="eyebrow">Spetsialiseerumine</p><h2>Land Roveri ja Jaguari spetsialiseeritud teenindus</h2>
    <p>Tehase diagnostikavahendid, tehase tehnilised juhendid ja ligipääs elektroonilisele hooldusraamatule.</p></div>
    <div class="spec-band__links"><a class="btn btn--accent" href="{rel(depth, "automargid/land-rover/")}">Land Rover {svg_icon("arrow")}</a>
    <a class="btn btn--accent" href="{rel(depth, "automargid/jaguar/")}">Jaguar {svg_icon("arrow")}</a></div>
  </div>
  {groups}
</div></section>
{form_html(depth)}'''
    page("teenused/", "Autoremondi ja hoolduse teenused Tartus | FullDrive",
         "Diagnostika, hooldus, mootori-, jõuülekande- ja veermikuremont Tartus. Põhisuund Land Rover ja Jaguar, teenindame ka teisi automarke.",
         body, current="teenused/", crumbs=[("Teenused", "teenused/")])


def service_page(s):
    def body(depth):
        do = "".join(f"<li>{svg_icon('check')}{esc(x)}</li>" for x in s["do"])
        when = "".join(f"<li>{esc(x)}</li>" for x in s["when"])
        rel_svcs = [x for x in SERVICES if x["cat"] == s["cat"] and x["slug"] != s["slug"]]
        rel_svcs = (rel_svcs + [x for x in SERVICES if x.get("key") and x not in rel_svcs and x is not s])[:3]
        rel_html = "".join(f'<a class="svc reveal" href="{rel(depth, "teenused/" + x["slug"] + "/")}"><h3>{x["title"]}</h3><p>{x["short"]}</p><span class="svc__go">{svg_icon("arrow")}</span></a>' for x in rel_svcs)
        return f'''
<section class="phead"><div class="wrap">
  <p class="eyebrow">{s["cat"]}</p>
  <h1>{s["title"]} <em>Tartus</em></h1>
  <p class="sec__lead">{s["intro"]}</p>
  <a class="btn btn--accent" href="#paring">Broneeri hooldus või remont {svg_icon("arrow")}</a>
</div></section>
<section class="sec sec--tight"><div class="wrap split">
  <div><h2>Mida teeme</h2><ul class="checks">{do}</ul></div>
  <div><h2>Millal pöörduda</h2><ul class="dashes">{when}</ul></div>
</div></section>
<section class="sec sec--tight"><div class="wrap">
  <div class="spec reveal">
    <div class="spec__mark" aria-hidden="true"><span>LR</span><span>JAG</span></div>
    <div>
      <p class="eyebrow">Põhisuund</p>
      <h2>Land Roveri ja Jaguari spetsialiseeritud teenindus</h2>
      <p>{s["jlr"]}</p>
      <p class="links"><a href="{rel(depth, "automargid/land-rover/")}">Land Roveri hooldus ja remont</a><a href="{rel(depth, "automargid/jaguar/")}">Jaguari hooldus ja remont</a></p>
    </div>
  </div>
  <p class="muted note-other">Teenust pakume ka teiste automarkide sõidukitele. <a href="{rel(depth, "automargid/")}">Vaata automarke</a>.</p>
</div></section>
{f'<section class="sec sec--tight"><div class="wrap"><h2 class="sgroup__h">Seotud teenused</h2><div class="svcs svcs--3">{rel_html}</div></div></section>' if rel_html else ""}
{form_html(depth)}'''
    path = f"teenused/{s['slug']}/"
    title = f"{s['title']} Tartus | FullDrive Service"
    if len(title) > 62:
        title = f"{s['title']} Tartus | FullDrive"
    desc = f"{s['title']} Tartus. {s['short']} Land Roveri ja Jaguari spetsialist, teenindame ka teisi automarke."
    page(path, title, desc, body, current=None, schema=service_schema(s["title"], path, s["intro"]),
         crumbs=[("Teenused", "teenused/"), (s["title"], path)])


# ------------------------------------------------------------------ MEIST, GALERII, KONTAKT, PRIVAATSUS, 404
def about():
    def body(depth):
        return f'''
<section class="phead"><div class="wrap">
  <p class="eyebrow">Meist</p>
  <h1>Land Roveri ja Jaguari töökoda <em>Tartus</em></h1>
  <p class="sec__lead">FullDrive Service OÜ on Tartus tegutsenud aastast {SITE["since"]}. Hooldame ja remondime sõiduautosid ja kaubikuid ning meie põhisuund on Land Rover ja Jaguar.</p>
</div></section>
<section class="sec sec--tight"><div class="wrap about">
  {photo(depth, "assets/foto/galerii/land-rover-defender-tartu.webp", "Land Rover Defender FullDrive'i töökoja juures", cls="about__img", art="shop", w=960, h=639)}
  <div>
    <h2>Selge töökorraldus</h2>
    <p>Iga töö algab sõiduki ülevaatusest. Selgitame, mida auto vajab, ja anname hinnapakkumise. Tööga alustame pärast Teie nõusolekut ning üleandmisel räägime tehtud tööd läbi.</p>
    <h2>Tehnilised võimalused</h2>
    <p>Land Roveri ja Jaguari töödel kasutame tehase diagnostikavahendeid ja tehase tehnilisi juhendeid ning meil on ligipääs elektroonilisele hooldusraamatule.</p>
    <h2>Usaldusväärne partner</h2>
    <p>Google'i hinnang {SITE["rating"]}/5 ({SITE["reviews"]} arvustust). FullDrive Service OÜ on Eesti Võlausaldajate Liidu märgise „Turvaline partner“ kandja.</p>
  </div>
</div></section>
<section class="sec sec--panel"><div class="wrap">
  <div class="sec__head"><p class="eyebrow">Tehnilised võimalused</p><h2>Margipõhine <em>diagnostika</em></h2></div>
  {capabilities(depth)}
</div></section>
<section class="sec"><div class="wrap">
  <div class="sec__head"><p class="eyebrow">Ettevõtte andmed</p><h2>{SITE["legal"]}</h2></div>
  <dl class="facts">
    <div><dt>Registrikood</dt><dd>{SITE["regcode"]}</dd></div><div><dt>KMKR</dt><dd>{SITE["vat"]}</dd></div>
    <div><dt>Aadress</dt><dd>{SITE["street"]}, {SITE["city"]}</dd></div><div><dt>Tegutseme alates</dt><dd>{SITE["since"]}</dd></div>
  </dl>
</div></section>
{form_html(depth)}'''
    page("meist/", "Meist: Land Roveri ja Jaguari töökoda Tartus | FullDrive",
         "FullDrive Service OÜ on Tartus alates 2015 tegutsev autotöökoda, mille põhisuund on Land Roveri ja Jaguari hooldus, diagnostika ja remont.",
         body, current="meist/", crumbs=[("Meist", "meist/")])


def gallery():
    def body(depth):
        g = "".join(f'<figure class="g reveal">{photo(depth, s, a, art="shop", w=w, h=h)}<figcaption>{esc(a)}</figcaption></figure>' for s, a, w, h in GALLERY)
        return f'''
<section class="phead"><div class="wrap">
  <p class="eyebrow">Galerii</p><h1>Töökoda ja <em>tehtud tööd</em></h1>
  <p class="sec__lead">Pilte FullDrive'i töökojast Tartus: Land Roveri tööd, mootoriremont, kereremont ja rataste joondamine.</p>
</div></section>
<section class="sec sec--tight"><div class="wrap"><div class="gal">{g}</div></div></section>
{form_html(depth)}'''
    page("galerii/", "Galerii: töökoda ja tehtud tööd | FullDrive Tartu",
         "Pilte FullDrive'i töökojast Tartus: Land Roveri ja Jaguari diagnostika, mootoriremont, kere- ja remonditööd.",
         body, current="galerii/", crumbs=[("Galerii", "galerii/")])


def team_html(depth):
    cards = "".join(f'''<article class="member reveal">
  <img class="member__img" src="{rel(depth, m["img"])}" alt="{esc(m["name"])}, {esc(m["role"].lower())}" width="600" height="600" loading="lazy" decoding="async">
  <div class="member__body">
    <h3>{esc(m["name"])}</h3>
    <p class="member__role">{esc(m["role"])}</p>
    <ul>
      <li>{svg_icon("phone")}<a href="{m["phone_href"]}">{m["phone"]}</a></li>
      <li>{svg_icon("mail")}<a href="mailto:{m["email"]}">{m["email"]}</a></li>
    </ul>
  </div>
</article>''' for m in TEAM)
    return f'''<section class="sec sec--tight" id="meeskond"><div class="wrap">
  <div class="sec__head"><p class="eyebrow">Meeskond</p><h2>Meie <em>meeskond</em></h2>
  <p class="sec__lead">Küsimuste korral võtke ühendust otse meie meeskonnaga.</p></div>
  <div class="team">{cards}</div>
</div></section>'''


def contact():
    def body(depth):
        return f'''
<section class="phead"><div class="wrap">
  <p class="eyebrow">Kontakt</p><h1>Broneeri hooldus või remont <em>Tartus</em></h1>
  <p class="sec__lead">FullDrive Service asub Tartus aadressil {SITE["street"]}. Oleme avatud {SITE["hours"]}. Helistage, kirjutage või saatke päring vormi kaudu.</p>
  <div class="hero__cta"><a class="btn btn--accent" href="{SITE["phone_href"]}">{svg_icon("phone")} {SITE["phone"]}</a>
  <a class="btn btn--line" href="mailto:{SITE["email"]}">{svg_icon("mail")} {SITE["email"]}</a>
  <a class="btn btn--line" href="{SITE["maps"]}" rel="noopener" target="_blank">{svg_icon("pin")} Ava kaardil</a></div>
</div></section>
{team_html(depth)}
{form_html(depth)}'''
    page("kontakt/", "Kontakt ja broneerimine | FullDrive Service Tartu",
         "FullDrive Service, Tähe 118, Tartu. E–R 08:30–17:00, tel +372 5599 3078. Broneeri Land Roveri, Jaguari või muu auto hooldus või remont.",
         body, current="kontakt/", schema=BIZ, crumbs=[("Kontakt", "kontakt/")])


def thanks():
    def body(depth):
        return f'''<section class="phead phead--center"><div class="wrap">
<p class="eyebrow">Päring saadetud</p><h1>Aitäh! <em>Päring jõudis meieni.</em></h1>
<p class="sec__lead">Vaatame päringu üle ja võtame Teiega ühendust. Kiire küsimuse korral helistage <a href="{SITE["phone_href"]}">{SITE["phone"]}</a>.</p>
<a class="btn btn--accent" href="{rel(depth, "")}">Tagasi avalehele</a></div></section>'''
    page("kontakt/aitah/", "Aitäh, päring on saadetud | FullDrive Service", "Täname päringu eest. FullDrive Service võtab Teiega peagi ühendust.", body)
    PAGES.remove("kontakt/aitah/")


def privacy():
    def body(depth):
        return f'''<section class="phead"><div class="wrap prose">
<p class="eyebrow">Privaatsus</p><h1>Isikuandmete töötlemine</h1>
<p>{SITE["legal"]} (registrikood {SITE["regcode"]}, {SITE["street"]}, {SITE["city"]}) töötleb päringuvormi kaudu saadetud andmeid (nimi, telefon, e-post, sõiduki andmed ja päringu sisu) ainult päringule vastamiseks ning hooldus- või remonditöö kokkuleppimiseks.</p>
<p>Andmeid ei kasutata turunduseks ega anta kolmandatele isikutele, välja arvatud vormi tehniline teenusepakkuja. [SÄILITAMISAEG: täpsustada, kui kaua päringuid säilitatakse.]</p>
<p>Veebileht ei kasuta jälgimisküpsiseid ega analüütikat.</p>
<p>Oma andmete kohta teabe saamiseks või nende kustutamiseks kirjutage <a href="mailto:{SITE["email"]}">{SITE["email"]}</a>.</p>
</div></section>'''
    page("privaatsus/", "Privaatsus | FullDrive Service", "FullDrive Service OÜ isikuandmete töötlemise põhimõtted päringuvormi kasutamisel.", body,
         crumbs=[("Privaatsus", "privaatsus/")])


def notfound():
    def body(depth):
        return f'''<section class="phead phead--center"><div class="wrap">
<p class="eyebrow">404</p><h1>Lehte ei leitud</h1>
<p class="sec__lead">Seda lehte ei ole olemas. Vaadake meie teenuseid või Land Roveri ja Jaguari lehti.</p>
<div class="hero__cta" style="justify-content:center"><a class="btn btn--accent" href="/">Avaleht</a><a class="btn btn--line" href="/automargid/land-rover/">Land Rover</a><a class="btn btn--line" href="/automargid/jaguar/">Jaguar</a></div></div></section>'''
    page("404", "Lehte ei leitud | FullDrive Service", "Lehte ei leitud.", body)
    PAGES.remove("404")


# ------------------------------------------------------------------ build
def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(os.path.dirname(__file__), "static"), os.path.join(OUT, "assets"))
    page("", "Land Rover ja Jaguar hooldus ja remont Tartus | FullDrive",
         "FullDrive – Land Roveri ja Jaguari hooldus, diagnostika ja remont Tartus. Tehase diagnostikavahendid ja elektrooniline hooldusraamat. Broneeri aeg.",
         home, current="", schema=[BIZ, faq_schema(HOME_FAQ)])
    marque_page(LR); marque_page(JAG)
    brands_index()
    for s, n in BRANDS:
        if s not in PRIMARY:
            brand_page(s, n)
    services_index()
    for s in SERVICES:
        service_page(s)
    about(); gallery(); contact(); thanks(); privacy(); notfound()

    prio = lambda p: "1.0" if p == "" else "0.9" if p in ("automargid/land-rover/", "automargid/jaguar/") else "0.7" if p.count("/") == 1 or p.startswith("teenused/") else "0.4"
    sm = "".join(f"<url><loc>{D}/{p}</loc><lastmod>{LASTMOD}</lastmod><priority>{prio(p)}</priority></url>\n" for p in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"""User-agent: *
Allow: /

# AI-otsingud ja kasutaja palvel lugemine: lubatud
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: PerplexityBot
User-agent: Perplexity-User
Allow: /

Sitemap: {D}/sitemap.xml
""")
    svc_lines = "\n".join(f"- [{s['title']}]({D}/teenused/{s['slug']}/): {s['short']}" for s in SERVICES)
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(f"""# FullDrive Service

> Land Roveri ja Jaguari hooldusele, diagnostikale ning remondile spetsialiseerunud sõltumatu autotöökoda Tartus (Tähe 118). Lisaks hooldame ja remondime ka teisi automarke. Tegutseme alates {SITE["since"]}. Avatud {SITE["hours"]}. Tel {SITE["phone"]}, {SITE["email"]}.

FullDrive ei ole Land Roveri ega Jaguari ametlik esindus. Land Roveri ja Jaguari töödel kasutatakse tehase diagnostikavahendeid, tehase tehnilisi juhendeid ning on ligipääs elektroonilisele hooldusraamatule.

## Põhisuund
- [Land Roveri hooldus ja remont Tartus]({D}/automargid/land-rover/)
- [Jaguari hooldus ja remont Tartus]({D}/automargid/jaguar/)

## Teenused
{svc_lines}

## Muu
- [Automargid]({D}/automargid/)
- [Meist]({D}/meist/)
- [Kontakt]({D}/kontakt/)
""")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    if not PREVIEW:
        open(os.path.join(OUT, "_redirects"), "w").write("/mustand/  /  301\n")
    print(len(PAGES), "lehte ->", OUT)


main()

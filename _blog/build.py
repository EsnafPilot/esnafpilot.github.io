"""EsnafPilot blog builder (Turkish + English).

Turkish posts live in _blog/posts.json. English translations live in _blog/en/*.json:
each file is an object {slug: {title, short, description, tag, image_alt, body}}.
Inside English bodies, write internal links as /blog/<slug> or "/" - the builder rewrites them to /en/...

Add a post to _blog/posts.json (sorted by date automatically), add its English entry, then run:
    python3 _blog/build.py
It regenerates blog/*.html, en/blog/*.html, sitemap.xml and robots.txt.
"""
import json, os, re, glob, html
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://esnafpilot.com"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
TAG_EN = {"E-ticaret ipuçları": "E-commerce tips", "İşletme yönetimi": "Business management",
          "Müşteri ilişkileri": "Customer relations", "Rehber": "Guide"}


def tr_date(d):
    y, m, dd = map(int, d.split("-"))
    return f"{dd} {AYLAR[m - 1]} {y}"


def en_date(d):
    y, m, dd = map(int, d.split("-"))
    return f"{MONTHS[m - 1]} {dd}, {y}"


def esc(s):
    return html.escape(s, quote=True)


def sw_tr(en_url):
    return ('<span class="langsw" role="group" aria-label="Language"><span aria-current="true">TR</span>'
            f'<a href="{en_url}" hreflang="en" lang="en" title="English">EN</a></span>')


def sw_en(tr_url):
    return ('<span class="langsw" role="group" aria-label="Language">'
            f'<a href="{tr_url}" hreflang="tr" lang="tr" title="Türkçe">TR</a><span aria-current="true">EN</span></span>')


L = {
    "tr": {
        "lang": "tr", "home": "/", "blog": "/blog/", "locale": "tr-TR",
        "nav": '<a href="/#ozellikler">Özellikler</a><a href="/#fiyatlar">Fiyatlar</a><a href="/blog/" aria-current="page">Blog</a><a href="mailto:destek@esnafpilot.com">İletişim</a>',
        "foot": '<a href="/blog/">Blog</a><a href="/gizlilik">Gizlilik Politikası</a><a href="/kosullar">Kullanım Koşulları</a><a href="/hesap-sil">Hesap Silme</a><a href="https://www.instagram.com/esnafpilotcom/" rel="noopener">Instagram</a><a href="mailto:destek@esnafpilot.com">destek@esnafpilot.com</a>',
        "cta_h": "EsnafPilot Google Play'de ve App Store'da yayında",
        "cta_p": "Gelir-gider, ürün, müşteri ve rapor takibi ücretsiz planda da var. Android ve iPhone'da hemen başla.",
        "cta_gp": "Google Play'den indir", "cta_as": "App Store'dan indir", "cta_ig": "Instagram'da takip et",
        "more": "Diğer yazılar", "blog_title": "Blog · EsnafPilot", "post_suffix": " · EsnafPilot Blog",
        "blog_desc": "Esnaflar, e-ticaret ve sosyal medya satıcıları için işletme yönetimi, ürün açıklaması ve satış ipuçları.",
        "eyebrow": "EsnafPilot Blog", "h1": "İşini büyütmek için pratik ipuçları",
        "lead": "Gelir-gider takibinden satan ürün açıklamasına; esnaflar, e-ticaret ve sosyal medya satıcıları için kısa ve uygulanabilir yazılar.",
    },
    "en": {
        "lang": "en", "home": "/en/", "blog": "/en/blog/", "locale": "en",
        "nav": '<a href="/en/#features">Features</a><a href="/en/#pricing">Pricing</a><a href="/en/blog/" aria-current="page">Blog</a><a href="mailto:destek@esnafpilot.com">Contact</a>',
        "foot": '<a href="/en/blog/">Blog</a><a href="/en/privacy">Privacy Policy</a><a href="/en/terms">Terms of Use</a><a href="/en/delete-account">Delete Account</a><a href="https://www.instagram.com/esnafpilotcom/" rel="noopener">Instagram</a><a href="mailto:destek@esnafpilot.com">destek@esnafpilot.com</a>',
        "cta_h": "EsnafPilot is on Google Play and the App Store",
        "cta_p": "Income, expense, product, customer and report tracking is included in the free plan too. Start now on Android and iPhone.",
        "cta_gp": "Get it on Google Play", "cta_as": "Download on the App Store", "cta_ig": "Follow on Instagram",
        "more": "More articles", "blog_title": "Blog · EsnafPilot", "post_suffix": " · EsnafPilot Blog",
        "blog_desc": "Business management, product description and sales tips for small shops, e-commerce and social media sellers.",
        "eyebrow": "EsnafPilot Blog", "h1": "Practical tips to grow your business",
        "lead": "From income and expense tracking to product descriptions that sell: short, practical articles for small shops, e-commerce and social media sellers.",
    },
}

HEAD = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#4F46E5">
<link rel="canonical" href="{url}">
{alts}<meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{image}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&display=swap">
<link rel="stylesheet" href="/style.css">
{extra}</head>
<body>
<header class="top"><div class="wrap">
  <a class="brand" href="{home}"><img src="/logo.png" alt="" width="34" height="34"><span>Esnaf<b>Pilot</b></span></a>
  <nav>{nav}{switch}</nav>
</div></header>
<main><div class="wrap">
"""

FOOT = """</div></main>
<footer><div class="wrap">
  <span>© 2026 EsnafPilot</span>
  <nav>{foot}</nav>
</div></footer>
</body>
</html>
"""

CTA = """<section class="cta">
  <h2>{cta_h}</h2>
  <p>{cta_p}</p>
  <div class="cta-row">
    <a class="btn" href="https://play.google.com/store/apps/details?id=com.esnafpilot.app" rel="noopener">{cta_gp}</a>
    <a class="btn" href="https://apps.apple.com/tr/app/esnafpilot/id6838620182" rel="noopener">{cta_as}</a>
    <a class="btn ghost" href="https://www.instagram.com/esnafpilotcom/" rel="noopener">{cta_ig}</a>
  </div>
</section>
"""


def to_en_links(body):
    body = re.sub(r'href="/blog/', 'href="/en/blog/', body)
    body = body.replace('href="/"', 'href="/en/"')
    return body


def alts(tr_url, en_url):
    if not en_url:
        return ""
    return (f'<link rel="alternate" hreflang="tr" href="{SITE}{tr_url}">\n'
            f'<link rel="alternate" hreflang="en" href="{SITE}{en_url}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{SITE}{tr_url}">\n')


def load_en():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "_blog", "en", "*.json"))):
        out.update(json.load(open(f, encoding="utf-8")))
    return out


def page_head(lang, **kw):
    return HEAD.format(lang=L[lang]["lang"], home=L[lang]["home"], nav=L[lang]["nav"], **kw)


def main():
    posts = json.load(open(os.path.join(ROOT, "_blog", "posts.json"), encoding="utf-8"))
    posts.sort(key=lambda p: p["date"], reverse=True)
    en = load_en()
    en_posts = []
    for p in posts:
        e = en.get(p["slug"])
        if e:
            q = dict(p)
            q.update({"title": e["title"], "short": e.get("short", e["title"]), "description": e["description"],
                      "tag": e.get("tag") or TAG_EN.get(p["tag"], p["tag"]), "image_alt": e["image_alt"],
                      "body": to_en_links(e["body"])})
            en_posts.append(q)
    en_slugs = {p["slug"] for p in en_posts}
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "en", "blog"), exist_ok=True)

    def write_posts(lst, lang):
        c = L[lang]
        for p in lst:
            base = "/blog/" if lang == "tr" else "/en/blog/"
            url = f"{SITE}{base}{p['slug']}"
            has_en = p["slug"] in en_slugs
            tr_u, en_u = f"/blog/{p['slug']}", (f"/en/blog/{p['slug']}" if has_en else None)
            ld = {
                "@context": "https://schema.org", "@type": "BlogPosting",
                "headline": p["title"], "description": p["description"],
                "image": SITE + p["image"], "datePublished": p["date"], "dateModified": p.get("updated", p["date"]),
                "inLanguage": c["locale"], "mainEntityOfPage": url,
                "author": {"@type": "Organization", "name": "EsnafPilot", "url": SITE},
                "publisher": {"@type": "Organization", "name": "EsnafPilot", "logo": {"@type": "ImageObject", "url": SITE + "/logo.png"}},
            }
            extra = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n"
            pool = lst
            others = [o for o in pool if o is not p][:3]
            more = ""
            if others:
                more = f'<aside class="more"><h2>{c["more"]}</h2><ul>' + "".join(
                    f'<li><a href="{base}{o["slug"]}">{esc(o["title"])}</a></li>' for o in others) + "</ul></aside>\n"
            switch = sw_tr(en_u or "/en/blog/") if lang == "tr" else sw_en(tr_u)
            body = page_head(lang, title=esc(p["title"]) + c["post_suffix"], desc=esc(p["description"]), url=url,
                             alts=alts(tr_u, en_u), ogtype="article", ogtitle=esc(p["title"]),
                             image=SITE + p["image"], extra=extra, switch=switch)
            dt = tr_date(p["date"]) if lang == "tr" else en_date(p["date"])
            body += f"""<article class="doc post">
<p class="crumbs"><a href="{c['blog']}">Blog</a> · <span>{esc(p['tag'])}</span></p>
<h1>{esc(p['title'])}</h1>
<p class="meta"><time datetime="{p['date']}">{dt}</time> · EsnafPilot</p>
<img class="cover" src="{p['image']}" alt="{esc(p['image_alt'])}" width="1080" height="1350">
{p['body']}
</article>
{more}{CTA.format(**c)}"""
            body += FOOT.format(**c)
            outdir = os.path.join(ROOT, "blog" if lang == "tr" else os.path.join("en", "blog"))
            open(os.path.join(outdir, p["slug"] + ".html"), "w", encoding="utf-8").write(body)

    def write_index(lst, lang):
        c = L[lang]
        base = "/blog/" if lang == "tr" else "/en/blog/"
        cards = "".join(f"""<a class="card" href="{base}{p['slug']}">
  <img src="{p['image']}" alt="" width="1080" height="1350" loading="lazy">
  <div><span class="ctag">{esc(p['tag'])}</span><h2>{esc(p['title'])}</h2><p>{esc(p['description'])}</p><time datetime="{p['date']}">{tr_date(p['date']) if lang == 'tr' else en_date(p['date'])}</time></div>
</a>
""" for p in lst)
        url = SITE + base
        switch = sw_tr("/en/blog/") if lang == "tr" else sw_en("/blog/")
        idx = page_head(lang, title=c["blog_title"], desc=c["blog_desc"], url=url, alts=alts("/blog/", "/en/blog/") if en_posts else "",
                        ogtype="website", ogtitle="EsnafPilot Blog", image=SITE + "/logo.png", extra="", switch=switch)
        idx += f"""<section class="blog-head">
  <span class="eyebrow">{c['eyebrow']}</span>
  <h1>{c['h1']}</h1>
  <p>{c['lead']}</p>
</section>
<div class="cards">
{cards}</div>
{CTA.format(**c)}"""
        idx += FOOT.format(**c)
        outdir = os.path.join(ROOT, "blog" if lang == "tr" else os.path.join("en", "blog"))
        open(os.path.join(outdir, "index.html"), "w", encoding="utf-8").write(idx)

    write_posts(posts, "tr")
    write_index(posts, "tr")
    if en_posts:
        write_posts(en_posts, "en")
        write_index(en_posts, "en")

    today = date.today().isoformat()
    urls = [(SITE + "/", today), (SITE + "/blog/", posts[0]["date"] if posts else today),
            (SITE + "/gizlilik", "2026-10-05"), (SITE + "/kosullar", "2026-10-05"), (SITE + "/hesap-sil", "2026-10-08"),
            (SITE + "/en/", "2026-12-19"), (SITE + "/en/privacy", "2026-12-19"), (SITE + "/en/terms", "2026-12-19"),
            (SITE + "/en/delete-account", "2026-12-19")]
    if en_posts:
        urls.append((SITE + "/en/blog/", en_posts[0]["date"]))
    urls += [(f"{SITE}/blog/{p['slug']}", p.get("updated", p["date"])) for p in posts]
    urls += [(f"{SITE}/en/blog/{p['slug']}", p.get("updated", p["date"])) for p in en_posts]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"built {len(posts)} tr posts, {len(en_posts)} en posts")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Ana sayfayı (TR + EN) üretir: python3 _home/build.py
İçerik: body.tr.html (EN metinleri aşağıdaki EN listesinden gelir), görünüm: style.css"""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(R, "_home")
rd = lambda f: open(os.path.join(H, f), encoding="utf-8").read()
css, tr, EN = rd("style.css"), rd("body.tr.html"), [l.split(" => ") for l in rd("en.txt").splitlines() if " => " in l]
slats = "".join(f'<path d="M58 {y}H622V{y+4}H58z" fill="#B7BCD6"/>' for y in range(232, 522, 20))
awn = "".join(f'<path d="M{40+i*60} 168h60v58a30 30 0 0 1-60 0z" fill="{"#fff" if i % 2 else "#E5484D"}"/>' for i in range(10)) + '<path d="M40 168H640V182H40z" fill="#1E1A78" opacity=".18"/>'
tick = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l5 5L17 5"/></svg>'
SHOTS = {"tr": [("anasayfa", "Anasayfa", "Son 30 günün geliri, gideri ve kasan."), ("urunler", "Ürünler", "Fotoğraf, fiyat, kategori ve stok."), ("musteriler", "Müşteriler", "Telefon, e-posta ve adres bir dokunuşta."), ("ai", "AI satış metni", "Pazaryeri, sosyal medya ve reklam için."), ("ai-gorsel", "AI görsel", "Platformu seç, görselini tarif et."), ("premium", "Paketler", "Planını uygulamadan yönet.")],
         "en": [("anasayfa", "Home", "Income, expenses and cash for the last 30 days."), ("urunler", "Products", "Photo, price, category and stock."), ("musteriler", "Customers", "Phone, email and address in one tap."), ("ai", "AI sales copy", "For marketplaces, social media and ads."), ("ai-gorsel", "AI images", "Pick a platform and describe your image."), ("premium", "Plans", "Manage your plan in the app.")]}
PLANS = {"tr": [("Ücretsiz", "0 ₺", "0 ₺", "her zaman", "her zaman", ["Gelir-gider, ürün ve müşteri takibi", "Raporlar ve nakit akışı", "1 AI metin denemesi"]),
                ("Plus", "399 ₺", "3.990 ₺", "her ay", "her yıl, 2 ay bedava", ["Temel işletme özellikleri", "Ayda 200 AI metin", "Ayda 30 AI görsel", "Öncelikli destek"]),
                ("Pro", "699 ₺", "6.990 ₺", "her ay", "her yıl, 2 ay bedava", ["Temel işletme özellikleri", "Ayda 500 AI metin", "Ayda 60 AI görsel", "Öncelikli destek"])],
         "en": [("Free", "0 ₺", "0 ₺", "forever", "forever", ["Income, expense, product and customer tracking", "Reports and cash flow", "1 AI text trial"]),
                ("Plus", "399 ₺", "3,990 ₺", "per month", "per year, 2 months free", ["Core business features", "200 AI texts per month", "30 AI images per month", "Priority support"]),
                ("Pro", "699 ₺", "6,990 ₺", "per month", "per year, 2 months free", ["Core business features", "500 AI texts per month", "60 AI images per month", "Priority support"])]}
HEAD = {"tr": ("tr", "EsnafPilot · İşletmeni cebinden yönet", "Esnaflar, e-ticaret ve sosyal medya satıcıları için gelir-gider takibi, ürün ve müşteri yönetimi ile yapay zeka destekli ürün açıklaması ve görsel üretimi.", "Gelir-gider, ürün ve müşteri takibi + yapay zeka ile ürün açıklaması ve görsel. Google Play ve App Store'da yayında.", "https://esnafpilot.com/"),
        "en": ("en", "EsnafPilot · Run your business from your pocket", "Income and expense tracking, product and customer management, plus AI-powered product descriptions and images for small shops, e-commerce and social media sellers.", "Income, expenses, products and customers, plus AI product descriptions and images. On Google Play and the App Store.", "https://esnafpilot.com/en/")}


def page(l):
    lang, title, desc, og, url = HEAD[l]
    b = tr
    if l == "en":
        for a, c in EN:
            assert a in b, "Çevrilecek metin bulunamadı: " + a
            b = b.replace(a, c)
    scr = "ekranı" if l == "tr" else "screen"
    shots = "".join(f'<figure><div class="ph"><img src="/img/{a}.webp" alt="{t} {scr}" width="540" height="1072" loading="lazy" decoding="async"></div><figcaption>{t}<span>{d}</span></figcaption></figure>' for a, t, d in SHOTS[l])
    plans = "".join(f'<div class="plan{" pro" if n == "Pro" else ""}"><h3>{n}</h3><div class="pr" data-m="{m}" data-yr="{y}" data-m2="{m2}" data-y2="{y2}">{m}</div><div class="pe">{m2}</div><ul>' + "".join(f"<li>{tick}{x}</li>" for x in u) + "</ul></div>" for n, m, y, m2, y2, u in PLANS[l])
    for k, v in dict(SLATS=slats, AWN=awn, SHOTS=shots, PLANS=plans, FAQ=rd(f"faq.{l}.html").strip()).items():
        b = b.replace("${" + k + "}", v)
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#4F46E5">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{og}">
<meta property="og:image" content="https://esnafpilot.com/logo.png">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="tr" href="https://esnafpilot.com/">
<link rel="alternate" hreflang="en" href="https://esnafpilot.com/en/">
<link rel="alternate" hreflang="x-default" href="https://esnafpilot.com/">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/manrope-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/manrope-latin-ext.woff2" as="font" type="font/woff2" crossorigin>
<style>
{css.strip()}
</style>
</head>
<body>
{b.strip()}
</body>
</html>
"""


for l, out in (("tr", "index.html"), ("en", "en/index.html")):
    open(os.path.join(R, out), "w", encoding="utf-8").write(page(l))
print("Ana sayfa üretildi (TR + EN)")

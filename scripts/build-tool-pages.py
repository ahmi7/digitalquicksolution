#!/usr/bin/env python3
"""Generate AI-tool price pages under public/<slug>-price-pakistan/index.html.

Prices are read from the T table in public/index.html so pages stay in sync
with the store. Run after price changes:  python3 scripts/build-tool-pages.py
"""
import html
import json
import pathlib
import re
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
WA = "12709357332"
BASE = "https://digitalquicksolution.com"
RATE = 280  # PKR per USD, same as C.rate in public/index.html
DUR = [("1 month", 1), ("3 months", 2.7), ("6 months", 5), ("12 months", 9)]

# name, slug, one-line use, who it is for, 3 selling points
TOOLS = [
    ("ChatGPT", "chatgpt", "AI chat, writing, coding help and image ideas in one assistant",
     "students, freelancers, content writers and businesses",
     ["Answers, essays, emails and code in seconds", "Works in English and Urdu", "Saves hours of daily writing work"]),
    ("Canva", "canva", "designs, social media posts, logos and presentations without a designer",
     "shop owners, social media managers and students",
     ["Thousands of ready templates", "Premium photos, fonts and background remover", "Design a full post in minutes"]),
    ("CapCut", "capcut", "reels and short-video editing with premium effects and no watermark",
     "TikTok, Instagram and YouTube creators",
     ["Trending templates and effects", "Auto captions in one tap", "Exports clean, without watermark"]),
    ("Gemini", "gemini", "Google's AI assistant for research, writing and productivity",
     "students, researchers and office teams",
     ["Fast research with sources", "Works with Google Docs and Gmail", "Great for summaries and drafts"]),
    ("Claude", "claude", "careful AI for long documents, coding and detailed reasoning",
     "developers, writers and analysts",
     ["Reads very long documents", "Strong, clean code help", "Natural, human-like writing"]),
    ("Netflix", "netflix", "movies and series streaming on phone, TV and laptop",
     "families and movie lovers",
     ["Watch on phone, TV and laptop", "HD streaming without ads", "New movies and series every week"]),
    ("Spotify", "spotify", "music and podcasts without ads, with offline downloads",
     "music lovers and daily commuters",
     ["No ads between songs", "Download and listen offline", "Playlists for every mood"]),
    ("SEMrush", "semrush", "keyword research and SEO competitor analysis for ranking on Google",
     "SEO freelancers, agencies and website owners",
     ["See competitors' keywords", "Track your Google rankings", "Find content ideas that rank"]),
    ("Grammarly", "grammarly", "grammar, spelling and tone checking for clear English writing",
     "students, writers and professionals",
     ["Fixes grammar as you type", "Makes emails sound professional", "Works in Word, Gmail and browsers"]),
    ("Notion", "notion", "notes, tasks, docs and team wikis in one workspace",
     "teams, students and freelancers",
     ["Notes, tasks and docs together", "Templates for every workflow", "Share pages with your team"]),
    ("YouTube Premium", "youtube-premium", "YouTube without ads, with background play and downloads",
     "daily YouTube viewers and learners",
     ["No ads on any video", "Play videos with screen off", "Download videos for offline"]),
    ("NordVPN", "nordvpn", "fast, secure VPN for privacy and safe browsing on any network",
     "remote workers, travellers and privacy-conscious users",
     ["Hides your location and IP", "Safe on public Wi-Fi", "Fast servers worldwide"]),
]

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;color:#1e1b4b;background:linear-gradient(180deg,#4f46e5 0,#7c6cff 300px,#c7d2fe 560px,#fde8d7 820px,#eef0ff 1150px);line-height:1.6}
.w{max-width:1080px;margin:0 auto;padding:0 20px}
header{position:sticky;top:14px;z-index:10;padding:0 20px}
.hb{max-width:1080px;margin:0 auto;background:#fff;border:1px solid #ddd6fe;border-radius:18px;box-shadow:0 18px 45px rgba(49,46,129,.22);padding:0 18px;height:68px;display:flex;align-items:center;gap:18px}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;color:#1e1b4b;font-weight:800}
.lm{width:40px;height:40px;border-radius:12px;background:linear-gradient(135deg,#4f46e5,#9333ea);color:#fff;display:grid;place-items:center;font-weight:900;box-shadow:0 8px 20px rgba(109,40,217,.4)}
nav{margin-left:auto;display:flex;gap:16px;flex-wrap:wrap}
nav a{color:#1e1b4b;text-decoration:none;font-weight:600;text-transform:uppercase;font-size:13px;letter-spacing:.6px}
.hero{text-align:center;padding:64px 20px 30px;color:#fff}
.eyebrow{text-transform:uppercase;letter-spacing:1.6px;font-size:12px;font-weight:800;color:#e0e7ff}
h1{font-size:clamp(30px,5.5vw,50px);line-height:1.12;margin:10px auto 16px;max-width:20ch;text-shadow:0 4px 30px rgba(49,46,129,.35)}
.lead{font-size:19px;color:#eef2ff;max-width:62ch;margin:0 auto}
.price{font-size:clamp(22px,3.5vw,30px);font-weight:900;color:#fff;margin:18px 0 0}
.cta-row{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin:24px 0 8px}
.btn{display:inline-block;border-radius:999px;background:linear-gradient(135deg,#4f46e5,#9333ea);color:#fff;text-decoration:none;font-weight:700;padding:13px 26px;box-shadow:0 12px 28px rgba(109,40,217,.35)}
.btn.o{background:rgba(255,255,255,.9);color:#312e81}
.btn.wa{background:#25d366;color:#06240f}
section{padding:34px 0}
.card{background:#fff;border-radius:24px;padding:clamp(24px,4vw,42px);box-shadow:0 25px 60px rgba(49,46,129,.13)}
h2{font-size:clamp(24px,3.6vw,34px);margin:0 0 12px;letter-spacing:-.5px}
.sub{color:#5b5680;max-width:68ch}
table{width:100%;border-collapse:collapse;margin-top:18px}
th,td{text-align:left;padding:13px 14px;border-bottom:1px solid #e4e0ff}
th{background:#f6f5ff;color:#312e81}
td b{color:#312e81}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:18px;margin-top:20px}
.mini{background:#f6f5ff;border:1px solid #e4e0ff;border-radius:18px;padding:20px}
details{border-bottom:1px solid #e4e0ff;padding:14px 4px}
summary{font-weight:700;cursor:pointer}
details p{color:#3f3a63;margin:8px 0 4px}
.rel{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.rel a{background:#eef0ff;border:1px solid #ddd6fe;color:#312e81;text-decoration:none;font-weight:700;border-radius:999px;padding:9px 16px}
.cta{background:linear-gradient(135deg,#4f46e5,#7c3aed 60%,#9333ea);border-radius:28px;color:#fff;text-align:center;padding:clamp(28px,5vw,48px)}
.cta h2{color:#fff}.cta p{color:#e6eaff;max-width:56ch;margin:0 auto 20px}
footer{background:#fff;border-radius:26px 26px 0 0;margin-top:34px;padding:30px 0;color:#5b5680}
footer a{color:#312e81}
@media(max-width:760px){nav{display:none}.hero{padding-top:42px}}
"""


def prices():
    index = (PUBLIC / "index.html").read_text(encoding="utf-8")
    table = re.search(r"const T=\{(.*?)\};", index, re.S).group(1)
    found = {}
    for name, price in re.findall(r"([A-Za-z0-9 .+&-]+):(\d+)", table):
        found[name.strip()] = int(price)
    return found


def pkr(n):
    return "Rs. " + f"{round(n):,}"


def usd(n):
    return "$" + f"{n / RATE:,.2f}"


def wa_link(text):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(text)


def render(tool, price, others):
    name, slug, use, who, points = tool
    page_slug = f"{slug}-price-pakistan"
    url = f"{BASE}/{page_slug}/"
    title = f"{name} Price in Pakistan — {pkr(price)}/month | Digital Quick Solution"
    desc = (f"Buy {name} subscription in Pakistan from {pkr(price)} per month "
            f"({usd(price)}). 1, 3, 6 and 12-month plans, PKR & USD prices, "
            f"WhatsApp checkout and support.")
    rows = ""
    for label, mult in DUR:
        total = price * mult
        rows += (f"<tr><td>{label}</td><td><b>{pkr(total)}</b></td>"
                 f"<td>{usd(total)}</td><td>{pkr(total / (mult if mult == 1 else {'2.7':3,'5':6,'9':12}[str(mult)]))}/month</td></tr>")
    minis = "".join(f'<div class="mini">{html.escape(p)}</div>' for p in points)
    faqs = [
        (f"How much is {name} in Pakistan?",
         f"{name} starts at {pkr(price)} for 1 month ({usd(price)}) at Digital Quick Solution. "
         f"Longer plans cost less per month — see the price table above."),
        (f"How do I buy {name}?",
         "Message us on WhatsApp with the plan you want, or add it to the cart in our AI tools "
         "store and check out on WhatsApp. We confirm the total and activate your plan."),
        ("Can I pay in PKR?",
         "Yes. All prices are shown in PKR and USD, so Pakistani clients pay in rupees with no "
         "card or dollar account needed."),
        ("What if it stops working?",
         "Message us on WhatsApp. Support is included with every plan, and we fix or replace "
         "plans that fail on our side."),
    ]
    faq_html = "".join(
        f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
        for q, a in faqs)
    related = "".join(
        f'<a href="/{s}-price-pakistan/">{html.escape(n)} price</a>' for n, s in others)
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Product", "name": f"{name} subscription", "url": url,
             "description": desc,
             "offers": {"@type": "Offer", "priceCurrency": "PKR", "price": price,
                        "availability": "https://schema.org/InStock", "url": url}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": "AI Tools", "item": BASE + "/ai-tools/"},
                {"@type": "ListItem", "position": 3, "name": f"{name} price in Pakistan", "item": url}]},
        ],
    }
    order = wa_link(f"Assalam-o-Alaikum! I want to buy {name} subscription. Please share plan details.")
    return page_slug, f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<script type="application/ld+json">{json.dumps(schema)}</script>
<style>{CSS}</style>
</head>
<body>
<header><div class="hb">
<a class="logo" href="/"><span class="lm" aria-hidden="true">DQ</span><span>Digital Quick Solution</span></a>
<nav><a href="/seo-services/">SEO</a><a href="/social-media-marketing/">Social Media</a><a href="/digital-marketing/">Digital Marketing</a><a href="/ai-tools/">AI Tools</a><a href="/#contact">Contact</a></nav>
</div></header>
<main>
<div class="hero w">
<p class="eyebrow">{html.escape(name)} Subscription · Pakistan</p>
<h1>{html.escape(name)} price in Pakistan</h1>
<p class="lead">{html.escape(name)} for {html.escape(use)} — made for {html.escape(who)}.</p>
<p class="price">From {pkr(price)}/month · {usd(price)}</p>
<p class="cta-row"><a class="btn wa" href="{order}" target="_blank" rel="noopener">Order on WhatsApp</a><a class="btn o" href="/#store">See all 101+ tools</a></p>
</div>
<section><div class="w"><div class="card">
<h2>{html.escape(name)} plans &amp; prices</h2>
<p class="sub">Starting prices in PKR and USD. Longer plans cost less per month. Final total is confirmed on WhatsApp before you pay.</p>
<table><tr><th>Plan</th><th>Price (PKR)</th><th>Price (USD)</th><th>Per month</th></tr>{rows}</table>
</div></div></section>
<section><div class="w"><div class="card">
<h2>Why people buy {html.escape(name)}</h2>
<div class="cols">{minis}</div>
<h2 style="margin-top:30px">How to buy in 3 steps</h2>
<p class="sub">1. Message us on WhatsApp and choose your plan. 2. Pay in PKR or USD as confirmed. 3. We activate your {html.escape(name)} plan and stay available on WhatsApp for support.</p>
</div></div></section>
<section><div class="w"><div class="card">
<h2>Questions, answered</h2>
{faq_html}
<h2 style="margin-top:28px">More tool prices</h2>
<div class="rel">{related}<a href="/ai-tools/">All AI tools</a></div>
</div></div></section>
<section><div class="w"><div class="cta">
<h2>Get {html.escape(name)} today</h2>
<p>Order on WhatsApp in minutes — PKR and USD prices, 1 to 12-month plans, support included.</p>
<a class="btn o" href="{order}" target="_blank" rel="noopener">Order {html.escape(name)} on WhatsApp</a>
</div></div></section>
</main>
<footer><div class="w">
<p><b>Digital Quick Solution</b> — SEO, social media and digital marketing, plus 101+ AI tools and subscriptions in USD and PKR.</p>
<p>WhatsApp: +1 270 935-7332 · <a href="/">digitalquicksolution.com</a></p>
<p>Independent business and reseller. All product names and logos belong to their owners.</p>
</div></footer>
</body>
</html>
"""


def main():
    found = prices()
    slugs = []
    for tool in TOOLS:
        name = tool[0]
        if name not in found:
            raise SystemExit(f"price not found for {name}")
        others = [(t[0], t[1]) for t in TOOLS if t[0] != name][:6]
        page_slug, page = render(tool, found[name], others)
        out = PUBLIC / page_slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        slugs.append(page_slug)
        print(page_slug, found[name], out.stat().st_size)
    (ROOT / "scripts" / "tool-page-slugs.json").write_text(json.dumps(slugs))


if __name__ == "__main__":
    main()

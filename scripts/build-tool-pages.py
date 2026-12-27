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
# Exact PKR plans (label, price) mirroring PL in public/index.html; tools not listed use DUR.
PLANS = {
    "ChatGPT": [
        [
            "Plus Shared – 1 month",
            1200
        ],
        [
            "Go – 1 month",
            1450
        ],
        [
            "Business Shared – 1 month",
            1700
        ],
        [
            "Go – 3 months",
            3000
        ],
        [
            "Plus VIP – 1 month",
            3000
        ],
        [
            "Plus Own-Account Upgrade – 1 month",
            5200
        ]
    ],
    "Canva": [
        [
            "Pro – 1 month",
            300
        ],
        [
            "Pro – 1 year",
            1300
        ]
    ],
    "CapCut": [
        [
            "Pro – 7 days",
            250
        ],
        [
            "Pro Personal – 30 days",
            700
        ],
        [
            "Pro Team – 1 month",
            1200
        ],
        [
            "Pro Team – 3 months",
            2300
        ],
        [
            "Pro VIP – 6 months",
            3800
        ],
        [
            "Pro VIP – 12 months",
            5500
        ]
    ],
    "Gemini": [
        [
            "AI Plus – 6 months",
            1000
        ]
    ],
    "Claude": [
        [
            "Pro – 1 month",
            2500
        ]
    ],
    "Netflix": [
        [
            "Premium 4K slot – 1 month",
            1000
        ],
        [
            "Premium 4K private slot – 3 months",
            3000
        ],
        [
            "Premium 4K full account – 1 month",
            3500
        ],
        [
            "Premium 4K private slot – 6 months",
            5500
        ]
    ],
    "Spotify": [
        [
            "Premium – 2 months",
            1500
        ],
        [
            "Family slot – 3 months",
            2000
        ],
        [
            "Family slot – 6 months",
            3500
        ],
        [
            "Family slot – 1 year",
            5000
        ]
    ],
    "Notion": [
        [
            "Business + Notion AI – 3 months",
            1600
        ],
        [
            "Plus – 1 year",
            1700
        ],
        [
            "Plus – 2 years",
            2500
        ]
    ],
    "YouTube Premium": [
        [
            "Family slot – 1 month",
            300
        ]
    ],
    "NordVPN": [
        [
            "Premium – 3 days",
            300
        ],
        [
            "Premium – 3 months",
            2500
        ]
    ]
}

# name, slug, one-line use, who it is for, 3 selling points
TOOLS = [
    ("ChatGPT", "chatgpt", "AI chat, writing, coding help and image ideas in one assistant",
     "students, freelancers, content writers and businesses",
     ["Answers, essays, emails and code in seconds", "Works in English", "Saves hours of daily writing work"]),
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
:root{--ink:#0F172A;--body:#334155;--muted:#64748B;--brand:#6D28D9;--brand-600:#7C3AED;--brand-50:#F5F3FF;--accent:#D97706;--whatsapp:#128C4E;--surface:#F8FAFC;--line:#E2E8F0;--footer:#0B1220;--shadow-card:0 1px 2px rgba(15,23,42,.06),0 8px 24px rgba(15,23,42,.06)}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;color:var(--body);background:#fff;line-height:1.625}
h1,h2,h3{color:var(--ink);letter-spacing:-.02em}
.w{max-width:1200px;margin:0 auto;padding:0 24px}
header{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.hb{max-width:1200px;margin:0 auto;padding:0 24px;height:64px;display:flex;align-items:center;gap:18px}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:800}
.lm{width:36px;height:36px;border-radius:10px;background:var(--brand);color:#fff;display:grid;place-items:center;font-weight:800;font-size:14px}
nav{margin-left:auto;display:flex;gap:20px;flex-wrap:wrap}
nav a{color:var(--body);text-decoration:none;font-weight:500;font-size:15px}
nav a:hover{color:var(--brand)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.hero-wrap{background:linear-gradient(180deg,var(--brand-50),#fff)}
.hero{padding:72px 24px 80px}.hero-grid{display:grid;grid-template-columns:1.15fr .85fr;gap:48px;align-items:center}.visual{background:linear-gradient(150deg,#6D28D9,#4338CA);border-radius:24px;min-height:420px;padding:32px;color:#fff;display:flex;flex-direction:column;box-shadow:0 24px 64px rgba(15,23,42,.24)}.visual .vtop{display:flex;align-items:center;gap:12px}.visual .vtop span.lm{box-sizing:border-box;background:rgba(255,255,255,.16);color:#fff;margin:0;width:44px;min-width:44px;height:44px;min-height:44px;padding:0;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;line-height:1;font-size:14px;font-weight:800;letter-spacing:.02em;text-align:center;flex:none;overflow:visible}.visual .vtop b{font-size:17px}.visual .vtop div span{display:block;font-size:13px;color:rgba(255,255,255,.8)}.sample{margin-top:auto;background:#fff;color:var(--body);border-radius:16px;padding:20px;box-shadow:var(--shadow-card)}.sample .stag{display:inline-block;background:var(--brand-50);color:var(--brand);font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;border-radius:999px;padding:3px 10px;margin-bottom:14px}.sample .srow{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line);font-size:14px}.sample .srow:last-child{border:0}.sample .srow b{color:var(--ink);font-variant-numeric:tabular-nums;white-space:nowrap}.bars{display:flex;align-items:flex-end;gap:8px;height:72px;margin:4px 0 10px}.bars i{flex:1;border-radius:6px 6px 2px 2px;background:var(--brand-50);border:1px solid #EDE9FE}.bars i:last-child{background:var(--brand)}.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin:4px 0 12px}.cal i{aspect-ratio:1;border-radius:8px;background:var(--surface);border:1px solid var(--line)}.cal i.on{background:var(--brand);border-color:var(--brand)}.cal i.tint{background:var(--brand-50);border-color:#EDE9FE}
.eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:12px;font-weight:700;color:var(--brand)}
h1{font-size:clamp(34px,4.6vw,52px);line-height:1.1;margin:12px 0 16px;max-width:16ch}
.lead{font-size:18px;color:var(--body);max-width:600px;margin:0}
.cta-row{display:flex;gap:12px;flex-wrap:wrap;margin:28px 0 8px}
.btn{display:inline-flex;align-items:center;justify-content:center;border-radius:12px;background:var(--brand);border:1px solid var(--brand);color:#fff;text-decoration:none;font-weight:600;padding:13px 24px;min-height:48px;transition:background .15s,transform .15s}
.btn:hover{background:var(--brand-600);transform:translateY(-1px)}
.btn.o{background:#fff;color:var(--ink);border-color:var(--line)}
.btn.o:hover{background:var(--surface)}
.btn.wa{background:var(--whatsapp);border-color:var(--whatsapp)}
.btn.wa:hover{background:#0E7A43}
section{padding:72px 0;scroll-margin-top:88px}section.alt{background:var(--surface)}section.alt .pkg{background:#fff}
.card{background:#fff;border:1px solid var(--line);border-radius:24px;padding:clamp(24px,4vw,42px);box-shadow:var(--shadow-card)}
h2{font-size:clamp(26px,3.6vw,36px);line-height:1.22;margin:0 0 12px}
.sub{color:var(--muted);max-width:680px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:24px;margin-top:24px}
.pkg{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:24px;display:flex;flex-direction:column;box-shadow:var(--shadow-card);transition:transform .18s ease-out,box-shadow .18s ease-out}.pkg:hover{transform:translateY(-2px)}.pkg.pop{border:2px solid var(--brand);background:#fff}.pkg .btn{margin-top:auto;width:100%}
.pkg h3{margin:0 0 4px;font-size:20px}.pkg .tag{color:var(--brand);font-weight:600;margin:0 0 12px}
.pkg ul{margin:0 0 20px;padding:0;list-style:none;color:var(--body);flex:1}
.pkg ul li{padding:5px 0 5px 26px;position:relative}
.pkg ul li::before{content:"✓";position:absolute;left:0;color:var(--brand);font-weight:700}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:24px;margin-top:24px}
.mini{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:20px;display:block;text-decoration:none;color:var(--body)}a.mini:hover{border-color:var(--brand-600)}a.mini .go{color:var(--brand);font-weight:600;font-size:14px}
.mini b{display:block;margin-bottom:6px;color:var(--ink)}
details{border-bottom:1px solid var(--line);padding:0 4px}
summary{font-weight:600;color:var(--ink);cursor:pointer;list-style:none;padding:16px 32px 16px 0;position:relative}
summary::-webkit-details-marker{display:none}
summary::after{content:"";position:absolute;right:6px;top:50%;width:9px;height:9px;border-right:2px solid var(--brand);border-bottom:2px solid var(--brand);transform:translateY(-70%) rotate(45deg);transition:transform .24s}
details[open] summary::after{transform:translateY(-30%) rotate(225deg)}
details p{color:var(--body);margin:0 0 16px;max-width:720px}
.rel{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.rel a{background:#fff;border:1px solid var(--line);color:var(--ink);text-decoration:none;font-weight:600;border-radius:999px;padding:10px 18px;min-height:44px;display:inline-flex;align-items:center}
.rel a:hover{border-color:var(--brand);color:var(--brand)}
.cta{background:linear-gradient(135deg,#6D28D9,#4338CA);border-radius:24px;color:#fff;text-align:center;padding:clamp(32px,5vw,48px)}
.cta h2{color:#fff}.cta p{color:rgba(255,255,255,.88);max-width:600px;margin:0 auto 22px}
.cta .btn.o{background:#fff;color:var(--brand);border-color:#fff}
footer{background:var(--footer);margin-top:24px;padding:48px 0 32px;color:#94A3B8}
footer b{color:#fff}footer a{color:#CBD5E1}footer a:hover{color:#fff}
@media(max-width:900px){.hero-grid{grid-template-columns:1fr;gap:32px}.visual{min-height:0}}@media(max-width:768px){nav{display:none}.hero{padding:48px 16px}.w,.hb{padding:0 16px}section{padding:48px 0}}@media(max-width:400px){.logo span:last-child{display:none}}
.dqs-chat-btn{bottom:88px!important}.dqs-chat-box{bottom:158px!important}@media(max-width:768px){.dqs-chat-btn{bottom:96px!important}.dqs-chat-box{bottom:166px!important}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}

.price{font-size:clamp(22px,3.5vw,30px);font-weight:800;color:var(--ink);margin:20px 0 0;font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;margin-top:20px;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:13px 14px;border-bottom:1px solid var(--line)}
th{background:var(--surface);color:var(--ink)}
td b{color:var(--ink)}
@media(max-width:560px){th,td{padding:10px 8px;font-size:14px}}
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
    title = f"{name} Price in Pakistan — from {pkr(price)} | Digital Quick Solution"
    desc = (f"Buy cheap {name} premium subscription in Pakistan from {pkr(price)} "
            f"({usd(price)}). PKR & USD prices, "
            f"WhatsApp checkout and support.")
    rows = ""
    if name in PLANS:
        for label, total in PLANS[name]:
            rows += (f"<tr><td>{html.escape(label)}</td><td><b>{pkr(total)}</b></td>"
                     f"<td>{usd(total)}</td></tr>")
        head = "<tr><th>Plan</th><th>Price (PKR)</th><th>Price (USD)</th></tr>"
    else:
        for label, mult in DUR:
            total = price * mult
            rows += (f"<tr><td>{label}</td><td><b>{pkr(total)}</b></td>"
                     f"<td>{usd(total)}</td><td>{pkr(total / (mult if mult == 1 else {'2.7':3,'5':6,'9':12}[str(mult)]))}/month</td></tr>")
        head = "<tr><th>Plan</th><th>Price (PKR)</th><th>Price (USD)</th><th>Per month</th></tr>"
    minis = "".join(f'<div class="mini">{html.escape(p)}</div>' for p in points)
    faqs = [
        (f"How much is {name} in Pakistan?",
         f"{name} starts at {pkr(price)} ({usd(price)}) at Digital Quick Solution — "
         f"see the plan prices in the table above."),
        (f"How do I buy {name}?",
         "Message us on WhatsApp with the plan you want, or add it to the cart in our AI tools "
         "store and check out on WhatsApp. We confirm the total and activate your plan."),
        ("Can I pay in PKR?",
         "Yes. All prices are shown in PKR and USD, so Pakistani clients pay in rupees with no "
         "international card or dollar account needed."),
        (f"What is the cheapest way to get {name} in Pakistan?",
         f"Our {name} plans start at {pkr(price)} ({usd(price)}) with PKR pricing and WhatsApp checkout — "
         "compare the plan table above and pick the duration that fits your budget."),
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
    order = wa_link(f"Hello! I want to buy {name} subscription. Please share plan details.")
    return page_slug, f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Digital Quick Solution">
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
<nav><a href="/seo-services/">SEO</a><a href="/social-media-marketing/">Social Media</a><a href="/digital-marketing/">Digital Marketing</a><a href="/ai-chatbot/">AI Chatbot</a><a href="/ai-tools/">AI Tools</a><a href="/#contact">Contact</a></nav>
</div></header>
<main>
<div class="hero-wrap"><div class="hero w"><div class="hero-grid"><div>
<p class="eyebrow">{html.escape(name)} Subscription · Pakistan</p>
<h1>{html.escape(name)} price in Pakistan</h1>
<p class="lead">{html.escape(name)} for {html.escape(use)} — made for {html.escape(who)}.</p>
<p class="price">From {pkr(price)} · {usd(price)}</p>
<p class="cta-row"><a class="btn wa" href="{order}" target="_blank" rel="noopener">Order on WhatsApp</a><a class="btn o" href="/#store">See all 101+ tools</a></p>
</div>
<div class="visual" aria-hidden="true"><div class="vtop"><span class="lm">DQ</span><div><b>{html.escape(name)}</b><span>AI Tools Store · USD &amp; PKR</span></div></div>
<div class="sample"><span class="stag">Starting price</span>
<div class="srow"><span>{html.escape(name)}</span><b>from {pkr(price)}</b></div>
<div class="srow"><span>In USD</span><b>from {usd(price)}</b></div>
<div class="srow"><span>Checkout</span><b>WhatsApp</b></div>
</div></div>
</div></div></div>
<section><div class="w">
<p class="eyebrow">Pricing</p>
<h2>{html.escape(name)} plans &amp; prices</h2>
<p class="sub">Plan prices in PKR and USD. Final total is confirmed on WhatsApp before you pay.</p>
<table>{head}{rows}</table>
</div></section>
<section class="alt"><div class="w">
<p class="eyebrow">Why buy</p>
<h2>Why people buy {html.escape(name)}</h2>
<div class="cols">{minis}</div>
<h2 style="margin-top:30px">How to buy in 3 steps</h2>
<p class="sub">1. Message us on WhatsApp and choose your plan. 2. Pay in PKR or USD as confirmed. 3. We activate your {html.escape(name)} plan and stay available on WhatsApp for support.</p>
</div></section>
<section><div class="w">
<p class="eyebrow">FAQ</p>
<h2>Questions, answered</h2>
{faq_html}
<h2 style="margin-top:28px">More tool prices</h2>
<div class="rel">{related}<a href="/ai-tools/">All AI tools</a></div>
</div></section>
<section><div class="w"><div class="cta">
<h2>Get {html.escape(name)} today</h2>
<p>Order on WhatsApp in minutes — PKR and USD prices, support included.</p>
<a class="btn o" href="{order}" target="_blank" rel="noopener">Order {html.escape(name)} on WhatsApp</a>
</div></div></section>
</main>
<footer><div class="w">
<p><b>Digital Quick Solution</b> — SEO, social media and digital marketing, plus 101+ AI tools and subscriptions in USD and PKR.</p>
<p>WhatsApp: +1 270 935-7332 · Email: <a href="mailto:info@digitalquicksolution.com">info@digitalquicksolution.com</a> · <a href="/">digitalquicksolution.com</a></p>
<p>Independent business and reseller. All product names and logos belong to their owners.</p>
</div></footer>
<script src="https://chat.digitalquicksolution.com/widget.js" data-bot-id="bot_dqs_main" defer></script>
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

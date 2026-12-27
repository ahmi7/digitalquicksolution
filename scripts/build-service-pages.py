#!/usr/bin/env python3
"""Generate the 4 SEO service pages under public/<slug>/index.html.

Content mirrors the homepage packages (SV in public/index.html).
Run after editing packages so pages stay in sync:  python3 scripts/build-service-pages.py
"""
import html
import json
import pathlib
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
WA = "12709357332"
BASE = "https://digitalquicksolution.com"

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
.pkg .price{font-size:30px;font-weight:800;color:var(--ink);margin:6px 0 2px}.pkg .price small{font-size:14px;color:var(--muted);font-weight:600}.pkg .popbadge{display:inline-block;background:var(--brand);color:#fff;font-size:12px;font-weight:700;border-radius:999px;padding:3px 10px;margin-bottom:10px}.chat{display:flex;flex-direction:column;gap:8px;margin:4px 0 12px}.chat p{margin:0;padding:9px 12px;border-radius:14px;font-size:14px;max-width:88%}.chat .q{background:var(--brand-50);color:var(--ink);align-self:flex-end;border-bottom-right-radius:4px}.chat .a{background:#fff;border:1px solid var(--line);align-self:flex-start;border-bottom-left-radius:4px}.dqs-chat-btn{bottom:88px!important}.dqs-chat-box{bottom:158px!important}@media(max-width:768px){.dqs-chat-btn{bottom:96px!important}.dqs-chat-box{bottom:166px!important}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

PAGES = [
    {
        "slug": "seo-services",
        "title": "SEO Services for USA, UK & Pakistan | Digital Quick Solution",
        "desc": "SEO services in Pakistan, SEO agency for USA small businesses and SEO services in the UK: technical SEO, AI SEO, content and backlinks. Remote, free audit.",
        "keywords": "seo services, seo agency, seo services in pakistan, seo agency for usa small business, seo services uk, ai seo services, affordable seo services, remote seo team, seo services for small business",
        "eyebrow": "SEO Services",
        "h1": "SEO services that rank you on Google — and AI search",
        "lead": "Technical, on-page and content SEO that earns lasting rankings, leads and revenue — measured in plain language, not vanity metrics. Serving businesses in the USA, UK, Canada, Australia, UAE, Pakistan and worldwide — fully remote, with USD pricing for international clients.",
        "intro_h": "Why businesses choose our SEO",
        "intro": "As an SEO agency, we know most websites are invisible on Google because of fixable problems: slow pages, wrong keywords, thin content and no authority. We fix the foundations first, then build rankings for SEO services in Pakistan, as an SEO agency for USA small businesses, and for SEO services in the UK — as your remote SEO team, for the exact searches your buyers make — on Google and in AI assistants like ChatGPT and Gemini, where more customers now ask for recommendations.",
        "minis": [
            ("Technical SEO", "Site speed, structure, indexing and Core Web Vitals fixed so Google can crawl and rank every page."),
            ("Keyword research", "The exact searches your buyers make, mapped to pages that answer them — local, national or international."),
            ("Content & backlinks", "Helpful pages and quality links that build authority month after month."),
            ("AI search (GEO/AEO)", "Structure and content that AI assistants can understand, cite and recommend."),
        ],
        "packages": [
            ("Basic", "Fix the foundations", ["Full site audit", "On-page fixes (10 pages)", "Google Business setup", "Keyword map"]),
            ("Standard", "Rank for key terms", ["10 target keywords", "Content plan", "Backlink building", "Monthly report"]),
            ("Premium", "Own your market", ["30 target keywords", "Technical SEO", "8 blog posts per month", "Competitor tracking"]),
        ],
        "faqs": [
            ("How long does SEO take to work?", "Most sites see movement in 4–8 weeks and meaningful traffic in 3–6 months, depending on competition. We report rankings, traffic and leads every month so you can see progress."),
            ("Do you guarantee first position on Google?", "No honest agency can guarantee a specific position. We guarantee the work, the reporting and a plan based on your market — and we show you the numbers."),
            ("What is AI SEO?", "AI SEO means optimising your website for both Google and AI assistants. It combines classic SEO with GEO (generative engine optimisation) and AEO (answer engine optimisation), so your business can appear in Google AI Overviews and in answers from ChatGPT, Gemini and Perplexity."),
            ("What is AI-search optimisation (GEO/AEO)?", "More buyers ask ChatGPT, Gemini and Perplexity for recommendations. We structure your content and business information so those assistants can find, cite and recommend you."),
            ("Do you offer affordable SEO services for small businesses in the USA?", "Yes. As a fully remote SEO team we keep overhead low, so small businesses in the USA and UK get technical SEO, content and monthly reporting quoted in USD for their exact scope — start with the free audit and we send clear package pricing before you commit."),
            ("How much do SEO services cost in Pakistan?", "SEO package pricing depends on your website size, competition and how many keywords you want to rank for. Our Basic, Standard and Premium packages cover most small businesses — ask for the free audit on WhatsApp and we send exact pricing for your site, with no hidden charges."),
            ("Do you work with clients in the USA and UK?", "Yes. We work fully remotely with clients in the USA, UK, Canada, Australia, the UAE, Pakistan and worldwide. Everything runs over WhatsApp and email — audit, plan, reports and approvals — and international clients are quoted in USD. We do not claim a local office in your country; you get the same team and reporting, without agency overhead."),
            ("What should a January SEO audit check?", "A January SEO audit should check technical issues, indexing, your keyword map, thin or outdated pages, Google Business details and AI-search visibility, then prioritise the fixes most likely to bring enquiries in the new year. Our free audit covers exactly that, with a clear action plan before you buy a package."),
            ("Can I hire an SEO agency near me if you work remotely?", "We do not claim a local office in your city or country. Our remote SEO team serves businesses in Pakistan, the USA, UK and worldwide over WhatsApp and email, with the same audit, keyword map and monthly reporting — and lower overhead than a local agency."),
            ("Do you provide SEO services in Pakistan, the USA and the UK?", "Yes. We provide SEO services in Pakistan in PKR, work as a remote SEO agency for USA small businesses in USD, and provide SEO services in the UK — fully remote over WhatsApp and email, with no local office claimed in any country."),
            ("How do I start?", "Ask for the free growth audit on WhatsApp. We review your website, rankings and competitors, then send a clear action plan with package pricing."),
        ],
    },
    {
        "slug": "social-media-marketing",
        "title": "Social Media Marketing Agency | Digital Quick Solution",
        "desc": "Social media marketing agency in Pakistan, social media marketing services in the USA and paid social marketing in the UK for small businesses. Remote.",
        "keywords": "social media marketing, social media marketing agency pakistan, social media marketing services usa, paid social marketing uk, social media marketing agency, paid social marketing services, social media management for small business, instagram marketing, facebook marketing, reels marketing",
        "eyebrow": "Social Media Marketing",
        "h1": "Social media marketing that builds an audience that buys",
        "lead": "A social media marketing agency for small business: content, reels and community management for Instagram, Facebook, TikTok and LinkedIn — planned around one goal: enquiries and sales, not just likes. Serving small businesses in the USA, UK, Canada, Australia, UAE, Pakistan and worldwide — fully remote, USD pricing.",
        "intro_h": "Content with a job to do",
        "intro": "Posting randomly does not grow a business. As a social media marketing agency, we connect social marketing and social media to business marketing: our social media marketing services in the USA, paid social marketing in the UK, and organic content for businesses in Pakistan work together, and every post is planned around what your buyers need to see before they message you — proof, answers, offers and personality — with branded designs and short-form video that stop the scroll.",
        "minis": [
            ("Content planning", "A monthly calendar tied to your offers and seasons, approved by you before posting."),
            ("Reels & short-form video", "Hooks, scripts and edits made for Instagram Reels, TikTok and YouTube Shorts — with captions and keywords people actually search for in each app."),
            ("Branded designs", "Posts that look like one professional brand everywhere your client sees you."),
            ("Community management", "Replies to comments and messages that turn interest into WhatsApp enquiries."),
        ],
        "packages": [
            ("Starter", "For brands starting out", ["12 posts per month", "2 platforms", "Branded designs", "Monthly summary"]),
            ("Growth", "For brands scaling up", ["24 posts + 8 reels", "3 platforms", "Community replies", "Monthly report"]),
            ("Pro", "For full-time presence", ["Daily content", "Reels and stories", "Paid social management", "Weekly reports"]),
        ],
        "faqs": [
            ("How do you create a social media marketing plan?", "We start with your offer and your buyers, choose the platforms they actually use, then plan a month of content around proof, answers and offers — posts, reels and stories with branded designs. You approve the plan before anything is posted, and we report enquiries, not just likes."),
            ("What is social search?", "People now search inside TikTok, Instagram and YouTube the way they search Google. We write captions, on-screen text and video hooks around the words your buyers type, so your content can be found in social search as well as in the feed."),
            ("Are you a social media marketing agency for UK small businesses?", "Yes — we plan, design and post content remotely for small businesses in the UK, USA, Pakistan and worldwide, with reels, branded designs and monthly reporting over WhatsApp and email, quoted in USD for international clients."),
            ("Do you provide social media marketing in Pakistan, the USA and the UK?", "Yes. As a social media marketing agency in Pakistan we quote local clients in PKR; our social media marketing services in the USA and paid social marketing in the UK are quoted in USD. All work is fully remote for small businesses, with no local office claimed."),
            ("Which platforms should my business be on?", "Where your buyers already spend time. For most local businesses that is Instagram and Facebook first, TikTok for reach, LinkedIn for B2B. The free audit tells you exactly."),
            ("Do you make the designs and videos too?", "Yes — branded post designs are included in every package, and reels are included from the Growth package up."),
            ("How soon will I see enquiries?", "Consistent, offer-led content usually starts producing enquiries within the first 4–8 weeks. We report reach, profile visits and enquiries monthly."),
            ("How much does social media management cost for a small business?", "Cost depends on how many platforms, posts and reels you need each month. Starter suits new brands, Growth adds reels and community replies, and Pro is a full-time presence. Message us on WhatsApp for exact package pricing after the free audit."),
            ("Do you work with clients in the USA and UK?", "Yes. We work fully remotely with clients in the USA, UK, Canada, Australia, the UAE, Pakistan and worldwide. Everything runs over WhatsApp and email — audit, plan, reports and approvals — and international clients are quoted in USD. We do not claim a local office in your country; you get the same team and reporting, without agency overhead."),
            ("Can you create a January social media content calendar?", "Yes. We build a new-year content calendar for January around your offers, seasonal moments and the questions buyers ask — posts, reels and stories planned a month ahead and approved by you before anything is posted, for small businesses in the USA, UK and Pakistan."),
            ("What social marketing tools do you use?", "We plan content with a monthly calendar, design branded posts and reels, and report reach, profile visits and enquiries in plain language. The tools matter less than the plan: the right platforms, offer-led content and consistent posting for your buyers."),
            ("Do you offer paid social marketing services?", "Yes. Paid social campaigns on Facebook and Instagram can run alongside organic content to promote offers and send enquiries to WhatsApp, with spend and cost per lead reported clearly. Ad budget is separate from our management packages."),
            ("How do I start?", "Message us on WhatsApp for a free growth audit. We review your profiles and competitors, then recommend the right package."),
        ],
    },
    {
        "slug": "digital-marketing",
        "title": "Digital Marketing Agency | Digital Quick Solution",
        "desc": "Digital marketing agency in Pakistan, digital marketing services for USA small businesses and a digital marketing company for UK small businesses. Remote.",
        "keywords": "digital marketing, digital marketing agency in pakistan, digital marketing services for usa small business, digital marketing company for uk small business, remote digital marketing agency, digital marketing strategy, digital marketing for small business, google ads management, meta ads, lead generation",
        "eyebrow": "Digital Marketing",
        "h1": "Digital marketing that turns clicks into customers",
        "lead": "A digital marketing agency for small business and B2B brands: Google and Meta ads, funnels and tracking managed as one system — every rupee and dollar measured by leads, cost per lead and return on ad spend. Serving clients in the USA, UK, Canada, Australia, UAE, Pakistan and worldwide — fully remote.",
        "intro_h": "Ads managed like an investment",
        "intro": "Boosting posts is not a strategy. As a digital marketing company and advertising agency, our digital marketing strategy — as a digital marketing agency in Pakistan, a remote digital marketing agency for USA small businesses, and a digital marketing company for UK small businesses — builds campaigns around your offer and your margins: the right audience, creative that earns the click, a landing page that converts, and tracking that proves what each lead cost.",
        "minis": [
            ("Google Ads", "Capture people already searching for what you sell, with keyword and landing-page discipline."),
            ("Meta ads", "Facebook and Instagram campaigns that create demand and retarget warm audiences."),
            ("Tracking & pixels", "Pixel and conversion tracking installed correctly, so decisions use real numbers."),
            ("Funnels & email", "Landing pages, WhatsApp flows and email automation that follow up while you sleep."),
        ],
        "packages": [
            ("Starter", "Launch your first campaigns", ["Meta ads setup", "1 campaign", "Pixel tracking", "Monthly report"]),
            ("Growth", "Meta and Google together", ["Meta + Google ads", "3 campaigns", "Landing page advice", "Weekly optimisation"]),
            ("Pro", "Full-funnel growth", ["Full-funnel ads", "Email automation", "A/B testing", "Live dashboard"]),
        ],
        "faqs": [
            ("What is digital marketing?", "Digital marketing is promoting your business online — Google and Meta ads, social media, SEO and email — so the right people find you, message you and buy. Unlike a printed flyer, every click and lead can be measured, so you know exactly what your budget produced."),
            ("How do you use AI in digital marketing?", "We use AI tools to speed up ad copy, creative testing and audience research, then a human checks every campaign before it runs. The goal stays the same: more WhatsApp enquiries and sales at a lower cost per lead."),
            ("Can I hire a remote digital marketing team for my USA or UK business?", "Yes. We run Google and Meta ads remotely for businesses in the USA, UK, Canada, Australia, UAE and Pakistan — campaign setup, weekly optimisation and plain-language reporting on cost per lead and ROAS, quoted in USD. No local office is claimed; you work directly with the team on WhatsApp and email."),
            ("How much ad budget do I need?", "It depends on your market and offer. Many local businesses start testing with a modest monthly budget; the free audit gives you a realistic number for your goals."),
            ("Google Ads or Meta ads — which is better?", "Google captures existing demand, Meta creates it. Most growing businesses end up using both, which is why our Growth package runs them together."),
            ("How will I know it is working?", "Plain-language reporting on spend, leads, cost per lead and return on ad spend — weekly on Growth and Pro packages."),
            ("How do click-to-WhatsApp ads work for lead generation?", "Click-to-WhatsApp ads on Facebook and Instagram send interested people straight into a WhatsApp chat with your business instead of a website form. We set up the ad, the opening message and tracking, so every enquiry is counted and you can reply while the lead is warm."),
            ("Do you work with clients in the USA and UK?", "Yes. We work fully remotely with clients in the USA, UK, Canada, Australia, the UAE, Pakistan and worldwide. Everything runs over WhatsApp and email — audit, plan, reports and approvals — and international clients are quoted in USD. We do not claim a local office in your country; you get the same team and reporting, without agency overhead."),
            ("How should a small business plan Google and Meta ads for January?", "Start January ads from your best-selling offer, not a boosted post: set one enquiry goal, check tracking, test a small number of audiences and creatives, and judge results by cost per lead and ROAS. Our free audit reviews your offer and competitors first, then recommends a realistic starting budget."),
            ("Do you provide digital marketing services in Pakistan, the USA and the UK?", "Yes. We are a digital marketing agency in Pakistan quoting in PKR, provide digital marketing services for USA small businesses in USD, and work as a digital marketing company for UK small businesses — fully remote over WhatsApp and email, with no local office claimed."),
            ("What should a digital marketing strategy include?", "A practical digital marketing strategy starts with your offer and margins, then chooses channels — SEO, social media, Google Ads or Meta ads — sets one enquiry goal, installs tracking, and judges every campaign by leads and cost per lead, not clicks alone."),
            ("How do I start?", "Ask for the free growth audit on WhatsApp. We review your offer, competitors and current ads, then send a plan with pricing."),
        ],
    },
    {
        "slug": "ai-tools",
        "title": "Buy ChatGPT, Canva & AI Tools in Pakistan | Digital Quick Solution",
        "desc": "Buy ChatGPT Plus, Canva Pro, CapCut, Claude and 101+ AI tools in Pakistan with PKR & USD prices. WhatsApp checkout, no dollar card needed.",
        "keywords": "buy ai tools pakistan, chatgpt plus price pakistan, canva pro price pakistan, ai subscriptions pakistan",
        "eyebrow": "AI Tools Store",
        "h1": "AI tools & subscriptions, priced in PKR and USD",
        "lead": "101+ tools across 8 categories — AI chat, creative, developer, productivity, marketing, VPN, entertainment and education — with 1, 3, 6 and 12-month plans and simple WhatsApp checkout.",
        "intro_h": "Popular tools, starting prices",
        "intro": "Starting prices below; open the store for every tool, plan durations and live USD/PKR switching. Add tools to the cart and check out on WhatsApp — no card needed.",
        "minis": [
            ("ChatGPT — from Rs. 1,200", "AI chat and writing for work, study and business."),
            ("Canva — from Rs. 300", "Designs, social posts and presentations in minutes."),
            ("CapCut — from Rs. 250", "Reels and video editing with premium effects."),
            ("Gemini — from Rs. 1,000", "Google's AI assistant for research and productivity."),
            ("Claude — from Rs. 2,500", "Long documents, coding help and careful reasoning."),
            ("SEMrush — from Rs. 1,500", "Keyword research and SEO competitor analysis."),
            ("Netflix — from Rs. 1,000", "Streaming plans at local-friendly prices."),
            ("Spotify — from Rs. 1,500", "Music without ads, on every device."),
            ("Grammarly — from Rs. 416", "Fix grammar and make your writing clear."),
            ("Notion — from Rs. 1,600", "Notes, tasks and team work in one place."),
            ("NordVPN — from Rs. 300", "Private, secure internet on every device."),
            ("YouTube Premium — from Rs. 300", "Ad-free videos, downloads and background play."),
        ],
        "packages": [
            ("1 month", "Try any tool", ["Any of 101+ tools", "USD & PKR prices", "WhatsApp checkout", "Support on WhatsApp"]),
            ("3–6 months", "Save on longer plans", ["Lower monthly cost", "Mix tools in one cart", "Renewal reminders", "Support on WhatsApp"]),
            ("12 months", "Best value", ["Lowest monthly cost", "Teams & heavy users", "Priority support", "Renewal reminders"]),
        ],
        "faqs": [
            ("How do I buy an AI tool subscription?", "Open the store, add tools to the cart, choose a duration and check out on WhatsApp. We confirm the total and activate your plan."),
            ("Can I pay in PKR?", "Yes. Every price shows in USD and PKR — switch currency at the top of the store. Pakistani clients see rupee prices with no confusion and no international card needed."),
            ("Which AI tools are most popular in Pakistan?", "ChatGPT Plus, Canva Pro, CapCut Pro, Claude and Gemini are the tools Pakistani freelancers, students and businesses ask for most. Each has its own price page with PKR and USD plans."),
            ("Which tools do you sell?", "101+ tools in 8 categories: AI & automation, creative, developer & API, productivity, marketing & SEO, VPN & security, entertainment and education."),
            ("Where can I buy AI subscriptions in Pakistan without a dollar card?", "Right here: every tool shows PKR and USD prices, you add plans to the cart and check out on WhatsApp, and we confirm payment and activation in rupees — no international or dollar card needed."),
            ("What if a tool stops working?", "Message us on WhatsApp. Support is part of every plan, and we fix or replace plans that fail on our side."),
        ],
    },
    {
        "slug": "ai-chatbot",
        "title": "AI Website Chatbot for Small Business | Digital Quick Solution",
        "desc": "AI chatbot in Pakistan, AI chatbot for small business in the USA and AI chatbot for UK small businesses: leads, bookings, 24/7 answers. From Rs 2,999 or $49/month.",
        "keywords": "ai chatbot, ai chatbot in pakistan, ai chatbot for small business in usa, ai chatbot for uk small business, website chatbot pakistan, customer support chatbot usa, customer support chatbot uk, ai chatbot development services pakistan, ai chatbot development services usa, ai chatbot development services uk, school ai chatbot pakistan, chatbot price in pakistan, custom ai chatbot, lead generation chatbot, booking chatbot, restaurant ai chatbot",
        "eyebrow": "AI Chatbot",
        "h1": "AI website chatbot for business — answers customers 24/7",
        "lead": "Our AI chatbot development services build and install a custom AI chatbot on your website, trained only on your business information — menu, prices, fees, timings and services. It answers in English, captures leads, and takes booking and order requests while you sleep. Try the live bot on this page, bottom right.",
        "intro_h": "What your AI chatbot does",
        "intro": "One chatbot, made separately for your business: your information stays private and is never mixed with another client's. If a customer asks something you have not provided, the bot does not invent an answer — it shows your WhatsApp number and email in front so the customer contacts you directly. Use it as a customer support chatbot, lead generation chatbot or booking chatbot — built for restaurants, a school AI chatbot in Pakistan for admissions and fees, education, shopping, real estate, healthcare, travel and other businesses — an AI chatbot in Pakistan, an AI chatbot for small business in the USA, and an AI chatbot for UK small businesses, fully remote.",
        "minis": [
            ("24/7 answers", "Instant replies from your own menu, price list, fees, timings and services — day and night."),
            ("Lead generation chatbot", "The bot asks for the customer's name and WhatsApp number, so enquiries become leads you can follow up."),
            ("Booking chatbot & orders", "Table bookings, appointments and orders collected with date, time and items."),
            ("Google Sheet leads", "Pro and Business plans can send every lead straight into your Google Sheet."),
            ("Your branding", "Business plan bots carry your own colours and logo, matching your website."),
            ("Customer support chatbot", "Routine questions answered instantly in clear English, any time — your contact shown when an answer is not provided."),
        ],
        "packages": [
            ("Starter", "For small businesses", ["Website AI chatbot trained on your business information", "200 conversations / month", "Lead capture (name + WhatsApp number)", "English answers, 24/7"]),
            ("Pro", "Most Popular", ["Everything in Starter", "1,000 conversations / month", "Leads into your Google Sheet", "Booking / order flow"]),
            ("Business", "For growing businesses", ["Everything in Pro", "2,000 conversations / month", "Custom branding — your colours & logo", "Priority setup for busier websites"]),
        ],
        "prices": [("Rs 2,999", "$49"), ("Rs 4,999", "$99"), ("Rs 9,999", "$199")],
        "pricing_note": "Chatbot price in Pakistan is in PKR (Rs 2,999–9,999/month); USA and UK prices are in USD ($49–$199/month). One customer's whole chat counts as 1 conversation, however many questions they ask. Annual plan: pay 10 months, get 12 months of service. 30% off the monthly price with a marketing package. Extra 1,000 conversations: Rs 999 or $19. One-time setup fee plus the first month in advance — the setup fee is confirmed on WhatsApp before payment. Nothing is free and there is no free trial; the live bot on this page is your demo.",
        "faqs": [
            ("What is the AI chatbot price in Pakistan?", "Chatbot price in Pakistan: Starter is Rs 2,999/month for 200 conversations, Pro is Rs 4,999/month for 1,000 conversations with Google Sheet leads and booking/order flow, and Business is Rs 9,999/month for 2,000 conversations with custom branding. A one-time setup fee plus the first month in advance applies; the setup fee is confirmed on WhatsApp before payment."),
            ("Do you provide an AI chatbot in the USA, UK and Pakistan?", "Yes. We provide an AI chatbot in Pakistan in PKR, an AI chatbot for small business in the USA in USD, and an AI chatbot for UK small businesses in USD — fully remote in English over WhatsApp and email, with no local office claimed in any country. International plans are $49, $99 and $199 per month."),
            ("How does the AI chatbot work?", "You send us your business information — menu or services, prices, timings, address and contact number. We create your separate bot, test it with real questions, then install a small code on your website so the chat button appears. When your prices or menu change, send us the update and we refresh the bot."),
            ("What information do you need from me?", "Your business name, services or menu with prices, opening timings, address or service area, and the WhatsApp number and email customers should contact. A price list photo or document is enough to start."),
            ("What if the bot does not know an answer?", "It never invents prices or timings. If the answer is not in your information, the bot shows your WhatsApp number and email in front and asks the customer to contact you there, and it can also take their name and number as a lead."),
            ("Is there a free AI chatbot or free trial?", "No. We do not offer a free website chatbot or free trial — nothing is free. Paid plans start at Rs 2,999/month in Pakistan and $49/month internationally, with a one-time setup fee plus the first month in advance, confirmed on WhatsApp before payment. The live bot on this page is your demo before you buy."),
            ("Can you add a ChatGPT chatbot to my website?", "We build a custom AI chatbot for your website that gives a similar chat experience, trained only on your business information — your menu, prices, fees and timings. We do not claim it is powered by ChatGPT; what matters for your customers is correct answers, lead capture and bookings from your own information."),
            ("How do I choose the best AI chatbot for my business?", "Compare four things: answers only from your own information (no invented prices), lead capture with name and WhatsApp number, booking or order requests, and a clear monthly price. Try the live bot on this page and judge it on those points before you buy."),
            ("Can a school use an AI chatbot for admissions and fees?", "Yes. A school AI chatbot can answer questions about admissions, fees, timings, classes and location from information you provide, and capture parent enquiries as leads with name and WhatsApp number."),
            ("What counts as one conversation?", "One customer's whole chat counts as 1 conversation, whether they ask 2 questions or 10. Plans include 200, 1,000 or 2,000 conversations per month, and extra 1,000 conversations cost Rs 999 or $19."),
        ],
    }
]

# Right-side hero visual per page. Mocks are labelled "Sample" and carry no
# invented results; AI-tools rows use real starting prices from the store.
PANELS = {
    "seo-services": ("SEO reporting", "Rankings · traffic · leads", "Sample report", "bars",
                     [("Google rankings", "Tracked weekly"), ("Traffic & leads", "Reported monthly"),
                      ("AI search visibility", "GEO / AEO ready")]),
    "social-media-marketing": ("Content calendar", "Posts · reels · stories", "Sample calendar", "cal",
                     [("Content plan", "Approved monthly"), ("Reels & designs", "Branded"),
                      ("Comments & messages", "Replies handled")]),
    "digital-marketing": ("Ads dashboard", "Google Ads · Meta ads", "Sample dashboard", "bars",
                     [("Spend & leads", "Tracked live"), ("Cost per lead", "Plain language"),
                      ("Optimisation", "Weekly testing")]),
    "ai-chatbot": ("AI Chatbot", "24/7 answers · leads · bookings", "Sample chat", "chat",
                     [("Answers from your information", "Menu · prices · timings"), ("Lead capture", "Name + WhatsApp number"),
                      ("Booking / order requests", "Collected for you")]),
    "ai-tools": ("AI Tools Store", "101+ subscriptions · USD & PKR", "Starting prices", "",
                     [("ChatGPT", "from Rs. 1,200"), ("Canva", "from Rs. 300"),
                      ("CapCut", "from Rs. 250"), ("Netflix", "from Rs. 1,000")]),
}

# /ai-tools/ mini cards link to each tool's price page (all 12).
PRICE_SLUGS = {"ChatGPT": "chatgpt", "Canva": "canva", "CapCut": "capcut",
               "Gemini": "gemini", "Claude": "claude", "SEMrush": "semrush",
               "Netflix": "netflix", "Spotify": "spotify", "Grammarly": "grammarly",
               "Notion": "notion", "NordVPN": "nordvpn", "YouTube Premium": "youtube-premium"}


def panel(slug):
    title, sub, tag, deco, rows = PANELS[slug]
    if deco == "bars":
        art = '<div class="bars">' + "".join(
            f'<i style="height:{h}%"></i>' for h in (30, 42, 38, 58, 72, 100)) + "</div>"
    elif deco == "cal":
        art = '<div class="cal">' + "".join(
            f'<i class="{"on" if i in (2, 9, 16, 23) else "tint" if i % 3 == 0 else ""}"></i>'
            for i in range(28)) + "</div>"
    elif deco == "chat":
        art = ('<div class="chat"><p class="q">Hello, I would like to book a table</p>'
               '<p class="a">Hello! For how many people, and at what time? Please also leave your name and number.</p></div>')
    else:
        art = ""
    body = "".join(f"<div class=\"srow\"><span>{html.escape(a)}</span><b>{html.escape(b)}</b></div>"
                   for a, b in rows)
    return (f'<div class="visual" aria-hidden="true"><div class="vtop"><span class="lm">DQ</span>'
            f"<div><b>{html.escape(title)}</b><span>{html.escape(sub)}</span></div></div>"
            f'<div class="sample"><span class="stag">{html.escape(tag)}</span>{art}{body}</div></div>')


RELATED = [(p["slug"], p["eyebrow"]) for p in PAGES]


def wa_link(text):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(text)


def render(page):
    slug = page["slug"]
    url = f"{BASE}/{slug}/"
    title = html.escape(page["title"])
    desc = html.escape(page["desc"])
    pkgs = ""
    for i, (name, tag, feats) in enumerate(page["packages"]):
        items = "".join(f"<li>{html.escape(f)}</li>" for f in feats)
        link = wa_link(f"Hello! I want a quote for {page['eyebrow']} — {name} package.")
        price = ""
        if page.get("prices"):
            pkr, usd = page["prices"][i]
            badge = '<span class="popbadge">Most Popular</span>' if i == 1 else ""
            price = f'{badge}<p class="price">{pkr}<small> /month · Pakistan</small></p><p class="tag">{usd}/month · International</p>'
            link = wa_link(f"Hello! I want the AI Chatbot {name} plan ({pkr}/month Pakistan, {usd}/month international).")
        pkgs += (f'<div class="pkg{" pop" if i == 1 else ""}"><h3>{html.escape(name)}</h3><p class="tag">{html.escape(tag)}</p>{price}'
                 f"<ul>{items}</ul>"
                 f'<a class="btn wa" href="{link}" target="_blank" rel="noopener">{"Order on WhatsApp" if page.get("prices") else "Get quote on WhatsApp"}</a></div>')
    minis = ""
    for h, t in page["minis"]:
        tool = h.split(" — ")[0]
        if slug == "ai-tools" and tool in PRICE_SLUGS:
            minis += (f'<a class="mini" href="/{PRICE_SLUGS[tool]}-price-pakistan/">'
                      f'<b>{html.escape(h)}</b>{html.escape(t)}<br>'
                      f'<span class="go">See {html.escape(tool)} plans &amp; prices →</span></a>')
        else:
            minis += f'<div class="mini"><b>{html.escape(h)}</b>{html.escape(t)}</div>'
    faqs = "".join(
        f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
        for q, a in page["faqs"])
    related = "".join(
        f'<a href="/{s}/">{html.escape(label)}</a>' for s, label in RELATED if s != slug)
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Service", "name": page["eyebrow"], "url": url, "areaServed": ["Pakistan", "United States", "United Kingdom", "Canada", "Australia", "United Arab Emirates"],
             "description": page["desc"], **({"priceRange": "Rs 2,999–9,999/month (Pakistan), $49–$199/month (international)"} if page.get("prices") else {}),
             "provider": {"@type": "Organization", "@id": BASE + "/#organization", "name": "Digital Quick Solution", "logo": BASE + "/favicon.svg",
                          "url": BASE + "/", "email": "info@digitalquicksolution.com",
                          "telephone": "+1-270-935-7332"}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in page["faqs"]]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": page["eyebrow"], "item": url}]},
        ],
    }
    store_btn = ('<a class="btn o" href="#pricing">See chatbot prices</a>' if slug == "ai-chatbot" else '<a class="btn o" href="/#store">Open the AI tools store</a>'
                 if slug == "ai-tools" else
                 '<a class="btn o" href="/#audit">Get a free growth audit</a>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="keywords" content="{html.escape(page.get('keywords',''))}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Digital Quick Solution">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og.png">
<meta property="og:image:alt" content="Digital Quick Solution – SEO, Social Media, Paid Ads and 101+ AI Tools">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE}/og.png">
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
<p class="eyebrow">{html.escape(page['eyebrow'])}</p>
<h1>{html.escape(page['h1'])}</h1>
<p class="lead">{html.escape(page['lead'])}</p>
<p class="cta-row"><a class="btn wa" href="{wa_link('Hello! I want to know more about ' + page['eyebrow'] + '.')}" target="_blank" rel="noopener">Chat on WhatsApp</a>{store_btn}</p>
</div>
{panel(slug)}
</div></div></div>
<section><div class="w">
<p class="eyebrow">{html.escape(page['eyebrow'])}</p>
<h2>{html.escape(page['intro_h'])}</h2>
<p class="sub">{html.escape(page['intro'])}</p>
<div class="cols">{minis}</div>
</div></section>
<section class="alt" id="pricing"><div class="w">
<p class="eyebrow">Pricing</p>
<h2>Packages</h2>
<p class="sub">{html.escape(page.get("pricing_note", "Clear packages, quoted for your business on WhatsApp — international clients in USD, no hidden charges. Not sure which fits? Start with the free growth audit."))}</p>
<div class="grid">{pkgs}</div>
</div></section>
<section><div class="w">
<p class="eyebrow">FAQ</p>
<h2>Questions, answered</h2>
{faqs}
<h2 style="margin-top:28px">Explore more</h2>
<div class="rel">{related}<a href="/">Home</a></div>
<p class="sub" style="margin-top:20px">Popular AI tools: <a href="/chatgpt-price-pakistan/">ChatGPT price in Pakistan</a> · <a href="/canva-price-pakistan/">Canva price in Pakistan</a> · <a href="/claude-price-pakistan/">Claude price in Pakistan</a> · <a href="/capcut-price-pakistan/">CapCut price in Pakistan</a></p>
</div></section>
<section><div class="w"><div class="cta">
<h2>Start with a free growth audit</h2>
<p>We review your website, Google presence, social profiles and ads — then send a clear action plan on WhatsApp. Free, no obligation.</p>
<a class="btn o" href="/#audit">Request my free audit</a>
</div></div></section>
</main>
<footer><div class="w">
<p><b>Digital Quick Solution</b> — SEO, social media and digital marketing for clients in Pakistan, the USA, UK and worldwide, plus AI chatbots for business and 101+ AI tools and subscriptions in USD and PKR.</p>
<p>WhatsApp: +1 270 935-7332 · Email: <a href="mailto:info@digitalquicksolution.com">info@digitalquicksolution.com</a> · <a href="/">digitalquicksolution.com</a></p>
<p>Independent business and reseller. All product names and logos belong to their owners.</p>
</div></footer>
<script src="https://chat.digitalquicksolution.com/widget.js" data-bot-id="bot_dqs_main" defer></script>
</body>
</html>
"""


def main():
    for page in PAGES:
        out = PUBLIC / page["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(page), encoding="utf-8")
        print(out.relative_to(ROOT), out.stat().st_size)


if __name__ == "__main__":
    main()

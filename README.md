# Digital Quick Solution

Business website for **Digital Quick Solution**, built with **Node.js** and **Express**:
SEO, social media and digital marketing services, plus a store of 100+ AI tools
and subscriptions with prices in USD and PKR.

## Features

- **Marketing services** — Social media marketing, Digital marketing and SEO,
  each with Starter/Growth/Pro (or Basic/Standard/Premium) packages and
  "Request a quote" via WhatsApp
- **AI tools store** — 101 tools across 8 categories (AI & automation, Creative,
  Developer & API, Productivity, Marketing & SEO, VPN & security, Entertainment,
  Education) with search, category filters, price sorting, plan durations
  (1/3/6/12 months), a cart, and WhatsApp checkout. Every tool card and plan
  popup shows the tool's official logo (lazy-loaded, with a letter-tile fallback)
- **USD / PKR currency toggle** (rate configurable) and **dark / light mode**,
  both remembered in the browser; the cart is remembered too
- **Free marketing tools** — SEO meta tag generator with Google preview,
  UTM link builder, hashtag & caption helper, ad ROI calculator
- **FAQ and contact form** that sends enquiries to WhatsApp or email
- **Agency-grade sections** (benchmarked against top US agencies): outcome-led hero,
  stats strip, 5-step process, transparent reporting view, industries served,
  full-funnel capabilities, why-us, and a free growth-audit lead form (WhatsApp)
- **SEO / AI-search ready**: canonical + Open Graph, Organization/WebSite/FAQ
  JSON-LD schema, `robots.txt`, `sitemap.xml` and `llms.txt`
- **Mobile sticky CTA** bar (free audit + WhatsApp) and a full footer
- **Golden ratio design** (φ = 1.618): the hero splits 61.8% / 38.2% and
  spacing follows the same scale
- **Fully responsive** on phones, tablets, laptops and large screens, with no
  horizontal overflow
- **Professional icons**: SVG icons for services/free tools, a DQ logo mark,
  and official brand logos on all 101 tool cards
- **Fast**: one self-contained page with inline CSS/JS and system fonts, served
  gzip-compressed; tool logos lazy-load only as they scroll into view

## Tech stack

- Node.js
- Express (local development)
- Cloudflare Workers + static assets (production)
- HTML, CSS and vanilla JavaScript (single page in `public/index.html`)

## Run locally

```bash
npm install
npm start
```

Then open <http://localhost:3000>. For development with automatic restarts:
`npm run dev`.

## Deploy to Cloudflare

Production runs on **Cloudflare Workers**: the page in `public/` is served as
static assets from Cloudflare's edge, and `src/worker.js` handles `/api/*`
(currently just `/api/health`). Configuration lives in `wrangler.jsonc`.
The Express server (`server.js`) is only for local Node.js development —
Cloudflare does not run it.

First time only, log in to your Cloudflare account:

```bash
npm install
npx wrangler login
```

Preview the Cloudflare setup locally, then deploy:

```bash
npm run cf:dev      # local preview (Wrangler)
npm run deploy      # deploy to Cloudflare Workers
```

Wrangler prints the live `*.workers.dev` URL after deploying. To use your own
domain, add it in the Cloudflare dashboard under
**Workers & Pages → digitalquicksolution → Settings → Domains & Routes**
(the domain's DNS must be on Cloudflare).

Alternatively, connect this GitHub repository in the Cloudflare dashboard
(**Workers & Pages → Create → Import a repository**) for automatic deploys on
every push to `main`. Use the default build settings — no build command is
needed; `wrangler.jsonc` already points at `public/`.

## Configuration

For local Express development, set `PORT` if needed (see `.env.example`).
Cloudflare settings live in `wrangler.jsonc`; secrets, if ever needed, go in
Wrangler secrets / `.dev.vars` locally (never commit them).

## Edit content and prices

Everything editable is at the top of the `<script>` in `public/index.html`,
under `/* ===== EDIT THESE ===== */`:

- `C` — brand name, **WhatsApp number**, email, and the PKR-per-USD `rate`
- `SV` — services and their packages
- `T` — AI tools and starting prices (PKR), grouped by category
- `DUR` / `PL` — plan durations and per-tool plan overrides

> ⚠️ Before launch, replace the placeholder WhatsApp number (`15551234567`)
> in `C.wa` with the real number (country code + number, digits only), and
> confirm the email address and exchange rate.

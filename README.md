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
  (1/3/6/12 months), a cart, and WhatsApp checkout
- **USD / PKR currency toggle** (rate configurable) and **dark / light mode**,
  both remembered in the browser; the cart is remembered too
- **Free marketing tools** — SEO meta tag generator with Google preview,
  UTM link builder, hashtag & caption helper, ad ROI calculator
- **FAQ and contact form** that sends enquiries to WhatsApp or email
- **Golden ratio design** (φ = 1.618): the hero splits 61.8% / 38.2% and
  spacing follows the same scale
- **Fully responsive** on phones, tablets, laptops and large screens, with no
  horizontal overflow
- **Fast**: one self-contained page with inline CSS/JS and system fonts — no
  external requests — served gzip-compressed by Express

## Tech stack

- Node.js
- Express
- HTML, CSS and vanilla JavaScript (single page in `public/index.html`)

## Run locally

```bash
npm install
npm start
```

Then open <http://localhost:3000>. For development with automatic restarts:
`npm run dev`.

## Configuration

Set `PORT` in your hosting provider's environment settings if needed
(see `.env.example`).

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

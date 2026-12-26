# Digital Quick Solution — AI Chatbot SaaS Platform (Phase 1)

One admin panel owned by Digital Quick Solution. Inside it, a **separate bot per
client** (Education, Restaurant, Shopping, Real Estate, Healthcare, Travel,
Business, Custom). Each client's knowledge, instructions, chat history and embed
code are kept separate and private. One shared AI engine (Google Gemini).
A bot answers **only** from its own knowledge — if it doesn't know, it says so
and gives the client's contact info. It must never invent prices or timings.

This is a proper foundation, not a throwaway demo: later phases extend this same
codebase (see "Phase 2" below).

## Run locally

```bash
cd ai-chatbot-platform
npm start
```

Then open:

- Admin panel: http://localhost:3000/
- Widget demo page: http://localhost:3000/demo
- Health check: http://localhost:3000/api/health

No `npm install` needed — zero dependencies, plain Node.js (>= 18).

## Environment variables

| Variable | Required | Notes |
|---|---|---|
| `ADMIN_PASSWORD` | **Yes, before official use** | Admin panel login password. If unset, a local-dev default (`admin123`) is used and the panel + server log warn about it. |
| `GEMINI_API_KEY` | For real AI answers | Free Google Gemini key. If unset, the platform runs in clearly-labelled **DEMO mode** (keyword matching over each bot's knowledge + honest fallback). |
| `GEMINI_MODEL` | No | Default `gemini-3.5-flash-lite` (free-tier friendly). |
| `PORT` | No | Default `3000`. |
| `SESSION_SECRET` | No | Signs admin session cookies. Set a long random value in production. |

Example:

```bash
ADMIN_PASSWORD='strong-password' GEMINI_API_KEY='...' npm start
```

## How it works

1. **Admin login** — password from `ADMIN_PASSWORD`, signed HttpOnly session
   cookie (12h), logout, all `/api/admin/*` routes protected, login rate-limited.
2. **Dashboard** — lists all client bots with category, active/inactive, message count.
3. **Create / edit / delete bot** — client name, category, bot name, welcome
   message, tone/instructions, knowledge text, fallback contact info,
   active toggle. Bot ID and public key are generated automatically.
4. **Test chat** — try each bot inside the panel before giving it to a client.
5. **Chat history** — stored separately per bot, viewable in the panel.
6. **Embed code** — one script tag on the client's website:

   ```html
   <script src="https://YOUR-PANEL-DOMAIN/widget.js" data-bot-id="bot_xxxx" defer></script>
   ```

   The widget renders a chat button + window and talks only to that bot
   (`GET /api/public/bots/:id`, `POST /api/public/bots/:id/chat`, CORS enabled,
   basic rate limit 20 messages/minute per IP+bot).
7. **AI engine** — Gemini `generateContent` with a strict system prompt built
   only from that bot's knowledge/instructions. Without a key: DEMO mode with a
   banner in the panel ("Demo mode — Gemini key lagane se asal AI jawab dega").

## Data storage

`data/db.json` — `{ bots: [...], chats: { botId: [...] } }`. The shape mirrors
future Supabase tables (`bots`, `chats`) so migration is straightforward.
Seeded with:

- **Digital Quick Solution** bot (Business) — real services/contact, no invented prices.
- **Sample Restaurant (demo)** bot — clearly labelled sample menu/timings, to prove isolation.

`data/db.json` is git-ignored (client data must not go to GitHub).

## Security notes

- Set a strong `ADMIN_PASSWORD` and `SESSION_SECRET` before any official use.
- The Gemini key lives **only** in environment variables / hosting secrets.
  Never in chat, never in frontend code, never committed to git.
- Serve over HTTPS in production (cookies should also get `Secure` there).
- Each bot's knowledge/history is isolated by bot ID; the public API exposes
  only bot name + welcome message, never knowledge or other clients.

## Live deployment (2026-12-27)

Panel is **live at https://chat.digitalquicksolution.com** as a separate
Cloudflare Worker `dqs-chatbot` with its own KV namespace `dqs-chatbot`
(binding `DB`). The main website Worker/KV (`digitalquicksolution` /
`dqs-site`) is untouched. Fallback URL:
https://dqs-chatbot.ahmadvlogging7.workers.dev

Worker source lives in `worker/` (`worker.src.js` + `admin.html` +
`widget.js` + `demo.html`); run `node worker/build.mjs` to rebuild
`worker/worker.js`, then upload it as the `dqs-chatbot` Worker script with
the KV binding. The local Node version above still works unchanged.

Live login design: first visit shows "Set your admin password", protected by
a one-time setup code (only its SHA-256 hash is stored in KV `auth`; the code
is deleted after setup). The owner sets their own password (salted SHA-256
hash in KV), then logs in with password only (HMAC-signed Secure session
cookie, 12h, login rate-limited). **Settings** in the panel: paste the Gemini
API key (stored in KV `settings`, only ever shown masked as ••••last4),
model name (default `gemini-3.5-flash-lite`), and change admin password. Until a
key is saved the panel runs in labelled demo mode. Saved settings pointing at
retired Gemini models (1.5 / 2.0 / 2.5 families) are migrated automatically to
`gemini-3.5-flash-lite` (full Flash models were slow: 12-26s/reply) on load, and the pasted key is trimmed, so the owner never
has to re-enter the key after a model retirement. The last Gemini error
(status + truncated Google message, never the key) is kept in settings and
shown in Settings and `/api/health` as `lastGeminiError` for diagnosis. If the
chosen model is busy/rate-limited/gone (503/429/404), the engine automatically
falls back through other current free Flash models (`gemini-3.6-flash`,
`gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`) before giving up; key errors
(400/403) fail fast.

KV note: storage is one JSON document per key (`db`, `settings`, `auth`), so
writes are eventually consistent and last-write-wins — fine for one admin;
move to D1/Supabase in Phase 2 for multi-user scale.

## Plan features (added 2026-12-27, live Worker)

The **live Worker in `worker/` is the source of truth** for these features;
the local Node version (`server.js` + `public/`) remains the Phase 1 build
and does not yet have them.

- **Plans & usage** — per bot: plan (Starter/Pro/Business/Custom), region
  (Pakistan Rs 2,999/4,999/9,999, International $49/$99/$199), monthly
  conversation limit 200/1,000/2,000 (editable), extra conversations top-up
  (1,000 = Rs 999 / $19, recorded by admin). **One customer's whole chat =
  1 conversation**: the widget keeps a session ID (sessionStorage, rotates
  after 30 min inactivity) and the server counts distinct sessions per bot
  per calendar month (Asia/Karachi). Dashboard shows used/limit. At the
  limit, new visitors get a polite message with the business's contact shown
  in front — there is deliberately **no "connect to agent" option**; when the
  bot lacks an answer it shows the business's provided WhatsApp/email/number
  and says to contact there.
- **Lead capture + booking/order** — widget "Leave your number" form, also shown automatically when the visitor wants a
  booking/order/quote/contact or the bot cannot answer. Leads (enquiry /
  booking / order, with date-time or items) are stored per bot, listed in the
  panel with click-to-WhatsApp to the lead, filterable, CSV export.
- **Google Sheet / notification webhook** — per-bot `sheetWebhookUrl`: each
  lead is POSTed as JSON (flattened lead fields + bot/client info + nested
  `lead`). The panel includes a ready Google Apps Script snippet
  (Sheet → Extensions → Apps Script → paste → Deploy as web app → paste URL).
  Honest limitation: there is no email/WhatsApp sending API connected, so
  instant notification happens only through this webhook (Apps Script/Zapier
  etc.); the panel itself does not send a WhatsApp message.
- **Custom branding** — per-bot brand colour + logo URL, applied by the
  widget (Business-plan feature; fields available for any bot, admin's call).
- **Manual payment tracking** — setup fee amount (no default; amount not yet
  decided) + paid checkbox, monthly amount (auto from plan/region, editable),
  annual billing (10 months paid / 12 months service), 30% marketing-package
  discount, paid-until date, payment note, overdue highlighting on the
  dashboard, and optional auto-pause when paid-until has passed (default on
  when a paid-until date is set; bot then shows the business contact). No
  card gateway — payment is collected manually (bank/JazzCash/PayPal etc.)
  and recorded in the panel. Nothing is free: setup fee + first month are
  collected before handover.

## Later phases (not built yet)

- Client login/dashboard (basic vs premium)
- File/PDF/Word upload for knowledge + website content import
- Supabase/D1 database (replace KV JSON documents)
- Card payment gateway + automatic subscription billing
- Monthly usage reports

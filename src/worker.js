// Cloudflare Worker entry point.
//
// The website itself is a single self-contained page in `public/`, served
// directly by Cloudflare Workers static assets (fast, cached at the edge).
// This Worker only runs for `/api/*` (see `run_worker_first` in
// wrangler.jsonc); everything else is served as a static asset.
//
// Local development with Node.js/Express still works via `npm start`
// (server.js) — Cloudflare does not run the Express server.

import { OG_PNG_BASE64 } from './og-image.js';

const securityHeaders = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', ...securityHeaders },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === '/api/health') {
      return json({ ok: true, service: 'Digital Quick Solution', runtime: 'Cloudflare Workers' });
    }

    if (url.pathname.startsWith('/api/')) {
      return json({ ok: false, error: 'Not found.' }, 404);
    }

    if (url.pathname === '/og.png') {
      const bin = atob(OG_PNG_BASE64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      return new Response(bytes, { headers: { 'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=86400', ...securityHeaders } });
    }

    // Fallback for any non-API request that reaches the Worker.
    return env.ASSETS.fetch(request);
  },
};

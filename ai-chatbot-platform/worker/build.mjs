// Builds worker.js from worker.src.js by embedding admin.html, widget.js, demo.html.
// Run: node worker/build.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
let src = readFileSync(join(here, 'worker.src.js'), 'utf8');
const admin = readFileSync(join(here, 'admin.html'), 'utf8');
const widget = readFileSync(join(here, 'widget.js'), 'utf8');
const demo = readFileSync(join(here, 'demo.html'), 'utf8');

// Function replacers: embedded pages contain "$" sequences that String.replace
// would otherwise interpret as special replacement patterns.
src = src
  .replace('__ADMIN_HTML__', () => JSON.stringify(admin))
  .replace('__WIDGET_JS__', () => JSON.stringify(widget))
  .replace('__DEMO_HTML__', () => JSON.stringify(demo));

if (src.includes('__ADMIN_HTML__') || src.includes('__WIDGET_JS__') || src.includes('__DEMO_HTML__')) {
  throw new Error('placeholder not replaced');
}
writeFileSync(join(here, 'worker.js'), src);
console.log('worker.js built:', src.length, 'bytes');

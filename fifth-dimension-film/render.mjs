import http from 'http'; import fs from 'fs'; import path from 'path';
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const root = path.dirname(new URL(import.meta.url).pathname);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const args = process.argv.slice(2);
const mode = args[0]; // 'frames' start end outdir   | 'stills' outdir t1 t2 ...
const server = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); });
await new Promise((res) => server.listen(0, res));
const port = server.address().port;
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-sandbox'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text()); });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
await page.goto(`http://localhost:${port}/index.html`);
await page.waitForFunction(() => window.ready === true, null, { timeout: 180000 });
const shot = async (t, file) => { await page.evaluate((t) => window.renderAt(t), t); await page.screenshot({ path: file, type: 'jpeg', quality: 93 }); };
if (mode === 'stills') {
  const out = args[1]; fs.mkdirSync(out, { recursive: true });
  for (const t of args.slice(2).map(Number)) { const t0 = Date.now(); await shot(t, `${out}/t${t.toFixed(2)}.jpg`); console.log('t', t, Date.now() - t0, 'ms'); }
} else {
  const [s, e, out] = [Number(args[1]), Number(args[2]), args[3]]; fs.mkdirSync(out, { recursive: true });
  const t0 = Date.now();
  for (let f = s; f < e; f++) {
    const file = `${out}/f${String(f).padStart(5, '0')}.jpg`;
    if (fs.existsSync(file)) continue;
    await shot((f + 0.5) / 30, file);
    if (f % 30 === 0) console.log('frame', f, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
}
await browser.close(); server.close();

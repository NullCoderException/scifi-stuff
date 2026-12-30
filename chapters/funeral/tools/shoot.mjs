// node tools/shoot.mjs hall out.png '{"pos":[0,6,1.65],"aim":[0,60,9]}' ...    renders with the machine's real GPU
import { chromium } from 'playwright-core'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), T = { html: 'text/html', js: 'text/javascript', json: 'application/json', css: 'text/css', webp: 'image/webp', png: 'image/png', mp3: 'audio/mpeg' };
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); fs.readFile(f, (e, d) => { s.writeHead(e ? 404 : 200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); s.end(d); }); }).listen(0);
const [room, ...rest] = process.argv.slice(2), b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 1600, height: 900 } });
p.on('console', m => (m.type() === 'error' || m.type() === 'warning') && console.log('  !', m.text().slice(0, 1500))); p.on('pageerror', e => console.log('  !!', e.stack || e.message));
await p.goto(`http://localhost:${srv.address().port}/lab.html?room=${room}`); try { await p.waitForFunction('window.ready', null, { timeout: 60000 }); } catch { console.log('not ready', await p.textContent('#log')); }
console.log(await p.textContent('#log'), '|', await p.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'), x = g.getExtension('WEBGL_debug_renderer_info'); return g.getParameter(x.UNMASKED_RENDERER_WEBGL); }));
for (let i = 0; i < rest.length; i += 2) { const o = JSON.parse(rest[i + 1]); console.log(path.basename(rest[i]), await p.evaluate(o => still(o), o), await p.evaluate(o => bench(o), o) + ' ms'); await p.evaluate(o => still(o), o); await p.screenshot({ path: rest[i] }); }
await b.close(); srv.close();

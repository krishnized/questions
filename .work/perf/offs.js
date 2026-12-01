// usage: node offs.js <dir of a built site> <page.html#id> ...   how far from the top of the window the target lands after opening the link
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
const http = require('http'), fs = require('fs'), path = require('path');
(async () => {
  const [dir, ...urls] = process.argv.slice(2);
  const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => e ? (r.writeHead(404), r.end()) : (r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html; charset=utf-8' : 'application/octet-stream' }), r.end(d))); }).listen(0);
  const base = 'http://localhost:' + srv.address().port;
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  for (const u of urls) { const page = await ctx.newPage(); await page.goto(base + '/' + u, { waitUntil: 'load' }); await page.waitForSelector('.content.ready', { state: 'attached' }); await page.waitForTimeout(1200);
    console.log(u.padEnd(34), JSON.stringify(await page.evaluate(() => { const t = document.getElementById(decodeURIComponent(location.hash.slice(1))); return { top: t && Math.round(t.getBoundingClientRect().top), y: Math.round(scrollY), height: document.documentElement.scrollHeight }; }))); await page.close(); }
  await browser.close(); srv.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

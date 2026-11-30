// usage: node float.js <url> <w> <h> <png>   the floating links after a scroll: what is on top at their place, and a screenshot
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, w, h, png] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const p = await (await b.newContext({ viewport: { width: +w, height: +h } })).newPage();
  await p.goto(url, { waitUntil: 'load' }); await p.waitForSelector('.content.ready');
  const out = { hiddenAtTop: await p.evaluate(() => document.querySelector('.top').hidden) };
  const probe = () => p.evaluate(() => { const t = document.querySelector('.top'); return { hidden: t.hidden, links: [...t.querySelectorAll('a')].map(a => { const r = a.getBoundingClientRect(), pts = [[r.left + 6, r.top + 6], [r.left + r.width / 2, r.top + r.height / 2], [r.right - 6, r.bottom - 6]]; return { text: a.textContent, href: a.getAttribute('href'), box: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], onTop: pts.every(([x, y]) => a.contains(document.elementFromPoint(x, y))) }; }) }; });
  // several scroll positions, so that a time label and a sticky heading each pass under the links
  out.steps = [];
  for (const y of [2000, 2137, 2291, 2463, 9000]) { await p.evaluate(v => scrollTo({ top: v, behavior: 'instant' }), y); await p.waitForTimeout(250); const s = await probe(); out.steps.push(s.links.map(l => l.onTop).join('/')); out.last = s; }
  await p.screenshot({ path: png });
  await p.locator('.top a').nth(1).click(); await p.waitForTimeout(1200);
  out.afterTopClick = await p.evaluate(() => ({ y: Math.round(scrollY), hidden: document.querySelector('.top').hidden }));
  console.log(JSON.stringify(out)); await b.close();
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });

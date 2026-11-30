// usage: node measure.js <url> [cpu rate]   prints load timings and the page's own performance marks
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, rate = '4'] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: 390, height: 844 } })).newPage();
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: +rate });
  const t0 = Date.now();
  await page.goto(url, { waitUntil: 'load', timeout: 120000 });
  await page.waitForSelector('.content.ready', { timeout: 120000 });
  await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
  const ready = Date.now() - t0;
  const m = await page.evaluate(async () => {
    const nav = performance.getEntriesByType('navigation')[0];
    const marks = Object.fromEntries(performance.getEntriesByType('mark').map(x => [x.name, Math.round(x.startTime)]));
    const inp = document.querySelector('input[type=search]');
    const time = async f => { const a = performance.now(); f(); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return Math.round(performance.now() - a); };
    const type = v => { inp.value = v; inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); };
    const search = await time(() => type('служение'));
    const shown = [...document.querySelectorAll('.content li')].filter(l => !l.hidden && l.offsetParent).length;
    const clear = await time(() => type(''));
    return { interactive: Math.round(nav.domInteractive), dcl: Math.round(nav.domContentLoadedEventEnd), load: Math.round(nav.loadEventEnd), marks, search, shown, clear, rows: document.querySelectorAll('.content li').length, nodes: document.getElementsByTagName('*').length };
  });
  console.log(JSON.stringify({ ready, ...m }));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });

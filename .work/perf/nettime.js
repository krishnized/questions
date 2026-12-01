// usage: node nettime.js <url> <Mbps down, as if gzipped> <rtt ms> [cpu rate] [gzip ratio]
// When the first rows can be read on a slowed phone over a slowed network: now (after the whole page is in and dressed),
// and the earliest a page that showed rows as they arrive could (when the first section has been parsed).
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, mbps, rtt, rate = '4', ratio = '4.2'] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: 390, height: 844 } })).newPage();
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: +rtt, downloadThroughput: Math.round(+mbps * +ratio * 1e6 / 8), uploadThroughput: 125000 });
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: +rate });
  await page.addInitScript(() => {
    window.__t = {};
    new MutationObserver((ms, o) => {
      if (!window.__t.firstSection && document.querySelectorAll('.content h2').length >= 2) window.__t.firstSection = performance.now();
      const c = document.querySelector('.content');
      if (c && !window.__t.shown && (c.classList.contains('ready') || getComputedStyle(c).display !== 'none') && c.querySelector('li')) { window.__t.shown = performance.now(); }
      if (c?.classList.contains('ready') && !window.__t.ready) { window.__t.ready = performance.now(); }
    }).observe(document, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
  });
  await page.goto(url, { waitUntil: 'load', timeout: 180000 });
  await page.waitForFunction(() => document.querySelector('.content.ready, .content.full') || window.__t.ready, null, { timeout: 180000 });
  await page.waitForTimeout(600);
  const t = await page.evaluate(() => ({ ...Object.fromEntries(Object.entries(window.__t).map(([k, v]) => [k, Math.round(v)])), responseEnd: Math.round(performance.getEntriesByType('navigation')[0].responseEnd), fcp: Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? 0), live: Math.round(window.__live ?? 0) }));
  console.log(`${url.split('/').pop()} @ ${mbps} Mbps, ${rtt} ms, cpu/${rate}:`, JSON.stringify(t));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

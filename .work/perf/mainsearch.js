// usage: node mainsearch.js <base> <query> [cpu rate]   time from the first keystroke on the main page to complete results
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [base, q, rate = '4'] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: 390, height: 844 } })).newPage();
  const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: +rate });
  await page.goto(base + '/index.html', { waitUntil: 'load' });
  const t0 = Date.now();
  await page.fill('input[type=search]', q);
  const first = await page.waitForFunction(() => document.querySelector('.hits h3'), null, { timeout: 120000 }).then(() => Date.now() - t0).catch(() => null);
  await page.waitForFunction(() => !document.querySelector('.hits').hidden && ![...document.querySelectorAll('.hits .note')].some(n => /Загружаю/.test(n.textContent)), null, { timeout: 120000 });
  const done = Date.now() - t0;
  const t1 = Date.now(); await page.fill('input[type=search]', q + ' '); await page.fill('input[type=search]', q.slice(0, -1)); await page.waitForTimeout(400); const again = Date.now() - t1 - 400;
  const out = await page.evaluate(() => ({ total: document.querySelector('.search output').textContent, groups: [...document.querySelectorAll('.hits h3')].map(h => h.textContent.replace(/\s+/g, ' ').slice(0, 44)).slice(0, 14), heap: Math.round((performance.memory?.usedJSHeapSize ?? 0) / 1e6) }));
  console.log(JSON.stringify({ q, firstResultsMs: first, allLoadedMs: done, nextKeystrokeMs: again, ...out }), errs.length ? '\nERRORS ' + errs.slice(0, 3).join(' | ') : '');
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

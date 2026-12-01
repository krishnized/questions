// usage: node midload.js <url> <w> <h> <ms> <png>   what the page shows <ms> after navigation began, on a slow network (1.6 Mbps as if gzipped) and a slowed CPU
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, w, h, ms, png] = process.argv.slice(2);
  const browser = await chromium.launch({ ignoreDefaultArgs: ['--hide-scrollbars'], executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: +w, height: +h } })).newPage();
  const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: Math.round(1.6 * 4.2 * 1e6 / 8), uploadThroughput: 125000 });
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  const nav = page.goto(url, { waitUntil: 'load', timeout: 120000 });
  await page.waitForTimeout(+ms);
  const st = await page.evaluate(() => ({ ready: document.querySelector('.content')?.classList.contains('ready'), sections: document.querySelectorAll('.content section').length, rows: document.querySelectorAll('.content li.row').length, raw: [...document.querySelectorAll('.content > ul > li:not(.row), .content > section > ul > li:not(.row)')].filter(l => l.offsetParent).length, navItems: document.querySelectorAll('aside nav a').length, topShown: !!document.querySelector('.top')?.offsetParent, jumpShown: !!document.querySelector('.jump')?.offsetParent, emptyShown: !!document.querySelector('.empty')?.offsetParent, y: scrollY }));
  await page.screenshot({ path: png });
  console.log(ms + ' ms in:', JSON.stringify(st));
  await nav; await page.waitForSelector('.content.ready'); await page.waitForTimeout(500);
  const end = await page.evaluate(() => ({ sections: document.querySelectorAll('.content section').length, rows: document.querySelectorAll('.content li.row').length, raw: [...document.querySelectorAll('.content li:not(.row)')].filter(l => !l.closest('li.row')).length, top: [...document.querySelector('.content').children].filter(c => !/^(SECTION|H1)$/.test(c.tagName)).length, noId: [...document.querySelectorAll('.content section')].filter(s => !s.id).length, h2ids: document.querySelectorAll('.content h2[id]').length, n0: document.querySelector('.content section').style.getPropertyValue('--n') }));
  console.log('at the end:', JSON.stringify(end), errs.length ? 'ERRORS ' + errs.slice(0, 3).join(' | ') : 'no errors');
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

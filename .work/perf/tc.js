// usage: node tc.js <url> <png> [n]   point at the n-th recording's heading, screenshot, click «таймкоды», print what was copied
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, png, n = 0] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 700 }, permissions: ['clipboard-read', 'clipboard-write'] });
  const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await page.goto(url, { waitUntil: 'load' }); await page.waitForSelector('.content.ready'); await page.waitForTimeout(300);
  const h = page.locator('.content section > h2').nth(+n);
  await h.scrollIntoViewIfNeeded(); await page.screenshot({ path: png.replace('.png', '-rest.png') });
  await h.hover(); await page.waitForTimeout(200); await page.screenshot({ path: png });
  const b = h.locator('.tc'); console.log('buttons on the page:', await page.locator('.content .tc').count(), '| sections:', await page.locator('.content section').count());
  await b.click(); await page.waitForTimeout(150); console.log('button says:', await b.textContent());
  const text = await page.evaluate(() => navigator.clipboard.readText());
  console.log(text.split('\n').length, 'lines,', text.length, 'chars; longest line', Math.max(...text.split('\n').map(l => l.length)));
  console.log(text.split('\n').slice(0, 7).join('\n'));
  await page.waitForTimeout(1600); console.log('later the button says:', await b.textContent());
  console.log(errs.length ? 'ERRORS ' + errs.slice(0, 3).join(' | ') : 'no errors');
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

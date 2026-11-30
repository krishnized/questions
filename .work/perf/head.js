// usage: node head.js <url> <png> <w1> <w2> ...   the header at several window widths, stacked into one picture's worth of files, with its measurements
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, png, ...ws] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  for (const w of ws) {
    const page = await (await browser.newContext({ viewport: { width: +w, height: 330 } })).newPage();
    await page.goto(url, { waitUntil: 'load' }); await page.waitForSelector('.content.ready'); await page.waitForTimeout(300);
    const m = await page.evaluate(() => {
      const r = s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
      const h1 = document.querySelector('h1'), lh = parseFloat(getComputedStyle(h1).lineHeight);
      return { header: r('header')[2], h1Lines: Math.round(h1.getBoundingClientRect().height / lh), authorLines: Math.round(document.querySelector('.author').getBoundingClientRect().height / parseFloat(getComputedStyle(document.querySelector('.author')).lineHeight || 20)), links: r('.links'), btn: r('.btn'), dir: getComputedStyle(document.querySelector('.actions')).flexDirection, overlap: (() => { const a = document.querySelector('header > div').getBoundingClientRect(), b = document.querySelector('.actions').getBoundingClientRect(); return a.right > b.left + 1 && a.bottom > b.top && b.bottom > a.top; })() };
    });
    await page.screenshot({ path: `${png}-${w}.png` });
    console.log(w, JSON.stringify(m));
    await page.context().close();
  }
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

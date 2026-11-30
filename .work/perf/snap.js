// usage: node snap.js <url> <w> <h> <png>   screenshot with scrollbars shown, and the sidebar's measurements
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, w, h, png] = process.argv.slice(2);
  const browser = await chromium.launch({ ignoreDefaultArgs: ['--hide-scrollbars'], executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: +w, height: +h } })).newPage();
  await page.goto(url, { waitUntil: 'load' }); await page.waitForSelector('.content.ready'); await page.waitForTimeout(400);
  const m = await page.evaluate(() => {
    const aside = document.querySelector('aside'), nav = aside.querySelector('nav'), as = [...nav.querySelectorAll('a')].filter(a => !a.hidden);
    const lh = parseFloat(getComputedStyle(as[0]).lineHeight);
    const lines = as.map(a => Math.round(a.querySelector('span').getBoundingClientRect().height / lh));
    const cut = as.filter(a => { const s = a.querySelector('span'); return s.scrollHeight > s.clientHeight + 1; });
    const hist = {}; for (const n of lines) hist[n] = (hist[n] ?? 0) + 1;
    return { asideDisplay: getComputedStyle(aside).display, side: Math.round(aside.getBoundingClientRect().width), main: Math.round(document.querySelector('main').getBoundingClientRect().width), textCol: Math.round(document.querySelector('.content .text')?.getBoundingClientRect().width ?? 0), items: as.length, titleLines: hist, cut: cut.length, cutExample: cut[0] && { shown: cut[0].querySelector('span').innerText.slice(0, 70), tip: cut[0].title }, tips: [as[0].title, as[1].title], navScrollbar: nav.offsetWidth - nav.clientWidth, top: getComputedStyle(document.querySelector('.top')).left };
  });
  await page.screenshot({ path: png });
  console.log(JSON.stringify(m));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

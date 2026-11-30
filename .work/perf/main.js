// usage: node main.js <base url> <w> <h> <png prefix>   the main page's search across lecturers: counts, timings, screenshots
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [base, w, h, png] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: +w, height: +h } })).newPage();
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 200))); page.on('console', m => m.type() === 'error' && errs.push(m.text().slice(0, 200)));
  await page.goto(base + '/', { waitUntil: 'load' });
  const state = () => page.evaluate(() => ({ out: document.querySelector('.search output').textContent, groups: [...document.querySelectorAll('.hits h3')].map(h => h.innerText.replace(/\s+/g, ' ')), rows: document.querySelectorAll('.hits li').length, marks: document.querySelectorAll('.hits mark').length, note: document.querySelector('.hits .note')?.textContent ?? '', listsHidden: getComputedStyle(document.querySelector('main > ul')).display === 'none', firstLink: document.querySelector('.hits h3 a')?.getAttribute('href'), firstRow: document.querySelector('.hits li')?.innerText.slice(0, 260) }));
  const res = { before: await page.evaluate(() => ({ box: !document.querySelector('.search').hidden, authors: document.querySelectorAll('main > ul li').length })) };
  const t0 = Date.now();
  await page.fill('.search input', 'служение');
  await page.waitForFunction(() => document.querySelector('.hits h3') && !document.querySelector('.hits .note'), null, { timeout: 60000 });
  res.loadMs = Date.now() - t0; res.text = await state();
  await page.screenshot({ path: png + '-text.png' });
  await page.fill('.search input', '#Гуру'); await page.waitForTimeout(500); res.tag = await state();
  await page.fill('.search input', 'йцукенгшщ'); await page.waitForTimeout(500); res.none = await state();
  await page.fill('.search input', ''); await page.waitForTimeout(400); res.cleared = await state();
  res.errors = errs;
  console.log(JSON.stringify(res, null, 1));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });

// usage: node faqmain.js <base url> <w> <h> <png prefix>   the main page: order of lecturers, questions unfolding in place, the full list, search
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [base, w, h, png] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const p = await (await b.newContext({ viewport: { width: +w, height: +h } })).newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 200))); p.on('console', m => m.type() === 'error' && errs.push(m.text().slice(0, 160)));
  await p.goto(base + '/', { waitUntil: 'load' });
  const vis = () => p.evaluate(() => { const v = e => !!e.offsetParent; const lis = [...document.querySelectorAll('.faq > li')]; const open = lis.filter(l => l.classList.contains('open')); return { questions: lis.filter(v).length, open: open.length, rows: [...document.querySelectorAll('.faq .rows li')].filter(v).length, quotes: [...document.querySelectorAll('.faq blockquote')].filter(v).length, all: (a => !!a && v(a))(document.querySelector('.all')), firstOpen: open[0]?.querySelector('.name').textContent.slice(0, 40), firstRow: open[0]?.querySelector('.rows li')?.innerText.replace(/\s+/g, ' ').slice(0, 170) }; });
  const out = { authors: await p.evaluate(() => [...document.querySelectorAll('main > ul .name')].map(n => n.textContent)), start: await vis() };
  const t0 = Date.now();
  await p.locator('.faq > li > a.q').nth(0).click(); await p.waitForSelector('.faq li.open .rows li'); out.unfoldMs = Date.now() - t0; out.first = await vis();
  await p.screenshot({ path: png + '-open.png' });
  await p.locator('.faq > li > a.q').nth(0).click(); await p.waitForTimeout(200); out.foldedAgain = await vis();
  await p.locator('.faq > li > a.q').nth(0).click(); await p.waitForTimeout(200); out.reopened = (await vis()).rows;
  await p.locator('.faq > li > a.q').nth(0).click();
  await p.locator('.all').click(); await p.waitForTimeout(200); out.full = await vis();
  const fall = p.locator('.faq > li > a.q[data-id="fall"]'); await fall.scrollIntoViewIfNeeded(); const t1 = Date.now(); await fall.click(); await p.waitForSelector('.faq li.open .rows li'); out.secondMs = Date.now() - t1; out.fall = await vis();
  await p.screenshot({ path: png + '-fall.png' });
  const pr = p.locator('.faq > li > a.q[data-id="meaning"]'); await pr.scrollIntoViewIfNeeded(); await pr.click(); await p.waitForTimeout(400);
  out.prabhupadaFirst = await p.evaluate(() => { const li = document.querySelector('.faq a.q[data-id="meaning"]').parentElement; const r = li.querySelector('.rows li'); return { who: r?.querySelector('.who')?.textContent.slice(0, 90), link: r?.querySelector('a.time')?.getAttribute('href').slice(0, 50), label: r?.querySelector('a.time')?.textContent }; });
  await p.fill('.search input', 'карма'); await p.waitForFunction(() => document.querySelector('.hits h3') && !document.querySelector('.hits .note'), null, { timeout: 60000 });
  out.searching = { faqVisible: (await vis()).questions, groups: await p.evaluate(() => [...document.querySelectorAll('.hits h3')].map(x => x.innerText.replace(/\s+/g, ' ')).slice(0, 3)) };
  await p.fill('.search input', ''); await p.waitForTimeout(400); out.cleared = (await vis()).questions;
  out.errors = errs; console.log(JSON.stringify(out, null, 1)); await b.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });

// usage: node anchors.js <base>   links into a page: a section, an old "s-" link, a tag, a search, a book; and a click on a sidebar item
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [base] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }); let page; const errs = [];
  const open = async u => { await page?.close(); page = await ctx.newPage(); page.on('pageerror', e => errs.push(String(e))); page.on('console', m => m.type() === 'error' && errs.push(m.text())); await page.goto(base + u, { waitUntil: 'load' }); await page.waitForSelector('.content.ready', { state: 'attached' }); await page.waitForTimeout(700);
    return page.evaluate(() => { const x = document.querySelector('.content').getBoundingClientRect().left + 40; return { hash: decodeURIComponent(location.hash), y: Math.round(scrollY), atTop: document.elementFromPoint(x, 20)?.closest('h2, h1')?.textContent.trim().slice(0, 40), q: document.querySelector('.search input').value, rows: [...document.querySelectorAll('.content li.row')].filter(l => !l.hidden).length, active: document.querySelector('aside a.active')?.textContent.trim().slice(0, 30), stream: document.querySelector('.content').classList.contains('stream') }; }); };
  for (const u of ['/vrajendra.html#выпуск-50', '/vrajendra.html#s-выпуск-120', '/cccp.html#Джапа', '/bvg.html?q=' + encodeURIComponent('страх смерти'), '/prabhupada.html#наука-самоосознания', '/top.html#japa', '/vrajendra.html'])
    console.log(u.slice(0, 44).padEnd(46), JSON.stringify(await open(u)));
  await page.locator('aside nav a:not(.group)').nth(5).click(); await page.waitForTimeout(900);
  console.log('click on the 6th sidebar item:', JSON.stringify(await page.evaluate(() => ({ hash: decodeURIComponent(location.hash), y: Math.round(scrollY), active: document.querySelector('aside a.active')?.textContent.trim() }))));
  console.log(errs.length ? 'ERRORS ' + errs.slice(0, 4).join(' | ') : 'no errors');
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });

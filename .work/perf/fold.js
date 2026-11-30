// usage: node fold.js <base url> <w> <h> <png prefix>   the folded page: closed list, unfold, search, a link to one question, clear
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [base, w, h, png] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const p = await (await b.newContext({ viewport: { width: +w, height: +h } })).newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  const st = () => p.evaluate(() => { const ss = [...document.querySelectorAll('.content section')]; const vis = e => !!e.offsetParent; return { sections: ss.filter(vis).length, open: ss.filter(s => s.classList.contains('open')).length, rowsVisible: [...document.querySelectorAll('.content li.row')].filter(vis).length, first: ss.filter(vis)[0]?.firstChild.textContent.slice(0, 40) + ' | ' + ss.filter(vis)[0]?.firstChild.dataset.n, aside: getComputedStyle(document.querySelector('aside')).display, H: document.documentElement.scrollHeight, y: Math.round(scrollY) }; });
  const out = {};
  await p.goto(base + '/top.html', { waitUntil: 'load' }); await p.waitForSelector('.content.ready'); await p.waitForTimeout(300);
  out.closed = await st(); await p.screenshot({ path: png + '-closed.png' });
  await p.locator('.content section h2').nth(2).click(); await p.waitForTimeout(300); out.unfolded = await st(); await p.screenshot({ path: png + '-open.png' });
  await p.locator('.content section h2').nth(2).click(); await p.waitForTimeout(300); out.foldedAgain = await st();
  await p.fill('input[type=search]', 'карма'); await p.keyboard.press('Enter'); await p.waitForTimeout(500); out.search = await st(); await p.screenshot({ path: png + '-search.png' });
  await p.fill('input[type=search]', ''); await p.keyboard.press('Enter'); await p.waitForTimeout(400); out.cleared = await st();
  const ids = await p.evaluate(() => [...document.querySelectorAll('.content section')].map(s => s.id));
  await p.goto(base + '/top.html#' + encodeURIComponent(ids[5]), { waitUntil: 'load' }); await p.waitForSelector('.content.ready'); await p.waitForTimeout(500);
  out.deepLink = await p.evaluate(id => { const s = document.getElementById(id); return { open: s.classList.contains('open'), top: Math.round(s.getBoundingClientRect().top), openCount: document.querySelectorAll('.content section.open').length }; }, ids[5]);
  await p.evaluate(id => { location.hash = id; }, ids[8]); await p.waitForTimeout(500);
  out.hashChange = await p.evaluate(id => { const s = document.getElementById(id); return { open: s.classList.contains('open'), top: Math.round(s.getBoundingClientRect().top) }; }, ids[8]);
  out.errors = errs; console.log(JSON.stringify(out, null, 1)); await b.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

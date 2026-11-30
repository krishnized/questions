// usage: node prof.js <base url> <png>   every lecturer's header links and the main page's names
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [base, png] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const p = await (await b.newContext({ viewport: { width: 1280, height: 420 } })).newPage();
  await p.goto(base + '/', { waitUntil: 'load' });
  console.log('index:', JSON.stringify(await p.evaluate(() => ({ om: document.querySelector('.om').href, authors: [...document.querySelectorAll('main > ul li')].map(li => li.querySelector('.name').textContent + (li.querySelector('.aka') ? ' (' + li.querySelector('.aka').textContent + ')' : '')) }))));
  for (const s of ['vrajendra', 'cccp', 'sadhu', 'bvg', 'sagara', 'madana', 'dayavan']) {
    await p.goto(`${base}/${s}.html`, { waitUntil: 'load' }); await p.waitForSelector('.content.ready');
    console.log(s + ':', JSON.stringify(await p.evaluate(() => ({ om: document.querySelector('.om').href, links: [...document.querySelectorAll('header .actions a')].map(a => (a.title || a.textContent.trim()) + ' -> ' + a.getAttribute('href')), overlap: (() => { const a = document.querySelector('header > div').getBoundingClientRect(), c = document.querySelector('.actions')?.getBoundingClientRect(); return !!c && a.right > c.left + 1 && a.bottom > c.top && c.bottom > a.top; })() }))));
    if (s === 'madana') await p.screenshot({ path: png });
  }
  await b.close();
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });

// usage: node qtest.js <base>   the search on a lecturer's page and on the main page: counts for a set of queries, highlights, clearing, a tag, a name
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [base] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 900 } })).newPage();
  const errs = []; page.on('pageerror', e => errs.push(String(e))); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  const QS = ['мантра', 'мантру', 'ум', 'пост', 'как выбрать гуру', 'джапа вкус', 'вкус к джапе', 'можно ли есть грибы', 'лук и чеснок', 'гнев на детей', 'страх смерти', 'шб 4.30.8', 'мант', 'как', 'абракадабра'];
  await page.goto(base + '/cccp.html', { waitUntil: 'load' }); await page.waitForSelector('.content.ready');
  const st = () => page.evaluate(() => ({ n: [...document.querySelectorAll('.content li.row')].filter(l => !l.hidden).length, found: document.querySelector('.found').textContent.trim(), hl: CSS.highlights?.get('q')?.size ?? -1, empty: !document.querySelector('.empty').hidden, sections: [...document.querySelectorAll('.content section')].filter(s => !s.hidden).length }));
  const line = [];
  for (const q of QS) { await page.fill('.search input', q); await page.waitForTimeout(250); const s = await st(); line.push(`${q}: ${s.n} rows, ${s.hl} marks${s.empty ? ', «ничего не найдено»' : ''}`); }
  console.log('cccp page |', line.join(' | '));
  await page.fill('.search input', 'страх смерти'); await page.waitForTimeout(250);
  console.log('first hit text:', await page.evaluate(() => { const li = [...document.querySelectorAll('.content li.row')].find(l => !l.hidden); return li.querySelector('.text').textContent.slice(0, 140) + ' || ' + (li.querySelector('.ans')?.textContent.slice(0, 120) ?? ''); }));
  await page.fill('.search input', ''); await page.waitForTimeout(250); console.log('cleared:', JSON.stringify(await st()));
  await page.locator('.content li.row .tags a').first().click(); await page.waitForTimeout(250); console.log('tag:', await page.inputValue('.search input'), JSON.stringify(await st()), 'hash', decodeURIComponent(await page.evaluate(() => location.hash)));
  await page.fill('.search input', ''); await page.waitForTimeout(200);
  await page.goto(base + '/cccp.html?q=' + encodeURIComponent('страх смерти'), { waitUntil: 'load' }); await page.waitForSelector('.content.ready'); await page.waitForTimeout(300); console.log('opened with ?q=:', JSON.stringify(await st()));
  // main page
  await page.goto(base + '/index.html', { waitUntil: 'load' });
  const mline = [];
  for (const q of ['мантра', 'как выбрать гуру', 'страх смерти', 'можно ли есть грибы', 'шб 4.30.8', '#Джапа']) {
    await page.fill('input[type=search]', q);
    await page.waitForFunction(() => { const h = document.querySelector('.hits'); return !h.hidden && ![...h.querySelectorAll('.note')].some(n => /Загружаю/.test(n.textContent)); }, null, { timeout: 60000 }); await page.waitForTimeout(350);
    const r = await page.evaluate(() => ({ total: document.querySelector('.search output').textContent, groups: document.querySelectorAll('.hits h3').length, marks: document.querySelectorAll('.hits mark').length, cccp: [...document.querySelectorAll('.hits h3')].find(h => /Чайтанья/.test(h.textContent))?.querySelector('span').textContent ?? '0' }));
    mline.push(`${q}: ${r.total || 'ничего'}, ${r.groups} lecturers, ${r.marks} marks, cccp ${r.cccp}`);
  }
  console.log('main page |', mline.join(' | '));
  if (errs.length) console.log('ERRORS:', errs.slice(0, 4).join(' | ')); else console.log('no console errors');
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });

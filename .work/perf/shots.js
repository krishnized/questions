// usage: node shots.js <base url> <opt url> <out prefix> <width> <height>   same steps on both pages, a screenshot after each
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
const fs = require('fs');
(async () => {
  const [base, opt, out, w, h] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const res = {};
  for (const [name, url] of [['base', base], ['opt', opt]]) {
    const page = await (await browser.newContext({ viewport: { width: +w, height: +h } })).newPage();
    const shot = async step => { await page.waitForTimeout(350); const f = `${out}-${step}-${name}.png`; await page.screenshot({ path: f }); (res[step] ??= {})[name] = fs.readFileSync(f).toString('base64').length + ':' + require('crypto').createHash('md5').update(fs.readFileSync(f)).digest('hex').slice(0, 8); };
    const info = async step => { (res[step + '-info'] ??= {})[name] = await page.evaluate(() => ({ y: Math.round(scrollY), H: document.documentElement.scrollHeight, active: document.querySelector('aside nav a.active')?.textContent.trim().slice(0, 40), shown: [...document.querySelectorAll('.content li.row')].filter(l => !l.hidden).length, found: document.querySelector('.found')?.textContent.trim() })); };
    await page.goto(url, { waitUntil: 'load' }); await page.waitForSelector('.content.ready');
    await shot('1top'); await info('1top');
    const ids = await page.evaluate(() => [...document.querySelectorAll('.content section')].map(s => s.id));
    // 2. jump to a section in the middle through its sidebar link's hash
    await page.evaluate(id => { location.hash = id; }, ids[2]); await page.waitForTimeout(1500); await shot('2hash'); await info('2hash');
    // 3. scroll a bit further: the heading should stick
    await page.evaluate(() => scrollBy({ top: 700, behavior: 'instant' })); await shot('3scroll'); await info('3scroll');
    // 4. search
    await page.evaluate(() => scrollTo(0, 0)); await page.fill('input[type=search]', 'служение'); await page.keyboard.press('Enter'); await shot('4search'); await info('4search');
    // 5. tag filter by click, then clear
    await page.fill('input[type=search]', ''); await page.keyboard.press('Enter'); await page.locator('.content .tags a').first().click(); await shot('5tag'); await info('5tag');
    await page.fill('input[type=search]', ''); await page.keyboard.press('Enter'); await shot('6clear'); await info('6clear');
    // 7. keyboard focus ring on the first time link
    await page.locator('.content li.row a.time').first().focus(); await shot('7focus');
    // 8. bottom of the page
    await page.evaluate(() => scrollTo(0, document.documentElement.scrollHeight)); await page.waitForTimeout(400); await page.evaluate(() => scrollTo(0, document.documentElement.scrollHeight)); await shot('8bottom'); await info('8bottom');
    await page.context().close();
  }
  for (const [k, v] of Object.entries(res)) console.log(k, JSON.stringify(v.base) === JSON.stringify(v.opt) ? 'SAME' : 'DIFF', JSON.stringify(v.base) === JSON.stringify(v.opt) ? '' : JSON.stringify(v).slice(0, 300));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });

// usage: node probe.js <url> <w> <h> <js file to evaluate>   prints the result
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, w, h, file] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: +w, height: +h } })).newPage();
  await page.goto(url, { waitUntil: 'load' }); await page.waitForSelector('.content.ready');
  const fn = require('fs').readFileSync(file, 'utf8');
  console.log(JSON.stringify(await page.evaluate(`(${fn})()`)));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 600)); process.exit(1); });

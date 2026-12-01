// usage: node cpuprof.js <url> [type-this-into-search]   CPU profile (4x slowed): self time by function, of page load or of a search typed after load
const { chromium } = require('/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, q] = process.argv.slice(2);
  const browser = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell' });
  const page = await (await browser.newContext({ viewport: { width: 390, height: 844 } })).newPage();
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
  if (q) { await page.goto(url, { waitUntil: 'load' }); await page.waitForTimeout(500); }
  await cdp.send('Profiler.start');
  if (q) { await page.fill('input[type=search]', q); await page.waitForFunction(() => { const h = document.querySelector('.hits'); return h ? !h.hidden && ![...h.querySelectorAll('.note')].some(n => /Загружаю/.test(n.textContent)) : true; }, null, { timeout: 120000 }); await page.waitForTimeout(300); }
  else { await page.goto(url, { waitUntil: 'load' }); await page.waitForSelector('.content.ready', { timeout: 120000 }); await page.waitForTimeout(300); }
  const { profile } = await cdp.send('Profiler.stop');
  const self = new Map(), dt = profile.timeDeltas, byId = new Map(profile.nodes.map(n => [n.id, n]));
  profile.samples.forEach((id, i) => { const n = byId.get(id), f = n.callFrame; const k = (f.functionName || '(anonymous)') + ' ' + (f.url.split('/').pop() || '') + ':' + f.lineNumber; self.set(k, (self.get(k) ?? 0) + dt[i]); });
  const tot = [...self.values()].reduce((a, b) => a + b, 0);
  console.log('total sampled ms', Math.round(tot / 1000));
  for (const [k, v] of [...self].sort((a, b) => b[1] - a[1]).slice(0, 16)) console.log(String(Math.round(v / 1000)).padStart(6), k.slice(0, 90));
  await browser.close();
})().catch(e => { console.error(String(e).slice(0, 500)); process.exit(1); });

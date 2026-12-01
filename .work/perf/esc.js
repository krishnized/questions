// usage: node esc.js <url> <chromium|firefox|webkit>   the player's focus and Esc, in one engine
const pw = require(process.env.PW || '/Users/div/.npm/_npx/9833c18b2d85bc59/node_modules/playwright-core');
(async () => {
  const [url, kind] = process.argv.slice(2), out = { kind };
  const opts = kind === 'chromium' ? { channel: 'chromium', headless: true } : { headless: true };
  const browser = await pw[kind].launch(opts);
  const page = await (await browser.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 160)));
  const st = () => page.evaluate(() => { const d = document.querySelector('dialog'); return [d.open, document.activeElement.tagName, document.fullscreenElement?.tagName ?? null]; });
  const open = async () => { await page.goto(url + '?t=' + Date.now()); await page.waitForSelector('.content.ready', { state: 'attached' }); await page.locator('.row .time').nth(2).click(); await page.waitForTimeout(6000); return page.frames().find(f => /youtube/.test(f.url())); };
  let f = await open();
  out.version = browser.version();
  out.opened = await st();
  out.player = await f.evaluate(() => ({ video: !!document.querySelector('video'), buttons: document.querySelectorAll('button').length, paused: document.querySelector('video')?.paused })).catch(e => String(e).slice(0, 100));
  const box = await page.locator('dialog iframe').boundingBox();
  await page.mouse.click(box.x + box.width * 0.3, box.y + box.height * 0.45); await page.waitForTimeout(900);
  out.afterClick = await st();
  out.pausedAfterClick = await f.evaluate(() => document.querySelector('video')?.paused).catch(() => null);
  await page.keyboard.press('Escape'); await page.waitForTimeout(500);
  out.afterEsc = await st();
  // a press held on the picture's lower edge and moved (the progress bar), then the settings menu
  f = await open();
  const t0 = await f.evaluate(() => Math.round(document.querySelector('video')?.currentTime ?? -1)).catch(() => null);
  await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.52); await page.waitForTimeout(400);
  const bar = await f.evaluate(() => { const e = document.querySelector('[aria-label="Seek slider"], .ytp-progress-bar'); const b = e?.getBoundingClientRect(); return b && b.width > 0 ? [b.left, b.top, b.width, b.height] : null; }).catch(() => null);
  const tnow = () => f.evaluate(() => Math.round(document.querySelector('video').currentTime));
  if (bar) { const y = box.y + bar[1] + bar[3] / 2, x = k => box.x + bar[0] + bar[2] * k;
    await page.mouse.click(x(0.3), y); await page.waitForTimeout(1500); const afterClickSeek = await tnow();
    await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.52); await page.waitForTimeout(300);
    await page.mouse.move(x(0.3), y); await page.mouse.down(); await page.waitForTimeout(800); await page.mouse.move(x(0.6), y, { steps: 10 }); await page.waitForTimeout(800); await page.mouse.up(); await page.waitForTimeout(1500);
    out.seek = { start: t0, clickAt30: afterClickSeek, dragTo60: await tnow(), dur: await f.evaluate(() => Math.round(document.querySelector('video').duration)), focus: await st() }; } else out.seek = 'no slider';
  const gear = f.locator('button[aria-label="Playback Settings"]');
  if (await gear.count()) { await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.5); await page.waitForTimeout(300); await gear.click({ timeout: 5000 }).catch(e => out.gearErr = String(e).slice(0, 80)); await page.waitForTimeout(700);
    await f.getByText('Speed', { exact: false }).first().click({ timeout: 5000 }).catch(e => out.speedErr = String(e).slice(0, 80)); await page.waitForTimeout(700);
    await f.getByRole('button', { name: '1.5x', exact: true }).click({ timeout: 5000 }).catch(e => out.rateErr = String(e).slice(0, 80)); await page.waitForTimeout(700);
    out.speed = [await f.evaluate(() => document.querySelector('video').playbackRate), await st()]; } else out.speed = 'no settings button';
  await page.keyboard.press('Escape'); await page.waitForTimeout(500);
  out.escAfterMenu = await st();
  // Tab goes in and stays
  f = await open();
  await page.keyboard.press('Tab'); await page.waitForTimeout(600);
  out.afterTab = await st();
  await page.mouse.click(20, 20); await page.waitForTimeout(400);
  out.backdrop = await st();
  // full screen
  f = await open();
  await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.52); await page.waitForTimeout(300);
  const fsb = f.locator('button[aria-label="Enter full screen"], .ytp-fullscreen-button').first();
  if (await fsb.count()) {
    await fsb.click({ timeout: 5000 }).catch(e => out.fsErr = String(e).slice(0, 100)); await page.waitForTimeout(1500);
    out.full = await st();
    const v = () => f.evaluate(() => document.querySelector('video')?.paused).catch(() => null);
    const p1 = await v(); await page.keyboard.press('k'); await page.waitForTimeout(700); out.kInFull = [p1, await v()];
    await page.keyboard.press('Escape'); await page.waitForTimeout(1200);
    out.afterEsc1 = await st();
    if (out.afterEsc1[2]) { await f.evaluate(() => document.exitFullscreen()).catch(e => out.exitErr = String(e).slice(0, 80)); await page.waitForTimeout(1000); out.afterExit = await st(); }
    if ((await st())[0]) { await page.keyboard.press('Escape'); await page.waitForTimeout(500); out.afterEsc2 = await st(); }
  } else out.full = 'no full screen button';
  out.errs = errs;
  console.log(JSON.stringify(out));
  await browser.close();
})().catch(e => { console.log('FAILED', String(e).slice(0, 300)); process.exit(1); });

// quick dev probe: load the page, report rig state at chosen times and frame timing
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', (e) => console.log('PAGEERROR', e.message));
  p.on('console', (m) => console.log('console', m.text()));
  await p.goto('file://' + path.join(__dirname, 'index.html'));
  await p.evaluate(() => window.ready);
  const out = process.argv[2], times = (process.argv[3] || '1,16,26.2').split(',').map(Number);
  const t0 = Date.now();
  for (const t of times) { await p.evaluate((t) => window.renderAtTime(t), t); await p.screenshot({ path: `${out}_${t}.png` }); }
  console.log('ms/frame', (Date.now() - t0) / times.length, JSON.stringify(await p.evaluate(() => window.rigStats())));
  await b.close();
})();

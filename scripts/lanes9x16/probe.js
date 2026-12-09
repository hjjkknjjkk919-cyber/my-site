// dev probe: node probe.js <scene> <outprefix> t1,t2,... -> PNG per time, plus rig stats and page errors
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', (e) => console.log('PAGEERROR', e.message));
  p.on('console', (m) => console.log('console', m.text()));
  await p.goto('file://' + path.join(__dirname, process.argv[2] + '.html'));
  await p.evaluate(() => window.ready);
  const out = process.argv[3], times = process.argv[4].split(',').map(Number);
  for (const t of times) { await p.evaluate((t) => window.renderAtTime(t), t); await p.screenshot({ path: `${out}_${t}.png` }); }
  console.log(JSON.stringify(await p.evaluate(() => window.rigStats())));
  await b.close();
})();

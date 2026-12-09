// dev: node elbow.js <scene> [limit] -> every frame where an elbow exceeds the limit, grouped by lane/arm/time ranges
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, process.argv[2] + '.html')); await p.evaluate(() => window.ready);
  const lim = +(process.argv[3] || 115), bad = await p.evaluate((lim) => {
    const out = {}; const D = window.META.DUR;
    for (let t = 0.1; t < D; t += 0.05) { STATS.maxElbow = 0; STATS.at = null; renderAtTime(t); if (STATS.maxElbow > lim && STATS.at) { const k = STATS.at[1] + ':' + STATS.at[2]; (out[k] = out[k] || []).push([+t.toFixed(2), Math.round(STATS.maxElbow)]); } }
    return out; }, lim);
  for (const [k, v] of Object.entries(bad)) console.log(k, v.length, 'frames', JSON.stringify(v.slice(0, 6)), '...', JSON.stringify(v[v.length - 1]));
  if (!Object.keys(bad).length) console.log('no frames above', lim);
  await b.close();
})();

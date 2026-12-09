// dev check: rig limits over the whole timeline for every character (lifters and background cast)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', (e) => console.log('PAGEERROR', e.message));
  await p.goto('file://' + path.join(__dirname, 'index.html'));
  await p.evaluate(() => window.ready);
  const r = await p.evaluate(() => {
    STATS.maxElbow = 0; STATS.minKneeFwd = 1;
    for (let f = 0; f < NF; f++) {
      const t = f / FPS; CUR_T = t;
      for (let i = 0; i < 3; i++) lifterState(i, t);
      for (let j = 0; j < 2; j++) { rig(BGL, JOCK, jockPose(j, t)); rig(BGL, BULLY, bullyPose(j, t)); }
      rig(BGL, BULLY, kickerPose(t));
    }
    return { ...STATS, EGO_BREAK, relImpact: EGO_B.relImpact, brkImpact: EGO_B.brkImpact };
  });
  console.log(JSON.stringify(r));
  await b.close();
})();

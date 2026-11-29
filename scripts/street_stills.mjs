import { bundle } from '@remotion/bundler';
import { selectComposition, renderStill } from '@remotion/renderer';
import fs from 'fs';
const root = '/home/user/my-site';
const BX = process.env.BX || '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const vo = JSON.parse(fs.readFileSync(root + '/src/street/vo.json'));
const W = (i, p) => { const l = vo.lines[i]; const w = l.words.find(x => x.w.toLowerCase().replace(/[^а-яё0-9]/g, '').startsWith(p)); return l.start + (w ? w.s : 0); };
const times = process.argv[2] ? process.argv[2].split(',').map(Number) : [1.5, W(1,'передай')+0.5, W(1,'умею'), vo.lines[2].start+1.2, W(3,'никого')+0.3, W(3,'шмеля')+0.3,
  vo.lines[4].start+1.8, vo.lines[5].start+1.0, W(6,'восемь'), W(6,'минут')+0.3, vo.lines[7].start+0.8, W(7,'льду')+0.5, vo.lines[8].start+2.5,
  W(9,'свистнул')+0.4, W(9,'врассыпную')+0.5, vo.lines[11].start+1.2, W(12,'асфальт')+0.4, W(13,'трамвай')+0.3, W(14,'дым')+0.5, vo.lines[15].start+4, vo.total-0.5];
const serve = await bundle({ entryPoint: root + '/src/street/index.ts', publicDir: root + '/public' });
const comp = await selectComposition({ serveUrl: serve, id: 'Street1', browserExecutable: BX });
for (const [i, t] of times.entries()) {
  await renderStill({ composition: comp, serveUrl: serve, browserExecutable: BX, frame: Math.min(comp.durationInFrames - 1, Math.round(t * 30)), output: `/tmp/claude-0/st/f${String(i).padStart(2, '0')}.jpeg`, imageFormat: 'jpeg', jpegQuality: 80, scale: 0.2 });
}
console.log('frames', times.length, 'dur', comp.durationInFrames);

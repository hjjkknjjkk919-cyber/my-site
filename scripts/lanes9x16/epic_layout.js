/* epic layout: 3 stacked lanes -> 2 centred lanes -> 1 hero lane (840 px). The scene defines EP = {ORD:[first, second], C1, C2, F1, F2, END, WIN}:
   ORD = lane indices eliminated first and second. A failed lane holds its impact, then shrinks to height 0 and fades while the survivors
   slide and grow toward the centre of the 9:16 frame. Shared by the epic boulder and truck scenes. */
'use strict';
const eio = (u) => { u = sat(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const epS1 = (t) => eio(ramp(t, EP.C1[0], EP.C1[1])), epS2 = (t) => eio(ramp(t, EP.C2[0], EP.C2[1]));
function epicRects(i, t) {
  const s1 = epS1(t), s2 = epS2(t), [o1, o2] = EP.ORD;
  const stageH = lerp(360, 460, s1), surv = lerp(stageH, 840, s2), g = lerp(30, 44, s1);
  const hOf = (k) => (k === o1 ? lerp(360, 0, s1) : k === o2 ? lerp(stageH, 0, s2) : surv);
  const aOf = (k) => (k === o1 ? 1 - s1 : k === o2 ? 1 - s2 : 1);
  const h = [0, 1, 2].map(hOf), a = [0, 1, 2].map(aOf);
  const gap = [0, Math.min(a[1], a[0]) * g, Math.min(a[2], Math.min(1, a[0] + a[1])) * g];
  const tot = h[0] + h[1] + h[2] + gap[1] + gap[2], cy = lerp(830, 880, s1), y0 = cy - tot / 2;
  const y = [y0, y0 + h[0] + gap[1], y0 + h[0] + gap[1] + h[1] + gap[2]];
  return { x: 32, y: y[i], w: 1016, h: h[i], r: 12, a: a[i], ah: [360, lerp(360, 460, s1), surv].map((v, k) => (k === o1 ? 360 : k === o2 ? stageH : surv))[i] };
}
// content zoom grows with the lane so figures stay big
const epZoom = (i, t) => { const r = epicRects(i, t); return 1.22 * r.ah / 360 * (r.ah > 700 ? 0.55 : r.ah > 400 ? 0.9 : 1); };
// failed-lane border flash: crimson, pulsing, from the failure until its collapse ends
const epBorder = (i, t) => { const k = EP.ORD.indexOf(i); if (k < 0) return null; const a = k ? EP.F2 : EP.F1, b = k ? EP.C2[1] : EP.C1[1]; return t >= a && t < b ? rgba(RED, 0.65 + 0.35 * Math.abs(Math.sin((t - a) * 18))) : null; };

// ---- unified impact system: every EP/IMPACTS entry [t, intensity 0..1, colour, type, lanes?] shakes the camera, punches the zoom, tilts the horizon,
// freezes 2..4 frames, fires a shockwave ring + rim flash, and (via impactAudio) a sub-bass BAM with layered foley.
function impactAudio(add, smp) {
  for (const [ti, int, col, type, mask, opt] of SC.IMPACTS) {
    if (opt && opt.silent) continue;
    const g = 0.55 + 0.45 * int, pan = mask && mask.length === 1 ? [-0.25, 0.25, 0.1, 0.3][mask[0]] : 0;
    add(ti, 'bam', pan, g);
    if (type === 'thunder') { smp(ti, 'crack', 0, 0.55 + 0.4 * int, { dur: 1.3 }); smp(ti + 0.1, 'rock_rumble', 0, 0.45, { dur: 2.2 }); }
    else if (type === 'mud') { add(ti + 0.02, 'thud', pan, 0.8); add(ti + 0.03, 'puff', pan, 0.9); }
    else if (type === 'slam' || type === 'knee') { add(ti, 'slam', pan, 0.55 * g); add(ti + 0.03, 'puff', pan, 0.8); add(ti + 0.02, 'thud', pan, 0.8); }
    else if (type === 'rock') { smp(ti, 'rock_crash', 0, 0.6, { dur: 1.2 }); add(ti, 'puff', 0, 0.7); }
    else if (type === 'punch') { add(ti, 'thud', pan, 0.8); add(ti, 'clank', pan, 0.45); smp(ti + 0.02, 'strain', pan, 0.4, { dur: 0.5 }); }
    else if (type === 'crush') { smp(ti, 'rock_crash', pan, 0.7, { dur: 1.5 }); add(ti, 'slam', pan, 0.7); add(ti + 0.02, 'puff', pan, 0.9); }
    else if (type === 'rope') { smp(ti - 0.02, 'rope_snap', pan, 1.0); add(ti, 'clank', pan, 0.6); }
    else if (type === 'spark') { add(ti, 'clank', pan, 0.5); add(ti, 'puff', pan, 0.4); }
    else if (type === 'step') { add(ti, 'step', pan, 0.9); add(ti + 0.02, 'thud', pan, 0.7); add(ti + 0.03, 'puff', pan, 0.7); }
    else if (type === 'mudslide') { add(ti, 'thud', 0, 1.0); add(ti, 'puff', 0, 1.0); smp(ti, 'rock_rumble', 0, 0.8, { dur: 2.2 }); add(ti + 0.1, 'puff', 0, 0.8); }
    else if (type === 'finish') { smp(ti, 'rock_rumble', 0, 0.8, { dur: 2.4 }); add(ti + 0.03, 'puff', 0, 0.7); }
  }
}

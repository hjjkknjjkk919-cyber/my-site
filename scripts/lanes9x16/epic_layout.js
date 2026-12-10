/* epic layout: 3 stacked lanes -> 2 centred lanes -> 1 hero lane (840 px). The scene defines EP = {ORD:[first, second], C1, C2, F1, F2, END, WIN}:
   ORD = lane indices eliminated first and second. A failed lane holds its impact, then shrinks to height 0 and fades while the survivors
   slide and grow toward the centre of the 9:16 frame. Shared by the epic boulder and truck scenes. */
'use strict';
const eio = (u) => { u = sat(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const epS1 = (t) => eio(ramp(t, EP.C1[0], EP.C1[1])), epS2 = (t) => eio(ramp(t, EP.C2[0], EP.C2[1]));
function epicRects(i, t) {
  const s1 = epS1(t), s2 = epS2(t), [o1, o2] = EP.ORD;
  const stageH = lerp(360, 440, s1), surv = lerp(stageH, 840, s2), g = lerp(30, 44, s1);
  const hOf = (k) => (k === o1 ? lerp(360, 0, s1) : k === o2 ? lerp(stageH, 0, s2) : surv);
  const aOf = (k) => (k === o1 ? 1 - s1 : k === o2 ? 1 - s2 : 1);
  const h = [0, 1, 2].map(hOf), a = [0, 1, 2].map(aOf);
  const gap = [0, Math.min(a[1], a[0]) * g, Math.min(a[2], Math.min(1, a[0] + a[1])) * g];
  const tot = h[0] + h[1] + h[2] + gap[1] + gap[2], cy = lerp(830, 880, s1), y0 = cy - tot / 2;
  const y = [y0, y0 + h[0] + gap[1], y0 + h[0] + gap[1] + h[1] + gap[2]];
  return { x: 32, y: y[i], w: 1016, h: h[i], r: 12, a: a[i], ah: [360, lerp(360, 440, s1), surv].map((v, k) => (k === o1 ? 360 : k === o2 ? stageH : surv))[i] };
}
// content zoom grows with the lane so figures stay big
const epZoom = (i, t) => { const r = epicRects(i, t); return 1.22 * r.ah / 360 * (r.ah > 700 ? 0.55 : r.ah > 400 ? 0.9 : 1); };
// failed-lane border flash: crimson, pulsing, from the failure until its collapse ends
const epBorder = (i, t) => { const k = EP.ORD.indexOf(i); if (k < 0) return null; const a = k ? EP.F2 : EP.F1, b = k ? EP.C2[1] : EP.C1[1]; return t >= a && t < b ? rgba(RED, 0.65 + 0.35 * Math.abs(Math.sin((t - a) * 18))) : null; };

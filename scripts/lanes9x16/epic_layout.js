/* epic layout: 3 stacked lanes -> 2 centred lanes -> 1 hero lane. Failed lanes hold their impact, then shrink to height 0 and fade
   while the survivors slide and grow to the centre of the 9:16 frame. Shared by the epic boulder and truck scenes. */
'use strict';
const EP = { F1: 6.5, C1: [7.05, 7.65], F2: 12.75, C2: [13.3, 13.9], END: 22.5, WIN: 22.2 };
const eio = (u) => { u = sat(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const epS1 = (t) => eio(ramp(t, EP.C1[0], EP.C1[1])), epS2 = (t) => eio(ramp(t, EP.C2[0], EP.C2[1]));
function epicRects(i, t) {
  const s1 = epS1(t), s2 = epS2(t);
  const h = [lerp(360, 0, s1), lerp(lerp(360, 440, s1), 0, s2), lerp(lerp(360, 440, s1), 620, s2)];
  const g01 = lerp(30, 0, s1), g12 = lerp(lerp(30, 44, s1), 0, s2);
  const tot = h[0] + g01 + h[1] + g12 + h[2], cy = lerp(830, 880, s1), y0 = cy - tot / 2;
  const y = [y0, y0 + h[0] + g01, y0 + h[0] + g01 + h[1] + g12];
  return { x: 32, y: y[i], w: 1016, h: h[i], r: 12, a: [1 - s1, 1 - s2, 1][i], ah: [360, lerp(360, 440, s1), h[2]][i] };
}
// content zoom grows with the lane so figures stay big; the hero lane gets the extra 1.35x push
const epZoom = (i, t) => { const r = epicRects(i, t); return 1.22 * r.ah / 360 * (i === 2 ? lerp(1, 0.78, epS2(t)) : 1); };
// failed-lane border flash: crimson, pulsing, from the failure until its collapse ends
const epBorder = (i, t) => { const [a, b] = i === 0 ? [EP.F1, EP.C1[1]] : i === 1 ? [EP.F2, EP.C2[1]] : [9e9, 9e9]; return t >= a && t < b ? rgba(RED, 0.65 + 0.35 * Math.abs(Math.sin((t - a) * 18))) : null; };

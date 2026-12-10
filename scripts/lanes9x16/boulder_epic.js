/* BOULDER EPIC — "WHO GETS IT TO THE TOP?" (24 s): AGGRESSION's boulder rolls back over him (lane 1 out), EGO quits at a pebble (lane 2 out),
   PATIENCE alone grinds the boulder up the steepest wall to the summit. No helper. Scene object SC is read by engine.js. */
'use strict';
const EP = { ORD: [1, 0], F1: 9.2, C1: [9.45, 10.05], F2: 16.0, C2: [16.4, 17.0], END: 99, WIN: 30.5 };
const ICE = '#8EEBFF', SLOW = 0.45;
const kfv = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], (t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]));
  return keys[keys.length - 1][1];
};
// ------------------------------------------------------------------ terrain: climb, a steep wall near 78 %, a rounded summit, a drop
const XB0 = 150, GR = 0.36, XS = 1500, RS = 80, GD = 1.1, R_B = 64, BX0 = 300;
const bxOf = (p) => BX0 + p / 100 * (XS - BX0), pctOf = (bx) => clamp((bx - BX0) / (XS - BX0) * 100, 0, 100);
function hillH(x0, gr) { return (x) => (x < x0 ? 0 : x < x0 + 200 ? gr * (x - x0) * (x - x0) / 400 : gr * (x - x0 - 100)); }
function hillD(x0, gr) { return (x) => (x < x0 ? 0 : x < x0 + 200 ? gr * (x - x0) / 200 : gr); }
const H1 = hillH(XB0, GR), D1 = hillD(XB0, GR), HA = H1(XS - RS);
const baseH = (x) => { if (x <= XS - RS) return H1(x); const u = Math.min(x - (XS - RS), 2 * RS); let h = HA + GR * u - (GR + GD) * u * u / (4 * RS); if (x > XS + RS) h -= GD * (x - XS - RS); return h; };
const baseD = (x) => (x <= XS - RS ? D1(x) : x < XS + RS ? lerp(GR, -GD, (x - (XS - RS)) / (2 * RS)) : -GD);
// a smooth extra-steep section [a, b]: integral and derivative of sin^2
const wallI = (x, a, b) => (x <= a ? 0 : x >= b ? (b - a) / 2 : (x - a) / 2 - (b - a) / (4 * Math.PI) * Math.sin(2 * Math.PI * (x - a) / (b - a)));
const wallD = (x, a, b) => (x <= a || x >= b ? 0 : Math.pow(Math.sin(Math.PI * (x - a) / (b - a)), 2));
const WA = bxOf(70), WB = bxOf(86), WK = 0.32, EA = 470, EB = 640, EK = 0.9;
const terH = (x) => baseH(x) + WK * wallI(x, WA, WB), terD = (x) => baseD(x) + WK * wallD(x, WA, WB);
const terEH = (x) => baseH(x) + EK * wallI(x, EA, EB), terED = (x) => baseD(x) + EK * wallD(x, EA, EB); // EGO's lane: a steep wall right behind his pebble
const TER = [{ h: terH, d: terD }, { h: terH, d: terD }, { h: terH, d: terD }];
const LL = [0, 1, 2].map((i) => ({ i, C: [CH_AGG, CH_EGO, CH_PAT][i], x: 0, color: [RED, GOLD, ICE][i] }));
const bcenT = (ter, bx, r = R_B) => { const a = Math.atan(ter.d(bx)); return [bx - r * Math.sin(a), FLOOR - ter.h(bx) - r * Math.cos(a)]; };
const bcen = (bx, r = R_B) => bcenT(TER[0], bx, r);

// ------------------------------------------------------------------ timeline
const T_TOP = EP.WIN, T_WIN = T_TOP + 0.05, T_BOOM = 31.6;
// gritty surges: the load moves in lunges, then micro-slips back a few pixels before the next one (t_eff < t on the slip)
const surge = (t, per, dur, t0 = 0) => { const u = Math.max(0, t - t0), k = Math.floor(u / per), f = (u - k * per) / per; return t0 + k * per + per * sine(clamp(f / dur, 0, 1)); };
const slipBack = (t, per, amp, t0 = 0) => { const u = Math.max(0, t - t0), f = (u / per) % 1; return -amp * Math.sin(Math.PI * clamp((f - 0.76) / 0.24, 0, 1)); };
// ---- the 33 s beat sheet: every entry shakes the camera, punches the zoom, tilts, freezes 2-4 frames, rings a shockwave and fires a sub-bass BAM
const CLODS = [4.2, 5.8, 7.4], T_ROCK = 4.8, PUNCH = [13.2, 14.4, 15.3], T_FALL = 11.2, T_RISE = 12.4;
const T_WALL = 23.5, T_ROAR = 26.0, T_SLIDE = 20.5;
const TWARP = (t) => (t < T_WALL ? t : t < T_ROAR ? T_WALL + 0.3 * (t - T_WALL) : t); // slow-mo 0.30x during the knee collapse, then it snaps back
const IMPACTS = [
  [0.0, 1.0, '#BFE8FF', 'thunder'], [1.8, 0.55, RED, 'spark', [0]], [3.0, 1.0, '#CFEFFF', 'thunder'],
  [CLODS[0], 0.55, GOLD, 'mud', [1]], [CLODS[1], 0.55, GOLD, 'mud', [1]], [CLODS[2], 0.55, GOLD, 'mud', [1]], [T_ROCK, 0.7, '#FFFFFF', 'rock'],
  [9.2, 1.0, GOLD, 'slam'], [T_FALL, 0.75, ICE, 'mud', [2]], [T_RISE, 0.55, ICE, 'step', [2]],
  [PUNCH[0], 0.6, RED, 'punch', [0]], [PUNCH[1], 0.7, RED, 'punch', [0]], [PUNCH[2], 0.85, RED, 'punch', [0]],
  [16.0, 1.0, RED, 'crush'], [18.5, 0.95, '#CFEFFF', 'thunder'], [T_SLIDE, 1.0, ICE, 'mudslide'],
  [T_WALL, 1.0, ICE, 'knee', [2]], [T_ROAR, 1.0, '#DFF8FF', 'thunder'], [27.8, 0.6, ICE, 'step', [2]], [29.2, 0.65, ICE, 'step', [2]], [30.5, 1.0, '#FFFFFF', 'finish'],
];
// AGGRESSION: pushes 0 -> 48 %, loses it at 13.2, hammers the boulder with three fists, his foot goes at 15.65 and it rolls back DOWNHILL over him at 16.0
const A_SLIP = 15.65, A_HIT = EP.F2, A_K = [[0, 0], [1.8, 11], [6, 26], [10, 38], [13.1, 48], [A_SLIP, 48]];
const ROLL = (() => { const out = [], dt = 1 / 600; let x = bxOf(48), v = 0; for (let t = A_SLIP; t <= A_SLIP + 6; t += dt) { const a = x > XB0 + 20 ? -1700 * terD(x) : (v < 0 ? 1500 : 0); v += a * dt; if (x <= XB0 + 20 && v > 0) v = 0; x += v * dt; out.push(x); } return out; })();
const aggBX = (t) => (t < A_SLIP ? bxOf(kfv(A_K, surge(t, 0.7, 0.62, 0.2))) + slipBack(t, 0.7, 4, 0.2) * (t < 13.1 ? 1 : 0.3) : ROLL[clamp(Math.round((t - A_SLIP) * 600), 0, ROLL.length - 1)]);
const A_PUSHX = bxOf(48) - R_B - 46;
// EGO: the SAME boulder, 0 -> 28 %; mud clods from the crowd; at 9.2 he shoves it away and walks off
const E_SHOVE = EP.F1, E_LEAVE = E_SHOVE + 0.5, E_K = [[0, 0], [1.5, 8], [4.2, 19], [8.0, 27], [E_SHOVE, 28]];
const E_ROLL = (() => { const out = [], dt = 1 / 600; let x = bxOf(28), v = 90; for (let t = E_SHOVE; t <= E_SHOVE + 6; t += dt) { const a = x > XB0 + 20 ? -1700 * terD(x) : (v < 0 ? 1500 : 0); v += a * dt; if (x <= XB0 + 20 && v > 0) v = 0; x += v * dt; out.push(x); } return out; })();
const egoBX = (t) => (t < E_SHOVE ? bxOf(kfv(E_K, surge(t, 0.8, 0.62, 0.2))) + slipBack(t, 0.8, 3, 0.2) : E_ROLL[clamp(Math.round((t - E_SHOVE) * 600), 0, E_ROLL.length - 1)]);
const egoP = (t) => pctOf(egoBX(t)), E_PUSHX = bxOf(28) - R_B - 46;
// DISCIPLINE: 0 -> 100 %; slips flat at 11.2, rises 12.4, the mudslide at 20.5, knees in the mud at 23.5 (slow-mo), roars up at 26.0, summit at 30.5
const PAT_K = [[0, 0], [3, 8], [6.5, 18], [T_FALL, 32], [T_RISE, 32.4], [16, 52], [17, 54], [T_SLIDE, 64], [21.5, 66], [T_WALL, 72], [T_ROAR, 72.5], [27.8, 84], [29.2, 93], [T_TOP, 100]];
const patKey = (t) => { const tt = Math.min(t, T_TOP); return kfv(PAT_K, lerp(surge(tt, 0.9, 0.66, 0.6), tt, ramp(tt, T_TOP - 2.2, T_TOP - 0.6))); };
const patBX = (t) => { if (t <= T_TOP) return bxOf(patKey(t)) + slipBack(t, 0.9, 2 + 5 * Math.max(0, terD(bxOf(patKey(t))) - 0.3), 0.6) * (t > T_FALL - 0.3 && t < T_RISE + 0.6 ? 0 : 1) - 26 * sine(ramp(t, T_SLIDE, T_SLIDE + 0.25)) * (1 - sine(ramp(t, T_SLIDE + 0.5, T_SLIDE + 1.6))); const u = (t - T_TOP) * SLOW; return XS + 240 * u + 0.5 * 1500 * u * u; };
const patPct = (t) => patKey(t);
const RAIN = (t) => clamp(0.5 + 0.28 * sine(ramp(t, 3, 4.2)) + 0.22 * sine(ramp(t, 17, 19)), 0, 1);
const thunderK = () => 0;
const mudK = (i, t) => clamp([0.12 + 0.12 * ramp(t, 4, 14) + 0.5 * ramp(t, A_HIT, A_HIT + 0.3), 0.1 + 0.3 * ramp(t, 3, 8), 0.08 + 0.15 * ramp(t, 3, T_FALL) + 0.45 * ramp(t, T_FALL, T_FALL + 0.5) + 0.2 * ramp(t, T_SLIDE, T_SLIDE + 0.5) + 0.2 * ramp(t, T_WALL, T_WALL + 0.8)][i], 0, 1);
const bloodK = (i, t) => [0, 0, 0.25 * ramp(t, 14, 17.4) + 0.4 * ramp(t, 17.4, 19.6) + 0.35 * ramp(t, T_WALL, T_WALL + 0.8)][i];
const CU1 = [17.5, 20.0], CU2 = [T_WALL, T_ROAR]; // hard-cut close-ups on the hero lane: bloodied hands, then the knee collapse in tunnel vision
// permanent scars on the ground (mud gouges / skid marks)
const SCARS = [[], [], []];
{ SCARS[0].push({ x: A_PUSHX + 10, len: 120, dir: -1, t0: A_SLIP + 0.1, seed: 1, n: 3 }, { x: bxOf(48) - 20, len: 340, dir: -1, t0: A_SLIP + 0.1, seed: 2, n: 2 });
  PUNCH.forEach((tp, n) => SCARS[0].push({ x: A_PUSHX - 40 + 10 * n, len: 40, dir: -1, t0: tp, seed: 20 + n, n: 2 }));
  SCARS[1].push({ x: E_PUSHX - 30, len: 90, dir: -1, t0: E_SHOVE, seed: 3, n: 2 }, { x: bxOf(28) - 50, len: 200, dir: -1, t0: E_SHOVE + 0.2, seed: 6, n: 2 });
  for (let n = 0; n < 40; n++) { const tt = 0.6 + 0.9 * n + 0.82; if (tt > T_TOP) break; SCARS[2].push({ x: bxOf(kfv(PAT_K, surge(tt, 0.9, 0.66, 0.6))) - R_B - 96, len: 16, dir: -1, t0: tt, seed: 10 + n, n: 2 }); }
  SCARS[2].push({ x: bxOf(32) - R_B - 90, len: 130, dir: 1, t0: T_FALL, seed: 4, n: 3 }, { x: bxOf(64) - R_B - 110, len: 150, dir: -1, t0: T_SLIDE, seed: 7, n: 4 }, { x: bxOf(64) - R_B - 70, len: 110, dir: -1, t0: T_SLIDE + 0.1, seed: 8, n: 4 }, { x: bxOf(72) - R_B - 80, len: 80, dir: -1, t0: T_WALL, seed: 5, n: 3 }); }
// blood smears on the boulder face: local angles, one more every ~1.2 s once his palms are raw
const SMEAR_T = [17.4, 18.4, 19.4, 21.0, 22.4, 24.0, 27.0, 28.6];
const smearsAt = (t) => SMEAR_T.filter((tt) => t >= tt).map((tt, n) => ({ a: Math.PI + 0.12 + 0.45 * hash(n * 4.1) - patBX(tt) / R_B, l: 12 + 12 * hash(n * 2.7), al: Math.min(1, 0.5 + 0.2 * n) }));

const ROCK_V = Array.from({ length: 15 }, (_, j) => 1 + 0.09 * (hash(j * 7.7) - 0.5) * 2 - (j % 4 === 0 ? 0.05 : 0));
function drawBoulder(c, r, rot, col, glowA, t, crack = 0, smears = null) {
  ctx.save(); ctx.translate(c[0], c[1]); ctx.rotate(rot); ctx.lineJoin = 'round';
  const n = ROCK_V.length;
  ctx.beginPath(); for (let j = 0; j < n; j++) { const a = j / n * Math.PI * 2, rr = r * ROCK_V[j]; ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } ctx.closePath();
  const g = ctx.createRadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r * 1.05);
  g.addColorStop(0, '#2A2A33'); g.addColorStop(1, '#0C0C11'); ctx.fillStyle = g; ctx.fill();
  glow(col, 14 * glowA, 0.6); ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.25), 0.25 + 0.6 * glowA); ctx.lineWidth = 2.4; ctx.stroke(); noGlow();
  // facets and moss-less cracks: rotate with the rock so the roll reads
  ctx.strokeStyle = 'rgba(255,255,255,0.08)'; ctx.lineWidth = 2; ctx.beginPath();
  ctx.moveTo(-r * 0.5, -r * 0.2); ctx.lineTo(-r * 0.1, r * 0.1); ctx.lineTo(r * 0.3, r * 0.05);
  ctx.moveTo(r * 0.1, -r * 0.55); ctx.lineTo(r * 0.25, -r * 0.2); ctx.moveTo(-r * 0.2, r * 0.5); ctx.lineTo(r * 0.05, r * 0.35);
  ctx.stroke();
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.beginPath(); ctx.ellipse(r * 0.3, r * 0.35, r * 0.18, r * 0.1, 0.5, 0, Math.PI * 2); ctx.fill();
  if (smears) for (const m of smears) { ctx.strokeStyle = rgba('#7A0A10', 0.8 * m.al); ctx.lineWidth = 3.2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(Math.cos(m.a) * r * 0.97, Math.sin(m.a) * r * 0.97); ctx.quadraticCurveTo(Math.cos(m.a + 0.12) * r * 0.86, Math.sin(m.a + 0.12) * r * 0.86, Math.cos(m.a + 0.05) * (r * 0.97 - m.l), Math.sin(m.a + 0.05) * (r * 0.97 - m.l)); ctx.stroke(); ctx.strokeStyle = rgba('#B3121B', 0.5 * m.al); ctx.lineWidth = 1.4; ctx.stroke(); }
  if (crack > 0) { ctx.strokeStyle = rgba('#FFFFFF', 0.5 * crack); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(-r * 0.9, -r * 0.05); ctx.lineTo(-r * 0.55, r * 0.05); ctx.lineTo(-r * 0.4, -r * 0.12); ctx.lineTo(-r * 0.15, 0); ctx.stroke(); }
  ctx.restore();
}
function drawPebble(x, rot, col, a = 1, drop = 0) {
  const c = bcen(x, 9); ctx.save(); ctx.globalAlpha = a; ctx.translate(c[0], c[1] + drop); ctx.rotate(rot);
  ctx.fillStyle = '#26262E'; ctx.beginPath(); for (let j = 0; j < 7; j++) { const an = j / 7 * Math.PI * 2, rr = 9 * (0.85 + 0.3 * hash(j * 2.3)); ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); } ctx.closePath(); ctx.fill();
  glow(col, 8, 0.8); ctx.strokeStyle = rgba(col, 0.8); ctx.lineWidth = 1.4; ctx.stroke(); noGlow(); ctx.restore(); ctx.globalAlpha = 1;
}

function laughMod(P, t, k, ph) {
  if (k <= 0) return;
  const sh = Math.abs(Math.sin(2 * Math.PI * 4.2 * t + ph));
  P.bob += 2.2 * sh * k; P.lean -= 0.2 * k * (0.55 + 0.45 * sh); P.headPitch -= 0.34 * k;
  P.mouth = Math.max(P.mouth, k * (0.45 + 0.55 * sh));
  if (k > 0.5) P.eyes = 'laugh';
}


function haTexts(cam, list, t) {
  for (const h of list) {
    const per = 0.42, n0 = Math.floor((t + h.ph) / per);
    for (let n = n0 - 2; n <= n0; n++) {
      const born = n * per - h.ph, age = t - born;
      if (age < 0 || age > 0.9 || h.k(born) < 0.45) continue;
      const side = hash(n * 1.7 + h.ph) < 0.5 ? -1 : 1, [x, y] = camXY(cam, h.head[0] + side * (10 + 8 * hash(n)), h.head[1] - 14 - age * 34);
      punch(['HA', 'HA!', 'HAHA'][Math.floor(hash(n * 3.3 + h.ph) * 3)], x, y, 22 * (1 + 0.7 * cam.fs) * Math.sqrt(cam.z), 'rgba(236,236,244,1)', Math.min(1, age * 6),
        { from: 1.4, alpha: Math.sin(Math.PI * age / 0.9) * clamp(h.k(t) * 2, 0, 1), rot: side * 0.18, glow: '#FFFFFF' });
    }
  }
}

// a heavy multi-stage fall: foot slides out, knees buckle, torso pitches, hands slam the mud, chest hits, heaving, pushes up on trembling arms
function fall(P, C, t, t0, dur, back, x, upA, upB, mx = 1) {
  const a = t - t0, sl = Math.atan(terD(x));
  if (a <= 0 || t >= upB) return 0;
  const up = sine(ramp(t, upA, upB));
  if (!back && a < 0.3) P.feet[1] = [P.feet[1][0], P.feet[1][1], P.feet[1][2] + 18 * sine(ramp(a, 0, 0.26))];
  const th = fallPose(P, C, a, dur, back, back ? 1.5 + sl : Math.PI / 2 - sl);
  if (a > dur) { P.shrug += 1.8 * Math.abs(Math.sin((a - dur) * 7.5)) * (1 - up); P.mouth = 0.45; P.eyes = 'scream'; }
  if (t > upA - 0.25) { // trembling arms press into the mud and lift him
    const k = sine(ramp(t, upA - 0.25, upA + 0.05)), tr = 1.2 * Math.sin(t * 38) * (1 - up);
    P.handAlt = [0, 1].map((i) => { const sg = i ? 1 : -1; return arcLerp(P.handAlt[i], [sg * 6 + tr, -30 + tr, 30], k); });
    P.d = lerp(P.d, 0.5, up); P.lean = lerp(P.lean, 0.35, up);
  }
  return (back ? -1 : 1) * th * (1 - up) * mx;
}
const lerpV2 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];
function drawFlag(vis, col, t, done) { // 100 % gate at the summit: glowing pole, crossbar and a checkered banner hung from it
  const x = XS, y = FLOOR - terH(x);
  if (x < vis.x0 - 160 || x > vis.x1 + 160) return;
  ctx.fillStyle = '#20202A'; ctx.fillRect(x - 3, y - 230, 6, 230);
  glow(col, 12, 0.7); ctx.strokeStyle = rgba(col, done ? 1 : 0.7); ctx.lineWidth = 1.6; ctx.strokeRect(x - 3, y - 230, 6, 230); noGlow();
  ctx.fillStyle = '#101016'; ctx.fillRect(x - 3, y - 232, 112, 5);
  const bx = x + 3, by = y - 227, bw = 100, bh = 40, q = 10;
  for (let c = 0; c < bw / q; c++) for (let r = 0; r < bh / q; r++) { ctx.fillStyle = (c + r) % 2 ? 'rgba(255,255,255,0.92)' : 'rgba(18,18,24,0.96)'; ctx.fillRect(bx + c * q, by + r * q + 1.1 * Math.sin(c * 0.7 + t * 6), q, q); }
  glow(col, done ? 20 : 12, 0.9); ctx.strokeStyle = rgba(col, 0.95); ctx.lineWidth = 2; ctx.strokeRect(bx, by, bw, bh); noGlow();
  glow(col, 14, 0.8); txt('100%', x + 52, y - 262, '700 28px Outfit', rgba(col, 1), '3px'); noGlow();
}
function drawMarkers(vis) {
  for (const p of [25, 50, 75]) {
    const x = bxOf(p); if (x < vis.x0 - 40 || x > vis.x1 + 40) continue;
    const y = FLOOR - terH(x);
    ctx.fillStyle = '#1C1C24'; ctx.fillRect(x - 2, y - 46, 4, 46);
    ctx.fillStyle = '#16161D'; ctx.beginPath(); ctx.roundRect(x - 24, y - 68, 48, 24, 4); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 1.2; ctx.stroke();
    txt(p + '%', x, y - 56, '700 14px Outfit', 'rgba(255,255,255,0.55)');
  }
}

// ------------------------------------------------------------------ poses
function standBase(L, x, dist, ws, yaw = SIDE, ter = TER[0]) {
  const C = L.C, P = basePose(L);
  P.yaw = yaw; P.x = x; P.yo = -ter.h(x); P.bar = 'none'; P.kneeOut = 0.35; P.handW = [1, 1];
  walkLegs(P, C, dist, ws); slopeFeet(P, C, ter.d(x));
  P.handAlt = [hangOff(C, -1, P.swing[0]), hangOff(C, 1, P.swing[1])];
  return P;
}
// lean into the boulder; the shoulders sit `reach` behind the contact points, palms on its back face
function pushPose(L, P, bx, reach = 48, a1 = 0.12, a2 = 0.5) {
  const c = bcen(bx), tg = [a1, a2].map((a) => [c[0] - R_B * Math.cos(a), c[1] - R_B * Math.sin(a)]);
  for (let k = 0; k < 2; k++) { const R0 = rig(L, L.C, P); P.x += tg[1][0] - reach - R0.sh[1][0]; P.yo = -terH(P.x); }
  return aimHands(L, L.C, P, [tg[1], tg[0]]);
}
function aggState(t) {
  const L = LL[0], C = L.C, bx = aggBX(t);
  let P, R, rot = 0, flat = 1;
  if (t < A_SLIP + 0.1) { // charges recklessly, then hammers the boulder; the foot slides out at 6.0
    const g = t < A_SLIP - 0.15 ? 0 : sine(ramp(t, A_SLIP - 0.15, A_SLIP + 0.1));
    P = standBase(L, bx - 110, bx * 1.4, 1);
    P.lean = 0.55; P.d = 0.35; P.eyes = g > 0.3 ? 'wide' : 'scream'; P.mouth = g > 0.3 ? 0.8 : 0.85; P.roll = 0.05 * noise(t * 9); P.shrug = 2.5;
    const pr = PUNCH.reduce((m, tp) => m + 9 * sine(ramp(t, tp - 0.32, tp - 0.05)) * (1 - ramp(t, tp - 0.05, tp + 0.04)), 0), bo = t > PUNCH[0] - 0.4 ? 1 : 0;
    P.lean += 0.12 * bo; P.shrug += 1.4 * bo;
    R = pushPose(L, P, bx, 44 + pr);
    if (g > 0) { P.feet[1] = [P.feet[1][0], P.feet[1][1], P.feet[1][2] + 16 * g]; R = pushPose(L, P, bx, 44 + 6 * g); }
    return { P, R, x: P.x, bx, flat, grip: [true, true], mode: 'push' };
  }
  // loses his footing: his own coordinates stay put (he is already down), the boulder rolls over him downhill
  const x = A_PUSHX - 44 * eout(ramp(t, A_HIT - 0.05, A_HIT + 0.5));
  P = standBase(L, x, 0, 0);
  rot = fall(P, C, t, A_SLIP + 0.1, 0.3, true, x, 99, 100);
  const over = Math.abs(bx - x) < R_B + 24 && t > A_HIT;
  flat = over ? 0.3 : (t > A_HIT + 0.2 && bx < x ? 0.3 : 1);
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, bx, flat, grip: [false, false], mode: 'fall' };
}
function egoState(t) {
  const L = LL[1], C = L.C, bx = egoBX(t);
  if (t < E_LEAVE - 0.3) { // pushes the boulder, laughs once at 2.0, flinches under every mud clod, slumps, then shoves it away
    const P = standBase(L, bx - 110, bx * 1.3, win(t, 0.2, E_SHOVE, 0.4));
    P.lean = 0.5; P.d = 0.3; P.eyes = 'slit'; P.mouth = 0.1; P.shrug = 1.6; P.blink = blinkAt(t, 3.1, 0.4);
    const lk = win(t, 1.6, 3.4, 0.3); P.headYaw = -0.7 * lk; if (lk > 0.5) { P.eyes = 'laugh'; P.mouth = 0.3; }
    const fl = CLODS.reduce((m, c) => Math.max(m, t >= c && t < c + 0.5 ? Math.exp(-(t - c) * 7) : 0), 0);
    P.lean -= 0.4 * fl; P.headPitch -= 0.35 * fl; P.shrug += 2 * fl; if (fl > 0.3) { P.eyes = 'wide'; P.mouth = 0.7; }
    const sl = sine(ramp(t, CLODS[2] + 0.4, E_SHOVE - 0.4)); P.lean = lerp(P.lean, 0.28, sl); P.headPitch += 0.4 * sl; if (t > CLODS[2] + 0.7 && fl < 0.3) { P.eyes = 'angry'; P.mouth = 0.2; }
    const sv = win(t, E_SHOVE - 0.15, E_SHOVE + 0.2, 0.05); P.lean += 0.1 * sv;
    const R = pushPose(L, P, bx, 44 - 4 * sv + 5 * fl);
    return { P, R, x: P.x, bx, grip: [true, true], mode: 'push' };
  }
  // shoved it away: turns his back and walks off
  const x0 = E_PUSHX - 46, w0 = E_LEAVE;
  const x = x0 - 150 * Math.max(0, t - w0), P = standBase(L, x, 0, 0);
  const th = sine(ramp(t, E_SHOVE + 0.15, E_SHOVE + 0.55)), w = sine(ramp(t, w0, w0 + 0.3));
  P.yaw = lerp(SIDE, -SIDE, th); P.eyes = 'angry'; P.mouth = 0.5; P.headPitch = 0.3; P.lean = 0.1; P.d = 0.05;
  walkLegs(P, C, 150 * Math.max(0, t - w0), w); slopeFeet(P, C, -terD(x));
  P.handAlt = [vadd(hangOff(C, -1), [0, 0, P.swing[0]]), vadd(hangOff(C, 1), [0, 0, P.swing[1]])];
  P.rot = 0; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, bx, grip: [false, false], mode: 'walk' };
}
function patState(t) {
  const L = LL[2], C = L.C, bx = patBX(Math.min(t, T_TOP)), v = (patBX(t + 0.05) - patBX(t - 0.05)) / 0.1, after = t > T_TOP;
  const th = bx * 1.2 / 18, pulse = 0.5 + 0.5 * Math.cos(2 * th), run = after ? 0 : clamp(Math.abs(v) / 25, 0, 1);
  const P = standBase(L, bx - 120, bx * 1.2, run);
  P.lean = 0.6 + 0.06 * pulse * run; P.d = 0.3; P.eyes = 'flat'; P.mouth = 0.12; P.blink = blinkAt(t, 3.6, 1.3); P.shrug = 1.4 + 1.6 * pulse * run;
  let reach = 46;
  if (!after && t >= T_FALL - 0.05 && t < T_RISE + 0.6) { // slips flat into the mud, rises on trembling arms
    P.walk = false; P.walkW = 0; P.eyes = 'slit'; P.mouth = 0.45;
    const rot = fall(P, C, t, T_FALL, 0.45, false, P.x, T_RISE - 0.5, T_RISE + 0.4); P.rot = rot; P.pivot = 'feet';
    return { P, R: rig(L, C, P), x: P.x, bx, grip: [false, false], pulse: 0 };
  }
  if (!after) {
    const kn = win(t, T_WALL - 0.15, T_ROAR + 0.6, 0.3), up = sine(ramp(t, T_ROAR, T_ROAR + 0.6)), tr = Math.sin(t * 44) * (1 - up);
    if (kn > 0) { // the wall: one knee down, palms clamped on the rock, legs trembling
      const k = sine(ramp(t, T_WALL - 0.1, T_WALL + 0.3)) * (1 - up);
      P.d = lerp(P.d, 1, k); P.lean = lerp(P.lean, 0.8, k); P.eyes = 'slit'; P.mouth = lerp(0.12, 0.3, k); P.walk = false; P.walkW = 0;
      P.feet = [[-6, 5, -30 + 1.4 * tr * k], [6, 5, 10 - 1.4 * tr * k]]; slopeFeet(P, C, terD(bx));
      P.shrug += 2.2 * Math.abs(Math.sin(t * 7)) * k; P.roll = 0.04 * tr * k; reach = lerp(46, 40, k);
    }
    if (t > T_ROAR) { P.eyes = 'scream'; P.mouth = lerp(1, 0.55, ramp(t, T_ROAR + 0.4, T_ROAR + 1.2)); P.lean += 0.12 * up; P.d = lerp(P.d, 0.42, up); }
    if (t > 20.5) { P.eyes = 'angry'; P.mouth = 0.55 + 0.3 * Math.abs(Math.sin(t * 6)); }
    { const trm = ramp(t, 16.2, 17.4) * (1 - up) * (t > T_ROAR ? 0.4 : 1); P.roll = (P.roll || 0) + 0.016 * Math.sin(t * 53) * trm; P.shrug += 0.9 * Math.abs(Math.sin(t * 39)) * trm; reach -= 1.2 * Math.abs(Math.sin(t * 47)) * trm; }
    const R = pushPose(L, P, bx, reach);
    return { P, R, x: P.x, bx, grip: [true, true], pulse: pulse * run };
  }
  // the boulder goes over the top: one stumbling step forward, straightens, fist up
  const ts = T_TOP + (t - T_TOP) * SLOW;
  const k = sine(ramp(ts, T_TOP, T_TOP + 0.5)), x = lerp(bxOf(100) - R_B - 70, XS - 36, eout(ramp(ts, T_TOP, T_TOP + 0.6)));
  const P2 = standBase(L, x, x * 1.2, win(ts, T_TOP, T_TOP + 0.6, 0.15));
  P2.lean = lerp(0.6, 0.05, k); P2.d = lerp(0.3, 0.05, k); P2.eyes = 'wide'; P2.mouth = 0.5; P2.headPitch = 0.35 * k;
  const w = sine(ramp(ts, T_WIN, T_WIN + 0.4));
  if (t > T_WIN) { P2.handAlt = [hangOff(C, -1), arcLerp(hangOff(C, 1), [6, 56, 10], w)]; P2.eyes = 'slit'; P2.mouth = 0.35; P2.headPitch = lerp(0.35, -0.15, w); P2.headYaw = -0.7 * w; }
  return { P: P2, R: rig(L, C, P2), x: P2.x, bx, grip: [false, false], pulse: 0 };
}
const crowdX = (t) => egoBX(Math.min(t, E_SHOVE)) - 340;
function crowdPose(j, t, k) {
  const P = basePose({ x: crowdX(t) + 45 * j, C: BULLY, color: '#4A4A55' });
  P.s = 0.72; P.yo = -34 - terH(P.x); P.bar = 'none'; P.headYaw = 0.55; P.lean = 0.06; P.eyes = 'dot'; P.kneeOut = 0.3;
  P.handW = [1, 1]; P.handAlt = [[5, -30, 11], [-5, -30, 11]];
  { const tt = t - (CLODS[j] - 0.62), w = sine(ramp(tt, -0.4, 0)) * (1 - sine(ramp(tt, 0, 0.12))), r = sine(ramp(tt, 0, 0.12)) * (1 - sine(ramp(tt, 0.12, 0.5))); if (w > 0.01 || r > 0.01) { P.handAlt[1] = arcLerp(arcLerp(P.handAlt[1], [-6, 52, 12], w), [30, 12, 26], r); P.eyes = 'angry'; } }
  if (k > 0) { laughMod(P, t, k, j * 1.3); P.handAlt = [arcLerp(P.handAlt[0], [-4, -30, 14], k), arcLerp(P.handAlt[1], [36, -6, 28], k * (j !== 1 ? 1 : 0))]; }
  return P;
}
const crowdLaugh = (t) => win(t, 1.8, 3.4, 0.25); // laughs once
const BGL = { i: 9 };

// ------------------------------------------------------------------ bursts
const BURSTS = [[], [], []];
{
  const g = (x) => FLOOR - terH(x), mud = (i, t0, x, y, n, seed, sp = 380) => { BURSTS[i].push({ t0, x, y: y - 6, n, kind: 'chip', sp, life: 1.0, size: 4.5, seed, g: 1000, c: MUD }); BURSTS[i].push({ t0, x, y: y - 4, n: 12, kind: 'dust', sp: 170, life: 0.9, size: 12, seed: seed + 1, g: 0, up: 30 }); };
  const bxs = [aggBX, egoBX, patBX];
  for (let i = 0; i < 3; i++) { const bx = bxs[i](T_ROCK) + R_B + 250; BURSTS[i].push({ t0: T_ROCK, x: bx, y: g(bx) - 6, n: 26, kind: 'chip', sp: 420, life: 0.9, size: 5, seed: 50 + i, g: 1000, c: '#3A3A44' }); BURSTS[i].push({ t0: T_ROCK, x: bx, y: g(bx) - 4, n: 18, kind: 'dust', sp: 230, life: 1.0, size: 15, seed: 55 + i, g: 0, up: 36 }); }
  for (let k = 0; k < 24; k++) { const tt = 0.3 + 0.5 * k; if (tt > 13.1) break; BURSTS[0].push({ t0: tt, x: aggBX(tt) - R_B - 90, y: g(aggBX(tt) - R_B - 90), n: 6, kind: 'dust', sp: 150, life: 0.6, size: 9, seed: 10 + k, g: 0, up: 20 }); BURSTS[0].push({ t0: tt + 0.2, x: aggBX(tt) - R_B * 0.4, y: g(aggBX(tt)) - 8, n: 7, kind: 'spark', sp: 220, life: 0.4, size: 1.4, seed: 70 + k, c: '#FFC890' }); }
  BURSTS[0].push({ t0: 1.8, x: aggBX(1.8) - R_B * 0.5, y: g(aggBX(1.8)) - 14, n: 36, kind: 'spark', sp: 520, life: 0.5, size: 1.7, seed: 31, c: '#FFE6B0' });
  PUNCH.forEach((tp, n) => { const bx = aggBX(tp), cc = bcen(bx); BURSTS[0].push({ t0: tp, x: cc[0] - R_B + 6, y: cc[1] + 10, n: 20 + 10 * n, kind: 'spark', sp: 460, life: 0.45, size: 1.6, seed: 40 + n, c: '#FFE0A8' }); BURSTS[0].push({ t0: tp, x: A_PUSHX, y: g(A_PUSHX) - 4, n: 6, kind: 'dust', sp: 190, life: 0.7, size: 10, seed: 45 + n, g: 0, up: 28 }); });
  BURSTS[0].push({ t0: A_HIT + 0.1, x: A_PUSHX - 30, y: g(A_PUSHX) - 10, n: 34, kind: 'spark', sp: 520, life: 0.5, size: 1.7, seed: 3, c: '#FFE6B0' });
  mud(0, A_HIT + 0.05, A_PUSHX - 20, g(A_PUSHX), 36, 91, 440);
  for (let k = 0; k < 14; k++) { const tt = 0.4 + 0.65 * k; if (tt > E_SHOVE) break; BURSTS[1].push({ t0: tt, x: egoBX(tt) - R_B - 90, y: g(egoBX(tt) - R_B - 90), n: 5, kind: 'dust', sp: 120, life: 0.6, size: 8, seed: 40 + k, g: 0, up: 16 }); }
  CLODS.forEach((tc, n) => { const h = egoState(tc).R[n === 1 ? 'sc' : 'head']; BURSTS[1].push({ t0: tc, x: h[0], y: h[1], n: 16, kind: 'chip', sp: 300, life: 0.8, size: 3.6, seed: 60 + n, g: 900, c: MUD }); BURSTS[1].push({ t0: tc, x: h[0], y: h[1], n: 7, kind: 'dust', sp: 100, life: 0.7, size: 8, seed: 65 + n, g: 0, up: 18 }); });
  BURSTS[1].push({ t0: E_SHOVE, x: bxOf(28) - R_B - 6, y: g(bxOf(28)) - 70, n: 46, kind: 'spark', sp: 560, life: 0.55, size: 1.8, seed: 5, c: '#FFE6B0' });
  mud(1, E_SHOVE + 0.1, E_PUSHX, g(E_PUSHX), 24, 92, 340);
  for (let k = 0; k < 40; k++) { const tt = 1 + 0.55 * k; if (tt > T_TOP) break; if (tt > T_FALL - 0.2 && tt < T_RISE + 0.6) continue; const bx = patBX(tt); BURSTS[2].push({ t0: tt, x: bx - R_B - 100, y: g(bx - R_B - 100), n: 5, kind: tt > 3 ? 'chip' : 'dust', sp: 140, life: 0.6, size: tt > 3 ? 3.4 : 8, seed: 30 + k, g: tt > 3 ? 900 : 0, up: 16, c: MUD }); }
  mud(2, T_FALL, bxOf(32) - R_B - 70, g(bxOf(32) - R_B - 70), 44, 93, 430); mud(2, T_RISE, bxOf(32) - R_B - 90, g(bxOf(32) - R_B - 90), 20, 94, 260);
  mud(2, T_SLIDE, bxOf(64) - R_B - 100, g(bxOf(64) - R_B - 100), 60, 95, 560); mud(2, T_SLIDE + 0.15, bxOf(64) - R_B - 60, g(bxOf(64) - R_B - 60), 30, 96, 380);
  mud(2, T_WALL, bxOf(72) - R_B - 110, g(bxOf(72) - R_B - 110), 40, 97, 430);
  [27.8, 29.2].forEach((ts, n) => mud(2, ts, patBX(ts) - R_B - 100, g(patBX(ts) - R_B - 100), 24, 98 + n, 380));
  BURSTS[2].push({ t0: T_TOP, x: XS, y: g(XS), n: 40, kind: 'dust', sp: 280, life: 1.4, size: 14, seed: 74, g: 0, up: 40 });
}

// ------------------------------------------------------------------ scene
const pk = (t, a, b) => win(t, a, b, 0.25);
const LANEBX = [aggBX, egoBX, patBX];
const SC = {
  NAME: 'video_1_boulder_epic', DUR: 33.0, GRAIN: true, END_T: 9999, END: [], END_DIM: 0, noStrike: true,
  IMPACTS, TWARP: (i, t) => (i === 2 ? TWARP(t) : t),
  CAPTIONS: [[9.5, 11.1, 'PRIDE FOLDS FIRST.'], [16.5, 18.1, 'RAGE BURNS OUT.'], [20.9, 22.6, 'NO ONE IS COMING.'], [23.7, 25.9, 'PAIN IS TEMPORARY.'], [30.8, 33.0, 'DISCIPLINE NEVER FOLDS.']],
  LAYOUT: { x: 32, y: 260, w: 1016, h: 360, gap: 30, r: 12, hud: true, outer: true },
  RECTS: epicRects,
  LANES: [{ name: 'AGGRESSION', color: RED }, { name: 'EGO', color: GOLD }, { name: 'DISCIPLINE', color: ICE }],
  FS_WIN: [],
  STILLS: { 120: 'b_02_three_lanes.png', 262: 'b_04_clod.png', 560: 'b_09_ego_slam.png', 676: 'b_11_slip.png', 840: 'b_14_punch.png', 962: 'b_16_crush.png', 1100: 'b_18_cu_hands.png', 1255: 'b_21_mudslide.png', 1450: 'b_24_knee.png', 1848: 'b_31_finish.png' },
  progress(i, t) {
    if (i === 0) { const p = pctOf(aggBX(Math.min(t, A_HIT))); return { label: Math.floor(p) + '%', frac: p / 100, fail: ramp(t, A_HIT, A_HIT + 0.3) }; }
    if (i === 1) { const p = egoP(Math.min(t, E_SHOVE)); return { label: Math.floor(p) + '%', frac: p / 100, fail: ramp(t, E_SHOVE, E_SHOVE + 0.3) }; }
    const p = patPct(t);
    return { label: Math.floor(p) + '%', frac: p / 100, flash: t >= T_TOP ? Math.exp(-(t - T_TOP) * 2.5) : 0 };
  },
  cam(i, t) {
    const z0 = epZoom(i, t);
    if (i === 0) { const bx = aggBX(t), x = t < A_HIT ? bx - 40 : A_PUSHX + 20; return [z0 * (1 + 0.3 * pk(t, A_HIT - 0.4, A_HIT + 0.9) + 0.12 * PUNCH.reduce((m, tp) => Math.max(m, pk(t, tp - 0.3, tp + 0.4)), 0)), x + 50, FLOOR - terH(x) - 80, 0.72]; }
    if (i === 1) { const bx = egoBX(Math.min(t, E_SHOVE)), x = bx - 40; return [z0 * (1 + 0.12 * CLODS.reduce((m, tc) => Math.max(m, pk(t, tc - 0.2, tc + 0.5)), 0)), x + 50, FLOOR - terH(x) - 80, 0.72]; }
    if (t >= CU1[0] && t < CU1[1]) { const h = patState(t).R.hand; return [4.3, (h[0][0] + h[1][0]) / 2 - 6, (h[0][1] + h[1][1]) / 2 - 4, 0.5]; }
    if (t >= CU2[0] && t < CU2[1]) { const R2 = patState(t).R, kz = 1 + 0.06 * (t - CU2[0]); return [3.0 * kz, R2.head[0] - 22, (R2.head[1] + R2.kn[1][1]) / 2 - 6, 0.5]; }
    const bx = patBX(Math.min(t, T_TOP)), top = sine(ramp(t, T_TOP - 0.4, T_TOP + 0.8)), cl = Math.max(0.5 * pk(t, T_SLIDE - 0.3, T_SLIDE + 1.4), 0.9 * pk(t, T_TOP - 1.0, T_TOP + 0.3));
    const x = lerp(bx - 60, XS + 100, top);
    return [z0 * (1 + 0.3 * cl - 0.2 * top), x - 10, FLOOR - terH(Math.min(x, XS)) - 84 + 70 * top, 0.68];
  },
  fcam(i, t) { return SC.cam(i, t); },
  shake(i, t) { return 1.4 * RAIN(t) + (i === 0 ? 2 * win(t, 0.3, 13.1, 0.3) : i === 2 ? 2.2 * win(t, T_ROAR, T_TOP, 0.4) : 0); },
  flash(i, t) {
    if (i === 0) return ['#FFFFFF', 0.24 * win(t, A_HIT, A_HIT + 0.14, 0.03)];
    if (i === 2) return [ICE, 0.12 * win(t, T_TOP, T_TOP + 0.5, 0.1)];
    return ['#FFFFFF', 0];
  },
  border: epBorder,
  dim() { return 0; },
  drawWorld(i, t, cam, v) {
    let SR = null;
    const L = LL[i], col = L.color, ter = TER[i];
    const vis = drawBackdrop(cam, v, t, col, 0.8, i * 13 + 2);
    drawDepth(cam, vis, col, t, i * 7 + 1, i === 2 ? 1 : 0.8);
    drawGround(vis, ter.h, col, 0.8, { seed: i + 3 });
    drawMudBed(vis, col, i, ter.h); drawPuddles(vis, col, i * 5, ter.h, XB0); drawScars(SCARS[i], t, ter.h);
    drawMarkers(vis); drawFlag(vis, i === 2 ? ICE : col, t, i === 2 && t > T_TOP);
    if (i === 0) {
      const S = aggState(t); SR = S.R;
      const c = bcen(S.bx);
      drawPool(S.x, FLOOR - terH(S.x), RED, 0.9);
      drawRage(S.R, t, S.mode === 'push' ? 0.85 + 0.15 * (t > PUNCH[0] ? 1 : 0) : 0.35 * (1 - ramp(t, A_HIT, A_HIT + 0.6)), 0.3, 0.3);
      const boulderFront = S.mode === 'fall' && S.bx - S.x < R_B + 24 + 30 && t > A_HIT - 0.05;
      if (!boulderFront) drawBoulder(c, R_B, S.bx / R_B, RED, 0.55, t);
      ctx.save();
      if (S.flat !== 1) { const gy = FLOOR - terH(S.x); ctx.translate(0, gy); ctx.scale(1 + (1 - S.flat) * 0.55, S.flat); ctx.translate(0, -gy); }
      drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x) });
      ctx.restore();
      if (boulderFront) drawBoulder(c, R_B, S.bx / R_B, RED, 0.55, t);
      drawBreath(S.R, t, 1.7, S.mode === 'push' ? 0.5 : 0, 1);
    } else if (i === 1) {
      const S = egoState(t), k = crowdLaugh(t); SR = S.R;
      for (let j = 0; j < 3; j++) { const P = crowdPose(j, t, k), R = rig(BGL, BULLY, P); drawBully(P, R, '#4A4A55', '#3A3A44'); }
      drawPool(S.x, FLOOR - terH(S.x), GOLD, 0.7);
      drawBoulder(bcen(S.bx), R_B, S.bx / R_B, GOLD, 0.5, t);
      drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x) });
      drawBreath(S.R, t, 1.0, 0.4 * (t < E_LEAVE ? 1 : 0), 2);
      CLODS.forEach((tc, n) => { // flying mud clod, then a persistent splat where it landed
        const tl = tc - 0.62;
        if (t >= tl && t < tc) { const u = (t - tl) / 0.62, a = rig(BGL, BULLY, crowdPose(n, tl, 0)).hand[1], b = egoState(tc).R[n === 1 ? 'sc' : 'head'], x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u) - 150 * Math.sin(Math.PI * u) * (1 - 0.3 * u);
          ctx.fillStyle = '#2A1D12'; ctx.beginPath(); ctx.ellipse(x, y, 8, 6.5, u * 9, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = 'rgba(160,120,80,0.5)'; ctx.lineWidth = 1.2; ctx.stroke(); }
        else if (t >= tc && t < E_LEAVE + 4) { const h = S.R[n === 1 ? 'sc' : 'head'], r = 6 + 2.5 * hash(n * 4.1);
          ctx.fillStyle = 'rgba(48,32,20,0.95)'; ctx.beginPath(); ctx.ellipse(h[0] + 3 * (n - 1), h[1] + 2, r * 1.3, r, 0.4 * n, 0, Math.PI * 2); ctx.fill(); ctx.fillRect(h[0] + 3 * (n - 1) - 1.5, h[1] + 2, 3, 6 + 10 * ramp(t, tc, tc + 1.2)); }
      });
    } else {
      const S = patState(t), bx = patBX(t), c = bcen(bx); SR = S.R;
      drawPool(S.x, FLOOR - terH(S.x), ICE, 0.9 + 0.8 * win(t, T_TOP, 33, 0.3));
      const slipS = t > T_WALL && t < T_ROAR ? 0.012 * Math.sin(t * 40) : 0;
      // mudslide wave from behind at 20.5
      const mu = ramp(t, T_SLIDE - 0.15, T_SLIDE + 0.3) * (1 - ramp(t, T_SLIDE + 0.55, T_SLIDE + 1.4));
      if (mu > 0.01) { const bs = bxOf(64), x0 = bs - R_B - 620, x1 = bs - R_B + 60; ctx.fillStyle = rgba(MUD, 0.92 * mu); ctx.beginPath(); ctx.moveTo(x0, FLOOR - terH(x0) + 30);
        for (let x = x0; x <= x1; x += 16) { const w = Math.sin(Math.PI * (x - x0) / (x1 - x0)); ctx.lineTo(x, FLOOR - terH(x) - 74 * mu * Math.pow(w, 0.7) * (0.75 + 0.25 * hash(x * 0.3))); }
        ctx.lineTo(x1, FLOOR - terH(x1) + 30); ctx.closePath(); ctx.fill(); }
      if (t < T_BOOM + 0.1) drawBoulder(c, R_B, bx / R_B + slipS, ICE, 0.5 + 0.4 * win(t, T_ROAR, T_TOP, 0.3), t, 0, smearsAt(t));
      drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x) });
      drawBreath(S.R, t, lerp(1.1, 2.6, ramp(t, 14, T_ROAR)), 0.55 + 0.4 * ramp(t, 3, 8), 3);
      if (t > T_SLIDE) { // glowing trenches carved by his boots
        const bs = bxOf(64) - R_B - 150, a = 0.5 * ramp(t, T_SLIDE, T_SLIDE + 0.35) * (1 - 0.5 * ramp(t, 22, 28));
        ctx.save(); ctx.strokeStyle = rgba(ICE, a); ctx.lineWidth = 3; glow(ICE, 12, 0.8 * a); for (const off of [0, 14]) { ctx.beginPath(); for (let x = bs; x <= bs + 150; x += 10) ctx.lineTo(x, FLOOR - terH(x) + 4 + off * 0.2); ctx.stroke(); } noGlow(); ctx.restore(); }
    }
    if (SR) drawStains(SR, mudK(i, t), bloodK(i, t), t, i);
    drawBursts(BURSTS[i], t);
    drawMotes(vis, t, col, 0.5 + 0.8 * RAIN(t), i * 5 + 1);
  },
  drawScreen(i, t, cam, v) {
    drawRain(v, t, RAIN(t) * (i === 2 ? 1.25 : 0.7));
    if (i === 2) drawRain(v, t * 1.4 + 2, RAIN(t) * 0.8);
    { // a rock tears loose and crashes onto the track ahead of the runner
      const u = (t - (T_ROCK - 0.3)) / 0.3;
      if (u > 0 && u < 1) { const lx = LANEBX[i](T_ROCK) + R_B + 250, [sx, sy] = camXY(cam, lx, FLOOR - terH(lx)), px = sx + 150 * (1 - u), py = lerp(v.y - 40, sy - 12, u * u), r = 20 * Math.sqrt(cam.z);
        ctx.save(); ctx.translate(px, py); ctx.rotate(u * 7); ctx.fillStyle = '#16161C'; ctx.beginPath(); for (let k = 0; k < 7; k++) { const an = k / 7 * 6.283, rr = r * (0.8 + 0.4 * hash(k * 2.7)); ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); } ctx.closePath(); ctx.fill(); ctx.strokeStyle = rgba(LL[i].color, 0.8); ctx.lineWidth = 1.6; ctx.stroke(); ctx.restore(); } }
    if (i === 2) {
      const sp = win(t, 14, T_WALL - 0.4, 0.6);
      if (sp > 0.02) {
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(142,235,255,${0.14 * sp})`; ctx.lineWidth = 2; ctx.beginPath();
        for (let k = 0; k < 16; k++) { const y = v.y + 80 + hash(k * 2.7) * (v.h - 110), x = v.x + v.w - ((hash(k * 5.1) + t * (1.2 + hash(k))) % 1) * (v.w + 300), l = 60 + 140 * hash(k * 9.1); ctx.moveTo(x, y); ctx.lineTo(x + l, y); }
        ctx.stroke(); ctx.restore();
      }
      drawTunnel(v, t, 0.92 * win(t, CU2[0], CU2[1], 0.12), 1.15);
      drawGodRay(v, t, ramp(t, T_TOP - 0.15, T_TOP + 0.7));
    }
  },
  audio() {
    // foley only: stone grinding, breathing, mud, thunder, heartbeat + a sub-bass BAM on every impact. No music, drone, riser or stings.
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    const vac = (s) => s >= T_WALL - 0.05 && s < T_ROAR;
    impactAudio(add, smp);
    // beds: rain in two stretches (cut out in the acoustic vacuum 23.5 -> 26.0)
    for (let s = 0; s < T_WALL; s += 5.7) smp(s, 'rain', 0, 0.6, { dur: Math.min(6, T_WALL - s) });
    for (let s = T_ROAR; s < SC.DUR; s += 5.7) smp(s, 'rain', 0, 0.6, { dur: Math.min(6, SC.DUR - s) });
    // AGGRESSION
    smp(0.2, 'rock_rumble', -0.2, 0.6, { dur: 3 }); for (let s = 0.6; s < 13.1; s += 2.6) smp(s, 'rock_rumble', -0.2, 0.4, { dur: 2.8 });
    for (let s = 0.3; s < 13.1; s += 0.31) add(s, 'step', -0.3, 0.42);
    for (let s = 0.5; s < 15.6; s += 1.7) smp(s, 'panting', -0.3, 0.28, { dur: 1.5 });
    smp(A_SLIP + 0.12, 'rock_rumble', -0.3, 0.9, { dur: 1.6 }); add(A_SLIP + 0.05, 'puff', -0.3, 0.6); smp(A_HIT + 0.1, 'rock_rumble', -0.3, 0.8, { dur: 2 });
    // EGO
    smp(1.9, 'laugh_group', 0.3, 0.35, { dur: 3.2 });
    for (let s = 0.4; s < E_SHOVE; s += 0.8) add(s, 'step', 0.3, 0.3); smp(0.3, 'rock_rumble', 0.3, 0.45, { dur: 3 });
    smp(E_SHOVE + 0.1, 'rock_rumble', 0.3, 0.9, { dur: 2 }); for (let s = E_LEAVE; s < E_LEAVE + 0.9; s += 0.4) add(s, 'step', 0.3, 0.38);
    // DISCIPLINE
    { let n0 = null; for (let s = 0.6; s < T_TOP; s += 1 / 240) { const n = Math.floor((patBX(s) * 1.2 / 18 - Math.PI / 2) / Math.PI); if (n0 !== null && n !== n0 && !vac(s) && !(s > T_FALL - 0.1 && s < T_RISE + 0.6)) add(s, 'step', 0.1, 0.4 + 0.25 * ramp(s, 13, 20)); n0 = n; } }
    for (let s = 0.8; s < T_TOP; s += 3.0) if (!vac(s)) smp(s, 'rock_rumble', 0.1, 0.34, { dur: 3.2 });
    for (let s = 3; s < T_TOP; s += 2.6) if (!vac(s)) smp(s, s > 14 ? 'wheeze' : 'panting', 0.1, 0.22 + 0.25 * ramp(s, 12, 19), { dur: 1.8 });
    smp(T_FALL + 0.3, 'strain', 0.1, 0.7, { dur: 1.2 }); smp(T_RISE - 0.3, 'wheeze', 0.1, 0.6, { dur: 1.4 });
    for (let s = CU1[0]; s < CU1[1]; s += 0.45) smp(s, 'strain', 0.1, 0.35, { dur: 0.5 });
    for (let s = T_WALL; s < T_ROAR; s += 0.85) add(s, 'heart', 0, 1.0); // lub-dub in the acoustic vacuum
    for (let s = T_ROAR; s < T_TOP; s += 0.55) add(s, 'heart', 0, 0.55);
    smp(T_WALL + 0.3, 'wheeze', 0.1, 0.5, { dur: 2 }); smp(T_ROAR, 'strain', 0.1, 0.8, { dur: 1.2 }); smp(T_ROAR + 0.6, 'rock_rumble', 0.1, 0.7, { dur: 2 });
    smp(T_TOP + 0.3, 'wheeze', 0, 0.6, { dur: 1.6 }); add(T_BOOM, 'slam', 0.4, 0.8); smp(T_BOOM, 'rock_crash', 0.4, 0.8, { dur: 1.8 });
    return ev;
  },
};

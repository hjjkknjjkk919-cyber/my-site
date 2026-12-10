/* TRUCK EPIC — "WHO PULLS IT 100 METERS?" (24 s): AGGRESSION yanks until the rope snaps (lane 1 out), EGO fakes it with a toy cart and quits
   (lane 2 out), PATIENCE alone drags the truck through lightning, storm and mud across 100 m. Scene object SC is read by engine.js. */
'use strict';
const EP = { ORD: [1, 0], F1: 9.2, C1: [9.45, 10.05], F2: 16.0, C2: [16.4, 17.0], END: 99, WIN: 30.5 };
const ICE = '#8EEBFF', SLOW = 0.45;
const M = 20, X0 = 100, FIN_X = X0 + 100 * M, SLOPE = 0.13;
const kfv = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], (t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]));
  return keys[keys.length - 1][1];
};
function laughMod(P, t, k, ph) {
  if (k <= 0) return;
  const sh = Math.abs(Math.sin(2 * Math.PI * 4.2 * t + ph));
  P.bob += 2.2 * sh * k; P.lean -= 0.2 * k * (0.55 + 0.45 * sh); P.headPitch -= 0.34 * k;
  P.mouth = Math.max(P.mouth, k * (0.45 + 0.55 * sh));
  if (k > 0.5) P.eyes = 'laugh';
}
const terH = (x) => (x < X0 ? 0 : x < X0 + 120 ? SLOPE * (x - X0) * (x - X0) / 240 : SLOPE * (x - X0 - 60));
const terD = (x) => (x < X0 ? 0 : x < X0 + 120 ? SLOPE * (x - X0) / 120 : SLOPE);
const TER = { h: terH, d: terD };
const LL = [0, 1, 2].map((i) => ({ i, C: [CH_AGG, CH_EGO, CH_PAT][i], x: 0, color: [RED, GOLD, ICE][i] }));

// ------------------------------------------------------------------ timeline (33 s)
const T_WIN = EP.WIN, SNAP = EP.F2;
const surge = (t, per, dur, t0 = 0) => { const u = Math.max(0, t - t0), k = Math.floor(u / per), f = (u - k * per) / per; return t0 + k * per + per * sine(clamp(f / dur, 0, 1)); };
const slipBack = (t, per, amp, t0 = 0) => { const u = Math.max(0, t - t0), f = (u / per) % 1; return -amp * Math.sin(Math.PI * clamp((f - 0.76) / 0.24, 0, 1)); };
const CLODS = [4.2, 5.8, 7.4], T_ROCK = 4.8, BOSS = [13.2, 14.4, 15.3], T_FALL = 11.2, T_RISE = 12.4, T_SLIDE = 20.5;
const T_SLIPP = 23.5, T_CLAW = 26.0; // knees in the mud (slow-mo) and the roar back up
const TWARP = (t) => (t < T_SLIPP ? t : t < T_CLAW ? T_SLIPP + 0.3 * (t - T_SLIPP) : t);
const IMPACTS = [
  [0.0, 1.0, '#BFE8FF', 'thunder'], [1.8, 0.55, RED, 'spark', [0]], [3.0, 1.0, '#CFEFFF', 'thunder'],
  [CLODS[0], 0.55, GOLD, 'mud', [1]], [CLODS[1], 0.55, GOLD, 'mud', [1]], [CLODS[2], 0.55, GOLD, 'mud', [1]], [T_ROCK, 0.7, '#FFFFFF', 'rock'],
  [9.2, 1.0, GOLD, 'slam'], [T_FALL, 0.75, ICE, 'mud', [2]], [T_RISE, 0.55, ICE, 'step', [2]],
  [BOSS[0], 0.6, RED, 'spark', [0]], [BOSS[1], 0.7, RED, 'spark', [0]], [BOSS[2], 0.85, RED, 'spark', [0]],
  [16.0, 1.0, RED, 'rope'], [18.5, 0.95, '#CFEFFF', 'thunder'], [T_SLIDE, 1.0, ICE, 'mudslide'],
  [T_SLIPP, 1.0, ICE, 'knee', [2]], [T_CLAW, 1.0, '#DFF8FF', 'thunder'], [27.8, 0.6, ICE, 'step', [2]], [29.2, 0.65, ICE, 'step', [2]], [30.5, 1.0, '#FFFFFF', 'finish'],
];
// AGGRESSION: violent yanks 0 -> 48 m, then three boss-yanks (13.2 / 14.4 / 15.3) up to 66 m; the frayed hook snaps at 16.0
const AGG_Y = []; for (let ty = 0.4; ty < 12.95; ty += 0.62) AGG_Y.push([ty, 48 * 20 / 21]);
BOSS.forEach((ty) => AGG_Y.push([ty, 6 * 20]));
const AGG_YT = AGG_Y.map((y) => y[0]);
const aggM = (t) => { let x = 0; for (const [ty, dx] of AGG_Y) x += dx * eout(ramp(t, ty, ty + 0.3)); return x; };
const aggYank = (t) => { let k = 0; for (const [ty, dx] of AGG_Y) k = Math.max(k, (dx > 60 ? 1.25 : 1) * win(t, ty - 0.06, ty + 0.42, 0.1)); return Math.min(1.25, k); };
const aggX = (t) => X0 + aggM(Math.min(t, SNAP));
const AGG_XS = aggX(SNAP);
const aggTruck = (t) => (t < SNAP ? X0 + aggM(t - 0.06) - 150 : X0 + aggM(SNAP - 0.06) - 150 - 0.5 * 240 * Math.pow(t - SNAP, 2));
// EGO: pulls the SAME truck 0 -> 28 m, is pelted with mud clods, at 9.2 he slams the rope down; the truck rolls back into the rear stop
const E_SHOVE = EP.F1, E_LEAVE = E_SHOVE + 0.5, E_K = [[0, 0], [1.5, 6], [4.2, 17], [8.0, 27], [E_SHOVE, 28]];
const egoM = (t) => kfv(E_K, lerp(surge(Math.min(t, E_SHOVE), 0.8, 0.62, 0.2), Math.min(t, E_SHOVE), ramp(t, E_SHOVE - 1.5, E_SHOVE - 0.3)));
const egoX = (t) => (t < E_LEAVE ? X0 + egoM(t) * M : X0 + 28 * M - 150 * (t - E_LEAVE));
const egoTruck = (t) => (t < E_SHOVE ? X0 + egoM(t) * M - 150 : X0 + 28 * M - 150 - Math.min(0.5 * 300 * Math.pow(t - E_SHOVE, 2), 28 * M - 60));
const crowdX = (t) => egoX(Math.min(t, E_SHOVE)) - 330;
// DISCIPLINE: 0 -> 100 m; slips at 11.2 (34 m), rises, 54 m at 16.0, mudslide 20.5, knee collapse 23.5, roar 26.0, finish 30.5
const PAT_K = [[0, 0], [3, 8], [6.5, 20], [T_FALL, 34], [T_RISE, 34.5], [16, 54], [17, 56], [T_SLIDE, 66], [21.5, 68], [T_SLIPP, 74], [T_CLAW, 74.5], [27.8, 85], [29.2, 93], [T_WIN, 100], [T_WIN + 0.5, 100.5]];
const patM = (t) => kfv(PAT_K, lerp(surge(t, 0.9, 0.62, 0.6), t, ramp(t, T_WIN - 2.2, T_WIN - 0.6)));
const patX = (t) => X0 + patM(t) * M + slipBack(Math.min(t, T_WIN), 0.9, 3 + 6 * ramp(t, 14, 17), 0.6) * (t < T_WIN && !(t > T_FALL - 0.3 && t < T_RISE + 0.6) ? 1 : 0) - 28 * sine(ramp(t, T_SLIDE, T_SLIDE + 0.25)) * (1 - sine(ramp(t, T_SLIDE + 0.5, T_SLIDE + 1.6)));
const CU1 = [17.5, 19.8], CU2 = [T_SLIPP, T_CLAW]; // macro close-ups of the fists on the wet rope
const patTruck = (t) => (t < T_WIN ? patX(t - 0.05) - 150 : patX(T_WIN - 0.05) - 150 + 30 * (1 - Math.exp(-(t - T_WIN) * 3 * SLOW)));
const RAIN = (t) => clamp(0.5 + 0.28 * sine(ramp(t, 3, 4.2)) + 0.22 * sine(ramp(t, 17, 19)), 0, 1);
const mudK = (i, t) => clamp([0.12 + 0.12 * ramp(t, 4, 14) + 0.55 * ramp(t, SNAP + 0.45, SNAP + 0.9), 0.1 + 0.3 * ramp(t, 3, 8), 0.08 + 0.15 * ramp(t, 3, T_FALL) + 0.45 * ramp(t, T_FALL, T_FALL + 0.5) + 0.2 * ramp(t, T_SLIDE, T_SLIDE + 0.5) + 0.2 * ramp(t, T_SLIPP, T_SLIPP + 0.8)][i], 0, 1);
const bloodK = (i, t) => [0.4 * ramp(t, SNAP + 0.5, SNAP + 1.0), 0, 0.25 * ramp(t, 14, 17.4) + 0.4 * ramp(t, 17.4, 19.6) + 0.35 * ramp(t, T_SLIPP, T_SLIPP + 0.8)][i];
const SCARS = [[], [], []];
{ SCARS[0].push({ x: AGG_XS + 100, len: 150, dir: 1, t0: SNAP + 0.5, seed: 1, n: 3 }, { x: AGG_XS - 20, len: 60, dir: -1, t0: SNAP, seed: 2, n: 2 });
  BOSS.forEach((tb, n) => SCARS[0].push({ x: X0 + aggM(tb + 0.3) - 40, len: 40, dir: -1, t0: tb, seed: 20 + n, n: 2 }));
  SCARS[1].push({ x: X0 + 28 * M - 60, len: 100, dir: -1, t0: E_SHOVE, seed: 3, n: 2 });
  for (let n = 0; n < 40; n++) { const tt = 0.6 + 0.9 * n + 0.82; if (tt > T_WIN) break; SCARS[2].push({ x: patX(tt) - 24, len: 16, dir: -1, t0: tt, seed: 10 + n, n: 2 }); }
  SCARS[2].push({ x: X0 + 34 * M - 20, len: 130, dir: 1, t0: T_FALL, seed: 4, n: 3 }, { x: X0 + 66 * M - 30, len: 150, dir: -1, t0: T_SLIDE, seed: 7, n: 4 }, { x: X0 + 66 * M + 10, len: 110, dir: -1, t0: T_SLIDE + 0.1, seed: 8, n: 4 }, { x: X0 + 74 * M - 20, len: 80, dir: -1, t0: T_SLIPP, seed: 5, n: 3 }); }

// ------------------------------------------------------------------ props
function drawTruck(xf, ter, col, sc, glowA, t) {
  const xc = xf - 145 * sc, by = FLOOR - ter.h(xc), ang = -Math.atan(ter.d(xc));
  ctx.save(); ctx.translate(xc, by); ctx.rotate(ang); ctx.scale(sc, sc);
  ctx.lineJoin = 'round';
  const edge = rgba(mixc(col, '#FFFFFF', 0.2), 0.75 * glowA + 0.1);
  ctx.fillStyle = '#0B0B10'; ctx.fillRect(-150, -36, 296, 14);
  // cargo box
  ctx.fillStyle = '#121219'; ctx.beginPath(); ctx.roundRect(-152, -180, 194, 146, 4); ctx.fill();
  glow(col, 12 * glowA, 0.6); ctx.strokeStyle = edge; ctx.lineWidth = 2.2 / sc; ctx.stroke(); noGlow();
  ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 2 / sc; ctx.beginPath();
  for (let x = -130; x < 40; x += 22) { ctx.moveTo(x, -172); ctx.lineTo(x, -42); }
  ctx.stroke();
  // cab
  ctx.fillStyle = '#17171F'; ctx.beginPath();
  ctx.moveTo(46, -34); ctx.lineTo(46, -150); ctx.lineTo(108, -150); ctx.lineTo(140, -98); ctx.lineTo(148, -92); ctx.lineTo(148, -34); ctx.closePath(); ctx.fill();
  glow(col, 12 * glowA, 0.6); ctx.strokeStyle = edge; ctx.lineWidth = 2.2 / sc; ctx.stroke(); noGlow();
  ctx.fillStyle = 'rgba(120,150,190,0.16)'; ctx.beginPath(); ctx.moveTo(84, -142); ctx.lineTo(106, -142); ctx.lineTo(134, -100); ctx.lineTo(84, -100); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#26262E'; ctx.fillRect(140, -44, 12, 14);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; spr(SPR.gold, 144, -66, 9, 0.6); ctx.restore(); ctx.globalAlpha = 1;
  ctx.strokeStyle = '#8A8A96'; ctx.lineWidth = 3 / sc; ctx.beginPath(); ctx.arc(156, -37, 5, 0, Math.PI * 2); ctx.stroke();
  // wheels
  for (const wx of [-118, -86, 100]) {
    ctx.fillStyle = '#060608'; ctx.beginPath(); ctx.arc(wx, -24, 24, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.lineWidth = 2 / sc; ctx.stroke();
    const ra = xc / (24 * sc);
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.beginPath();
    for (let q = 0; q < 3; q++) { const a = ra + q * Math.PI * 2 / 3; ctx.moveTo(wx, -24); ctx.lineTo(wx + Math.cos(a) * 14, -24 + Math.sin(a) * 14); }
    ctx.stroke(); ctx.fillStyle = '#3A3A44'; ctx.beginPath(); ctx.arc(wx, -24, 5, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
  const c = Math.cos(ang), s = Math.sin(ang), hx = 156 * sc, hy = -37 * sc;
  return [xc + hx * c - hy * s, by + hx * s + hy * c];
}

function drawMarkers(vis, ter, upTo) {
  for (let m = 10; m <= upTo; m += 10) {
    const x = m * M; if (x < vis.x0 - 40 || x > vis.x1 + 40) continue;
    const y = FLOOR - ter.h(x);
    ctx.fillStyle = '#1C1C24'; ctx.fillRect(x - 2, y - 52, 4, 52);
    ctx.fillStyle = m === 50 ? '#2A2A33' : '#16161D'; ctx.beginPath(); ctx.roundRect(x - 22, y - 74, 44, 24, 4); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 1.2; ctx.stroke();
    txt(m + 'm', x, y - 62, '700 14px Outfit', 'rgba(255,255,255,0.55)');
  }
}

function drawPhone(h, ang, lit) {
  ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(ang);
  ctx.fillStyle = '#0D0D12'; ctx.beginPath(); ctx.roundRect(-4, -9, 8, 16, 2); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 1; ctx.stroke();
  if (lit) { ctx.fillStyle = 'rgba(190,220,255,0.55)'; ctx.fillRect(-3, -8, 6, 13); }
  ctx.restore();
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

// rope through a list of points; `sag` droops the middle (slack/tension oscillation); optional frayed spot with sparks
function drawRope(a, b, w, sag, fray, fu, t) {
  const m = [lerp(a[0], b[0], 0.5), lerp(a[1], b[1], 0.5) + sag], pts = [a, m, b];
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const path = () => { ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.quadraticCurveTo(m[0], m[1] + sag * 0.6, b[0], b[1]); };
  ctx.strokeStyle = '#2A2418'; ctx.lineWidth = w + 2; path(); ctx.stroke();
  ctx.strokeStyle = '#C9B48A'; ctx.lineWidth = w; path(); ctx.stroke();
  ctx.strokeStyle = 'rgba(80,64,40,0.7)'; ctx.lineWidth = 1; ctx.setLineDash([3, 4]); path(); ctx.stroke(); ctx.setLineDash([]);
  if (fray > 0) {
    const p = [lerp(a[0], b[0], fu), lerp(a[1], b[1], fu) + sag * (1 - Math.pow(2 * fu - 1, 2)) * 0.8], n = Math.round(4 + 14 * fray);
    ctx.strokeStyle = '#E2CFA4'; ctx.lineWidth = 1.1;
    for (let j = 0; j < n; j++) {
      const an = hash(j * 3.1) * Math.PI * 2 + 0.3 * Math.sin(t * 20 + j), l = (4 + 10 * hash(j * 1.7)) * fray;
      ctx.beginPath(); ctx.moveTo(p[0] + (hash(j) - 0.5) * 8, p[1]); ctx.lineTo(p[0] + Math.cos(an) * l, p[1] + Math.sin(an) * l); ctx.stroke();
    }
  }
}
function ropeBlood(a, b, sag, k, t) { if (k <= 0.02) return; const m = [lerp(a[0], b[0], 0.5), lerp(a[1], b[1], 0.5) + sag];
  ctx.save(); ctx.lineCap = 'round'; for (let j = 0; j < 7; j++) { const u = 0.62 + 0.38 * hash(j * 3.3) , w = 1 - u, x = w * w * a[0] + 2 * w * u * m[0] + u * u * b[0], y = w * w * a[1] + 2 * w * u * m[1] + u * u * b[1]; if (hash(j * 1.9) > k + 0.2) continue; ctx.strokeStyle = rgba('#8C0B12', 0.85); ctx.lineWidth = 3.4 + 1.6 * hash(j); ctx.beginPath(); ctx.moveTo(x - 4, y); ctx.lineTo(x + 3 + 5 * hash(j * 7), y + 0.6); ctx.stroke(); }
  ctx.restore(); }
function drawHarness(R, col) { // chest strap from the front shoulder to the far hip, buckle on the sternum
  const a = R.sh[1], b = R.hp[0]; ctx.save(); ctx.lineCap = 'round'; ctx.strokeStyle = '#0F0F14'; ctx.lineWidth = 6.5; ctx.beginPath(); ctx.moveTo(a[0], a[1] - 4); ctx.lineTo(b[0], b[1] - 2); ctx.stroke();
  ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.3), 0.55); ctx.lineWidth = 1.2; ctx.stroke(); ctx.fillStyle = '#8A8A96'; ctx.fillRect(lerp(a[0], b[0], 0.35) - 2.5, lerp(a[1], b[1], 0.35) - 5, 5, 5); ctx.restore(); }
// finish gate at 100 m: a glowing pole, a checkered banner hung from a crossbar, and the 100m sign; the tape snaps when the winner crosses
function drawFinish(ter, t, broken, col) {
  const x = FIN_X, y = FLOOR - ter.h(x);
  ctx.fillStyle = '#20202A'; ctx.fillRect(x - 3, y - 250, 6, 250);
  glow(col, 12, 0.7); ctx.strokeStyle = rgba(col, 0.8); ctx.lineWidth = 1.6; ctx.strokeRect(x - 3, y - 250, 6, 250); noGlow();
  ctx.fillStyle = '#101016'; ctx.fillRect(x - 3, y - 252, 120, 5);
  const bx = x + 3, by = y - 247, bw = 110, bh = 40, q = 10, wv = 2.2 * Math.sin(t * 5);
  for (let c = 0; c < bw / q; c++) for (let r = 0; r < bh / q; r++) { ctx.fillStyle = (c + r) % 2 ? 'rgba(255,255,255,0.92)' : 'rgba(18,18,24,0.96)'; ctx.fillRect(bx + c * q, by + r * q + wv * Math.sin(c * 0.7 + t * 6) * 0.35, q, q); }
  glow(col, 14, 0.9); ctx.strokeStyle = rgba(col, 0.9); ctx.lineWidth = 2; ctx.strokeRect(bx, by, bw, bh); noGlow();
  glow(col, 14, 0.8); txt('100m', x + 58, y - 282, '700 30px Outfit', rgba(col, 1), '3px'); noGlow();
  if (broken < 0) { glow(col, 12, 0.9); ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.5), 1); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x + 10, y - 2); ctx.lineTo(x + 10, y - 120); ctx.stroke(); noGlow(); }
  else {
    const u = eout(clamp(broken / 0.8, 0, 1));
    ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.5), 1 - 0.5 * u); ctx.lineWidth = 3; ctx.beginPath();
    ctx.moveTo(x + 10, y - 120); ctx.quadraticCurveTo(x + 10 + 40 * u, y - 120 + 30 * u, x + 10 + 70 * u, y - 120 + 110 * u); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x + 10, y - 2); ctx.quadraticCurveTo(x + 10 + 30 * u, y - 40, x + 10 + 60 * u, y - 4); ctx.stroke();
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
// ------------------------------------------------------------------ poses
const HOLD = [[-3, -6, 40], [3, -2, 40]];
function pullBase(L, x, dist, ws) {
  const C = L.C, P = basePose(L);
  P.yaw = SIDE; P.x = x; P.yo = -terH(x); P.bar = 'none'; P.kneeOut = 0.35; P.handW = [1, 1];
  walkLegs(P, C, dist, ws); slopeFeet(P, C, terD(x));
  P.handAlt = HOLD.map((v) => v.slice());
  return P;
}
function aggState(t) {
  const L = LL[0], C = L.C, x = t < SNAP ? aggX(t) : AGG_XS + 70 * eout(ramp(t, SNAP, SNAP + 0.55));
  const yk = aggYank(t), P = pullBase(L, x, aggM(Math.min(t, SNAP)) + (t > SNAP ? 70 * ramp(t, SNAP, SNAP + 0.55) : 0), 1);
  P.lean = 0.22 + 0.26 * yk; P.d = 0.22 + 0.16 * yk; P.mouth = 0.22 + 0.75 * yk; P.eyes = yk > 0.45 ? 'scream' : 'angry';
  P.headPitch = -0.05 - 0.2 * yk; P.shrug = 1.5 + 2 * yk; P.roll = 0.03 * noise(t * 7);
  P.handAlt = [[-3, -6 - 3 * yk, 40 - 3 * yk], [3, -2 - 3 * yk, 40 - 3 * yk]];
  let grip = [true, true], rot = 0;
  if (t >= SNAP) { // rope snaps: lunges forward, arms fly out, dives face-first into the dirt
    grip = [false, false];
    P.lean = 0.3; P.d = 0.15; P.eyes = 'wide'; P.mouth = 0.9;
    const fly = sine(ramp(t, SNAP, SNAP + 0.2));
    P.handAlt = [arcLerp(HOLD[0], [-10, -20, 50], fly), arcLerp(HOLD[1], [10, -16, 50], fly)];
    rot = fallPose(P, C, t - SNAP - 0.1, 0.45, false, Math.PI / 2 - Math.atan(SLOPE), 0.3);
    if (t > SNAP + 0.6) { P.eyes = 'sad'; P.mouth = 0.15; }
  }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, yk, grip };
}
function egoState(t) {
  const L = LL[1], C = L.C, x = egoX(t);
  const pulling = t < E_SHOVE + 0.15, moving = pulling ? win(t, 0.4, E_SHOVE - 0.2, 0.4) : 0;
  const P = pullBase(L, x, x, t < E_LEAVE ? moving : 0);
  P.d = 0.1; P.lean = 0.12; P.eyes = 'slit'; P.mouth = 0.1; P.blink = blinkAt(t, 3.3, 0.5);
  P.handAlt = [[-4, -44, -18], [4, -38, 26]]; // idle hands; the free hand holds the rope string
  const lk = win(t, 1.6, 3.4, 0.3); P.headYaw = -0.75 * lk; if (lk > 0.5) { P.eyes = 'laugh'; P.mouth = 0.35; } P.shrug = 1 + 1.2 * lk;
  P.handAlt = [[-3, -6, 40], [3, -2, 40]];
  const fl = CLODS.reduce((m, c) => Math.max(m, t >= c && t < c + 0.5 ? Math.exp(-(t - c) * 7) : 0), 0);
  P.lean -= 0.35 * fl; P.headPitch -= 0.35 * fl; P.shrug += 2 * fl; if (fl > 0.3) { P.eyes = 'wide'; P.mouth = 0.7; }
  const sl = sine(ramp(t, CLODS[2] + 0.4, E_SHOVE - 0.4)); P.lean = lerp(P.lean, 0.26, sl); P.headPitch += 0.4 * sl; if (t > CLODS[2] + 0.7 && fl < 0.3) { P.eyes = 'angry'; P.mouth = 0.2; }
  let rot = 0;
  if (t >= E_SHOVE - 0.1) { // slams the rope down, stares, turns his back
    const k = sine(ramp(t, E_SHOVE - 0.1, E_SHOVE + 0.15));
    P.handAlt = [arcLerp([-3, -6, 40], [-14, -40, 14], k), arcLerp([3, -2, 40], [14, -34, 14], k)];
    P.eyes = 'angry'; P.mouth = 0.6; P.lean = lerp(P.lean, 0.14, k); P.headPitch = 0.2 * k;
    if (t >= E_LEAVE - 0.3) {
      const ws = sine(ramp(t, E_LEAVE, E_LEAVE + 0.3)), th = sine(ramp(t, E_SHOVE + 0.15, E_SHOVE + 0.5));
      P.yaw = lerp(SIDE, -SIDE, th); P.eyes = 'angry'; P.mouth = 0.4; P.headPitch = 0.3;
      walkLegs(P, C, 150 * Math.max(0, t - E_LEAVE), ws); slopeFeet(P, C, -terD(x));
      P.handAlt = [vadd(hangOff(C, -1), [0, 0, P.swing[0]]), vadd(hangOff(C, 1), [0, 0, P.swing[1]])];
    }
  }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x };
}
function patState(t) {
  const L = LL[2], C = L.C, x = patX(t), v = (patX(t + 0.05) - patX(t - 0.05)) / 0.1;
  const ws = clamp(v / 26, 0, 1), P = pullBase(L, x, x, ws), th = x / 18, pulse = 0.5 + 0.5 * Math.cos(2 * th); // one pulse per stride
  P.lean = 0.42 + 0.09 * pulse * ws; P.d = 0.2 + 0.06 * (1 - pulse) * ws; P.eyes = 'flat'; P.mouth = 0.12; P.blink = blinkAt(t, 3.6, 1.3);
  P.shrug = 1.2 + 1.8 * pulse * ws + 0.4 * Math.sin(t * 5); P.roll = 0.025 * Math.sin(2 * th) * ws;
  // arms haul the rope in time with the stride: elbows flex and the hands pump
  P.handAlt = [[-3, -6 + 4 * pulse * ws, 40 + 5 * (1 - pulse) * ws], [3, -2 + 4 * (1 - pulse) * ws, 40 + 5 * pulse * ws]];
  if (t >= T_FALL - 0.05 && t < T_RISE + 0.6) { // slips flat into the mud and rises on trembling arms
    P.walk = false; P.walkW = 0; P.eyes = 'slit'; P.mouth = 0.45;
    const r0 = fall(P, C, t, T_FALL, 0.45, false, P.x, T_RISE - 0.5, T_RISE + 0.4); P.rot = r0; P.pivot = 'feet';
    return { P, R: rig(L, C, P), x, grip: [false, false], pulse: 0 };
  }
  let grip = [true, true], rot = 0;
  const sl = win(t, T_SLIPP - 0.25, T_CLAW + 0.5, 0.25);
  if (sl > 0) { // foot slides out on the mud, drops to one knee, trembles, claws back up
    const k = sine(ramp(t, T_SLIPP - 0.2, T_SLIPP + 0.25)), up = sine(ramp(t, T_CLAW, T_CLAW + 0.6)), tr = Math.sin(t * 42) * (1 - up) * k;
    P.d = lerp(P.d, 1, k * (1 - up)); P.lean = lerp(P.lean, 0.78, k * (1 - up)); P.eyes = 'slit'; P.mouth = lerp(0.12, 0.3, k * (1 - up));
    P.walk = false; P.walkW = 0;
    P.feet = [[-6, 5, -28 + 1.4 * tr], [6, 5, 10 - 1.4 * tr]]; slopeFeet(P, C, terD(x));
    P.handAlt = [arcLerp(P.handAlt[0], [-3, -22, 38], k * (1 - up)), arcLerp(P.handAlt[1], [3, -16, 38], k * (1 - up))];
    P.shrug += 2.2 * Math.abs(Math.sin(t * 7)) * k * (1 - up); P.roll += 0.04 * tr;
    if (t > T_CLAW + 0.2) { P.eyes = 'angry'; P.mouth = 0.6; P.d = lerp(P.d, 0.3, up); }
  }
  { const trm = ramp(t, 16.0, 17.4) * (t > T_CLAW ? 0.4 : 1) * (t > T_WIN ? 0 : 1); P.roll += 0.016 * Math.sin(t * 53) * trm; P.shrug += 0.9 * Math.abs(Math.sin(t * 39)) * trm; }
  if (t > T_WIN) { // lets go, fist up
    const ts = T_WIN + (t - T_WIN) * SLOW, k = sine(ramp(ts, T_WIN + 0.1, T_WIN + 0.5));
    grip = [k < 0.5, k < 0.5];
    P.handAlt = [arcLerp(HOLD[0], hangOff(C, -1), k), arcLerp(HOLD[1], [6, 56, 10], k)];
    P.lean = lerp(P.lean, -0.05, k); P.d = lerp(P.d, 0, k); P.mouth = lerp(P.mouth, 0.35, k); P.eyes = k > 0.5 ? 'slit' : P.eyes;
    P.headYaw = -0.7 * k; P.headPitch = -0.15 * k;
  }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, grip, pulse: pulse * ws };
}
function crowdPose(j, t, k) {
  const P = basePose({ x: crowdX(t) + 45 * j, C: BULLY, color: '#4A4A55' });
  P.s = 0.72; P.yo = -34 - terH(P.x); P.bar = 'none'; P.headYaw = 0.55; P.lean = 0.06; P.eyes = 'dot'; P.kneeOut = 0.3;
  P.handW = [1, 1]; P.handAlt = [[5, -30, 11], [-5, -30, 11]];
  { const tt = t - (CLODS[j] - 0.62), w = sine(ramp(tt, -0.4, 0)) * (1 - sine(ramp(tt, 0, 0.12))), r = sine(ramp(tt, 0, 0.12)) * (1 - sine(ramp(tt, 0.12, 0.5))); if (w > 0.01 || r > 0.01) { P.handAlt[1] = arcLerp(arcLerp(P.handAlt[1], [-6, 52, 12], w), [30, 12, 26], r); P.eyes = 'angry'; } }
  if (k > 0) { laughMod(P, t, k, j * 1.3); P.handAlt = [arcLerp(P.handAlt[0], [-4, -30, 14], k), arcLerp(P.handAlt[1], [36, -6, 28], k * (j !== 1 ? 1 : 0))]; }
  return P;
}
const crowdLaugh = (t) => win(t, 1.8, 3.4, 0.25); // laughs once
const BGL_T = { i: 9 };

// ------------------------------------------------------------------ bursts
const BURSTS = [[], [], []];
{
  const g = (x) => FLOOR - terH(x), mud = (i, t0, x, y, n, seed, sp = 380) => { BURSTS[i].push({ t0, x, y: y - 6, n, kind: 'chip', sp, life: 1.0, size: 4.5, seed, g: 1000, c: MUD }); BURSTS[i].push({ t0, x, y: y - 4, n: 12, kind: 'dust', sp: 170, life: 0.9, size: 12, seed: seed + 1, g: 0, up: 30 }); };
  const xs = [aggX, egoX, patX];
  for (let i = 0; i < 3; i++) { const lx = xs[i](T_ROCK) + 260; BURSTS[i].push({ t0: T_ROCK, x: lx, y: g(lx) - 6, n: 26, kind: 'chip', sp: 420, life: 0.9, size: 5, seed: 50 + i, g: 1000, c: '#3A3A44' }); BURSTS[i].push({ t0: T_ROCK, x: lx, y: g(lx) - 4, n: 18, kind: 'dust', sp: 230, life: 1.0, size: 15, seed: 55 + i, g: 0, up: 36 }); }
  AGG_Y.forEach(([ty], k) => BURSTS[0].push({ t0: ty + 0.05, x: X0 + aggM(ty + 0.3) - 150 - 120, y: g(X0 + aggM(ty + 0.3) - 270), n: 8, kind: 'dust', sp: 140, life: 0.7, size: 10, seed: 10 + k, g: 0, up: 30 }));
  BURSTS[0].push({ t0: 1.8, x: X0 + aggM(1.8) - 90, y: g(X0 + aggM(1.8)) - 120, n: 36, kind: 'spark', sp: 520, life: 0.5, size: 1.7, seed: 31, c: '#FFE6B0' });
  BOSS.forEach((tb, n) => BURSTS[0].push({ t0: tb, x: X0 + aggM(tb + 0.1) - 130, y: g(X0 + aggM(tb)) - 130, n: 22 + 10 * n, kind: 'spark', sp: 480, life: 0.45, size: 1.6, seed: 40 + n, c: '#FFE0A8' }));
  BURSTS[0].push({ t0: SNAP, x: AGG_XS - 60, y: g(AGG_XS) - 150, n: 44, kind: 'spark', sp: 600, life: 0.55, size: 1.8, seed: 3, c: '#FFE6B0' });
  BURSTS[0].push({ t0: SNAP + 0.5, x: AGG_XS + 120, y: g(AGG_XS + 120) - 6, n: 34, kind: 'chip', sp: 420, life: 1.0, size: 4.5, seed: 81, g: 1000, c: MUD });
  BURSTS[0].push({ t0: SNAP + 0.5, x: AGG_XS + 120, y: g(AGG_XS + 120), n: 24, kind: 'dust', sp: 260, life: 1.0, size: 13, seed: 4, g: 0, up: 40 });
  for (let k = 0; k < 14; k++) { const tt = 0.4 + 0.65 * k; if (tt > E_SHOVE) break; BURSTS[1].push({ t0: tt, x: egoX(tt) - 40, y: g(egoX(tt)) - 4, n: 5, kind: 'dust', sp: 120, life: 0.6, size: 8, seed: 40 + k, g: 0, up: 16 }); }
  CLODS.forEach((tc, n) => { const h = egoState(tc).R[n === 1 ? 'sc' : 'head']; BURSTS[1].push({ t0: tc, x: h[0], y: h[1], n: 16, kind: 'chip', sp: 300, life: 0.8, size: 3.6, seed: 60 + n, g: 900, c: MUD }); BURSTS[1].push({ t0: tc, x: h[0], y: h[1], n: 7, kind: 'dust', sp: 100, life: 0.7, size: 8, seed: 65 + n, g: 0, up: 18 }); });
  BURSTS[1].push({ t0: E_SHOVE, x: X0 + 28 * M - 20, y: g(X0 + 28 * M) - 10, n: 24, kind: 'chip', sp: 340, life: 0.8, size: 4, seed: 8, g: 900, c: MUD });
  BURSTS[1].push({ t0: E_SHOVE + 1.75, x: X0 + 60, y: g(X0 + 60) - 40, n: 46, kind: 'spark', sp: 560, life: 0.55, size: 1.8, seed: 5, c: '#FFE6B0' }); // the truck hits the rear stop
  for (let k = 0; k < 40; k++) { const tt = 1 + 0.55 * k; if (tt > T_WIN) break; if ((tt > T_FALL - 0.2 && tt < T_RISE + 0.6) || (tt > T_SLIPP - 0.2 && tt < T_CLAW)) continue; BURSTS[2].push({ t0: tt, x: patX(tt) - 20, y: g(patX(tt)) - 4, n: 8, kind: tt > 3 ? 'chip' : 'dust', sp: 200, life: 0.7, size: tt > 3 ? 3.4 : 8, seed: 100 + k, g: tt > 3 ? 900 : 0, up: 16, c: MUD }); }
  mud(2, T_FALL, X0 + 34 * M - 20, g(X0 + 34 * M - 20), 44, 93, 430); mud(2, T_RISE, X0 + 34.5 * M - 30, g(X0 + 34.5 * M - 30), 20, 94, 260);
  mud(2, T_SLIDE, X0 + 66 * M - 40, g(X0 + 66 * M - 40), 60, 95, 560); mud(2, T_SLIDE + 0.15, X0 + 66 * M, g(X0 + 66 * M), 30, 96, 380);
  mud(2, T_SLIPP, X0 + 74 * M - 20, g(X0 + 74 * M - 20), 40, 97, 430);
  [27.8, 29.2].forEach((ts, n) => mud(2, ts, patX(ts) - 20, g(patX(ts) - 20), 24, 98 + n, 380));
  BURSTS[2].push({ t0: T_WIN, x: FIN_X, y: g(FIN_X), n: 40, kind: 'dust', sp: 280, life: 1.4, size: 14, seed: 74, g: 0, up: 40 });
}

// ------------------------------------------------------------------ scene
const punchK = (t, a, b) => win(t, a, b, 0.25);
const LANEX = [aggX, egoX, patX];
const SC = {
  NAME: 'video_2_truck_epic', DUR: 33.0, GRAIN: true, END_T: 9999, END: [], END_DIM: 0, noStrike: true,
  IMPACTS, TWARP: (i, t) => (i === 2 ? TWARP(t) : t),
  CAPTIONS: [[9.5, 11.1, 'PRIDE FOLDS FIRST.'], [16.5, 18.1, 'RAGE BURNS OUT.'], [20.9, 22.6, 'NO ONE IS COMING.'], [23.7, 25.9, 'PAIN IS TEMPORARY.'], [30.8, 33.0, 'BUILT IN THE DARK.']],
  LAYOUT: { x: 32, y: 260, w: 1016, h: 360, gap: 30, r: 12, hud: true, outer: true },
  RECTS: epicRects,
  LANES: [{ name: 'AGGRESSION', color: RED }, { name: 'EGO', color: GOLD }, { name: 'DISCIPLINE', color: ICE }],
  FS_WIN: [],
  STILLS: { 120: 't_02_three_lanes.png', 262: 't_04_clod.png', 560: 't_09_ego_slam.png', 676: 't_11_slip.png', 840: 't_14_boss_yank.png', 962: 't_16_snap.png', 1100: 't_18_cu_hands.png', 1255: 't_21_mudslide.png', 1450: 't_24_cu_knee.png', 1848: 't_31_finish.png' },
  progress(i, t) {
    if (i === 0) { const m = (t < SNAP ? aggM(t) : aggM(SNAP)) / M; return { label: Math.floor(m) + 'm', frac: m / 100, fail: ramp(t, SNAP + 0.05, SNAP + 0.3) }; }
    if (i === 1) { const m = egoM(Math.min(t, E_SHOVE)); return { label: Math.floor(m) + 'm', frac: m / 100, fail: ramp(t, E_SHOVE, E_SHOVE + 0.3) }; }
    const m = Math.min(100, patM(t));
    return { label: Math.floor(m) + 'm', frac: m / 100, flash: t >= T_WIN ? Math.exp(-(t - T_WIN) * 2.5) : 0 };
  },
  cam(i, t) {
    const z0 = epZoom(i, t);
    if (i === 0) { const x = t < SNAP ? aggX(t) : AGG_XS + 30; return [z0 * (1 + 0.3 * punchK(t, SNAP - 0.3, SNAP + 0.9) + 0.06 * aggYank(t)), x + 40, FLOOR - terH(x) - 70, 0.72]; }
    if (i === 1) { const x = egoX(Math.min(t, E_SHOVE + 0.6)); return [z0 * (1 + 0.12 * CLODS.reduce((m, tc) => Math.max(m, punchK(t, tc - 0.2, tc + 0.5)), 0)), x + 20, FLOOR - terH(x) - 70, 0.72]; }
    if ((t >= CU1[0] && t < CU1[1]) || (t >= CU2[0] && t < CU2[1])) { const h = patState(t).R.hand, kz = t >= CU2[0] ? 1 + 0.06 * (t - CU2[0]) : 1; return [(t >= CU2[0] ? 3.8 : 4.3) * kz, (h[0][0] + h[1][0]) / 2 + 6, (h[0][1] + h[1][1]) / 2, 0.5]; }
    const x = patX(t), fin = sine(ramp(t, T_WIN - 0.2, T_WIN + 0.6));
    const cl = Math.max(0.5 * punchK(t, T_SLIDE - 0.3, T_SLIDE + 1.4), 0.9 * punchK(t, T_WIN - 1.0, T_WIN + 0.6));
    return [z0 * (1 + 0.3 * cl), lerp(x + 36, FIN_X + 10, fin), FLOOR - terH(x) - 72 - 22 * fin, 0.68];
  },
  fcam(i, t) { return SC.cam(i, t); },
  shake(i, t) { return 1.4 * RAIN(t) + (i === 0 ? 2.2 * aggYank(t) : i === 2 ? 2.2 * win(t, T_CLAW, T_WIN, 0.4) : 0); },
  flash(i, t) {
    if (i === 0) return ['#FFFFFF', Math.max(0.22 * win(t, SNAP, SNAP + 0.16, 0.04), 0)];
    if (i === 2) return [ICE, 0.1 * win(t, T_WIN, T_WIN + 0.5, 0.1)];
    return ['#FFFFFF', 0];
  },
  border: epBorder,
  dim() { return 0; },
  drawWorld(i, t, cam, v) {
    let SR = null;
    const L = LL[i], col = L.color;
    const vis = drawBackdrop(cam, v, t, col, 0.8, i * 13 + 1);
    drawDepth(cam, vis, col, t, i * 7 + 1, i === 2 ? 1 : 0.8);
    drawGround(vis, terH, col, 0.8, { seed: i });
    drawMudBed(vis, col, i, terH); drawPuddles(vis, col, i * 5, terH, X0); drawScars(SCARS[i], t, terH);
    drawMarkers(vis, TER, 90);
    drawFinish(TER, t, i === 2 && t > T_WIN ? t - T_WIN : -1, i === 2 ? ICE : rgba(col, 1));
    if (i === 0) {
      const S = aggState(t), xf = aggTruck(t); SR = S.R;
      drawPool(S.x, FLOOR - terH(S.x), RED, 0.9);
      drawRage(S.R, t, clamp(0.5 + 0.5 * aggYank(t), 0, 1) * (1 - 0.8 * ramp(t, SNAP, SNAP + 0.9)), 0.3, 0.6 * aggYank(t));
      const hook = drawTruck(xf, TER, RED, 1, 0.5, t), sh = [S.R.sh[1][0], S.R.sh[1][1] - 6];
      if (t < SNAP) {
        drawRope(hook, sh, 3.4, 4 * Math.sin(t * 23) * ramp(t, 1, 6), ramp(t, 2, SNAP), 0.45, t);
        drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x), held: () => drawRope(sh, S.R.hand[1], 3.4, 0, 0, 0, t) });
        drawHarness(S.R, RED); drawBreath(S.R, t, 1.8, 0.45, 1);
      } else {
        const a = t - SNAP, fall = eout(clamp(a / 0.5, 0, 1)), g = [hook[0] + 40, FLOOR - terH(hook[0] + 40)];
        drawRope(hook, [lerp(hook[0] + 60, g[0], fall), lerp(hook[1] - 30, g[1] - 2, fall)], 3.2, 0, 0, 0, t);
        drawFigure(S.P, S.R, { shadowY: FLOOR - terH(S.x) });
        if (a < 1.2) { const tip = [S.R.hand[1][0] - 60 + 110 * eout(clamp(a / 0.35, 0, 1)), S.R.hand[1][1] - 30 + 56 * eout(clamp(a / 0.6, 0, 1))]; drawRope(S.R.hand[1], tip, 3.2, 8 * Math.sin(a * 30) * (1 - a), 0, 0, t); }
      }
    } else if (i === 1) {
      const S = egoState(t), k = crowdLaugh(t), xf = egoTruck(t); SR = S.R;
      for (let j = 0; j < 3; j++) { const P = crowdPose(j, t, k), R = rig(BGL_T, BULLY, P); drawBully(P, R, '#4A4A55', '#3A3A44'); }
      drawPool(S.x, FLOOR - terH(S.x), GOLD, 0.7);
      const hook = drawTruck(xf, TER, GOLD, 1, 0.5, t);
      const sh = [S.R.sh[1][0], S.R.sh[1][1] - 6];
      if (t < E_SHOVE + 0.2) { drawRope(hook, sh, 3.4, 3 + 5 * (t > E_SHOVE - 0.2 ? 1 : 0), 0, 0, t); drawFigure(S.P, S.R, { grip: [true, true], shadowY: FLOOR - terH(S.x), held: () => drawRope(sh, S.R.hand[1], 3.4, 0, 0, 0, t) }); drawHarness(S.R, GOLD); }
      else { const gd = [S.x + 10, FLOOR - terH(S.x + 10)]; drawRope(hook, gd, 3.2, 6, 0, 0, t); drawFigure(S.P, S.R, { shadowY: FLOOR - terH(S.x) }); }
      drawBreath(S.R, t, 1.0, 0.4 * (t < E_LEAVE ? 1 : 0), 2);
      CLODS.forEach((tc, n) => {
        const tl = tc - 0.62;
        if (t >= tl && t < tc) { const u = (t - tl) / 0.62, a = rig(BGL_T, BULLY, crowdPose(n, tl, 0)).hand[1], b = egoState(tc).R[n === 1 ? 'sc' : 'head'], x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u) - 150 * Math.sin(Math.PI * u) * (1 - 0.3 * u);
          ctx.fillStyle = '#2A1D12'; ctx.beginPath(); ctx.ellipse(x, y, 8, 6.5, u * 9, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = 'rgba(160,120,80,0.5)'; ctx.lineWidth = 1.2; ctx.stroke(); }
        else if (t >= tc && t < E_LEAVE + 4) { const h = S.R[n === 1 ? 'sc' : 'head'], r = 6 + 2.5 * hash(n * 4.1);
          ctx.fillStyle = 'rgba(48,32,20,0.95)'; ctx.beginPath(); ctx.ellipse(h[0] + 3 * (n - 1), h[1] + 2, r * 1.3, r, 0.4 * n, 0, Math.PI * 2); ctx.fill(); ctx.fillRect(h[0] + 3 * (n - 1) - 1.5, h[1] + 2, 3, 6 + 10 * ramp(t, tc, tc + 1.2)); }
      });
    } else {
      const S = patState(t), xf = patTruck(t); SR = S.R;
      drawPool(S.x, FLOOR - terH(S.x), ICE, 0.9 + 0.8 * win(t, T_WIN, 33, 0.3));
      const mu = ramp(t, T_SLIDE - 0.15, T_SLIDE + 0.3) * (1 - ramp(t, T_SLIDE + 0.55, T_SLIDE + 1.4));
      const hook = drawTruck(xf, TER, ICE, 1, 0.5 + 0.5 * win(t, T_WIN, 33, 0.3), t), sh = [S.R.sh[1][0], S.R.sh[1][1] - 6];
      if (mu > 0.01) { const bs = X0 + 66 * M, x0 = bs - 640, x1 = bs + 40; ctx.fillStyle = rgba(MUD, 0.92 * mu); ctx.beginPath(); ctx.moveTo(x0, FLOOR - terH(x0) + 30);
        for (let x = x0; x <= x1; x += 16) { const w = Math.sin(Math.PI * (x - x0) / (x1 - x0)); ctx.lineTo(x, FLOOR - terH(x) - 74 * mu * Math.pow(w, 0.7) * (0.75 + 0.25 * hash(x * 0.3))); }
        ctx.lineTo(x1, FLOOR - terH(x1) + 30); ctx.closePath(); ctx.fill(); }
      if (t < T_WIN + 0.3) {
        const sag = 7 * (1 - S.pulse) + 2 + (t > T_SLIPP - 0.1 && t < T_CLAW ? 6 : 0), hs = S.R.hand, tail = [hs[0][0] + 34, hs[0][1] + 7], bk = Math.min(1, bloodK(2, t) * 1.2);
        drawRope(hook, sh, 7, sag, 0.55 * ramp(t, 15, 17.8), 0.5, t); ropeBlood(hook, sh, sag, bloodK(2, t), t);
        drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x), held: () => { // the rope runs over the shoulder and THROUGH both clenched fists, tail pointing forward
          drawRope(sh, hs[1], 7, 0, 0, 0, t); drawRope(hs[1], hs[0], 7, 0, 0, 0, t); drawRope(hs[0], tail, 7, 2, 0, 0, t);
          ropeBlood(sh, hs[1], 0, bk, t); ropeBlood(hs[1], hs[0], 0, bk, t); ropeBlood(hs[0], tail, 2, bk, t); } });
        drawHarness(S.R, ICE); drawBreath(S.R, t, lerp(1.1, 2.6, ramp(t, 3, T_CLAW)), 0.55 + 0.4 * ramp(t, 3, 8), 3);
        // water dripping off the wet rope
        for (let n = 0; n < 5; n++) { const u = (t * 1.6 + hash(n * 3.3)) % 1, px = lerp(hook[0], sh[0], 0.3 + 0.12 * n), py = lerp(hook[1], sh[1], 0.3 + 0.12 * n) + sag * 0.5 + 40 * u * u; ctx.fillStyle = rgba('#BFE8FF', 0.55 * (1 - u)); ctx.beginPath(); ctx.ellipse(px, py, 1.1, 2.2, 0, 0, Math.PI * 2); ctx.fill(); }
      } else {
        const g = [S.x - 20, FLOOR - terH(S.x - 20)];
        drawRope(hook, [lerp(sh[0], g[0], ramp(t, T_WIN + 0.3, T_WIN + 0.7)), lerp(sh[1], g[1], eout(ramp(t, T_WIN + 0.3, T_WIN + 0.7)))], 5, 5, 0, 0, t);
        drawFigure(S.P, S.R, { shadowY: FLOOR - terH(S.x) });
      }
      if (t > T_SLIDE) { const bs = X0 + 66 * M - 150, a = 0.5 * ramp(t, T_SLIDE, T_SLIDE + 0.35) * (1 - 0.5 * ramp(t, 22, 28)); // glowing trenches carved by his boots
        ctx.save(); ctx.strokeStyle = rgba(ICE, a); ctx.lineWidth = 3; glow(ICE, 12, 0.8 * a); for (const off of [0, 14]) { ctx.beginPath(); for (let x = bs; x <= bs + 150; x += 10) ctx.lineTo(x, FLOOR - terH(x) + 4 + off * 0.2); ctx.stroke(); } noGlow(); ctx.restore(); }
    }
    if (SR) drawStains(SR, mudK(i, t), bloodK(i, t), t, i);
    drawBursts(BURSTS[i], t);
    drawMotes(vis, t, col, 0.7, i * 5);
  },
  drawScreen(i, t, cam, v) {
    drawRain(v, t, RAIN(t) * (i === 2 ? 1.25 : 0.7));
    if (i === 2) drawRain(v, t * 1.4 + 2, RAIN(t) * 0.8);
    { const u = (t - (T_ROCK - 0.3)) / 0.3; // a rock tears loose and crashes onto the track ahead of the runner
      if (u > 0 && u < 1) { const lx = LANEX[i](T_ROCK) + 260, [sx, sy] = camXY(cam, lx, FLOOR - terH(lx)), px = sx + 150 * (1 - u), py = lerp(v.y - 40, sy - 12, u * u), r = 20 * Math.sqrt(cam.z);
        ctx.save(); ctx.translate(px, py); ctx.rotate(u * 7); ctx.fillStyle = '#16161C'; ctx.beginPath(); for (let k = 0; k < 7; k++) { const an = k / 7 * 6.283, rr = r * (0.8 + 0.4 * hash(k * 2.7)); ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); } ctx.closePath(); ctx.fill(); ctx.strokeStyle = rgba(LL[i].color, 0.8); ctx.lineWidth = 1.6; ctx.stroke(); ctx.restore(); } }
    if (i === 2) {
      const sp = win(t, 14, T_SLIPP - 0.4, 0.5);
      if (sp > 0.02) {
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(142,235,255,${0.16 * sp})`; ctx.lineWidth = 2; ctx.beginPath();
        for (let k = 0; k < 18; k++) { const y = v.y + 80 + hash(k * 2.7) * (v.h - 110), x = v.x + v.w - ((hash(k * 5.1) + t * (1.4 + hash(k))) % 1) * (v.w + 300), l = 60 + 140 * hash(k * 9.1); ctx.moveTo(x, y); ctx.lineTo(x + l, y); }
        ctx.stroke(); ctx.restore();
      }
      drawTunnel(v, t, 0.92 * win(t, CU2[0], CU2[1], 0.12), 1.15);
      drawGodRay(v, t, ramp(t, T_WIN - 0.15, T_WIN + 0.7));
    }
  },
  audio() {
    // foley only: rope creak, strain, breathing, mud, thunder, heartbeat + a sub-bass BAM on every impact. No music, drone, riser or stings.
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    const vac = (s) => s >= T_SLIPP - 0.05 && s < T_CLAW;
    impactAudio(add, smp);
    for (let s = 0; s < T_SLIPP; s += 5.7) smp(s, 'rain', 0, 0.6, { dur: Math.min(6, T_SLIPP - s) });
    for (let s = T_CLAW; s < SC.DUR; s += 5.7) smp(s, 'rain', 0, 0.6, { dur: Math.min(6, SC.DUR - s) });
    for (let s = 0.2; s < T_WIN; s += 3.9) if (!vac(s)) smp(s, 'truck_roll', 0, 0.3, { dur: 4 });
    smp(0.1, 'truck_horn', 0, 0.5, { dur: 1.6 });
    // AGGRESSION
    AGG_Y.forEach(([ty], k) => { add(ty, 'yank', -0.2, 0.85); add(ty + 0.04, 'creak', -0.2, 0.5 + 0.4 * ramp(ty, 2, SNAP), { dur: 0.32 }); if (k % 3 === 1) smp(ty - 0.02, 'strain', -0.2, 0.38, { dur: 0.7 }); });
    for (let s = 0.5; s < SNAP; s += 1.7) smp(s, 'panting', -0.2, 0.25, { dur: 1.5 });
    add(SNAP + 0.5, 'thud', -0.2, 1.0); add(SNAP + 0.52, 'puff', -0.2, 0.8);
    // EGO
    smp(1.9, 'laugh_group', 0.2, 0.35, { dur: 3.2 });
    for (let s = 0.4; s < E_SHOVE; s += 0.8) add(s, 'step', 0.2, 0.3);
    for (let s = 0.6; s < E_SHOVE; s += 1.4) add(s, 'creak', 0.2, 0.35, { dur: 0.4 });
    add(E_SHOVE + 0.1, 'thud', 0.2, 0.6); add(E_SHOVE + 1.75, 'clank', 0.2, 0.9); add(E_SHOVE + 1.75, 'slam', 0.2, 0.6); smp(E_SHOVE + 0.3, 'rock_rumble', 0.2, 0.6, { dur: 1.6 });
    for (let s = E_LEAVE + 0.15; s < E_LEAVE + 0.9; s += 0.4) add(s, 'step', 0.2, 0.35);
    // DISCIPLINE
    { let n0 = null; for (let s = 0.4; s < T_WIN; s += 1 / 240) { const x = patX(s), n = Math.floor((x / 18 - Math.PI / 2) / Math.PI); if (n0 !== null && n !== n0 && !vac(s) && !(s > T_FALL - 0.1 && s < T_RISE + 0.6)) add(s, 'step', 0.1, 0.4 + 0.25 * ramp(s, 13, 20)); n0 = n; } }
    for (let s = 3; s < T_WIN; s += 2.6) if (!vac(s)) smp(s, s > 14 ? 'wheeze' : 'panting', 0.1, 0.22 + 0.25 * ramp(s, 12, 19), { dur: 1.8 });
    for (let s = 3; s < T_WIN; s += 0.9) if (!vac(s) && !(s > T_FALL - 0.1 && s < T_RISE + 0.6)) smp(s, 'creak', 0.1, 0.3 + 0.2 * ramp(s, 10, 20), { dur: 0.5 });
    smp(T_FALL + 0.3, 'strain', 0.1, 0.7, { dur: 1.2 }); smp(T_RISE - 0.3, 'wheeze', 0.1, 0.6, { dur: 1.4 });
    for (let s = CU1[0]; s < CU1[1]; s += 0.45) smp(s, 'strain', 0.1, 0.35, { dur: 0.5 });
    for (let s = T_SLIPP; s < T_CLAW; s += 0.85) add(s, 'heart', 0, 1.0); // lub-dub in the acoustic vacuum
    for (let s = T_CLAW; s < T_WIN; s += 0.55) add(s, 'heart', 0, 0.55);
    smp(T_SLIPP + 0.3, 'wheeze', 0.1, 0.5, { dur: 2 }); smp(T_CLAW, 'strain', 0.1, 0.8, { dur: 1.2 }); smp(T_CLAW + 0.6, 'rock_rumble', 0.1, 0.6, { dur: 2 });
    smp(T_WIN + 0.3, 'wheeze', 0, 0.6, { dur: 1.6 });
    return ev;
  },
};

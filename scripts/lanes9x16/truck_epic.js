/* TRUCK EPIC — "WHO PULLS IT 100 METERS?" (24 s): AGGRESSION yanks until the rope snaps (lane 1 out), EGO fakes it with a toy cart and quits
   (lane 2 out), PATIENCE alone drags the truck through lightning, storm and mud across 100 m. Scene object SC is read by engine.js. */
'use strict';
const EP = { ORD: [1, 0], F1: 7.2, C1: [7.45, 8.3], F2: 13.5, C2: [13.75, 14.35], END: 23.6, WIN: 22.4 };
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

// ------------------------------------------------------------------ timeline
const T_SLIP0 = 17.85;
const SNAP = EP.F2, T_RAIN = 14.3, T_WIN = EP.WIN;
const surge = (t, per, dur, t0 = 0) => { const u = Math.max(0, t - t0), k = Math.floor(u / per), f = (u - k * per) / per; return t0 + k * per + per * sine(clamp(f / dur, 0, 1)); };
const slipBack = (t, per, amp, t0 = 0) => { const u = Math.max(0, t - t0), f = (u / per) % 1; return -amp * Math.sin(Math.PI * clamp((f - 0.76) / 0.24, 0, 1)); };
const CU1 = [15.9, 17.4], CU2 = [17.85, 19.5]; // hard-cut close-ups: bloodied hands on the frayed rope, then the slip and tunnel-vision breakdown
// AGGRESSION: violent yanks, 0 -> 68 m, then the rope snaps and he dives face-first
const AGG_Y = []; for (let ty = 0.4; ty < SNAP - 0.35; ty += 0.62) AGG_Y.push(ty);
const AGG_DX = 68 * M / AGG_Y.length;
const aggM = (t) => { let x = 0; for (const ty of AGG_Y) x += AGG_DX * eout(ramp(t, ty, ty + 0.3)); return x; };
const aggYank = (t) => { let k = 0; for (const ty of AGG_Y) k = Math.max(k, win(t, ty - 0.06, ty + 0.42, 0.1)); return k; };
const aggX = (t) => X0 + aggM(Math.min(t, SNAP));
const AGG_XS = aggX(SNAP);
const aggTruck = (t) => (t < SNAP ? X0 + aggM(t - 0.06) - 150 : X0 + aggM(SNAP - 0.06) - 150 - 0.5 * 240 * Math.pow(t - SNAP, 2));
// EGO: toy cart 0 -> 6 m, jams on a small rock, he tugs, throws the rope and walks off
const E_JAM = 4.3, E_THROW = 6.7, E_QUIT = EP.F1, E_LEAVE = 7.45, E_TUG = [4.6, 5.4, 6.1];
const EGO_K = [[0, 0], [1.0, 0.6], [4.0, 5.6], [E_JAM, 6]];
const egoM = (t) => kfv(EGO_K, Math.min(t, E_JAM));
const egoX = (t) => (t < E_LEAVE ? X0 + egoM(t) * M : X0 + 6 * M - 150 * (t - E_LEAVE));
const ROCK_X = X0 + 6 * M - 36;
const cartX = (t) => (t < E_JAM ? X0 + egoM(t) * M - 70 : ROCK_X - 22 - 6 * Math.max(0, Math.sin((t - E_JAM) * 9)) * Math.exp(-(t - E_JAM) * 3) * 0);
// PATIENCE
const PAT_K = [[0, 0], [6.5, 20], [14.2, 44], [17.5, 80], [T_SLIP0, 82], [19.3, 82.8], [22.4, 100], [22.9, 100.5]];
const patM = (t) => kfv(PAT_K, lerp(surge(t, 0.9, 0.62, 0.6), t, ramp(t, T_WIN - 2.2, T_WIN - 0.6)));
const patX = (t) => X0 + patM(t) * M + slipBack(Math.min(t, T_WIN), 0.9, 3 + 6 * ramp(t, 14, 17), 0.6) * (t < T_WIN ? 1 : 0);
const T_SLIPP = T_SLIP0, T_CLAW = 19.3;
const patTruck = (t) => (t < T_WIN ? X0 + patM(t - 0.05) * M - 150 : X0 + patM(T_WIN - 0.05) * M - 150 + 30 * (1 - Math.exp(-(t - T_WIN) * 3 * SLOW)));
const RAIN = (t) => sine(ramp(t, T_RAIN, T_RAIN + 1.2));
const THUNDER = [T_RAIN, 19.6];
const SCARS = [[], [], []];
{ SCARS[0].push({ x: AGG_XS + 100, len: 150, dir: 1, t0: SNAP + 0.5, seed: 1, n: 3 }, { x: AGG_XS - 20, len: 60, dir: -1, t0: SNAP, seed: 2, n: 2 });
  SCARS[1].push({ x: ROCK_X - 90, len: 70, dir: -1, t0: E_JAM, seed: 3, n: 2 });
  for (let n = 0; n < 40; n++) { const tt = 0.6 + 0.9 * n + 0.82; if (tt > T_WIN) break; SCARS[2].push({ x: X0 + kfv(PAT_K, lerp(surge(tt, 0.9, 0.62, 0.6), tt, ramp(tt, T_WIN - 2.2, T_WIN - 0.6))) * M - 24, len: 16, dir: -1, t0: tt, seed: 10 + n, n: 2 }); }
  SCARS[2].push({ x: X0 + 80 * M - 20, len: 90, dir: -1, t0: T_SLIPP, seed: 4, n: 3 }, { x: X0 + 82.5 * M, len: 60, dir: 1, t0: T_CLAW, seed: 5, n: 3 }); }
const mudK = (i, t) => clamp([0.12 + 0.55 * ramp(t, SNAP + 0.45, SNAP + 0.9), 0.1 + 0.35 * ramp(t, 3, 7), 0.08 + 0.15 * ramp(t, 4, 14) + 0.1 * ramp(t, 14.3, 17) + 0.55 * ramp(t, T_SLIPP, T_SLIPP + 0.6) + 0.2 * ramp(t, 19, 22)][i], 0, 1);
const bloodK = (i, t) => [0.4 * ramp(t, SNAP + 0.5, SNAP + 1.0), 0, 0.3 * ramp(t, 14.3, 15.9) + 0.35 * ramp(t, 15.9, T_SLIPP) + 0.35 * ramp(t, T_SLIPP, T_SLIPP + 0.6)][i];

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
  const moving = t < E_JAM ? win(t, 0.6, E_JAM - 0.2, 0.3) : 0;
  const P = pullBase(L, x, t < E_LEAVE ? x : x, t < E_LEAVE ? moving : 0);
  P.d = 0.05; P.lean = -0.02; P.eyes = 'slit'; P.mouth = 0.1; P.blink = blinkAt(t, 3.3, 0.5);
  const pose = win(t, 1.4, 3.3, 0.25);
  P.handAlt = [[-4, -44, -18], [4, -38, 26]]; // string in the back hand
  P.headYaw = -0.75 * pose; if (pose > 0.5) { P.eyes = 'laugh'; P.mouth = 0.35; }
  P.shrug = 1 + 1.2 * pose; P.lean -= 0.08 * pose;
  if (pose > 0.1) P.handAlt[1] = arcLerp(P.handAlt[1], [14, 22, 26], pose); // flexes the free arm
  if (t > E_JAM && t < E_THROW) { // cart jammed: three hard tugs, each one a lean back and a snap forward
    const tug = Math.max(...E_TUG.map((q) => win(t, q, q + 0.5, 0.12)));
    P.lean = -0.18 * tug; P.d = 0.2 * tug; P.eyes = tug > 0.3 ? 'scream' : 'wide'; P.mouth = 0.3 + 0.6 * tug; P.headPitch = 0.1;
    P.handAlt = [[-3, -40, -14 * tug - 6], [4, -38, 26]];
  }
  let rot = 0;
  if (t >= E_THROW) { // throws the rope down, stares, turns his back
    const k = sine(ramp(t, E_THROW, E_THROW + 0.25)), a = sine(ramp(t, E_QUIT - 0.4, E_QUIT));
    P.handAlt = [arcLerp(P.handAlt[0], [-14, -40, 14], k), arcLerp([4, -30, 20], [14, -30, 14], k)];
    P.eyes = 'angry'; P.mouth = 0.6; P.lean = 0.12 * k; P.headPitch = 0.2 * k;
    if (t >= E_LEAVE) {
      const ws = sine(ramp(t, E_LEAVE, E_LEAVE + 0.3)), th = sine(ramp(t, E_LEAVE - 0.1, E_LEAVE + 0.25));
      P.yaw = lerp(SIDE, -SIDE, th); P.eyes = 'sad'; P.mouth = 0.12; P.headPitch = 0.3;
      walkLegs(P, C, 150 * (t - E_LEAVE), ws); slopeFeet(P, C, -terD(x));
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
  const P = basePose({ x: X0 - 190 + 40 * j, C: BULLY, color: '#4A4A55' });
  P.s = 0.72; P.yo = -34; P.bar = 'none'; P.headYaw = 0.55; P.lean = 0.06; P.eyes = 'dot'; P.kneeOut = 0.3;
  P.handW = [1, 1]; P.handAlt = [[5, -30, 11], [-5, -30, 11]];
  if (k > 0) { laughMod(P, t, k, j * 1.3); P.handAlt = [arcLerp(P.handAlt[0], [-4, -30, 14], k), arcLerp(P.handAlt[1], [36, -6, 28], k * (j !== 1 ? 1 : 0))]; }
  return P;
}
const crowdLaugh = (t) => win(t, 1.8, 3.4, 0.25); // laughs once
const BGL_T = { i: 9 };

// ------------------------------------------------------------------ bursts
const BURSTS = [[], [], []];
{
  const g = (x) => FLOOR - terH(x);
  AGG_Y.forEach((ty, k) => BURSTS[0].push({ t0: ty + 0.05, x: X0 + aggM(ty + 0.3) - 150 - 120, y: g(X0 + aggM(ty + 0.3) - 270), n: 8, kind: 'dust', sp: 140, life: 0.7, size: 10, seed: 10 + k, g: 0, up: 30 }));
  for (let k = 0; k < 7; k++) { const tt = 3.0 + 0.5 * k; BURSTS[0].push({ t0: tt, x: X0 + aggM(tt) - 80, y: g(X0 + aggM(tt)) - 120, n: 5, kind: 'spark', sp: 170, life: 0.35, size: 1.2, seed: 90 + k, c: '#FFD9A0' }); }
  BURSTS[0].push({ t0: SNAP, x: AGG_XS - 60, y: g(AGG_XS) - 150, n: 34, kind: 'spark', sp: 560, life: 0.5, size: 1.7, seed: 3, c: '#FFE6B0' });
  BURSTS[0].push({ t0: SNAP + 0.5, x: AGG_XS + 120, y: g(AGG_XS + 120) - 6, n: 34, kind: 'chip', sp: 420, life: 1.0, size: 4.5, seed: 81, g: 1000, c: MUD });
  BURSTS[0].push({ t0: SNAP + 0.5, x: AGG_XS + 120, y: g(AGG_XS + 120), n: 24, kind: 'dust', sp: 260, life: 1.0, size: 13, seed: 4, g: 0, up: 40 });
  BURSTS[1].push({ t0: E_JAM, x: ROCK_X, y: g(ROCK_X) - 10, n: 14, kind: 'chip', sp: 200, life: 0.7, size: 3, seed: 7, g: 900, c: '#3A3A44' });
  BURSTS[1].push({ t0: E_THROW + 0.2, x: egoX(E_THROW) + 30, y: g(egoX(E_THROW)), n: 14, kind: 'dust', sp: 160, life: 0.8, size: 9, seed: 8, g: 0, up: 25 });
  const sp = patX(T_SLIPP);
  BURSTS[2].push({ t0: T_SLIPP + 0.05, x: sp - 6, y: g(sp) - 6, n: 44, kind: 'chip', sp: 470, life: 1.1, size: 5, seed: 83, g: 1000, c: MUD });
  BURSTS[2].push({ t0: T_SLIPP + 0.05, x: sp, y: g(sp), n: 26, kind: 'dust', sp: 280, life: 1.2, size: 15, seed: 8, g: 0, up: 40 });
  BURSTS[2].push({ t0: T_CLAW, x: sp + 20, y: g(sp) - 6, n: 20, kind: 'chip', sp: 280, life: 0.9, size: 4, seed: 84, g: 900, c: MUD });
  for (let k = 0; k < 14; k++) { const tt = 14 + 0.6 * k; if (tt > T_WIN - 0.3 || (tt > T_SLIPP - 0.3 && tt < T_CLAW + 0.3)) continue; BURSTS[2].push({ t0: tt, x: patX(tt) - 20, y: g(patX(tt)) - 4, n: 10, kind: 'chip', sp: 240, life: 0.8, size: 3.4, seed: 100 + k, g: 900, c: MUD }); }
}

// ------------------------------------------------------------------ scene
const kick = (t, tk, a, d = 5) => (t >= tk && t < tk + 1.3 ? a * Math.exp(-(t - tk) * d) : 0);
const thunderK = (t) => THUNDER.reduce((m, T) => Math.max(m, t >= T && t < T + 0.1 ? 0.55 : 0), 0); // two-frame lightning flash
const punchK = (t, a, b) => win(t, a, b, 0.25);
const SC = {
  NAME: 'video_2_truck_epic', DUR: 25.0, GRAIN: true, HIT: [SNAP, T_SLIPP + 0.04],
  CAPTIONS: [[7.5, 9.2, 'COMFORT IS A TRAP.'], [14.5, 16.0, 'EMOTION BURNS OUT.'], [17.9, 19.3, 'NO ONE IS COMING.'], [19.6, 21.2, 'PAIN IS TEMPORARY.'], [22.6, 23.5, 'DISCIPLINE NEVER FOLDS.']],
  END_T: EP.END, END_DIM: 0.88, noStrike: true,
  LAYOUT: { x: 32, y: 260, w: 1016, h: 360, gap: 30, r: 12, hud: true, outer: true },
  RECTS: epicRects,
  LANES: [{ name: 'AGGRESSION', color: RED }, { name: 'EGO', color: GOLD }, { name: 'PATIENCE', color: ICE }],
  FS_WIN: [],
  END: [['HYPE SNAPS.', '#FFFFFF', 830, 60], ['EGO FAKES IT.', '#FFFFFF', 920, 60], ['GRIT PULLS THROUGH.', ICE, 1030, 72]],
  STILLS: { 120: 'truck_epic_02_three_lanes.png', 420: 'truck_epic_07_ego_quits.png', 812: 'truck_epic_14_snap.png', 960: 'truck_epic_16_cu_hands.png', 1100: 'truck_epic_18_cu_slip.png', 1350: 'truck_epic_22_light.png' },
  progress(i, t) {
    if (i === 0) { const m = (t < SNAP ? aggM(t) : aggM(SNAP)) / M; return { label: Math.floor(m) + 'm', frac: m / 100, fail: ramp(t, SNAP + 0.05, SNAP + 0.3) }; }
    if (i === 1) { const m = egoM(t); return { label: Math.floor(m) + 'm', frac: m / 100, fail: ramp(t, E_QUIT, E_QUIT + 0.3) }; }
    const m = Math.min(100, patM(t));
    return { label: Math.floor(m) + 'm', frac: m / 100, flash: t >= T_WIN ? Math.exp(-(t - T_WIN) * 2.5) : 0 };
  },
  cam(i, t) { // follow the runner; punch-ins on the big beats; the hero lane grows with the layout
    const z0 = epZoom(i, t);
    if (i === 0) { const x = t < SNAP ? aggX(t) : AGG_XS + 30; return [z0 * (1 + 0.3 * punchK(t, SNAP - 0.3, SNAP + 0.9) + 0.06 * aggYank(t)), x + 40, FLOOR - terH(x) - 70, 0.72]; }
    if (i === 1) { const x = Math.min(egoX(t), X0 + 6 * M + 40); return [z0 * (1 + 0.15 * punchK(t, E_JAM - 0.2, E_JAM + 1.0) + 0.1 * punchK(t, E_THROW - 0.3, E_QUIT + 0.6)), x + 20, FLOOR - terH(x) - 70, 0.72]; }
    if (t >= CU1[0] && t < CU1[1]) { const h = patState(t).R.hand; return [4.3, (h[0][0] + h[1][0]) / 2 + 4, (h[0][1] + h[1][1]) / 2, 0.5]; }
    if (t >= CU2[0] && t < CU2[1]) { const R2 = patState(t).R, kz = 1 + 0.06 * (t - CU2[0]); return [3.0 * kz, R2.head[0] - 8, (R2.head[1] + R2.kn[1][1]) / 2 - 4, 0.5]; }
    const x = patX(t), fin = sine(ramp(t, T_WIN - 0.2, T_WIN + 0.6));
    const cl = Math.max(punchK(t, 16.0, 19.2), 0.9 * punchK(t, T_WIN - 1.0, T_WIN + 0.6));
    return [z0 * (1 + 0.3 * cl), lerp(x + 36, FIN_X + 10, fin), FLOOR - terH(x) - 72 - 22 * fin, 0.68];
  },
  fcam(i, t) { return SC.cam(i, t); },
  shake(i, t) {
    const th = THUNDER.reduce((m, T) => Math.max(m, kick(t, T, 4, 6)), 0);
    if (i === 0) return 2.2 * aggYank(t) + kick(t, SNAP, 16) + kick(t, SNAP + 0.5, 11, 4);
    if (i === 1) return kick(t, E_JAM, 5) + kick(t, E_QUIT, 6, 6) + 1.5 * win(t, 8, 11.5, 0.2);
    return th + kick(t, T_SLIPP + 0.05, 12, 4) + 2.2 * win(t, T_CLAW, T_WIN, 0.4) + kick(t, T_WIN, 12, 3) + 1.2 * RAIN(t);
  },
  flash(i, t) {
    const th = thunderK(t);
    if (i === 0) return ['#FFFFFF', Math.max(0.22 * win(t, SNAP, SNAP + 0.16, 0.04), 0)];
    if (i === 2) return [th > 0 ? '#DFF8FF' : ICE, th > 0 ? th : 0.1 * win(t, T_WIN, T_WIN + 0.5, 0.1)];
    return ['#FFFFFF', th];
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
    drawMarkers(vis, TER, i === 1 ? 0 : 90);
    if (i !== 1) drawFinish(TER, t, i === 2 && t > T_WIN ? t - T_WIN : -1, i === 2 ? ICE : rgba(col, 1));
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
      const S = egoState(t), cx = cartX(t), k = crowdLaugh(t); SR = S.R;
      for (let j = 0; j < 3; j++) { const P = crowdPose(j, t, k), R = rig(BGL_T, BULLY, P); drawBully(P, R, '#4A4A55', '#3A3A44'); }
      // the small rock that stops the cart
      ctx.fillStyle = '#1B1B22'; ctx.beginPath(); ctx.ellipse(ROCK_X, FLOOR - terH(ROCK_X) - 6, 14, 10, 0, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1.4; ctx.stroke();
      drawPool(S.x, FLOOR - terH(S.x), GOLD, 0.7);
      const hook = drawTruck(cx, TER, GOLD, 0.2, 0.9, t);
      const jerk = t > E_JAM && t < E_THROW ? 6 * Math.max(...E_TUG.map((q) => win(t, q, q + 0.5, 0.12))) : 0;
      if (t < E_THROW + 0.5) { // the string: taut while he tugs, slack once he throws it
        const h0 = t < E_THROW ? S.R.hand[0] : [lerp(S.R.hand[0][0], hook[0] + 30, ramp(t, E_THROW, E_THROW + 0.4)), lerp(S.R.hand[0][1], FLOOR - terH(hook[0] + 30), ramp(t, E_THROW, E_THROW + 0.4))];
        drawRope(hook, h0, 1.8, t < E_THROW ? 2 - jerk * 0.2 : 8, 0, 0, t);
      }
      drawFigure(S.P, S.R, { shadowY: FLOOR - terH(S.x) });
      drawBreath(S.R, t, 1.0, 0.4 * (t < E_LEAVE ? 1 : 0), 2);
    } else {
      const S = patState(t), xf = patTruck(t); SR = S.R;
      drawPool(S.x, FLOOR - terH(S.x), ICE, 0.9 + 0.8 * win(t, T_WIN, 24, 0.3));
      const hook = drawTruck(xf, TER, ICE, 1, 0.5 + 0.5 * win(t, T_WIN, 24, 0.3), t), sh = [S.R.sh[1][0], S.R.sh[1][1] - 6];
      if (t < T_WIN + 0.3) {
        const sag = 7 * (1 - S.pulse) + 2 + (t > T_SLIPP - 0.1 && t < T_CLAW ? 6 : 0); // rope tension breathes with every stride
        drawRope(hook, sh, 3.6, sag, 0.55 * ramp(t, 15, 17.8), 0.5, t); ropeBlood(hook, sh, sag, bloodK(2, t), t);
        drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x), held: () => { drawRope(sh, [S.R.hand[1][0] + 4, S.R.hand[1][1] + 4], 3.6, 0, 0, 0, t); ropeBlood(sh, [S.R.hand[1][0] + 4, S.R.hand[1][1] + 4], 0, bloodK(2, t), t); } });
        drawHarness(S.R, ICE); drawBreath(S.R, t, lerp(1.1, 2.6, ramp(t, 14.5, 19.3)), 0.55 + 0.4 * ramp(t, T_RAIN, 16.5), 3);
      } else {
        const g = [S.x - 20, FLOOR - terH(S.x - 20)];
        drawRope(hook, [lerp(sh[0], g[0], ramp(t, T_WIN + 0.3, T_WIN + 0.7)), lerp(sh[1], g[1], eout(ramp(t, T_WIN + 0.3, T_WIN + 0.7)))], 3.4, 5, 0, 0, t);
        drawFigure(S.P, S.R, { shadowY: FLOOR - terH(S.x) });
      }
    }
    if (SR) drawStains(SR, mudK(i, t), bloodK(i, t), t, i);
    drawBursts(BURSTS[i], t);
    drawMotes(vis, t, col, 0.7, i * 5);
  },
  drawScreen(i, t, cam, v) {
    drawRain(v, t, RAIN(t) * (i === 2 ? 1.25 : 0.7));
    if (i === 2) drawRain(v, t * 1.4 + 2, RAIN(t) * 0.8);
    const sz = Math.min(1.5, v.h / 360);
    if (i === 0) {
      const S = aggState(t);
    }
    if (i === 1) {
      const S = egoState(t), heads = [0, 1, 2].map((j) => rig(BGL_T, BULLY, crowdPose(j, t, crowdLaugh(t))).head);
    }
    if (i === 2) {
      const sp = win(t, 14.4, 17.6, 0.5);
      if (sp > 0.02) {
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(142,235,255,${0.16 * sp})`; ctx.lineWidth = 2; ctx.beginPath();
        for (let k = 0; k < 18; k++) { const y = v.y + 80 + hash(k * 2.7) * (v.h - 110), x = v.x + v.w - ((hash(k * 5.1) + t * (1.4 + hash(k))) % 1) * (v.w + 300), l = 60 + 140 * hash(k * 9.1); ctx.moveTo(x, y); ctx.lineTo(x + l, y); }
        ctx.stroke(); ctx.restore();
      }
      drawTunnel(v, t, 0.92 * win(t, CU2[0], CU2[1], 0.12), 1.15);
      drawGodRay(v, t, ramp(t, T_WIN - 0.15, T_WIN + 0.7) * (1 - ramp(t, EP.END - 0.4, EP.END)));
    }
  },
  audio() {
    // foley only: rope creak, strain, breathing, mud, thunder, heartbeat. No music, drone, riser or stings.
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    smp(0.0, 'rock_rumble', 0, 0.4, { dur: 3 });
    for (let s = 0.2; s < T_WIN; s += 3.9) smp(s, 'truck_roll', 0, 0.3, { dur: 4 });
    // AGGRESSION
    AGG_Y.forEach((ty, k) => { add(ty, 'yank', -0.2, 0.85); add(ty + 0.04, 'creak', -0.2, 0.5 + 0.4 * ramp(ty, 2, SNAP), { dur: 0.32 }); if (k % 3 === 1) smp(ty - 0.02, 'strain', -0.2, 0.38, { dur: 0.7 }); });
    for (let s = 0.5; s < SNAP; s += 1.7) smp(s, 'panting', -0.2, 0.25, { dur: 1.5 });
    smp(SNAP - 0.02, 'rope_snap', -0.2, 1.0); add(SNAP, 'sub', -0.2, 0.9); add(SNAP + 0.04, 'puff', -0.2, 0.5);
    add(SNAP + 0.5, 'thud', -0.2, 1.0); add(SNAP + 0.52, 'puff', -0.2, 0.8);
    // EGO
    smp(1.9, 'laugh_group', 0.2, 0.35, { dur: 3.2 });
    add(E_JAM, 'thud', 0.2, 0.7); add(E_JAM, 'clank', 0.2, 0.5);
    E_TUG.forEach((s) => { smp(s, 'strain', 0.2, 0.45, { dur: 0.6 }); add(s + 0.3, 'yank', 0.2, 0.6); });
    add(E_THROW + 0.1, 'thud', 0.2, 0.6);
    for (let s = E_LEAVE + 0.15; s < E_LEAVE + 1.1; s += 0.4) add(s, 'step', 0.2, 0.35);
    // PATIENCE
    { let n0 = null; for (let s = 0.4; s < T_WIN; s += 1 / 240) { const x = patX(s), n = Math.floor((x / 18 - Math.PI / 2) / Math.PI); if (n0 !== null && n !== n0 && !(s > T_SLIPP - 0.2 && s < T_CLAW)) add(s, 'step', 0.1, 0.4 + 0.25 * ramp(s, 13, 20)); n0 = n; } }
    for (let s = 3; s < T_WIN; s += 2.6) smp(s, s > 14.5 ? 'wheeze' : 'panting', 0.1, 0.22 + 0.25 * ramp(s, 12, 19), { dur: 1.8 });
    for (let s = 14.4; s < T_WIN; s += 0.9) smp(s, 'creak', 0.1, 0.4, { dur: 0.5 });
    smp(T_RAIN, 'crack', 0, 0.95, { dur: 1.2 }); add(T_RAIN, 'sub', 0, 1.0); smp(T_RAIN + 0.1, 'rock_rumble', 0, 0.6, { dur: 3 });
    for (let s = T_RAIN - 0.1; s < EP.END + 1; s += 5.7) smp(s, 'rain', 0, 0.6, { dur: 6 });
    smp(19.6, 'crack', 0, 0.7, { dur: 1.0 }); add(19.6, 'sub', 0, 0.8);
    for (let s = CU1[0]; s < CU1[1]; s += 0.45) smp(s, 'strain', 0.1, 0.35, { dur: 0.5 });
    add(T_SLIPP + 0.05, 'thud', 0.1, 1.0); add(T_SLIPP + 0.06, 'puff', 0.1, 1.0); smp(T_SLIPP + 0.3, 'strain', 0.1, 0.7, { dur: 1.2 }); smp(T_SLIPP + 0.7, 'wheeze', 0.1, 0.6, { dur: 1.5 });
    for (let s = CU1[0]; s < T_WIN; s += 0.5) add(s, 'heart', 0, 0.8 + 0.2 * ramp(s, T_SLIPP, T_CLAW));
    for (let s = T_SLIPP + 0.2; s < T_WIN; s += 1 / 3) add(s, 'heart', 0, 0.9);
    smp(T_CLAW, 'strain', 0.1, 0.8, { dur: 1.2 }); smp(T_CLAW + 0.6, 'rock_rumble', 0.1, 0.5, { dur: 2 });
    smp(T_WIN, 'wheeze', 0, 0.6, { dur: 1.6 }); add(T_WIN, 'sub', 0, 0.6);
    return ev;
  },
};

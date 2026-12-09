/* TRUCK — "WHO PULLS IT 100 METERS?": AGGRESSION yanks and snaps the rope, EGO poses with a toy truck and quits,
   PATIENCE pulls step by step through the rain and crosses the line. Scene object SC is read by engine.js. */
'use strict';
const M = 22, FIN_X = 100 * M; // 22 world px per metre
function hillH(x0, gr) { return (x) => (x < x0 ? 0 : x < x0 + 200 ? gr * (x - x0) * (x - x0) / 400 : gr * (x - x0 - 100)); }
function hillD(x0, gr) { return (x) => (x < x0 ? 0 : x < x0 + 200 ? gr * (x - x0) / 200 : gr); }
const TER = [{ h: hillH(700, 0.16), d: hillD(700, 0.16) }, { h: hillH(20, 0.22), d: hillD(20, 0.22) }, { h: hillH(700, 0.16), d: hillD(700, 0.16) }];
const LL = [0, 1, 2].map((i) => ({ i, C: [CH_AGG, CH_EGO, CH_PAT][i], x: 0, color: [RED, GOLD, GREEN][i] }));
const kfv = (keys, t) => { // piecewise-linear value keys [[t, v], ...]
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

// ------------------------------------------------------------------ timeline
const T_SNAP = 14.4, T_CRASH = 16.25, AGG_Y = [];
for (let ty = 0.6; ty < T_SNAP - 0.1; ty += 0.72) AGG_Y.push(ty);
const AGG_DX = 55 * M / (AGG_Y.length - 0.6);
const aggX = (t) => { let x = 0; for (const ty of AGG_Y) x += AGG_DX * eout(ramp(t, ty, ty + 0.3)); return x; };
const aggYank = (t) => { let k = 0; for (const ty of AGG_Y) if (ty < T_SNAP) k = Math.max(k, win(t, ty - 0.06, ty + 0.42, 0.1)); return k; };
const AGG_XS = aggX(T_SNAP), TRUCK_XS = aggX(T_SNAP - 0.06) - 150;
const aggTruck = (t) => (t < T_SNAP ? aggX(t - 0.06) - 150 : TRUCK_XS - 0.5 * 300 * Math.pow(t - T_SNAP, 2));
const T_DOWN = 15.15, T_UP = [16.8, 17.6];

const EGO_K = [[0, 40], [0.8, 40], [6, 170], [8, 185], [10.5, 185], [12, 150], [17.6, 150]];
const T_LETGO = 8.0, T_TURN = 9.2, T_FALL = 14.6, T_EGOUP = 16.4, T_LEAVE = 17.6;
const egoX = (t) => (t < T_LEAVE ? kfv(EGO_K, t) : 150 - 140 * (t - T_LEAVE));
// the toy truck rolls back down the slope once EGO lets go of the string (integrated once)
const CAR = (() => {
  const out = [], dt = 1 / 600; let x = egoX(T_LETGO) - 70, v = 0;
  for (let t = T_LETGO; t <= 40; t += dt) {
    const a = -900 * TER[1].d(x) * 0.9 + (v < 0 ? 26 : 0);
    v += a * dt; if (v > 0 && x < 60) v = 0; x += v * dt;
    if (x < -78) { x = -78; v = -v * 0.25; }
    out.push(x);
  }
  return out;
})();
const carX = (t) => (t < T_LETGO ? egoX(t) - 70 : CAR[clamp(Math.round((t - T_LETGO) * 600), 0, CAR.length - 1)]);

const PAT_K = [[0, 0], [0.8, 0], [8, 3], [14, 12], [18, 35], [20.9, 52], [21.9, 52.3], [24, 78], [26, 95], [26.6, 97.4], [29.0, 98.2], [29.9, 100.8], [30.6, 101.4]];
const patM = (t) => kfv(PAT_K, t), patX = (t) => patM(t) * M;
const T_SLIP = 21.0, T_FRAY = 26.6, T_HEAVE = 29.0, T_WIN = 29.9;
const PAT_TRUCK_STOP = patX(T_WIN - 0.05) - 150;
const patTruck = (t) => (t < T_WIN ? patX(t - 0.05) - 150 : PAT_TRUCK_STOP + 30 * (1 - Math.exp(-(t - T_WIN) * 3)));
const RAIN = (t) => sine(ramp(t, 17.5, 18.6));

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
// rope polyline with an optional frayed spot (fibres sticking out)
function drawRope(pts, w, fray, fu = 0.5, t = 0) {
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.strokeStyle = '#2A2418'; ctx.lineWidth = w + 2; ctx.beginPath(); pts.forEach((p, j) => (j ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.stroke();
  ctx.strokeStyle = '#C9B48A'; ctx.lineWidth = w; ctx.stroke();
  ctx.strokeStyle = 'rgba(80,64,40,0.7)'; ctx.lineWidth = 1; ctx.setLineDash([3, 4]); ctx.stroke(); ctx.setLineDash([]);
  if (fray > 0 && pts.length > 1) {
    const a = pts[0], b = pts[1], p = [lerp(a[0], b[0], fu), lerp(a[1], b[1], fu)], n = Math.round(4 + 14 * fray);
    ctx.strokeStyle = '#E2CFA4'; ctx.lineWidth = 1.1;
    for (let j = 0; j < n; j++) {
      const an = hash(j * 3.1) * Math.PI * 2 + 0.3 * Math.sin(t * 20 + j), l = (4 + 10 * hash(j * 1.7)) * fray;
      ctx.beginPath(); ctx.moveTo(p[0] + (hash(j) - 0.5) * 8, p[1]); ctx.lineTo(p[0] + Math.cos(an) * l, p[1] + Math.sin(an) * l); ctx.stroke();
    }
    ctx.fillStyle = '#2A2418'; ctx.beginPath(); ctx.ellipse(p[0], p[1], 3, w * (0.5 - 0.3 * fray), Math.atan2(b[1] - a[1], b[0] - a[0]) + Math.PI / 2, 0, Math.PI * 2); ctx.fill();
  }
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
function drawFinish(ter, t, broken, col) {
  const x = FIN_X, y = FLOOR - ter.h(x);
  ctx.fillStyle = '#1A1A22'; ctx.fillRect(x - 3, y - 230, 6, 230);
  ctx.fillStyle = '#101016'; ctx.fillRect(x - 70, y - 262, 140, 36);
  for (let c = 0; c < 14; c++) for (let r = 0; r < 2; r++) if ((c + r) % 2) { ctx.fillStyle = 'rgba(255,255,255,0.75)'; ctx.fillRect(x - 70 + c * 10, y - 262 + r * 18, 10, 18); }
  glow(col, 14, 0.8); txt('FINISH', x, y - 290, '700 30px Outfit', rgba(col, 1), '3px'); noGlow();
  // the tape (seen edge-on): a bright vertical line, it snaps and falls when the winner breaks it
  if (broken < 0) { glow(col, 12, 0.9); ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.5), 1); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x + 10, y - 2); ctx.lineTo(x + 10, y - 120); ctx.stroke(); noGlow(); }
  else {
    const u = eout(clamp(broken / 0.8, 0, 1));
    ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.5), 1 - 0.5 * u); ctx.lineWidth = 3; ctx.beginPath();
    ctx.moveTo(x + 10, y - 120); ctx.quadraticCurveTo(x + 10 + 40 * u, y - 120 + 30 * u, x + 10 + 70 * u, y - 120 + 110 * u); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x + 10, y - 2); ctx.quadraticCurveTo(x + 10 + 30 * u, y - 40, x + 10 + 60 * u, y - 4); ctx.stroke();
  }
}
function drawPhone(h, ang, lit) {
  ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(ang);
  ctx.fillStyle = '#0D0D12'; ctx.beginPath(); ctx.roundRect(-4, -9, 8, 16, 2); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 1; ctx.stroke();
  if (lit) { ctx.fillStyle = 'rgba(190,220,255,0.55)'; ctx.fillRect(-3, -8, 6, 13); }
  ctx.restore();
}

// ------------------------------------------------------------------ poses
const HOLD = [[-3, -6, 40], [3, -2, 40]];
function pullBase(L, x, dist, ws) {
  const C = L.C, P = basePose(L);
  P.yaw = SIDE; P.x = x; P.yo = -TER[L.i].h(x); P.bar = 'none'; P.kneeOut = 0.35; P.handW = [1, 1];
  walkLegs(P, C, dist, ws); slopeFeet(P, C, TER[L.i].d(x));
  P.handAlt = HOLD.map((v) => v.slice());
  return P;
}
function aggState(t) {
  const L = LL[0], C = L.C;
  const x = t < T_SNAP ? aggX(t) : AGG_XS + 80 * eout(ramp(t, T_SNAP, T_DOWN));
  const yk = aggYank(t), P = pullBase(L, x, aggX(Math.min(t, T_SNAP)) + (t > T_SNAP ? 80 * ramp(t, T_SNAP, T_DOWN) : 0), 1);
  P.lean = 0.22 + 0.26 * yk; P.d = 0.22 + 0.16 * yk; P.mouth = 0.22 + 0.75 * yk; P.eyes = yk > 0.45 ? 'scream' : 'angry';
  P.headPitch = -0.05 - 0.2 * yk; P.shrug = 1.5 + 2 * yk; P.roll = 0.03 * noise(t * 7);
  P.handAlt[0][2] -= 3 * yk; P.handAlt[1][2] -= 3 * yk;
  let grip = [true, true], rot = 0;
  if (t >= T_SNAP) { // rope snaps: lunges forward, arms fly out, face-plants
    const f = ein(ramp(t, T_SNAP + 0.05, T_DOWN)), up = sine(ramp(t, T_UP[0], T_UP[1]));
    grip = [false, false];
    P.lean = 0.3; P.d = 0.15; P.eyes = 'wide'; P.mouth = 0.9; // lurches forward, two stumbling steps, then dives
    P.handAlt = [arcLerp(HOLD[0], [-10, -20, 50], sine(ramp(t, T_SNAP, T_SNAP + 0.2))), arcLerp(HOLD[1], [10, -16, 50], sine(ramp(t, T_SNAP, T_SNAP + 0.2)))];
    rot = fallPose(P, C, t - T_SNAP - 0.32, T_DOWN - T_SNAP - 0.32, false, Math.PI / 2 - Math.atan(TER[0].d(x))) * (1 - up);
    if (t > T_DOWN + 0.2) { P.eyes = 'sad'; P.mouth = 0.15; }
    if (t > T_UP[0]) { // pushes up and stays on his knees, beats the ground, then hangs his head
      P.d = lerp(0.25, 1, up); P.lean = lerp(0.5, 0.55, up); P.eyes = 'angry'; P.mouth = 0.2;
      const hit = Math.max(win(t, 18.2, 18.55, 0.1), win(t, 18.8, 19.15, 0.1));
      P.handAlt = [[-5, -36, 30], arcLerp([5, -36, 30], [6, 6, 34], 1 - hit)];
      P.handAlt[1] = arcLerp([5, 8, 34], [6, -48, 34], hit);
      const dn = sine(ramp(t, 19.6, 20.4));
      P.headPitch = lerp(0.1, 0.65, dn); P.shrug = 1 + 0.8 * Math.sin(t * 2 * Math.PI * 0.8) * dn; if (dn > 0.5) P.eyes = 'sad';
      P.feet = [[-6, 5, -24], [6, 5, -20]]; slopeFeet(P, C, TER[0].d(x));
    }
  }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, yk, grip };
}
function egoState(t) {
  const L = LL[1], C = L.C, x = egoX(t);
  const moving = t < 6 ? win(t, 0.8, 6, 0.3) : (t > 10.5 && t < 12 ? win(t, 10.5, 12, 0.3) : 0);
  const P = pullBase(L, x, Math.abs(x - 40) + (t > T_LEAVE ? 0 : 0), moving);
  P.d = 0.05; P.lean = -0.02; P.eyes = 'slit'; P.mouth = 0.1; P.blink = blinkAt(t, 3.3, 0.5);
  const pose = Math.max(win(t, 1.2, 2.6, 0.2), win(t, 4.0, 5.4, 0.2), win(t, 6.2, 7.6, 0.2));
  // string in the back hand, phone up front for selfies
  P.handAlt = [[-4, -44, -18], arcLerp([4, -30, 20], [4, 14, 36], sine(ramp(t, 0.3, 0.8)))];
  P.headYaw = -0.75 * pose; if (pose > 0.5) { P.eyes = 'laugh'; P.mouth = 0.35; }
  P.shrug = 1 + 1.2 * pose; P.lean -= 0.08 * pose;
  if (t > T_LETGO) { const k = sine(ramp(t, T_LETGO, T_LETGO + 0.3)); P.handAlt[0] = arcLerp(P.handAlt[0], [-2, 10, 34], k); }
  let rot = 0;
  if (t > T_TURN) { // notices the toy truck rolling away: turns round, stares
    const k = sine(ramp(t, T_TURN, T_TURN + 0.45));
    P.yaw = lerp(SIDE, -SIDE, k); P.headYaw = 0; P.eyes = 'wide'; P.mouth = 0.5;
    P.handAlt = [arcLerp(P.handAlt[0], [-6, -20, 30], k), arcLerp(P.handAlt[1], [6, 4, 34], k)];
    if (t > 10.5 && t < 12) P.walk = true;
    if (t > 12) { P.eyes = 'sad'; P.mouth = 0.12; P.headPitch = 0.25; }
  }
  if (t > 14.42) { // the snap above startles him: jumps, drops the phone, falls on his back
    const j = win(t, 14.42, 14.7, 0.1), f = ein(ramp(t, T_FALL, T_FALL + 0.4)), up = sine(ramp(t, T_EGOUP, T_EGOUP + 0.8));
    P.yo -= 14 * j; P.eyes = 'wide'; P.mouth = 0.7;
    rot = fallPose(P, C, t - T_FALL, 0.42, true, 1.45 - Math.atan(TER[1].d(x))) * (1 - up);
    if (t > T_EGOUP + 0.8) { // throws his hands down and walks off
      const th = win(t, T_EGOUP + 0.8, T_LEAVE + 0.2, 0.15);
      P.handAlt = [arcLerp(hangOff(C, -1), [-16, -40, 8], th), arcLerp(hangOff(C, 1), [16, -40, 8], th)];
      P.eyes = 'sad'; P.mouth = 0.15; P.headPitch = 0.3; P.yaw = -SIDE;
      P.headYaw = 0.6 * th;
    }
    if (t > T_LEAVE) {
      const ws = sine(ramp(t, T_LEAVE, T_LEAVE + 0.3));
      walkLegs(P, C, 140 * (t - T_LEAVE), ws); slopeFeet(P, C, -TER[1].d(x));
      P.handAlt = [vadd(hangOff(C, -1), [0, 0, P.swing[0]]), vadd(hangOff(C, 1), [0, 0, P.swing[1]])];
    }
  }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x };
}
function patState(t) {
  const L = LL[2], C = L.C, x = patX(t), v = (patX(t + 0.05) - patX(t - 0.05)) / 0.1;
  const P = pullBase(L, x, x, clamp(v / 20, 0, 1));
  P.lean = 0.42; P.d = 0.2; P.eyes = 'flat'; P.mouth = 0.12; P.blink = blinkAt(t, 3.6, 1.3); P.shrug = 1.2 + 0.6 * Math.sin(t * 5);
  let grip = [true, true], rot = 0;
  const sl = win(t, T_SLIP, T_SLIP + 0.95, 0.2);
  if (sl > 0) { P.d = lerp(P.d, 0.95, sl); P.lean += 0.25 * sl; rot = 0.12 * sl; P.eyes = 'wide'; P.mouth = 0.45; }
  // re-grip behind the frayed spot, then the last heave
  const r0 = win(t, 27.6, 28.05, 0.12), r1 = win(t, 28.0, 28.45, 0.12);
  if (r0 > 0) { P.handAlt[0] = arcLerp(HOLD[0], [-3, 4, 40], r0); grip[0] = r0 < 0.5; }
  if (r1 > 0) { P.handAlt[1] = arcLerp(HOLD[1], [3, 6, 40], r1); grip[1] = r1 < 0.5; }
  const hv = win(t, T_HEAVE, T_WIN + 0.1, 0.2);
  if (hv > 0) { P.lean += 0.3 * hv; P.d += 0.15 * hv; P.mouth = lerp(P.mouth, 1, hv); P.eyes = hv > 0.5 ? 'scream' : 'flat'; P.headPitch = -0.15 * hv; P.shrug += 2 * hv; }
  if (t > T_FRAY && t < T_WIN) P.eyes = hv > 0.5 ? 'scream' : 'angry';
  if (t > T_WIN) { // lets go, fist up
    const k = sine(ramp(t, T_WIN + 0.1, T_WIN + 0.5));
    grip = [k < 0.5, k < 0.5];
    P.handAlt = [arcLerp(HOLD[0], hangOff(C, -1), k), arcLerp(HOLD[1], [6, 56, 10], k)];
    P.lean = lerp(P.lean, -0.05, k); P.d = lerp(P.d, 0, k); P.mouth = lerp(P.mouth, 0.35, k); P.eyes = k > 0.5 ? 'slit' : P.eyes;
    P.headYaw = -0.7 * k; P.headPitch = -0.15 * k;
  }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, grip };
}
function crowdPose(j, t, k) {
  const P = basePose({ x: -170 + 40 * j, C: BULLY, color: '#4A4A55' });
  P.s = 0.72; P.yo = -34; P.bar = 'none'; P.headYaw = 0.55; P.lean = 0.06; P.eyes = 'dot'; P.kneeOut = 0.3;
  P.handW = [1, 1]; P.handAlt = [[5, -30, 11], [-5, -30, 11]];
  if (k > 0) {
    laughMod(P, t, k, j * 1.3);
    P.handAlt = [arcLerp(P.handAlt[0], [-4, -30, 14], k), arcLerp(P.handAlt[1], [36, -6, 28], k * (j !== 1 ? 1 : 0))];
  }
  return P;
}
const crowdLaugh = (t) => Math.max(win(t, 1.3, 5.6, 0.3), win(t, 9.5, 13.0, 0.3), win(t, 14.9, 20.5, 0.3), 0.6 * win(t, 21, 33, 0.5));

// ------------------------------------------------------------------ bursts (pure functions of time)
const BURSTS = [[], [], []];
AGG_Y.forEach((ty, k) => { if (ty < T_SNAP) BURSTS[0].push({ t0: ty + 0.05, x: aggX(ty + 0.3) - 150 - 120, y: FLOOR - TER[0].h(aggX(ty + 0.3) - 270), n: 8, kind: 'dust', sp: 140, life: 0.7, size: 10, seed: 10 + k, g: 0, up: 30 }); });
BURSTS[0].push({ t0: T_SNAP, x: AGG_XS - 60, y: FLOOR - TER[0].h(AGG_XS) - 150, n: 26, kind: 'spark', sp: 520, life: 0.45, size: 1.6, seed: 3, c: '#FFE6B0' });
BURSTS[0].push({ t0: T_DOWN, x: AGG_XS + 164, y: FLOOR - TER[0].h(AGG_XS + 164), n: 24, kind: 'dust', sp: 260, life: 1.0, size: 13, seed: 4, g: 0, up: 40 });
BURSTS[0].push({ t0: T_CRASH, x: aggTruck(T_CRASH) - 60, y: FLOOR - 40, n: 40, kind: 'dust', sp: 380, life: 1.6, size: 26, seed: 5, g: -80, up: 80 });
BURSTS[0].push({ t0: T_CRASH, x: aggTruck(T_CRASH) - 60, y: FLOOR - 60, n: 24, kind: 'chip', sp: 520, life: 1.2, size: 4, seed: 6, g: 900, c: '#2A2A33' });
[18.4, 19.0].forEach((tt, k) => BURSTS[0].push({ t0: tt, x: AGG_XS + 124, y: FLOOR - TER[0].h(AGG_XS + 124), n: 10, kind: 'dust', sp: 160, life: 0.6, size: 9, seed: 20 + k, g: 0, up: 20 }));
BURSTS[1].push({ t0: T_FALL + 0.4, x: 150 + 60, y: FLOOR - TER[1].h(210), n: 18, kind: 'dust', sp: 200, life: 0.8, size: 11, seed: 7, g: 0, up: 30 });
[2.0, 4.8, 7.0].forEach((tt, k) => BURSTS[1].push({ t0: tt, x: egoX(tt) + 34, y: FLOOR - TER[1].h(egoX(tt)) - 150, n: 10, kind: 'white', sp: 120, life: 0.35, size: 4, seed: 30 + k, g: 0 }));
BURSTS[2].push({ t0: T_SLIP + 0.3, x: patX(T_SLIP) - 10, y: FLOOR - TER[2].h(patX(T_SLIP)), n: 14, kind: 'dust', sp: 180, life: 0.7, size: 10, seed: 8, g: 0, up: 20 });
for (let k = 0; k < 7; k++) { const tt = T_FRAY + 0.4 * k; BURSTS[2].push({ t0: tt, x: patX(tt) - 85, y: FLOOR - TER[2].h(patX(tt)) - 110, n: 5, kind: 'spark', sp: 160, life: 0.35, size: 1.2, seed: 40 + k, c: '#F2E2B8' }); }
BURSTS[2].push({ t0: T_WIN, x: FIN_X + 10, y: FLOOR - TER[2].h(FIN_X) - 160, n: 70, kind: 'confetti', sp: 520, life: 2.2, size: 5, seed: 9, g: 520, up: 260, cols: [GREEN, '#FFFFFF', '#FFE45C', '#7FF8FF'] });
BURSTS[2].push({ t0: T_WIN, x: FIN_X + 10, y: FLOOR - TER[2].h(FIN_X) - 80, n: 40, kind: 'green', sp: 420, life: 0.9, size: 4, seed: 11, g: 0 });

const mudK = (i, t) => clamp([0.1 + 0.55 * ramp(t, T_DOWN, T_DOWN + 0.5) + 0.2 * ramp(t, 18.2, 19.2), 0.08 + 0.6 * ramp(t, T_FALL + 0.4, T_FALL + 0.9), 0.06 + 0.12 * ramp(t, 17.5, 26) + 0.45 * ramp(t, T_SLIP + 0.3, T_SLIP + 0.9)][i], 0, 1);
const bloodK = (i, t) => [0.7 * ramp(t, T_DOWN + 0.2, T_DOWN + 0.7) + 0.3 * ramp(t, 18.3, 19), 0, 0.7 * ramp(t, T_FRAY, T_FRAY + 0.8)][i];
BURSTS[0].push({ t0: T_DOWN + 0.05, x: AGG_XS + 150, y: FLOOR - TER[0].h(AGG_XS + 150) - 6, n: 34, kind: 'chip', sp: 420, life: 1.0, size: 4.5, seed: 81, g: 1000, c: MUD });
BURSTS[1].push({ t0: T_FALL + 0.4, x: 210, y: FLOOR - TER[1].h(210) - 6, n: 28, kind: 'chip', sp: 380, life: 1.0, size: 4.5, seed: 82, g: 1000, c: MUD });
BURSTS[2].push({ t0: T_SLIP + 0.35, x: patX(T_SLIP) - 6, y: FLOOR - TER[2].h(patX(T_SLIP)) - 6, n: 26, kind: 'chip', sp: 340, life: 1.0, size: 4, seed: 83, g: 1000, c: MUD });
[18.4, 19.0].forEach((tt, k) => BURSTS[0].push({ t0: tt, x: AGG_XS + 124, y: FLOOR - TER[0].h(AGG_XS + 124) - 4, n: 8, kind: 'chip', sp: 240, life: 0.8, size: 3.5, seed: 84 + k, g: 900, c: BLOOD }));

// ------------------------------------------------------------------ screen texts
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

// ------------------------------------------------------------------ the scene
const SC = {
  NAME: 'mindset_truck_pull_9x16', DUR: 33.6, END_T: 31.2,
  LAYOUT: { x: 32, y: 230, w: 1016, h: 400, gap: 50, r: 12, hud: true, outer: true }, END_DIM: 0.7,
    LANES: [{ name: 'AGGRESSION', color: RED }, { name: 'EGO', color: GOLD }, { name: 'PATIENCE', color: GREEN }],
  FS_WIN: [[0, 13.85, 16.45], [2, 25.55, 31.3]],
  END: [['AGGRESSION SNAPS.', '#FFFFFF', 830, 58], ['EGO FAKES IT.', '#FFFFFF', 920, 58], ['PATIENCE PULLS.', GREEN, 1040, 78]],
  STILLS: { 870: 'truck_frame_14_snap_fullscreen.png', 1260: 'truck_frame_21_rain.png', 1800: 'truck_frame_30_win_fullscreen.png' },
  progress(i, t) {
    if (i === 0) { const m = (t < T_SNAP ? aggX(t) : AGG_XS) / M; return { label: Math.floor(m) + ' m', frac: m / 100, fail: ramp(t, T_SNAP + 0.1, T_SNAP + 0.5), tag: 'SNAPPED' }; }
    if (i === 1) { const m = Math.max(0, (Math.min(egoX(Math.min(t, 9)), 185) - 40) / M); return { label: Math.floor(m) + ' m', frac: m / 100, fail: ramp(t, T_LEAVE, T_LEAVE + 0.4), tag: 'QUIT' }; }
    const m = Math.min(100, patM(t));
    return { label: Math.floor(m) + ' m', frac: m / 100, flash: t >= T_WIN ? Math.exp(-(t - T_WIN) * 2.5) : 0 };
  },
  cam(i, t) {
    if (i === 0) {
      const x = t < T_SNAP ? aggX(t) : AGG_XS + 70, pul = aggYank(t) * 0.05;
      return [1.28 + pul + 0.15 * win(t, T_UP[0], 30, 1), x + 30, FLOOR - TER[0].h(x) - 80, 0.68];
    }
    if (i === 1) { const x = clamp(egoX(t), 120, 185); return [1.3 + 0.15 * win(t, T_FALL, T_LEAVE, 0.4), x - 20, FLOOR - TER[1].h(x) - 80, 0.68]; }
    const x = patX(t);
    return [1.28 + 0.3 * win(t, T_SLIP - 0.1, T_SLIP + 1.2, 0.3), x + 40, FLOOR - TER[2].h(x) - 80, 0.68];
  },
  fcam(i, t) {
    if (i === 0) {
      const x = t < T_SNAP ? aggX(t) : AGG_XS + 70, pz = win(t, T_SNAP - 0.04, T_SNAP + 0.5, 0.08);
      return [2.9 + 0.6 * pz, x - 40 + 70 * ramp(t, T_SNAP, T_DOWN), FLOOR - TER[0].h(x) - 100 + 30 * ramp(t, T_SNAP, T_DOWN), 0.6];
    }
    const x = patX(t), fin = sine(ramp(t, T_WIN - 0.2, T_WIN + 0.6));
    return [2.7 + 0.45 * win(t, T_HEAVE - 0.4, T_WIN + 0.05, 0.4) - 0.55 * fin, lerp(x - 30, FIN_X + 10, fin), FLOOR - TER[2].h(x) - 105 - 25 * fin, 0.6];
  },
  shake(i, t) {
    const kick = (tk, a, d = 5) => (t >= tk && t < tk + 1.2 ? a * Math.exp(-(t - tk) * d) : 0);
    if (i === 0) { let s = 2.5 * aggYank(t) + kick(T_SNAP, 16) + kick(T_DOWN, 8) + kick(T_CRASH, 10, 3) + kick(18.4, 3) + kick(19.0, 3); return s; }
    if (i === 1) return kick(T_FALL + 0.4, 6) + kick(14.42, 3);
    return kick(T_SLIP + 0.3, 6) + 2.5 * win(t, T_HEAVE, T_WIN, 0.2) + kick(T_WIN, 12, 3);
  },
  flash(i, t) {
    if (i === 0) return ['#FFFFFF', 0.22 * win(t, T_SNAP, T_SNAP + 0.16, 0.04)];
    if (i === 1) return ['#FFFFFF', 0.22 * Math.max(win(t, 2.0, 2.2, 0.05), win(t, 4.8, 5.0, 0.05), win(t, 7.0, 7.2, 0.05))];
    return [GREEN, 0.2 * win(t, T_WIN, T_WIN + 0.35, 0.05)];
  },
  dim(i, t) { return i === 1 ? 0.4 * ramp(t, 20, 21) : i === 0 ? 0.25 * ramp(t, 20, 21) : 0; },
  drawWorld(i, t, cam, v) {
    let SR = null;
    const L = LL[i], ter = TER[i], col = L.color;
    const vis = drawBackdrop(cam, v, t, col, 0.8, i * 13 + 1);
    drawGround(vis, ter.h, col, 0.8, { seed: i });
    drawMudBed(vis, col, i, ter.h); drawPuddles(vis, col, i * 5, ter.h, 0);
    drawMarkers(vis, ter, i === 1 ? 0 : 90);
    if (i !== 1) drawFinish(ter, t, i === 2 && t > T_WIN ? t - T_WIN : -1, i === 2 ? GREEN : rgba(col, 1));
    if (i === 0) {
      const S = aggState(t), xf = aggTruck(t); SR = S.R;
      drawPool(S.x, FLOOR - ter.h(S.x), RED, 0.9);
      drawRage(S.R, t, clamp(0.45 + 0.5 * aggYank(t), 0, 1) * (1 - 0.8 * ramp(t, T_SNAP, T_UP[1])), 0.3, 0.6 * aggYank(t));
      const hook = drawTruck(xf, ter, RED, 1, 0.5, t), sh = [S.R.sh[1][0], S.R.sh[1][1] - 6];
      if (t < T_SNAP) {
        drawRope([hook, sh], 3.4, ramp(t, 9.5, T_SNAP), 0.45, t);
        drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - ter.h(S.x), held: () => drawRope([sh, S.R.hand[0], S.R.hand[1], [S.R.hand[1][0] + 16, S.R.hand[1][1] + 22]], 3.4, 0) });
      } else { // two loose ends: one whips back past his head, one drops to the ground at the truck
        const a = t - T_SNAP, mid = [lerp(hook[0], sh[0], 0.45), lerp(hook[1], sh[1], 0.45)];
        const fall = eout(clamp(a / 0.5, 0, 1)), g = [hook[0] + 40, FLOOR - ter.h(hook[0] + 40)];
        drawRope([hook, [lerp(mid[0] - 30, g[0], fall), lerp(mid[1] + 20, g[1] - 2, fall)]], 3.4, 0);
        drawFigure(S.P, S.R, { shadowY: FLOOR - ter.h(S.x) });
        if (a < 1.4) {
          const wl = 60 * (1 - eout(clamp(a / 0.9, 0, 1))), tip = [S.R.hand[1][0] - 70 + 120 * eout(clamp(a / 0.35, 0, 1)) + wl * Math.sin(a * 30), S.R.hand[1][1] - 40 + 60 * eout(clamp(a / 0.6, 0, 1))];
          drawRope([S.R.hand[1], [lerp(S.R.hand[1][0], tip[0], 0.5), S.R.hand[1][1] - 30 * (1 - fall)], tip], 3.2, 0);
        }
        drawStars(S.R.head[0], S.R.head[1] - 24, t, win(t, T_DOWN + 0.1, T_UP[1], 0.3));
      }
    } else if (i === 1) {
      const S = egoState(t), cx = carX(t), k = crowdLaugh(t); SR = S.R;
      for (let j = 0; j < 3; j++) { const P = crowdPose(j, t, k), R = rig(BGL_T, BULLY, P); drawBully(P, R, '#4A4A55', '#3A3A44'); }
      drawPool(S.x, FLOOR - ter.h(S.x), GOLD, 0.7);
      const hook = drawTruck(cx, ter, GOLD, 0.2, 0.9, t);
      if (t < T_LETGO + 0.6) { // the string goes slack and drops once he lets go
        const h0 = t < T_LETGO ? S.R.hand[0] : [lerp(S.R.hand[0][0], hook[0] + 40, ramp(t, T_LETGO, T_LETGO + 0.4)), lerp(S.R.hand[0][1], FLOOR - ter.h(hook[0] + 40), ramp(t, T_LETGO, T_LETGO + 0.4))];
        ctx.strokeStyle = 'rgba(230,220,190,0.8)'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(hook[0], hook[1]); ctx.quadraticCurveTo((hook[0] + h0[0]) / 2, Math.max(hook[1], h0[1]) + 10, h0[0], h0[1]); ctx.stroke();
      }
      drawFigure(S.P, S.R, { shadowY: FLOOR - ter.h(S.x), held: () => {
        const ph = t < 14.45 ? S.R.hand[1] : [S.R.hand[1][0] + 60 * ramp(t, 14.45, 14.9), lerp(S.R.hand[1][1], FLOOR - ter.h(S.x + 60) - 4, ein(ramp(t, 14.45, 14.9)))];
        if (t < 17) drawPhone(ph, t < 14.45 ? -0.2 : 1.4 * ramp(t, 14.45, 14.9), t < 14.45);
      } });
      drawStars(S.R.head[0], S.R.head[1] - 24, t, 0.8 * win(t, T_FALL + 0.45, T_EGOUP + 0.3, 0.3));
    } else {
      const S = patState(t), xf = patTruck(t); SR = S.R;
      drawPool(S.x, FLOOR - ter.h(S.x), GREEN, 0.9 + 0.8 * win(t, T_WIN, 33, 0.3));
      const hook = drawTruck(xf, ter, GREEN, 1, 0.5 + 0.5 * win(t, T_WIN, 33, 0.3), t), sh = [S.R.sh[1][0], S.R.sh[1][1] - 6];
      if (t < T_WIN + 0.3) {
        drawRope([hook, sh], 3.4, ramp(t, T_FRAY, T_HEAVE), 0.4, t);
        drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - ter.h(S.x), held: () => drawRope([sh, S.R.hand[0], S.R.hand[1], [S.R.hand[1][0] + 16, S.R.hand[1][1] + 22]], 3.4, 0) });
      } else {
        const g = [S.x - 20, FLOOR - ter.h(S.x - 20)];
        drawRope([hook, [lerp(sh[0], g[0], ramp(t, T_WIN + 0.3, T_WIN + 0.7)), lerp(sh[1], g[1], eout(ramp(t, T_WIN + 0.3, T_WIN + 0.7)))]], 3.4, 0.5, 0.4, t);
        drawFigure(S.P, S.R, { shadowY: FLOOR - ter.h(S.x) });
      }
    }
    if (SR) drawStains(SR, mudK(i, t), bloodK(i, t), t, i);
    drawBursts(BURSTS[i], t);
    drawMotes(vis, t, col, 0.7, i * 5);
  },
  drawScreen(i, t, cam, v) {
    drawRain(v, t, RAIN(t) * (i === 2 ? 1 : 0.6));
    const sz = (1 + 0.8 * cam.fs);
    if (i === 0) {
      const S = aggState(t);
      const sk = ramp(t, T_SNAP, T_SNAP + 0.1) * (1 - ramp(t, T_SNAP + 1.1, T_SNAP + 1.4));
      if (sk > 0) { const [x, y] = camXY(cam, S.x - 40, FLOOR - TER[0].h(S.x) - 190); punch('SNAP!', clamp(x, v.x + 140, v.x + v.w - 160), y, 58 * sz, '#FF2A4A', sk, { rot: -0.12, core: '#FFFFFF', glow: RED }); }
      const ck = ramp(t, T_CRASH, T_CRASH + 0.1) * (1 - ramp(t, T_CRASH + 1.0, T_CRASH + 1.3));
      if (ck > 0) punch('CRASH!', v.x + 150 * sz, v.y + v.h * 0.55, 44 * sz, '#F2F2F6', ck, { rot: 0.15 });
      if (t < T_SNAP) for (const ty of AGG_Y) { const a = t - ty; if (a > 0 && a < 0.45 && ty > 0.5) { const [x, y] = camXY(cam, S.R.head[0] + 34, S.R.head[1] - 34); punch(['HUAH!', 'RAAH!', 'GRR!'][Math.floor(hash(ty) * 3)], x, y, 26 * sz, '#FF5A70', Math.min(1, a * 8), { alpha: 1 - a / 0.45 }); } }
    }
    if (i === 1) {
      const S = egoState(t), heads = [0, 1, 2].map((j) => rig(BGL_T, BULLY, crowdPose(j, t, crowdLaugh(t))).head);
      haTexts(cam, heads.map((h, j) => ({ head: h, k: crowdLaugh, ph: j * 0.19 })), t);
      const fk = ramp(t, 1.25, 1.45) * (1 - ramp(t, 2.5, 2.7));
      if (fk > 0) { const [x, y] = camXY(cam, S.R.head[0] + 10, S.R.head[1] - 46); punch('#1 STRONGEST', x, y, 26 * sz, GOLD, fk, { rot: -0.08 }); }
      const ok = ramp(t, T_FALL + 0.35, T_FALL + 0.5) * (1 - ramp(t, T_FALL + 1.3, T_FALL + 1.6));
      if (ok > 0) { const [x, y] = camXY(cam, S.x + 40, FLOOR - TER[1].h(S.x) - 80); punch('OOPS', x, y, 34 * sz, '#F2F2F6', ok, { rot: 0.15 }); }
    }
    if (i === 2) {
      // time-lapse speed lines while he gains ground
      const sp = win(t, 14.2, 26.0, 0.6) * (1 - win(t, T_SLIP - 0.2, T_SLIP + 1.2, 0.2));
      if (sp > 0.02) {
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(57,255,136,${0.16 * sp})`; ctx.lineWidth = 2;
        ctx.beginPath();
        for (let k = 0; k < 16; k++) { const y = v.y + 80 + hash(k * 2.7) * (v.h - 110), x = v.x + v.w - ((hash(k * 5.1) + t * (1.4 + hash(k))) % 1) * (v.w + 300), l = 60 + 140 * hash(k * 9.1); ctx.moveTo(x, y); ctx.lineTo(x + l, y); }
        ctx.stroke(); ctx.restore();
      }
      const S = patState(t);
      const xk = win(t, T_FRAY + 0.1, T_HEAVE + 0.2, 0.15);
      if (xk > 0) { const [x, y] = camXY(cam, S.x - 100, FLOOR - TER[2].h(S.x) - 150); punch('!', x, y, 60 * sz, '#FFE45C', xk, { glow: '#FFE45C' }); }
      const wk = ramp(t, T_WIN + 0.05, T_WIN + 0.25);
      if (wk > 0) { punch('WIN', v.x + v.w / 2, v.y + v.h * lerp(0.36, 0.3, cam.fs), 110 * sz * 0.8, GREEN, wk, { from: 2.2, core: '#E4FFEF', glow: GREEN, sp: '4px' });
        txt('100 METERS', v.x + v.w / 2, v.y + v.h * lerp(0.36, 0.3, cam.fs) + 80 * sz * 0.8, `700 ${Math.round(24 * sz)}px Outfit`, rgba('#FFFFFF', 0.85 * ramp(t, T_WIN + 0.3, T_WIN + 0.6)), '4px'); }
    }
  },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    add(0, 'bed', 0, 1, { end: SC.DUR - 0.2, keys: [[0, 0.07], [13.8, 0.13], [T_SNAP, 0.15], [T_SNAP + 0.05, 0.04], [17.5, 0.09], [25.5, 0.14], [T_WIN - 0.05, 0.17], [T_WIN, 0.05], [SC.END_T, 0.15]],
      tens: [[11.6, T_SNAP], [T_FRAY, T_WIN]], endT: SC.END_T });
    add(0, 'sub', 0, 0.8); smp(0.05, 'truck_horn', 0, 0.75, { dur: 1.6 });
    // AGGRESSION
    AGG_Y.forEach((ty, k) => { if (ty >= T_SNAP) return; add(ty, 'yank', -0.1, 0.85); add(ty + 0.04, 'creak', -0.1, 0.45 + 0.4 * ramp(ty, 9, T_SNAP), { dur: 0.32 }); if (k % 3 === 1) smp(ty - 0.02, 'strain', -0.1, 0.38, { dur: 0.7 }); });
    for (let s = 0.6; s < T_SNAP; s += 3.9) smp(s, 'truck_roll', -0.15, 0.32, { dur: 4 });
    smp(T_SNAP - 0.02, 'rope_snap', -0.1, 1.0); add(T_SNAP, 'sub', -0.1, 0.9); add(T_SNAP, 'whoomp', -0.1, 0.7); smp(T_SNAP + 0.03, 'scream_a', -0.1, 0.55, { dur: 0.6 });
    add(T_DOWN, 'thud', -0.1, 1.0); smp(T_DOWN + 0.05, 'bonk', -0.1, 0.55); smp(T_SNAP + 0.1, 'truck_roll', -0.35, 0.75, { dur: 1.9 });
    add(T_CRASH, 'slam', -0.6, 1.0); smp(T_CRASH, 'rock_crash', -0.6, 0.55, { dur: 1.6 }); add(T_CRASH, 'sub', -0.6, 0.6);
    add(18.4, 'thud', -0.1, 0.5); add(19.0, 'thud', -0.1, 0.5);
    // EGO
    smp(1.3, 'laugh_group', 0.2, 0.4, { dur: 3.2 }); smp(9.6, 'laugh_group', 0.2, 0.55); smp(10.5, 'laugh_bros', 0.25, 0.45);
    [2.0, 4.8, 7.0].forEach((tt) => add(tt, 'shutter', 0.2, 0.7));
    add(T_LETGO, 'flick', 0.2, 0.35); for (let s = T_LETGO + 0.2; s < T_LETGO + 2.2; s += 0.11) add(s, 'tick', 0.2, 0.18 * (1 - ramp(s, T_LETGO, T_LETGO + 2.4)));
    smp(14.46, 'crowd_ooh', 0.2, 0.45); add(14.9, 'tick', 0.25, 0.6); add(T_FALL + 0.4, 'thud', 0.2, 0.75);
    smp(T_FALL + 0.5, 'laugh_group', 0.2, 0.8); smp(T_FALL + 0.9, 'laugh_bros', 0.25, 0.55);
    for (let s = T_LEAVE + 0.15; s < T_LEAVE + 2.6; s += 0.4) add(s, 'step', 0.2, 0.35);
    // PATIENCE: a footstep on every contact
    { let n0 = null; for (let s = 0.8; s < T_WIN; s += 1 / 240) { const n = Math.floor((patX(s) / 18 - Math.PI / 2) / Math.PI); if (n0 !== null && n !== n0) add(s, 'step', 0.1, 0.4 + 0.2 * ramp(s, 24, 29)); n0 = n; } }
    for (let s = 0.9; s < T_WIN; s += 3.9) smp(s, 'truck_roll', 0.1, 0.22, { dur: 4 });
    for (let s = 17.4; s < SC.END_T; s += 5.6) smp(s, 'rain', 0, 0.42 * (s < 18 ? 0.7 : 1), { dur: 6 });
    add(T_SLIP + 0.3, 'thud', 0.1, 0.6); smp(T_SLIP + 0.35, 'strain', 0.1, 0.6, { dur: 1.2 });
    for (let k = 0; k < 7; k++) add(T_FRAY + 0.4 * k, 'creak', 0.1, 0.5, { dur: 0.3 });
    smp(T_HEAVE - 0.05, 'strain', 0.1, 0.85, { dur: 1.1 }); add(T_HEAVE - 0.6, 'riser', 0, 0.7, { dur: T_WIN - T_HEAVE + 0.6 });
    add(T_WIN, 'lock', 0, 1.0, { tone: 'gold' }); smp(T_WIN, 'victory_hit', 0, 0.95); add(T_WIN + 0.03, 'whoomp', 0, 0.8);
    // end card
    add(SC.END_T, 'whoomp', 0, 0.9); add(SC.END_T, 'sub', 0, 0.8); add(SC.END_T + 0.05, 'shimmer', 0, 0.6);
    [0, 1, 2].forEach((j) => add(SC.END_T + 0.12 + 0.32 * j, 'tick', 0, 0.5));
    return ev;
  },
};
const BGL_T = { i: 9 };

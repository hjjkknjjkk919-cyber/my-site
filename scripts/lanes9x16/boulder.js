/* BOULDER — "WHO GETS IT TO THE TOP?": AGGRESSION rams the boulder, gets rolled over and breaks his hand on it,
   EGO kicks a pebble and quits on a real rock, PATIENCE pushes steadily, asks DISCIPLINE for help, together they
   send it over the summit. Scene object SC is read by engine.js. */
'use strict';
function hillH(x0, gr) { return (x) => (x < x0 ? 0 : x < x0 + 200 ? gr * (x - x0) * (x - x0) / 400 : gr * (x - x0 - 100)); }
function hillD(x0, gr) { return (x) => (x < x0 ? 0 : x < x0 + 200 ? gr * (x - x0) / 200 : gr); }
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

// ------------------------------------------------------------------ terrain: a long climb, a rounded summit, a cliff-like drop
const XB0 = 150, GR = 0.36, XS = 1500, RS = 80, GD = 1.1, R_B = 64, BX0 = 300;
const H1 = hillH(XB0, GR), D1 = hillD(XB0, GR), HA = H1(XS - RS);
const terH = (x) => { if (x <= XS - RS) return H1(x); const u = Math.min(x - (XS - RS), 2 * RS); let h = HA + GR * u - (GR + GD) * u * u / (4 * RS); if (x > XS + RS) h -= GD * (x - XS - RS); return h; };
const terD = (x) => (x <= XS - RS ? D1(x) : x < XS + RS ? lerp(GR, -GD, (x - (XS - RS)) / (2 * RS)) : -GD);
const TER = { h: terH, d: terD };
const LL = [0, 1, 2].map((i) => ({ i, C: [CH_AGG, CH_EGO, CH_PAT][i], x: 0, color: [RED, GOLD, GREEN][i] }));
const LD = { i: 3, C: CH_DISC, x: 0, color: CYAN };
const pctOf = (bx) => clamp((bx - BX0) / (XS - BX0) * 100, 0, 100);
const bxOf = (p) => BX0 + p / 100 * (XS - BX0);
// boulder centre for a ground contact point x
const bcen = (bx, r = R_B) => { const a = Math.atan(terD(bx)); return [bx - r * Math.sin(a), FLOOR - terH(bx) - r * Math.cos(a)]; };

// ------------------------------------------------------------------ timeline
// AGGRESSION: rams it (1.0), falls; pushes it to 50 % (3.3-5.9), it rolls back over him (6.4-), he chases it, punches it (12.35), sits
const A_HIT = 1.0, A_UP0 = [2.2, 2.9], A_PUSH = [3.3, 5.9], A_ROLL = 6.4, A_FLAT1 = 9.0, A_UP1 = [9.35, 10.0], A_RUN = [10.2, 12.0], A_PUNCH = 12.35, A_SIT = [13.8, 14.6];
const ROLL = (() => { // boulder rolls back down from 50 %, decelerates on the flat (integrated once)
  const out = [], dt = 1 / 600; let x = bxOf(45), v = 0;
  for (let t = A_ROLL; t <= 40; t += dt) { const a = x > XB0 ? -760 * terD(x) / GR * 0.36 * 2.0 : (v < 0 ? 1900 : 0); v += a * dt; if (x <= XB0 && v > 0) v = 0; x += v * dt; out.push(x); }
  return out;
})();
const aggBX = (t) => (t < A_ROLL ? kfv([[0, BX0], [A_PUSH[0], BX0], [A_PUSH[1], bxOf(50)], [A_ROLL, bxOf(45)]], t) : ROLL[clamp(Math.round((t - A_ROLL) * 600), 0, ROLL.length - 1)]);
const A_STOP = ROLL[ROLL.length - 1];
// AGG x when standing behind the boulder (contact - R - arms) is solved by pushPose; his own path otherwise:
const A_PX = bxOf(45) - R_B - 46; // where he stands when the boulder comes back
const T_OVER = (() => { for (let t = A_ROLL; t < 12; t += 1 / 600) if (aggBX(t) < A_PX + 10) return t; return 7; })();
const A_RUN_END = A_STOP + R_B + 44;
const aggRunX = (t) => lerp(A_PX, A_RUN_END, sine(ramp(t, A_RUN[0], A_RUN[1])) * 0.15 + ramp(t, A_RUN[0], A_RUN[1]) * 0.85);

// EGO: walks in, kicks a pebble (1.15) "FIRST!", it rolls back into a crack (3.6-4.5), tries a real rock, slips (8.6), quits (11.2)
const E_KICK = 1.15, E_ROCK = 640, E_SLIP = 8.6, E_UP = [9.8, 10.6], E_LEAVE = 11.2, CRACK_X = 236;
const egoX = (t) => (t < E_LEAVE ? kfv([[0, -150], [0.2, -150], [1.0, 96], [4.8, 96], [6.1, E_ROCK - R_B - 50], [8.6, E_ROCK - R_B - 50], [8.75, E_ROCK - R_B - 62]], t) : E_ROCK - R_B - 62 - 160 * (t - E_LEAVE));
const pebX = (t) => (t < E_KICK ? 128 : t < 1.7 ? lerp(128, 360, eout(ramp(t, E_KICK, 1.7))) : t < 3.6 ? 360 : lerp(360, CRACK_X, ein(ramp(t, 3.6, 4.3))));

// PATIENCE: steady, slips at 90 % (22.0), calls for help (23.0), DISCIPLINE runs in (23.5-25.0), both push to the top (28.4)
const T_SLIP = 22.0, T_HELP = 23.0, D_RUN = [23.5, 25.0], T_BOTH = 25.3, T_TOP = 28.4, T_BOOM = 29.9, T_WIN = 29.95;
const PAT_K = [[0, 0], [0.6, 0], [6, 10], [12, 30], [18, 60], [21.9, 90], [22.0, 90], [22.45, 82], [T_BOTH, 81.5], [26.4, 88], [27.4, 95], [T_TOP, 100]];
const patBX = (t) => (t <= T_TOP ? bxOf(kfv(PAT_K, t)) : XS + 260 * (t - T_TOP) + 0.5 * 1500 * Math.pow(t - T_TOP, 2));
const patPct = (t) => kfv(PAT_K, Math.min(t, T_TOP));

// ------------------------------------------------------------------ props
const ROCK_V = Array.from({ length: 15 }, (_, j) => 1 + 0.09 * (hash(j * 7.7) - 0.5) * 2 - (j % 4 === 0 ? 0.05 : 0));
function drawBoulder(c, r, rot, col, glowA, t, crack = 0) {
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
  if (crack > 0) { ctx.strokeStyle = rgba('#FFFFFF', 0.5 * crack); ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(-r * 0.9, -r * 0.05); ctx.lineTo(-r * 0.55, r * 0.05); ctx.lineTo(-r * 0.4, -r * 0.12); ctx.lineTo(-r * 0.15, 0); ctx.stroke(); }
  ctx.restore();
}
function drawPebble(x, rot, col, a = 1, drop = 0) {
  const c = bcen(x, 9); ctx.save(); ctx.globalAlpha = a; ctx.translate(c[0], c[1] + drop); ctx.rotate(rot);
  ctx.fillStyle = '#26262E'; ctx.beginPath(); for (let j = 0; j < 7; j++) { const an = j / 7 * Math.PI * 2, rr = 9 * (0.85 + 0.3 * hash(j * 2.3)); ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr); } ctx.closePath(); ctx.fill();
  glow(col, 8, 0.8); ctx.strokeStyle = rgba(col, 0.8); ctx.lineWidth = 1.4; ctx.stroke(); noGlow(); ctx.restore(); ctx.globalAlpha = 1;
}
function drawCrack(x) {
  const y = FLOOR - terH(x);
  ctx.fillStyle = '#000000'; ctx.beginPath(); ctx.moveTo(x - 22, y + 1); ctx.lineTo(x - 6, y + 4); ctx.lineTo(x - 3, y + 40); ctx.lineTo(x + 4, y + 5); ctx.lineTo(x + 20, y + 1); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 1; ctx.stroke();
}
function drawSummit(vis, col, t, done) {
  const x = XS, y = FLOOR - terH(x);
  if (x < vis.x0 - 100 || x > vis.x1 + 100) return;
  ctx.fillStyle = '#1A1A22'; ctx.fillRect(x - 3, y - 170, 5, 170);
  const wv = Math.sin(t * 6) * 6;
  ctx.fillStyle = done ? rgba(col, 0.95) : '#2A2A33'; glow(done ? col : '#000000', done ? 16 : 0, 0.9);
  ctx.beginPath(); ctx.moveTo(x + 2, y - 170); ctx.quadraticCurveTo(x + 40, y - 160 + wv, x + 74, y - 156); ctx.lineTo(x + 70, y - 132); ctx.quadraticCurveTo(x + 40, y - 138 + wv, x + 2, y - 128); ctx.closePath(); ctx.fill(); noGlow();
  txt('TOP', x + 36, y - 196, '700 22px Outfit', rgba(done ? col : '#FFFFFF', done ? 1 : 0.55), '3px');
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
function standBase(L, x, dist, ws, yaw = SIDE) {
  const C = L.C, P = basePose(L);
  P.yaw = yaw; P.x = x; P.yo = -terH(x); P.bar = 'none'; P.kneeOut = 0.35; P.handW = [1, 1];
  walkLegs(P, C, dist, ws); slopeFeet(P, C, terD(x));
  P.handAlt = [hangOff(C, -1, P.swing[0]), hangOff(C, 1, P.swing[1])];
  return P;
}
// lean into the boulder; feet placed so the shoulders sit `reach` behind the contact points, hands on its back face
function pushPose(L, P, bx, reach = 48, a1 = 0.12, a2 = 0.5) {
  const c = bcen(bx), tg = [a1, a2].map((a) => [c[0] - R_B * Math.cos(a), c[1] - R_B * Math.sin(a)]);
  for (let k = 0; k < 2; k++) { const R0 = rig(L, L.C, P); P.x += tg[1][0] - reach - R0.sh[1][0]; P.yo = -terH(P.x); }
  return aimHands(L, L.C, P, [tg[1], tg[0]]);
}
function aggState(t) {
  const L = LL[0], C = L.C;
  let P, R, rot = 0, grip = [false, false], flat = 1;
  if (t < A_HIT) { // runs at it
    const x = lerp(-150, BX0 - R_B - 44, ramp(t, 0.25, A_HIT));
    P = standBase(L, x, x * 1.3, sine(ramp(t, 0.2, 0.45)));
    P.lean = 0.3; P.eyes = 'angry'; P.mouth = 0.6; P.swing = [P.swing[0] * 2, P.swing[1] * 2];
    P.handAlt = [[-4, -36, 28 + P.swing[0] * 1.2], [4, -36, 28 + P.swing[1] * 1.2]];
    R = rig(L, C, P);
  } else if (t < A_PUSH[0]) { // bounces off, falls on his back, gets up
    const x = BX0 - R_B - 44 - 40 * eout(ramp(t, A_HIT, A_HIT + 0.3));
    P = standBase(L, x, 0, 0);
    const up = sine(ramp(t, A_UP0[0], A_UP0[1]));
    rot = -fallPose(P, C, t - A_HIT, 0.36, true, 1.45 + Math.atan(terD(x))) * (1 - up);
    if (t > A_UP0[0]) { P.eyes = 'angry'; P.mouth = 0.3; P.d = lerp(0.12, 0.3, up); }
    if (t > A_UP0[1]) { const k = sine(ramp(t, A_UP0[1], A_PUSH[0])); P.handAlt = [arcLerp(P.handAlt[0], [-4, -10, 40], k), arcLerp(P.handAlt[1], [4, -6, 40], k)]; }
    R = rig(L, C, P);
  } else if (t < T_OVER) { // pushes in rage, stalls, the rock comes back
    const bx = aggBX(t), m = (bxOf(50) - bx);
    P = standBase(L, bx - 120, bx * 1.5, t < A_PUSH[1] ? 1 : 0.2);
    P.lean = 0.55; P.d = 0.35; P.eyes = t < A_PUSH[1] ? 'scream' : 'wide'; P.mouth = t < A_PUSH[1] ? 0.85 : 0.7;
    P.roll = 0.05 * noise(t * 9); P.shrug = 2.5;
    R = pushPose(L, P, bx, 44 + 0.05 * m); grip = [true, true];
  } else { // run over → pancake → pops back → chases → punches → sits
    const flatK = ramp(t, T_OVER - 0.05, T_OVER + 0.05), pop = t > A_FLAT1 ? t - A_FLAT1 : -1;
    flat = pop < 0 ? lerp(1, 0.22, flatK) : 1 + 0.35 * Math.exp(-pop * 6) * Math.sin(pop * 20) - 0.78 * Math.exp(-pop * 30);
    const ux = t < A_RUN[0] ? A_PX : aggRunX(t), facing = t > A_UP1[1] ? -SIDE : SIDE;
    const run = t > A_RUN[0] && t < A_RUN[1] + 0.1 ? sine(ramp(t, A_RUN[0], A_RUN[0] + 0.2)) * (1 - ramp(t, A_RUN[1] - 0.1, A_RUN[1] + 0.1)) : 0;
    P = standBase(L, ux, Math.abs(ux - A_PX) * 1.2, run, facing);
    const up = sine(ramp(t, A_UP1[0], A_UP1[1]));
    rot = -fallPose(P, C, t - (T_OVER - 0.12), 0.14, true, 1.45 + Math.atan(terD(ux))) * (1 - up);
    if (t > A_FLAT1) { P.eyes = 'wide'; P.mouth = 0.4; }
    if (t > A_UP1[0]) { P.eyes = 'scream'; P.mouth = 0.8 * (1 - ramp(t, 10.6, 10.9)) + 0.2; P.d = lerp(P.d, 0.2, up); P.handAlt = [arcLerp(P.handAlt[0], [-6, -32, 30], up), arcLerp(P.handAlt[1], [6, -32, 30], up)]; }
    if (run > 0) { P.lean = 0.35; P.eyes = 'angry'; P.mouth = 0.5; P.handAlt = [[-4, -36, 28 + P.swing[0] * 1.2], [4, -36, 28 + P.swing[1] * 1.2]]; }
    if (t > A_RUN[1]) { // wind-up and punch (facing -x: forward is toward the rock)
      const wu = sine(ramp(t, A_RUN[1], A_PUNCH - 0.12)), hit = eout(ramp(t, A_PUNCH - 0.12, A_PUNCH)), back = sine(ramp(t, A_PUNCH + 0.05, A_PUNCH + 0.4));
      P.lean = 0.25 + 0.2 * hit; P.eyes = 'angry'; P.mouth = 0.6;
      let pr = arcLerp([6, -30, 30], [10, -4, -44], wu); pr = arcLerp(pr, [4, -2, 62], hit); pr = arcLerp(pr, [8, -20, 40], back);
      P.handAlt = [[-6, -30, 30], pr];
      if (t > A_PUNCH) { P.eyes = 'scream'; P.mouth = 1; P.headPitch = -0.3; }
      if (t > A_PUNCH + 0.5) { // holds the hand, hops
        const hop = Math.abs(Math.sin((t - A_PUNCH - 0.5) * 9)) * (1 - ramp(t, A_SIT[0] - 0.2, A_SIT[0]));
        P.yo -= 9 * hop; P.handAlt = [[10, -22, 42], [-2, -18, 44]]; P.eyes = 'scream'; P.mouth = 0.7; P.headPitch = 0.1;
        P.roll = 0.08 * Math.sin(t * 9);
      }
      if (t > A_SIT[0]) { // drops to his knees, head down
        const s = sine(ramp(t, A_SIT[0], A_SIT[1]));
        P.d = lerp(P.d, 1, s); P.lean = lerp(P.lean, 0.5, s); P.headPitch = lerp(0.1, 0.65, s); P.eyes = s > 0.5 ? 'sad' : P.eyes; P.mouth = lerp(0.7, 0.15, s);
        P.feet = [[-6, 5, -24], [6, 5, -20]]; slopeFeet(P, C, -terD(ux));
        P.shrug = 1 + 0.8 * Math.sin(t * 2 * Math.PI * 0.8) * s;
      }
    }
    P.rot = rot; P.pivot = 'feet';
    R = rig(L, C, P);
    return { P, R, x: P.x, grip, flat };
  }
  P.rot = rot; P.pivot = 'feet';
  if (rot) R = rig(L, C, P);
  return { P, R, x: P.x, grip, flat };
}
function egoState(t) {
  const L = LL[1], C = L.C, x = egoX(t);
  const moving = t < 1.0 ? win(t, 0.2, 1.0, 0.2) : (t > 4.8 && t < 6.1 ? win(t, 4.8, 6.1, 0.25) : 0);
  const facing = t > E_UP[1] ? -SIDE : SIDE;
  const P = standBase(L, x, Math.abs(x + 150) * (t > E_LEAVE ? -1 : 1), moving, facing);
  P.d = 0.05; P.lean = -0.04; P.eyes = 'slit'; P.mouth = 0.1; P.blink = blinkAt(t, 3.1, 0.4);
  let rot = 0, grip = [false, false], R;
  // kick: right foot swings forward and up
  const kk = win(t, E_KICK - 0.2, E_KICK + 0.25, 0.15);
  if (kk > 0) { P.feet[1] = [4, 5 + 26 * kk, 6 + 34 * kk]; P.feet[0] = [-6, 5, -6]; P.lean = -0.12 * kk; P.handAlt = [[-16, -40, -10], [14, -40, 10]]; }
  // victory pose: "FIRST!"
  const vp = win(t, 1.45, 3.5, 0.25);
  if (vp > 0) { P.handAlt = [arcLerp(P.handAlt[0], [-16, 56, 8], vp), arcLerp(P.handAlt[1], [16, 56, 8], vp)]; P.eyes = vp > 0.5 ? 'laugh' : P.eyes; P.mouth = 0.4 * vp; P.headPitch = -0.2 * vp; P.shrug = 2 * vp; }
  if (t > 3.6 && t < 4.9) { P.headYaw = 0.9 * sine(ramp(t, 3.6, 3.9)); P.headPitch = 0.35; P.eyes = 'wide'; P.mouth = 0.3; }
  if (t > 6.1 && t < E_SLIP + 0.01) { // strains on the real rock: nothing moves
    const k = sine(ramp(t, 6.1, 6.4));
    P.lean = lerp(P.lean, 0.5, k); P.d = lerp(0.05, 0.32, k); P.eyes = 'scream'; P.mouth = 0.6 + 0.3 * Math.abs(Math.sin(t * 7));
    P.roll = 0.04 * noise(t * 11); P.shrug = 2.5 * k;
    R = pushPose(L, P, E_ROCK, 46); grip = [k > 0.5, k > 0.5];
  }
  if (t > E_SLIP) { // feet skid back, face-plants
    const up = sine(ramp(t, E_UP[0], E_UP[1]));
    P.lean = 0.5; P.d = 0.32;
    rot = fallPose(P, C, t - E_SLIP, 0.42, false, 1.42 - Math.atan(terD(x))) * (1 - up);
    if (t > E_SLIP + 0.9) { P.eyes = 'sad'; P.mouth = 0.15; }
    if (t > E_UP[1]) { // throws his hands down and walks off
      const th = win(t, E_UP[1], E_LEAVE + 0.2, 0.15);
      P.handAlt = [arcLerp(hangOff(C, -1), [-16, -40, 8], th), arcLerp(hangOff(C, 1), [16, -40, 8], th)];
      P.eyes = 'sad'; P.mouth = 0.15; P.headPitch = 0.3; P.headYaw = 0.6 * th;
    }
    if (t > E_LEAVE) {
      const ws = sine(ramp(t, E_LEAVE, E_LEAVE + 0.3));
      walkLegs(P, C, 160 * (t - E_LEAVE), ws); slopeFeet(P, C, -terD(x));
      P.handAlt = [vadd(hangOff(C, -1), [0, 0, P.swing[0]]), vadd(hangOff(C, 1), [0, 0, P.swing[1]])];
    }
  }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rot || !R ? rig(L, C, P) : R, x: P.x, grip };
}
function patState(t) {
  const L = LL[2], C = L.C, bx = patBX(Math.min(t, T_TOP)), v = (patBX(t + 0.05) - patBX(t - 0.05)) / 0.1;
  const after = t > T_TOP;
  const P = standBase(L, bx - 120, bx * 1.2, after ? 0 : clamp(Math.abs(v) / 25, 0, 1));
  P.lean = 0.62; P.d = 0.3; P.eyes = 'flat'; P.mouth = 0.12; P.blink = blinkAt(t, 3.6, 1.3); P.shrug = 1.4 + 0.6 * Math.sin(t * 4);
  let R, grip = [true, true], reach = 46;
  const sl = win(t, T_SLIP, T_BOTH + 0.4, 0.3);
  if (sl > 0) { P.d = lerp(P.d, 0.75, sl); P.lean += 0.12 * sl; P.eyes = 'scream'; P.mouth = lerp(0.12, 0.75, sl); P.roll = 0.05 * noise(t * 10) * sl; }
  const hp = win(t, T_HELP, 24.9, 0.25);
  if (hp > 0) { P.headYaw = -1.1 * hp; P.headPitch = -0.15 * hp; P.mouth = Math.max(P.mouth, 0.9 * hp); }
  if (t > T_BOTH && !after) { P.eyes = 'angry'; P.mouth = 0.55 + 0.3 * Math.abs(Math.sin(t * 5)); P.d = 0.4; P.lean = 0.68; }
  if (!after) R = pushPose(L, P, bx, reach);
  else { // the rock goes over: stumbles a step forward, straightens, fist up at the crash
    const k = sine(ramp(t, T_TOP, T_TOP + 0.5)), x0 = bxOf(100) - R_B - 70, x = lerp(x0, XS - 36, eout(ramp(t, T_TOP, T_TOP + 0.6)));
    const P2 = standBase(L, x, x * 1.2, win(t, T_TOP, T_TOP + 0.6, 0.15));
    P2.lean = lerp(0.6, 0.05, k); P2.d = lerp(0.3, 0.05, k); P2.eyes = 'wide'; P2.mouth = 0.5; P2.headPitch = 0.35 * k;
    const w = sine(ramp(t, T_WIN, T_WIN + 0.4));
    if (t > T_WIN) { P2.handAlt = [hangOff(C, -1), arcLerp(hangOff(C, 1), [6, 56, 10], w)]; P2.eyes = 'slit'; P2.mouth = 0.35; P2.headPitch = lerp(0.35, -0.15, w); P2.headYaw = -0.7 * w; }
    P2.rot = 0; grip = [false, false];
    return { P: P2, R: rig(L, C, P2), x: P2.x, grip, bx: patBX(t) };
  }
  P.rot = 0;
  return { P, R, x: P.x, grip, bx };
}
// DISCIPLINE: runs in from the left, plants his hands lower on the rock, pushes with PATIENCE
function discState(t) {
  const L = LD, C = L.C;
  if (t < D_RUN[0]) return null;
  const pat = patState(t), bx = pat.bx;
  if (t > T_TOP) { // stumbles forward next to him, fist up
    const k = sine(ramp(t, T_TOP, T_TOP + 0.5)), x = lerp(bxOf(100) - R_B - 76, XS - 64, eout(ramp(t, T_TOP + 0.05, T_TOP + 0.7)));
    const P = standBase(L, x, x * 1.2, win(t, T_TOP, T_TOP + 0.7, 0.15));
    P.lean = lerp(0.6, 0.05, k); P.d = lerp(0.35, 0.05, k); P.eyes = 'wide'; P.mouth = 0.5; P.headPitch = 0.35 * k;
    const w = sine(ramp(t, T_WIN + 0.08, T_WIN + 0.5));
    if (t > T_WIN) { P.handAlt = [arcLerp(hangOff(C, -1), [-6, 56, 10], w), hangOff(C, 1)]; P.eyes = 'slit'; P.mouth = 0.35; P.headPitch = lerp(0.35, -0.15, w); P.headYaw = -0.5 * w; }
    return { P, R: rig(L, C, P), x: P.x, grip: [false, false] };
  }
  const xEnd = bx - R_B - 60, x = lerp(xEnd - 620, xEnd, ramp(t, D_RUN[0], D_RUN[1]));
  if (t < D_RUN[1]) {
    const P = standBase(L, x, x * 1.3, sine(ramp(t, D_RUN[0], D_RUN[0] + 0.15)));
    P.lean = 0.35; P.eyes = 'angry'; P.mouth = 0.3; P.handAlt = [[-4, -36, 28 + P.swing[0] * 1.2], [4, -36, 28 + P.swing[1] * 1.2]];
    return { P, R: rig(L, C, P), x, grip: [false, false] };
  }
  const P = standBase(L, xEnd, bx * 1.2, t > T_BOTH ? 1 : 0);
  P.lean = 0.7; P.d = 0.42; P.eyes = 'angry'; P.mouth = 0.4 + 0.3 * Math.abs(Math.sin(t * 5 + 1)); P.shrug = 1.8;
  const k = sine(ramp(t, D_RUN[1], T_BOTH));
  const R = pushPose(L, P, bx, lerp(64, 50, k), 0.0, 0.3);
  return { P, R, x: P.x, grip: [k > 0.5, k > 0.5] };
}
function crowdPose(j, t, k) {
  const P = basePose({ x: -300 + 40 * j, C: BULLY, color: '#4A4A55' });
  P.s = 0.72; P.yo = -34; P.bar = 'none'; P.headYaw = 0.55; P.lean = 0.06; P.eyes = 'dot'; P.kneeOut = 0.3;
  P.handW = [1, 1]; P.handAlt = [[5, -30, 11], [-5, -30, 11]];
  if (k > 0) { laughMod(P, t, k, j * 1.3); P.handAlt = [arcLerp(P.handAlt[0], [-4, -30, 14], k), arcLerp(P.handAlt[1], [36, -6, 28], k * (j !== 1 ? 1 : 0))]; }
  return P;
}
const crowdLaugh = (t) => Math.max(win(t, 1.6, 4.0, 0.3), win(t, 4.4, 6.0, 0.3), win(t, 9.0, 14.0, 0.3), 0.5 * win(t, 14, 33, 0.5));
const BGL = { i: 9 };

// ------------------------------------------------------------------ bursts
const BURSTS = [[], [], []];
{
  const g = (x) => FLOOR - terH(x);
  BURSTS[0].push({ t0: A_HIT, x: BX0 - R_B, y: g(BX0) - 70, n: 18, kind: 'spark', sp: 360, life: 0.4, size: 1.5, seed: 1, c: '#FFE6B0' });
  BURSTS[0].push({ t0: A_HIT + 0.36, x: BX0 - R_B - 120, y: g(BX0 - 180), n: 18, kind: 'dust', sp: 200, life: 0.8, size: 11, seed: 2, g: 0, up: 30 });
  for (let k = 0; k < 6; k++) { const tt = A_PUSH[0] + 0.45 * k; BURSTS[0].push({ t0: tt, x: aggBX(tt) - R_B - 90, y: g(aggBX(tt) - R_B - 90), n: 7, kind: 'dust', sp: 140, life: 0.6, size: 9, seed: 10 + k, g: 0, up: 20 }); }
  BURSTS[0].push({ t0: T_OVER, x: A_PX, y: g(A_PX), n: 30, kind: 'dust', sp: 320, life: 1.1, size: 16, seed: 3, g: 0, up: 50 });
  BURSTS[0].push({ t0: A_FLAT1, x: A_PX, y: g(A_PX) - 10, n: 16, kind: 'white', sp: 240, life: 0.4, size: 4, seed: 4, g: 0 });
  BURSTS[0].push({ t0: A_PUNCH, x: A_STOP + R_B * 0.9, y: g(A_STOP) - R_B, n: 22, kind: 'spark', sp: 420, life: 0.45, size: 1.6, seed: 5, c: '#FFE6B0' });
  BURSTS[0].push({ t0: A_PUNCH, x: A_STOP + R_B * 0.9, y: g(A_STOP) - R_B, n: 10, kind: 'chip', sp: 300, life: 0.8, size: 3, seed: 6, g: 900, c: '#3A3A44' });
  BURSTS[1].push({ t0: E_KICK, x: 128, y: g(128) - 8, n: 10, kind: 'dust', sp: 150, life: 0.6, size: 8, seed: 7, g: 0, up: 20 });
  BURSTS[1].push({ t0: 4.3, x: CRACK_X, y: g(CRACK_X), n: 8, kind: 'dust', sp: 90, life: 0.6, size: 7, seed: 8, g: 0, up: 30 });
  BURSTS[1].push({ t0: E_SLIP + 0.42, x: egoX(E_SLIP) + 60, y: g(egoX(E_SLIP) + 60), n: 20, kind: 'dust', sp: 220, life: 0.9, size: 12, seed: 9, g: 0, up: 30 });
  for (let k = 0; k < 5; k++) { const tt = 6.5 + 0.4 * k; BURSTS[1].push({ t0: tt, x: egoX(tt) + 40, y: g(egoX(tt)) - 150, n: 3, kind: 'sweat', sp: 90, life: 0.6, size: 3, seed: 20 + k, g: 700, c: '#9FD8FF' }); }
  for (let k = 0; k < 40; k++) { const tt = 1 + 0.75 * k; if (tt > T_TOP) break; const bx = patBX(tt); BURSTS[2].push({ t0: tt, x: bx - R_B - 100, y: g(bx - R_B - 100), n: 5, kind: 'dust', sp: 110, life: 0.6, size: 8, seed: 30 + k, g: 0, up: 16 }); }
  BURSTS[2].push({ t0: T_SLIP + 0.1, x: bxOf(88) - R_B - 110, y: g(bxOf(88) - R_B - 110), n: 22, kind: 'dust', sp: 240, life: 0.9, size: 12, seed: 71, g: 0, up: 30 });
  BURSTS[2].push({ t0: T_SLIP + 0.1, x: bxOf(88) - R_B * 0.2, y: g(bxOf(88)), n: 14, kind: 'chip', sp: 260, life: 0.8, size: 3, seed: 72, g: 900, c: '#3A3A44' });
  BURSTS[2].push({ t0: D_RUN[1], x: bxOf(81.5) - R_B - 140, y: g(bxOf(81.5) - R_B - 140), n: 18, kind: 'dust', sp: 200, life: 0.8, size: 11, seed: 73, g: 0, up: 30 });
  BURSTS[2].push({ t0: T_TOP, x: XS, y: g(XS), n: 26, kind: 'dust', sp: 260, life: 1.0, size: 14, seed: 74, g: 0, up: 40 });
  BURSTS[2].push({ t0: T_BOOM, x: XS + 360, y: g(XS) + 40, n: 60, kind: 'dust', sp: 520, life: 2.0, size: 30, seed: 75, g: -160, up: 220 });
  BURSTS[2].push({ t0: T_BOOM, x: XS + 360, y: g(XS) + 20, n: 40, kind: 'chip', sp: 700, life: 1.4, size: 4, seed: 76, g: 1100, c: '#3A3A44' });
  BURSTS[2].push({ t0: T_WIN, x: XS - 40, y: g(XS) - 160, n: 70, kind: 'confetti', sp: 520, life: 2.2, size: 5, seed: 77, g: 520, up: 260, cols: [GREEN, CYAN, '#FFFFFF', '#FFE45C'] });
}

const mudK = (i, t) => clamp([0.1 + 0.5 * ramp(t, T_OVER, T_OVER + 0.4) + 0.2 * ramp(t, A_HIT + 0.3, A_HIT + 0.8), 0.08 + 0.55 * ramp(t, E_SLIP + 0.4, E_SLIP + 0.9), 0.08 + 0.1 * ramp(t, 5, 22) + 0.4 * ramp(t, T_SLIP + 0.2, T_SLIP + 0.8) + 0.2 * ramp(t, T_BOTH, T_TOP)][i], 0, 1);
const bloodK = (i, t) => [0.8 * ramp(t, A_PUNCH + 0.05, A_PUNCH + 0.5) + 0.2 * ramp(t, T_OVER, T_OVER + 0.5), 0.5 * ramp(t, E_SLIP + 0.5, E_SLIP + 1.0), 0.6 * ramp(t, T_SLIP + 0.3, T_SLIP + 0.9)][i];
{ const g = (x) => FLOOR - terH(x), mud = (i, t0, x, n, seed, sp = 380) => BURSTS[i].push({ t0, x, y: g(x) - 6, n, kind: 'chip', sp, life: 1.0, size: 4.5, seed, g: 1000, c: MUD });
  mud(0, A_HIT + 0.36, BX0 - R_B - 140, 24, 90); mud(0, T_OVER, A_PX, 30, 91, 420); mud(1, E_SLIP + 0.42, egoX(E_SLIP) + 60, 34, 92, 430); mud(2, T_SLIP + 0.1, bxOf(88) - R_B - 110, 24, 93);
  BURSTS[0].push({ t0: A_PUNCH, x: A_STOP + R_B * 0.9, y: g(A_STOP) - R_B, n: 12, kind: 'chip', sp: 200, life: 0.8, size: 2.6, seed: 94, g: 900, c: BLOOD }); }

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
const pop = (t, a, b) => ramp(t, a, a + 0.1) * (1 - ramp(t, b - 0.25, b));
function crackLines(v, k, seed) { // lane border cracks after the crash
  if (k <= 0) return;
  ctx.save(); ctx.beginPath(); ctx.rect(v.x + 2, v.y + 2, v.w - 4, v.h - 4); ctx.clip(); ctx.globalAlpha = k; ctx.strokeStyle = 'rgba(255,255,255,0.85)'; ctx.lineWidth = 1.6; glow('#FFFFFF', 8, 0.7);
  for (let c = 0; c < 3; c++) {
    const corner = [[v.x, v.y], [v.x + v.w, v.y], [v.x + v.w, v.y + v.h], [v.x, v.y + v.h]][Math.floor(hash(seed + c * 3.1) * 4)];
    let [x, y] = corner; const dx = x < v.x + 1 ? 1 : -1, dy = y < v.y + 1 ? 1 : -1;
    ctx.beginPath(); ctx.moveTo(x, y);
    for (let s = 0; s < 6; s++) { x += dx * (14 + 26 * hash(seed + c + s * 1.3)); y += dy * (8 + 22 * hash(seed + c * 2 + s * 2.1)); ctx.lineTo(x, y); }
    ctx.stroke();
  }
  noGlow(); ctx.restore();
}

// ------------------------------------------------------------------ the scene
const SC = {
  NAME: 'mindset_boulder_push_9x16', DUR: 34.4, END_T: 31.9,
  LAYOUT: { x: 32, y: 230, w: 1016, h: 400, gap: 50, r: 12, hud: true, outer: true }, END_DIM: 0.7,
    LANES: [{ name: 'AGGRESSION', color: RED }, { name: 'EGO', color: GOLD }, { name: 'PATIENCE', color: GREEN }],
  FS_WIN: [[0, 6.2, 9.6], [2, 22.1, 29.6], [2, 30.5, 32.0]],
  END: [['AGGRESSION CRASHES.', '#FFFFFF', 800, 54], ['EGO QUITS.', '#FFFFFF', 885, 54], ['PATIENCE + DISCIPLINE', GREEN, 1000, 62], ['MOVE MOUNTAINS.', CYAN, 1080, 70]],
  STILLS: { 410: 'boulder_frame_07_rolled_fullscreen.png', 1420: 'boulder_frame_24_help_fullscreen.png', 1800: 'boulder_frame_30_crash_fullscreen.png' },
  progress(i, t) {
    if (i === 0) { const p = pctOf(aggBX(t)); return { label: Math.round(p) + '%', frac: p / 100, fail: ramp(t, A_PUNCH + 0.3, A_PUNCH + 0.7), tag: 'CRUSHED' }; }
    if (i === 1) { const p = t < 1.7 ? 0 : t < 3.6 ? 2 : 0; return { label: p + '%', frac: p / 100, fail: ramp(t, E_LEAVE, E_LEAVE + 0.4), tag: 'QUIT' }; }
    const p = patPct(t);
    return { label: Math.floor(p) + '%', frac: p / 100, flash: t >= T_TOP ? Math.exp(-(t - T_TOP) * 2.5) : 0 };
  },
  cam(i, t) {
    if (i === 0) {
      const bx = aggBX(t), S = aggState(t), x = t < A_ROLL ? lerp(S.x, bx, 0.5) : t < A_RUN[0] ? lerp(A_PX, bx, 0.4 * (1 - ramp(t, 8, 9.5))) : lerp(S.x, A_STOP, 0.5);
      return [1.2, x + 20, FLOOR - terH(x) - 90, 0.68];
    }
    if (i === 1) { const x = clamp(egoX(t), -60, E_ROCK - 100); return [1.25, x + 40, FLOOR - terH(x) - 80, 0.68]; }
    const bx = patBX(Math.min(t, T_TOP)), top = sine(ramp(t, T_TOP - 0.4, T_TOP + 0.8));
    const x = lerp(bx - 70, XS + 140, top);
    return [1.2 - 0.35 * top, x, FLOOR - terH(Math.min(x, XS)) - 90 + 120 * top, 0.68];
  },
  fcam(i, t) {
    if (i === 0) { const x = lerp(A_PX + 40, A_PX, ramp(t, T_OVER, T_OVER + 0.5)); return [2.5 + 0.4 * win(t, T_OVER - 0.1, T_OVER + 0.6, 0.1), x, FLOOR - terH(x) - 70, 0.6]; }
    if (t > 30) { return [1.9, XS - 50, FLOOR - terH(XS) - 110, 0.6]; }
    const bx = patBX(Math.min(t, T_TOP)), run = win(t, D_RUN[0] - 0.2, D_RUN[1] + 0.3, 0.4), top = sine(ramp(t, T_TOP - 0.3, T_TOP + 0.9));
    const x = lerp(lerp(bx - 90, bx - 260, run), XS + 160, top);
    return [lerp(2.6 + 0.3 * win(t, T_HELP, 24.9, 0.4) - 1.0 * run, 1.25, top), x, FLOOR - terH(Math.min(x, XS)) - 110 + 140 * top, 0.6];
  },
  shake(i, t) {
    const kick = (tk, a, d = 5) => (t >= tk && t < tk + 1.6 ? a * Math.exp(-(t - tk) * d) : 0);
    const boom = kick(T_BOOM, i === 2 ? 22 : 14, 2.6);
    if (i === 0) return kick(A_HIT, 10) + 2 * win(t, A_PUSH[0], A_PUSH[1], 0.2) + kick(T_OVER, 18, 3) + kick(A_PUNCH, 9) + boom;
    if (i === 1) return kick(E_KICK, 2) + kick(E_SLIP + 0.42, 7) + boom;
    return kick(T_SLIP + 0.1, 9) + 2 * win(t, T_BOTH, T_TOP, 0.2) + kick(T_TOP, 6) + boom;
  },
  flash(i, t) {
    const boom = 0.2 * win(t, T_BOOM, T_BOOM + 0.3, 0.04);
    if (i === 0) return ['#FFFFFF', Math.max(0.2 * win(t, A_HIT, A_HIT + 0.12, 0.03), 0.22 * win(t, T_OVER, T_OVER + 0.14, 0.03), 0.18 * win(t, A_PUNCH, A_PUNCH + 0.12, 0.03), boom)];
    if (i === 1) return ['#FFFFFF', boom];
    return [GREEN, Math.max(0.18 * win(t, T_TOP, T_TOP + 0.3, 0.05), boom)];
  },
  border(i, t) { const k = Math.exp(-Math.max(0, t - T_BOOM) * 1.5) * (t >= T_BOOM ? 1 : 0); return k > 0.02 ? rgba(mixc('#FFFFFF', [RED, GOLD, GREEN][i], 0.5 - 0.5 * k), 0.72) : null; },
  dim(i, t) { return i === 1 ? 0.4 * ramp(t, 13.5, 14.5) : i === 0 ? 0.3 * ramp(t, 15, 16) : 0; },
  drawWorld(i, t, cam, v) {
    let SR = null;
    const L = LL[i], col = L.color;
    const vis = drawBackdrop(cam, v, t, col, 0.8, i * 13 + 2);
    drawGround(vis, terH, col, 0.8, { seed: i + 3 });
    drawMudBed(vis, col, i, terH); drawPuddles(vis, col, i * 5, terH, XB0);
    drawMarkers(vis); drawSummit(vis, i === 2 ? GREEN : col, t, i === 2 && t > T_TOP);
    if (i === 0) {
      const S = aggState(t), bx = aggBX(t), c = bcen(bx); SR = S.R;
      drawPool(S.x, FLOOR - terH(S.x), RED, 0.9);
      drawRage(S.R, t, t < A_PUSH[1] || (t > A_UP1[0] && t < A_SIT[0]) ? 0.8 : 0.25, 0.3, 0.3);
      const rockFirst = t < T_OVER - 0.05 || t > T_OVER + 0.5;
      if (rockFirst) drawBoulder(c, R_B, bx / R_B, RED, 0.5, t, ramp(t, A_PUNCH, A_PUNCH + 0.1));
      ctx.save();
      if (S.flat !== 1) { const gy = FLOOR - terH(S.x); ctx.translate(0, gy); ctx.scale(1 + (1 - S.flat) * 0.5, S.flat); ctx.translate(0, -gy); }
      drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x) });
      ctx.restore();
      if (!rockFirst) drawBoulder(c, R_B, bx / R_B, RED, 0.5, t);
      drawStars(S.R.head[0], S.R.head[1] - 22, t, Math.max(win(t, A_HIT + 0.4, A_UP0[1], 0.3), win(t, A_FLAT1 + 0.1, A_UP1[1], 0.2)));
    } else if (i === 1) {
      const S = egoState(t), k = crowdLaugh(t); SR = S.R;
      for (let j = 0; j < 3; j++) { const P = crowdPose(j, t, k), R = rig(BGL, BULLY, P); drawBully(P, R, '#4A4A55', '#3A3A44'); }
      drawCrack(CRACK_X);
      const jig = t > 6.3 && t < E_SLIP ? 0.012 * Math.sin(t * 40) : 0;
      drawBoulder(bcen(E_ROCK), R_B, 0.4 + jig, GOLD, 0.35, t);
      drawPool(S.x, FLOOR - terH(S.x), GOLD, 0.7);
      if (t < 4.6) drawPebble(pebX(t), pebX(t) / 9, GOLD, 1 - ramp(t, 4.35, 4.55), 30 * ein(ramp(t, 4.3, 4.55)));
      drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x) });
      drawStars(S.R.head[0], S.R.head[1] - 22, t, 0.8 * win(t, E_SLIP + 0.5, E_UP[1], 0.3));
    } else {
      const S = patState(t), D = discState(t), bx = patBX(t), c = bcen(bx); SR = S.R;
      drawPool(S.x, FLOOR - terH(S.x), GREEN, 0.9 + 0.8 * win(t, T_WIN, 34, 0.3));
      if (t < T_BOOM + 0.05) drawBoulder(c, R_B, bx / R_B, GREEN, 0.5 + 0.4 * win(t, T_BOTH, T_BOOM, 0.3), t);
      if (D) { drawPool(D.x, FLOOR - terH(D.x), CYAN, 0.7); drawFigure(D.P, D.R, { grip: D.grip, shadowY: FLOOR - terH(D.x) }); drawStains(D.R, 0.25 + 0.3 * ramp(t, 26, 29), 0, t, 3); }
      drawFigure(S.P, S.R, { grip: S.grip, shadowY: FLOOR - terH(S.x) });
    }
    if (SR) drawStains(SR, mudK(i, t), bloodK(i, t), t, i);
    drawBursts(BURSTS[i], t);
    drawMotes(vis, t, col, 0.7, i * 5 + 1);
  },
  drawScreen(i, t, cam, v) {
    const sz = 1 + 0.8 * cam.fs;
    if (i === 0) {
      const S = aggState(t);
      const bk = pop(t, A_HIT, A_HIT + 1.0); if (bk > 0) { const [x, y] = camXY(cam, S.R.head[0] + 40, S.R.head[1] - 50); punch('BONK!', x, y, 40 * sz, '#F2F2F6', bk, { rot: -0.15 }); }
      if (t > A_PUSH[0] && t < A_PUSH[1]) { const a = (t - A_PUSH[0]) % 0.8; if (a < 0.45) { const [x, y] = camXY(cam, S.R.head[0] - 10, S.R.head[1] - 40); punch(['RAAH!', 'MOVE!', 'GRR!'][Math.floor((t - A_PUSH[0]) / 0.8) % 3], x, y, 26 * sz, '#FF5A70', Math.min(1, a * 8), { alpha: 1 - a / 0.45 }); } }
      const ek = pop(t, A_PUSH[1] + 0.1, A_ROLL + 0.35); if (ek > 0) { const [x, y] = camXY(cam, S.R.head[0], S.R.head[1] - 46); punch('UH-OH', x, y, 30 * sz, '#FFE45C', ek, { rot: 0.1 }); }
      const fk = pop(t, T_OVER, T_OVER + 1.2); if (fk > 0) punch('SPLAT!', v.x + v.w * 0.5, v.y + v.h * 0.3, 60 * sz, '#FF2A4A', fk, { rot: -0.1, core: '#FFFFFF', glow: RED });
      const ok = pop(t, A_PUNCH, A_PUNCH + 1.3); if (ok > 0) { const [x, y] = camXY(cam, S.R.head[0] - 30, S.R.head[1] - 56); punch('OUCH!', x, y, 40 * sz, '#FF2A4A', ok, { rot: 0.12, glow: RED }); }
    }
    if (i === 1) {
      const S = egoState(t), heads = [0, 1, 2].map((j) => rig(BGL, BULLY, crowdPose(j, t, crowdLaugh(t))).head);
      haTexts(cam, heads.map((h, j) => ({ head: h, k: crowdLaugh, ph: j * 0.19 })), t);
      const fk = pop(t, 1.45, 3.4); if (fk > 0) { const [x, y] = camXY(cam, S.R.head[0] + 10, S.R.head[1] - 60); punch('FIRST!', x, y, 34 * sz, GOLD, fk, { rot: -0.08 }); }
      const qk = pop(t, 4.35, 5.4); if (qk > 0) { const [x, y] = camXY(cam, S.R.head[0] + 20, S.R.head[1] - 44); punch('?', x, y, 44 * sz, '#F2F2F6', qk); }
      const gk = pop(t, 6.5, E_SLIP); if (gk > 0) { const [x, y] = camXY(cam, S.R.head[0] - 6, S.R.head[1] - 46); punch('HNNGH', x, y, 24 * sz, GOLD, gk, { rot: 0.06 * Math.sin(t * 20) }); }
    }
    if (i === 2) {
      const S = patState(t), sp = win(t, 6, T_SLIP - 0.3, 0.6);
      if (sp > 0.02) { // time-lapse streaks while he grinds up
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(57,255,136,${0.14 * sp})`; ctx.lineWidth = 2; ctx.beginPath();
        for (let k = 0; k < 14; k++) { const y = v.y + 80 + hash(k * 2.7) * (v.h - 110), x = v.x + v.w - ((hash(k * 5.1) + t * (1.2 + hash(k))) % 1) * (v.w + 300), l = 60 + 140 * hash(k * 9.1); ctx.moveTo(x, y); ctx.lineTo(x + l, y); }
        ctx.stroke(); ctx.restore();
      }
      const ok = pop(t, D_RUN[1] - 0.2, D_RUN[1] + 1.0); if (ok > 0) { const D = discState(t); if (D) { const [x, y] = camXY(cam, D.R.head[0] - 20, D.R.head[1] - 50); punch("I GOT YOU", x, y, 26 * sz, CYAN, ok, { glow: CYAN }); } }
      if (t > T_BOTH && t < T_TOP) { const a = (t - T_BOTH) % 0.9; if (a < 0.5) { const [x, y] = camXY(cam, S.R.head[0] + 10, S.R.head[1] - 50); punch('PUSH!', x, y, 30 * sz, '#E4FFEF', Math.min(1, a * 8), { alpha: 1 - a / 0.5, glow: GREEN }); } }
      const wk = ramp(t, T_WIN + 0.05, T_WIN + 0.25);
      if (wk > 0) { const yy = v.y + v.h * lerp(0.3, 0.26, cam.fs); punch('WIN', v.x + v.w / 2, yy, 110 * sz * 0.8, GREEN, wk, { from: 2.2, core: '#E4FFEF', glow: GREEN, sp: '4px' });
        txt('TOGETHER', v.x + v.w / 2, yy + 80 * sz * 0.8, `700 ${Math.round(24 * sz)}px Outfit`, rgba(CYAN, 0.9 * ramp(t, T_WIN + 0.3, T_WIN + 0.6)), '4px'); }
      const bm = pop(t, T_BOOM, T_BOOM + 1.1); if (bm > 0) punch('BOOM!', v.x + v.w * 0.72, v.y + v.h * 0.62, 56 * sz, '#F2F2F6', bm, { rot: 0.12 });
    }
  },
  drawAfter(i, t, cam, v) { crackLines(v, t >= T_BOOM ? (1 - ramp(t, T_BOOM + 1.2, T_BOOM + 2.2)) : 0, 11 + i * 5); },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    add(0, 'bed', 0, 1, { end: SC.DUR - 0.2, keys: [[0, 0.07], [6.2, 0.13], [T_OVER, 0.04], [9.6, 0.09], [T_SLIP, 0.13], [T_HELP, 0.06], [T_BOTH, 0.14], [T_BOOM - 0.05, 0.18], [T_BOOM, 0.05], [SC.END_T, 0.15]],
      tens: [[A_PUSH[0], A_ROLL], [T_SLIP, T_TOP]], endT: SC.END_T });
    add(0, 'sub', 0, 0.8);
    // AGGRESSION
    for (let s = 0.3; s < A_HIT; s += 0.16) add(s, 'step', -0.15, 0.45);
    smp(A_HIT - 0.02, 'bonk', -0.15, 1.0); add(A_HIT, 'thud', -0.15, 0.7); add(A_HIT + 0.36, 'thud', -0.15, 0.9); smp(A_HIT + 0.4, 'kick_hit', -0.15, 0.3);
    smp(A_PUSH[0], 'strain', -0.15, 0.55, { dur: 1.2 }); smp(A_PUSH[0] + 0.1, 'rock_rumble', -0.15, 0.5, { dur: 2.6 }); smp(A_PUSH[0] + 1.3, 'scream_a', -0.15, 0.4, { dur: 0.6 });
    add(A_PUSH[1] + 0.1, 'creak', -0.15, 0.6, { dur: 0.4 }); smp(A_ROLL, 'rock_rumble', -0.2, 0.9, { dur: 2.2 }); smp(A_ROLL + 0.1, 'scream_e', -0.15, 0.6, { dur: 0.7 });
    add(T_OVER, 'slam', -0.15, 1.0); add(T_OVER, 'sub', -0.15, 0.8); smp(T_OVER + 0.02, 'whistle_fall', -0.15, 0.35, { dur: 0.5 }); add(A_FLAT1, 'puff', -0.15, 0.8); add(A_FLAT1, 'flick', -0.15, 0.6);
    for (let s = A_RUN[0]; s < A_RUN[1]; s += 0.15) add(s, 'step', -0.2, 0.45);
    add(A_PUNCH, 'clank', -0.2, 0.9); smp(A_PUNCH, 'crack', -0.2, 0.6); smp(A_PUNCH + 0.06, 'scream_a', -0.2, 0.75, { dur: 0.9 }); add(A_SIT[0] + 0.5, 'thud', -0.2, 0.4);
    // EGO
    for (let s = 0.25; s < 1.0; s += 0.3) add(s, 'step', 0.2, 0.35);
    smp(E_KICK, 'kick_hit', 0.2, 0.5); add(1.5, 'shutter', 0.2, 0.6); smp(1.6, 'laugh_group', 0.2, 0.45, { dur: 3 });
    for (let s = 3.6; s < 4.3; s += 0.09) add(s, 'tick', 0.2, 0.25); add(4.4, 'drip', 0.2, 0.6); smp(4.6, 'laugh_bros', 0.25, 0.45);
    smp(6.3, 'strain', 0.2, 0.5, { dur: 1.4 }); smp(7.6, 'wheeze', 0.2, 0.4);
    add(E_SLIP + 0.42, 'thud', 0.2, 0.8); smp(E_SLIP + 0.5, 'crowd_ooh', 0.2, 0.4); smp(E_SLIP + 0.7, 'laugh_group', 0.2, 0.8); smp(E_SLIP + 1.2, 'laugh_bros', 0.25, 0.55);
    for (let s = E_LEAVE + 0.15; s < E_LEAVE + 2.6; s += 0.4) add(s, 'step', 0.2, 0.3);
    // PATIENCE
    { let n0 = null; for (let s = 0.6; s < T_TOP; s += 1 / 240) { const n = Math.floor((patBX(s) * 1.2 / 18 - Math.PI / 2) / Math.PI); if (n0 !== null && n !== n0) add(s, 'step', 0.1, 0.35); n0 = n; } }
    for (let s = 0.8; s < T_SLIP; s += 4.2) smp(s, 'rock_rumble', 0.1, 0.25, { dur: 4.4 });
    smp(T_SLIP, 'rock_rumble', 0.1, 0.7, { dur: 1.2 }); add(T_SLIP + 0.1, 'thud', 0.1, 0.6); smp(T_SLIP + 0.15, 'strain', 0.1, 0.7, { dur: 1.4 });
    smp(T_HELP, 'scream_e', 0.1, 0.35, { dur: 0.5 }); add(T_HELP, 'riser', 0, 0.4, { dur: D_RUN[1] - T_HELP });
    for (let s = D_RUN[0]; s < D_RUN[1]; s += 0.14) add(s, 'step', -0.3 + 0.4 * ramp(s, D_RUN[0], D_RUN[1]), 0.45);
    add(D_RUN[1], 'whoomp', 0, 0.6); add(D_RUN[1] + 0.05, 'clank', 0, 0.4);
    smp(T_BOTH, 'strain', 0.1, 0.75, { dur: 1.3 }); smp(T_BOTH + 0.2, 'rock_rumble', 0.1, 0.7, { dur: 3 }); smp(26.8, 'strain', 0, 0.7, { dur: 1.2 });
    add(T_TOP - 1.2, 'riser', 0, 0.8, { dur: 1.3 }); add(T_TOP, 'lock', 0, 0.9, { tone: 'gold' }); smp(T_TOP + 0.1, 'whistle_fall', 0.4, 0.7, { dur: 1.4 }); smp(T_TOP + 0.2, 'rock_rumble', 0.4, 0.8, { dur: 1.4 });
    add(T_BOOM, 'slam', 0.4, 1.0); add(T_BOOM, 'sub', 0, 1.0); smp(T_BOOM, 'rock_crash', 0.4, 1.0, { dur: 2.0 }); add(T_BOOM + 0.02, 'whoomp', 0, 0.8);
    smp(T_WIN + 0.1, 'victory_hit', 0, 0.9);
    // end card
    add(SC.END_T, 'whoomp', 0, 0.9); add(SC.END_T, 'sub', 0, 0.8); add(SC.END_T + 0.05, 'shimmer', 0, 0.6);
    [0, 1, 2, 3].forEach((j) => add(SC.END_T + 0.12 + 0.3 * j, 'tick', 0, 0.5));
    return ev;
  },
};

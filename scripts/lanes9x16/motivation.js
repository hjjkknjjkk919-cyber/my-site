/* MOTIVATION — "BLEED. FALL. KEEP MOVING.": three runners drag iron chains up a mud-and-storm gauntlet (0% -> 100%).
   AGGRESSION charges and falls, EGO shows off and slips, DISCIPLINE never stops, collapses once and still wins.
   Scene object SC is read by engine.js. 26 s, nobody idles. */
'use strict';
const kfv = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], (t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]));
  return keys[keys.length - 1][1];
};
const MUD = '#3A2E28', BLOOD = '#D50000', X0 = 90, X1 = 990, SLOPE = 0.1, SS = 0.9;
const terH = (x) => (x < X0 ? 0 : x < X0 + 120 ? SLOPE * (x - X0) * (x - X0) / 240 : SLOPE * (x - X0 - 60));
const terD = (x) => (x < X0 ? 0 : x < X0 + 120 ? SLOPE * (x - X0) / 120 : SLOPE);
const xOfPct = (p) => X0 + p * (X1 - X0) / 100;
const LL = [{ i: 0, C: CH_AGG, x: 0, color: RED }, { i: 1, C: CH_EGO, x: 0, color: GOLD }, { i: 2, C: CH_DISC, x: 0, color: CYAN }];

// ------------------------------------------------------------------ progress keys (percent along the track)
const PK = [
  [[0, 0], [4.5, 34], [6.0, 45.5], [6.5, 46.5], [7.6, 46.5], [8.9, 56], [9.2, 56], [9.5, 52.5], [11.5, 64], [11.8, 66.5], [13.8, 72], [14.6, 72.4], [16, 76], [17, 76.4], [21.5, 85], [26, 91]],
  [[0, 0], [4.5, 26], [6.5, 35], [7.95, 42], [8.9, 41.5], [9.5, 46], [11.5, 54], [13.4, 64], [14.3, 60], [16, 62], [21.5, 73], [26, 79]],
  [[0, 0], [4.5, 20], [9.5, 44], [13, 61], [16, 74], [16.8, 76], [18.5, 76.5], [19.5, 78], [21.5, 86], [24.4, 100], [25, 100.7], [26, 101]],
];
const pct = (i, t) => kfv(PK[i], t), xOf = (i, t) => xOfPct(pct(i, t));
// events (s)
const A_FALL = 6.0, A_UP = [7.0, 7.6], A_SMASH = 11.5, A_KNEE = 14.0, A_CRAWL = 17.0;
const E_LAUGH = 6.4, E_SLIP = 8.0, E_UP = [9.0, 9.5], E_WIPE = [9.6, 11.6], E_SLIP2 = 13.4, E_UP2 = [14.5, 15.2], E_CRAWL = 16.0;
const D_VAULT = [6.7, 7.35], D_CHAIN = 13.0, D_COLLAPSE = 16.8, D_UP = [18.3, 18.8], T_FIN = 24.4;
const THUNDER = [0.05, 6.0, 13.3, 16.8, 21.2];
// persistent dirt and blood (pure functions of time): 0..1
const mudK = (i, t) => clamp([0.12 + 0.5 * ramp(t, 6.1, 6.6) + 0.28 * ramp(t, 14.0, 14.5), 0.08 + 0.5 * ramp(t, 8.1, 8.6) + 0.25 * ramp(t, 13.5, 14.0), 0.06 + 0.45 * ramp(t, 16.9, 17.4) + 0.2 * ramp(t, 18.4, 19.0)][i] + 0.06 * (t / 26), 0, 1);
const bloodK = (i, t) => [ramp(t, 6.3, 6.9) * 0.75 + 0.25 * ramp(t, 14.0, 14.6), 0, ramp(t, D_CHAIN, D_CHAIN + 0.5) * 0.7 + 0.3 * ramp(t, D_COLLAPSE + 0.2, D_COLLAPSE + 0.7)][i];

// ------------------------------------------------------------------ poses
function base(L, x, dist, ws) {
  const C = L.C, P = basePose(L);
  P.s = SS; P.yaw = SIDE; P.x = x; P.yo = -terH(x); P.bar = 'none'; P.kneeOut = 0.35; P.handW = [1, 1];
  walkLegs(P, C, dist, ws); slopeFeet(P, C, terD(x));
  P.handAlt = [hangOff(C, -1, P.swing[0]), hangOff(C, 1, P.swing[1])];
  return P;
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
// scrambling on all fours: knees and hands in the mud, one hand reaches while the other pulls
function crawl(P, C, t, x, sp) {
  const ph = x * 0.11 * sp; // gait phase follows the distance
  P.d = 1; P.lean = 0.95; P.walk = false; P.walkW = 0; P.shrug = 2 + 1.2 * Math.sin(t * 9);
  P.feet = [[-7, 5, -22 + 8 * Math.sin(ph)], [7, 5, -22 - 8 * Math.sin(ph)]]; slopeFeet(P, C, terD(x));
  P.handAlt = [[-5, -34, 34 + 12 * Math.sin(ph + 1.57)], [5, -34, 34 - 12 * Math.sin(ph + 1.57)]];
  P.eyes = 'angry'; P.mouth = 0.5 + 0.3 * Math.abs(Math.sin(t * 6)); P.headPitch = -0.3; P.roll = 0.03 * Math.sin(ph * 2);
  P.yo -= 1.5 * Math.abs(Math.sin(ph));
}
function aggState(t) {
  const L = LL[0], C = L.C, x = xOf(0, t), run = t < A_FALL || (t > A_UP[1] && t < A_KNEE - 0.3) ? 1 : 0;
  const P = base(L, x, x * 3, run);
  const yk = Math.pow(Math.abs(Math.sin(x * 0.12)), 2);
  P.lean = 0.34 + 0.12 * yk; P.d = 0.18; P.eyes = 'angry'; P.mouth = 0.5 + 0.3 * yk; P.shrug = 2 + yk; P.blink = 0;
  P.handAlt = [[-4, -38, -24 - 6 * yk], [4, -36, 22 + P.swing[1] * 1.4]]; // back hand hauls the chain, front arm pumps
  let rot = 0, chainHand = true;
  if (t > 9.1 && t < 9.5) { P.lean = lerp(P.lean, -0.1, win(t, 9.1, 9.5, 0.12)); P.feet[1][2] += 14 * win(t, 9.1, 9.5, 0.12); P.eyes = 'wide'; }
  if (t > A_FALL) { rot = fall(P, C, t, A_FALL, 0.62, false, x, A_UP[0], A_UP[1]); if (t < A_UP[1]) chainHand = false; }
  if (t > A_UP[1] && t < 9.1) { const k = 1 - ramp(t, A_UP[1], A_UP[1] + 0.5); P.lean += 0.25 * k; P.d += 0.25 * k; }
  const sm = win(t, A_SMASH - 0.35, A_SMASH + 0.3, 0.1); // shoulder through the barricade
  if (sm > 0) { P.lean = lerp(P.lean, 0.85, sm); P.handAlt = [arcLerp(P.handAlt[0], [-4, 10, 42], sm), arcLerp(P.handAlt[1], [4, 14, 46], sm)]; P.eyes = 'scream'; P.mouth = 1; }
  if (t >= A_KNEE - 0.3 && t < 16.2) { // tangled in the mud: drops to one knee, then drags himself on
    const k = sine(ramp(t, A_KNEE - 0.3, A_KNEE + 0.2)), g = ramp(t, 14.6, 15.2);
    P.walk = false; P.walkW = 0; P.d = lerp(P.d, 0.95, k); P.lean = lerp(P.lean, 0.55, k) + 0.2 * Math.sin(t * 5) * g;
    P.feet = [[-7, 5, -28 + 10 * g * Math.sin(t * 5)], [7, 5, 12]]; slopeFeet(P, C, terD(x));
    P.handAlt = [[-4, -34, 22 + 10 * g * Math.sin(t * 5)], [5, -14, 38]]; P.eyes = 'angry'; P.mouth = 0.6; chainHand = false;
    P.headPitch = 0.1;
  }
  if (t >= 16.2 && t < A_CRAWL) { const k = sine(ramp(t, 16.2, 16.6)); P.d = lerp(P.d, 0.8, k); P.lean = lerp(P.lean, 0.7, k); P.walkW = 0.4; chainHand = false; }
  if (t >= A_CRAWL) { crawl(P, C, t, x, 1); chainHand = false; }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, chainHand, mode: t >= A_CRAWL ? 'crawl' : t > A_FALL && t < A_UP[1] ? 'fall' : 'run' };
}
function egoState(t) {
  const L = LL[1], C = L.C, x = xOf(1, t);
  const run = (t < E_SLIP || (t > E_UP[1] && t < E_SLIP2 - 0.1) || (t > E_UP2[1] && t < E_CRAWL)) ? 1 : 0;
  const P = base(L, x, x * 3, run);
  P.d = 0.05; P.lean = -0.04; P.eyes = 'slit'; P.mouth = 0.1; P.blink = blinkAt(t, 2.8, 0.4); P.headPitch = -0.12; P.shrug = 1;
  P.handAlt = [[-4, -48, 10 + P.swing[0] * 1.2], [8, 52, 34]]; // cocky: free hand held up, pointing ahead
  let rot = 0, chainHand = false;
  if (t < E_LAUGH - 0.3) { P.headYaw = -0.8 * win(t, 1.0, 4.4, 0.3); P.shrug = 2 * win(t, 1.0, 4.4, 0.3); }
  if (t > E_LAUGH - 0.1 && t < E_SLIP) { const k = win(t, E_LAUGH, E_SLIP + 0.1, 0.15); laughShake(P, t, k); P.headYaw = -0.9 * k; P.lean -= 0.1 * k; }
  if (t > E_SLIP) rot = fall(P, C, t, E_SLIP, 0.7, true, x, E_UP[0], E_UP[1]);
  if (t > E_WIPE[0] && t < E_WIPE[1]) { // sees the mud on himself: rubs his forearm in panic while stumbling on
    const w = Math.sin(t * 16), k = win(t, E_WIPE[0], E_WIPE[1], 0.2);
    P.handAlt = [arcLerp(P.handAlt[0], [-6, -12, 40], k), arcLerp(P.handAlt[1], [-5 + 7 * w, -16, 36 + 3 * w], k)]; P.eyes = 'wide'; P.mouth = 0.55; P.lean = 0.1 * k; P.d = 0.18 * k; P.headPitch = 0.4 * k;
    P.shrug = 2 * k;
  }
  if (t > E_SLIP2 - 0.1 && t < E_UP2[1]) { rot = fall(P, C, t, E_SLIP2, 0.55, false, x, E_UP2[0], E_UP2[1]); if (t > E_SLIP2 && t < E_UP2[0]) P.mouth = 0.8; }
  if (t >= E_CRAWL) { crawl(P, C, t, x, 1.3); P.eyes = 'wide'; }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, chainHand, mode: t >= E_CRAWL ? 'crawl' : (t > E_SLIP && t < E_UP[1]) || (t > E_SLIP2 && t < E_UP2[1]) ? 'fall' : 'run' };
}
function laughShake(P, t, k) {
  const sh = Math.abs(Math.sin(t * 26));
  P.bob += 2 * sh * k; P.headPitch -= 0.3 * k; P.mouth = Math.max(P.mouth, k * (0.5 + 0.5 * sh)); if (k > 0.5) P.eyes = 'laugh';
}
function discState(t) {
  const L = LL[2], C = L.C, x = xOf(2, t), fin = t > T_FIN;
  const slowed = t > D_COLLAPSE - 0.1 && t < D_UP[1];
  const run = slowed ? 0 : fin ? clamp(1 - ramp(t, T_FIN + 0.2, T_FIN + 1.2), 0, 1) : 1;
  const P = base(L, x, x * 3, run);
  P.lean = 0.5 + 0.12 * (t > 21.5 ? 1 : 0); P.d = 0.28; P.eyes = 'flat'; P.mouth = 0.14 + 0.1 * Math.abs(Math.sin(t * 5)); P.blink = blinkAt(t, 3.4, 1.0); P.shrug = 1.4;
  P.handAlt = [[-3, -40, -20], [3, -40, -20]]; // both hands lock the chain at his hips
  let rot = 0, chainHand = true;
  if (t > D_VAULT[0] && t < D_VAULT[1]) { // clean vault over the barbed barrier without breaking cadence
    const u = sine(ramp(t, D_VAULT[0], D_VAULT[1])), a = Math.sin(Math.PI * ramp(t, D_VAULT[0], D_VAULT[1]));
    P.yo -= 46 * a; P.feet = [[-7, 5 + 40 * a, -8 + 24 * a], [7, 5 + 26 * a, 22 * a]]; P.lean = 0.62; P.d = 0.1 * a;
    P.handAlt = [[-3, -22, 40], [3, -18, 42]]; chainHand = false;
  }
  if (t > D_COLLAPSE) { rot = fall(P, C, t, D_COLLAPSE, 0.8, false, x, D_UP[0], D_UP[1]); chainHand = false; }
  if (t >= D_UP[1] && t < 19.8) { const k = 1 - ramp(t, D_UP[1], D_UP[1] + 0.9); P.lean += 0.25 * k; P.d += 0.2 * k; P.walkW = 0.5; P.eyes = 'angry'; }
  if (fin) { const k = sine(ramp(t, T_FIN + 0.5, T_FIN + 1.3)); P.handAlt = [arcLerp(P.handAlt[0], [-6, -42, 24], k), arcLerp(P.handAlt[1], [6, -42, 24], k)]; P.lean = lerp(P.lean, 0.6, k); P.d = lerp(P.d, 0.4, k); P.shrug = 1.5 + 1.2 * Math.abs(Math.sin(t * 6)) * k; P.mouth = 0.5; chainHand = false; }
  P.rot = rot; P.pivot = 'feet';
  return { P, R: rig(L, C, P), x, chainHand, mode: slowed ? 'fall' : 'run' };
}
const STATE = [aggState, egoState, discState];

// ------------------------------------------------------------------ props
function drawMudBed(vis, col, seed) { // churned mud: dark wet earth under the track with lumps, ruts and a faint rim light
  const y0 = (x) => FLOOR - terH(x) + 2;
  ctx.beginPath(); ctx.moveTo(vis.x0, FLOOR + 600);
  for (let x = vis.x0; x <= vis.x1 + 8; x += 8) ctx.lineTo(x, y0(x) + 1.6 * Math.sin(x * 0.21 + seed) + 1.2 * Math.sin(x * 0.57));
  ctx.lineTo(vis.x1 + 8, FLOOR + 600); ctx.closePath();
  const g = ctx.createLinearGradient(0, FLOOR - 200, 0, FLOOR + 90); g.addColorStop(0, '#34271E'); g.addColorStop(1, '#0F0A08');
  ctx.fillStyle = g; ctx.fill();
  ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.3), 0.35); ctx.lineWidth = 1.4; ctx.beginPath();
  for (let x = vis.x0; x <= vis.x1 + 8; x += 8) { const y = y0(x) + 1.6 * Math.sin(x * 0.21 + seed) + 1.2 * Math.sin(x * 0.57); x === vis.x0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
  ctx.stroke();
  for (let k = 0; k < 40; k++) { const x = vis.x0 + hash(k * 2.9 + seed) * (vis.x1 - vis.x0), y = y0(x) + 8 + 30 * hash(k * 1.1 + seed), w = 8 + 22 * hash(k * 4.4);
    ctx.fillStyle = `rgba(90,68,52,${0.12 + 0.1 * hash(k)})`; ctx.beginPath(); ctx.ellipse(x, y, w, 2.4, 0, 0, Math.PI * 2); ctx.fill(); }
}
function drawPuddles(vis, col, seed) {
  for (let k = 0; k < 18; k++) {
    const x = vis.x0 + hash(k * 3.1 + seed) * (vis.x1 - vis.x0); if (x < X0 - 20) continue;
    const y = FLOOR - terH(x) + 5 + 4 * hash(k * 1.3), w = 20 + 38 * hash(k * 7.7 + seed);
    ctx.fillStyle = 'rgba(14,10,8,0.8)'; ctx.beginPath(); ctx.ellipse(x, y, w, 3.6, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.5), 0.12); ctx.beginPath(); ctx.ellipse(x - w * 0.2, y - 0.8, w * 0.55, 1.1, 0, 0, Math.PI * 2); ctx.fill();
  }
}
function drawLines(col) {
  const yS = FLOOR - terH(X0), yF = FLOOR - terH(X1);
  ctx.fillStyle = rgba('#FFFFFF', 0.35); ctx.fillRect(X0 - 2, yS - 24, 3, 28);
  txt('0%', X0, yS - 36, '700 14px Outfit', 'rgba(255,255,255,0.5)');
  ctx.fillStyle = '#1A1A22'; ctx.fillRect(X1 - 3, yF - 130, 5, 134);
  for (let c = 0; c < 6; c++) for (let r = 0; r < 2; r++) { ctx.fillStyle = (c + r) % 2 ? 'rgba(255,255,255,0.85)' : 'rgba(20,20,26,0.95)'; ctx.fillRect(X1 - 3 + c * 8, yF - 130 + r * 8, 8, 8); }
  glow(col, 10, 0.7); txt('100%', X1 + 16, yF - 148, '700 16px Outfit', rgba(col, 1), '1px'); noGlow();
  ctx.save(); ctx.globalAlpha = 0.5; ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 1.6; ctx.setLineDash([6, 6]); ctx.beginPath(); ctx.moveTo(X1, yF - 2); ctx.lineTo(X1, yF - 122); ctx.stroke(); ctx.restore();
}
function drawBarbed(x, a = 1) {
  const y = FLOOR - terH(x);
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#26201C'; ctx.fillRect(x - 20, y - 52, 5, 56); ctx.fillRect(x + 16, y - 52, 5, 56);
  ctx.strokeStyle = '#A8A8B4'; ctx.lineWidth = 1.6;
  for (const [yy, sag] of [[-44, 4], [-26, 6]]) {
    ctx.beginPath(); ctx.moveTo(x - 18, y + yy); ctx.quadraticCurveTo(x, y + yy + sag, x + 18, y + yy); ctx.stroke();
    ctx.beginPath(); for (let b = 0; b < 6; b++) { const bx = x - 14 + b * 6; ctx.moveTo(bx - 2, y + yy + sag * 0.5 - 3); ctx.lineTo(bx + 2, y + yy + sag * 0.5 + 3); ctx.moveTo(bx + 2, y + yy + sag * 0.5 - 3); ctx.lineTo(bx - 2, y + yy + sag * 0.5 + 3); } ctx.stroke();
  }
  ctx.restore();
}
const PL = [[-26, 16, 0.2], [-8, 22, -0.1], [10, 18, 0.15], [-18, 56, 0], [4, 52, -0.15], [20, 48, 0.1]]; // barricade planks [dx, dy, tilt]
function drawBarricade(x, t) {
  const y = FLOOR - terH(x), age = t - A_SMASH;
  if (age < 0) {
    ctx.fillStyle = '#2A1E16'; ctx.fillRect(x - 28, y - 70, 6, 74); ctx.fillRect(x + 24, y - 70, 6, 74); ctx.fillRect(x - 2, y - 66, 6, 70);
    ctx.strokeStyle = 'rgba(255,200,140,0.18)'; ctx.lineWidth = 1.2;
    for (const yy of [-58, -36, -14]) { ctx.fillStyle = '#3A281C'; ctx.fillRect(x - 32, y + yy, 66, 12); ctx.strokeRect(x - 32, y + yy, 66, 12); }
    ctx.fillStyle = '#9A9AA6'; for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(x - 30 + k * 20, y - 70); ctx.lineTo(x - 26 + k * 20, y - 84); ctx.lineTo(x - 22 + k * 20, y - 70); ctx.fill(); }
    return;
  }
  for (let j = 0; j < 9; j++) { // splinters fly forward and drop
    const vx = 120 + 220 * hash(j * 2.3), vy = -200 - 160 * hash(j * 5.1), a = Math.min(age, 1.4);
    const px = x + 10 + vx * a, py = Math.min(y - 8 + vy * a + 560 * a * a, y + 4), rot = hash(j) * 6 + a * (4 + 6 * hash(j * 3));
    ctx.save(); ctx.translate(px, py); ctx.rotate(py >= y + 3 ? 0.1 : rot); ctx.fillStyle = j % 3 ? '#3A281C' : '#52382A'; ctx.fillRect(-14 + 4 * hash(j), -3, 28 - 6 * hash(j * 2), 6); ctx.restore();
  }
}
function drawChain(from, ballX, t, col) {
  const by = FLOOR - terH(ballX) - 13, a = from, ctl = [lerp(a[0], ballX, 0.7), by - 2];
  ctx.save(); ctx.lineCap = 'round';
  ctx.strokeStyle = '#0A0A0D'; ctx.lineWidth = 5.5; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.quadraticCurveTo(ctl[0], ctl[1], ballX, by); ctx.stroke();
  ctx.strokeStyle = '#8A8A96'; ctx.lineWidth = 3.4; ctx.setLineDash([5, 3.5]); ctx.stroke(); ctx.setLineDash([]);
  const g = ctx.createRadialGradient(ballX - 5, by - 5, 2, ballX, by, 17); g.addColorStop(0, '#5A5A66'); g.addColorStop(1, '#101014');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(ballX, by, 15, 0, Math.PI * 2); ctx.fill();
  glow(col, 8, 0.5); ctx.strokeStyle = rgba(col, 0.55); ctx.lineWidth = 1.6; ctx.stroke(); noGlow(); ctx.restore();
}
// mud patches and blood on the rig, with blood running down in the rain
function drawStains(R, m, b, t, i) {
  const s = R.s, sp = (a, c, rr, al, sq = 1) => { ctx.fillStyle = rgba(c, al); ctx.beginPath(); ctx.ellipse(a[0], a[1], rr * s, rr * s * sq, hash(a[0]) * 3, 0, Math.PI * 2); ctx.fill(); };
  ctx.save();
  if (m > 0.02) {
    for (let k = 0; k < 2; k++) {
      sp(lerpV(R.kn[k], R.an[k], 0.45), MUD, 5 + 4 * m, 0.85 * m, 1.5); sp(R.kn[k], MUD, 5 + 3 * m, 0.8 * m); sp(lerpV(R.el[k], R.hand[k], 0.5), MUD, 3.5 + 3 * m, 0.8 * m, 1.3);
      sp(lerpV(R.an[k], R.kn[k], 0.1), MUD, 5, 0.9 * m);
    }
    sp(lerpV(R.pel, R.sc, 0.45), MUD, 7 + 6 * m, 0.7 * m, 1.3); sp(lerpV(R.hp[0], R.kn[0], 0.5), MUD, 6 * m + 2, 0.7 * m);
  }
  if (b > 0.02) {
    for (let k = 0; k < 2; k++) {
      sp(R.hand[k], BLOOD, 4 + 3 * b, 0.95 * Math.min(1, b * 1.4)); sp(lerpV(R.el[k], R.hand[k], 0.75), BLOOD, 2.5 + 2 * b, 0.8 * b, 1.6);
      if (b > 0.5) { sp(R.kn[k], BLOOD, 3.5 + 2 * b, 0.85); sp(R.el[k], BLOOD, 2.5 + b, 0.8); }
      for (let d = 0; d < 3; d++) { // drips falling off the hands
        const u = (t * (1.1 + 0.3 * d) + hash(d * 3 + k * 7 + i * 11)) % 1, hx = R.hand[k][0] + (d - 1) * 3, hy = R.hand[k][1] + 4 + u * u * 46 * s;
        ctx.fillStyle = rgba(BLOOD, 0.9 * (1 - u) * Math.min(1, b * 1.5)); ctx.beginPath(); ctx.ellipse(hx, hy, 1.6, 2.6, 0, 0, Math.PI * 2); ctx.fill();
      }
    }
  }
  ctx.restore();
}
const lerpV = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];

// ------------------------------------------------------------------ bursts
const BURSTS = [[], [], []];
{
  const g = (x) => FLOOR - terH(x);
  const mud = (i, t0, x, n = 26, seed = 1, sp = 340) => { BURSTS[i].push({ t0, x, y: g(x) - 6, n, kind: 'chip', sp, life: 1.0, size: 4.5, seed, g: 1000, c: MUD }); BURSTS[i].push({ t0, x, y: g(x) - 4, n: 12, kind: 'dust', sp: 160, life: 0.8, size: 12, seed: seed + 1, g: 0, up: 30 }); };
  const bl = (i, t0, x, y, seed) => BURSTS[i].push({ t0, x, y, n: 12, kind: 'chip', sp: 180, life: 0.7, size: 2.4, seed, g: 900, c: BLOOD });
  // AGGRESSION
  mud(0, A_FALL + 0.55, xOf(0, A_FALL + 0.6) + 40, 34, 10, 420); bl(0, A_FALL + 0.7, xOf(0, A_FALL + 0.7) + 50, g(500) - 18, 12);
  mud(0, A_UP[0] + 0.3, xOf(0, A_UP[0]) + 20, 12, 14, 220);
  BURSTS[0].push({ t0: A_SMASH, x: xOf(0, A_SMASH) + 20, y: g(666) - 50, n: 36, kind: 'chip', sp: 520, life: 0.9, size: 3.4, seed: 16, g: 900, c: '#52382A' });
  BURSTS[0].push({ t0: A_SMASH, x: xOf(0, A_SMASH) + 20, y: g(666) - 50, n: 26, kind: 'spark', sp: 600, life: 0.45, size: 1.6, seed: 17, c: '#FFE6B0' });
  mud(0, A_KNEE, xOf(0, A_KNEE) + 30, 22, 18, 260); bl(0, A_KNEE + 0.1, xOf(0, A_KNEE) + 30, g(738) - 30, 19);
  for (let k = 0; k < 8; k++) { const tt = 17.2 + 0.55 * k; mud(0, tt, xOf(0, tt) + 28, 6, 30 + k, 120); }
  // EGO
  mud(1, E_SLIP + 0.5, xOf(1, E_SLIP + 0.5) - 30, 40, 40, 440); mud(1, E_SLIP2 + 0.45, xOf(1, E_SLIP2 + 0.5) + 30, 30, 44, 360);
  for (let k = 0; k < 9; k++) { const tt = 16.2 + 0.6 * k; mud(1, tt, xOf(1, tt) + 24, 6, 50 + k, 130); }
  // DISCIPLINE
  mud(2, D_VAULT[1], xOf(2, D_VAULT[1]) + 20, 14, 60, 200);
  mud(2, D_COLLAPSE + 0.72, xOf(2, D_COLLAPSE + 0.8) + 60, 40, 62, 430); bl(2, D_COLLAPSE + 0.8, xOf(2, D_COLLAPSE + 0.8) + 60, g(xOf(2, 17)) - 14, 64);
  mud(2, D_UP[0] + 0.2, xOf(2, 18.4) + 20, 14, 66, 200);
  BURSTS[2].push({ t0: T_FIN, x: X1, y: g(X1) - 70, n: 60, kind: 'confetti', sp: 460, life: 2.0, size: 4.5, seed: 68, g: 520, up: 240, cols: [CYAN, '#FFFFFF', '#7FF8FF', '#BFEFFF'] });
}

// ------------------------------------------------------------------ the scene
const thunderK = (t) => THUNDER.reduce((m, T) => Math.max(m, 0.2 * Math.max(win(t, T, T + 0.09, 0.03), 0.5 * win(t, T + 0.14, T + 0.22, 0.03))), 0);
const kick = (t, tk, a, d = 5) => (t >= tk && t < tk + 1.4 ? a * Math.exp(-(t - tk) * d) : 0);
const SC = {
  NAME: 'video_motivation_9x16', DUR: 26.0, END_T: 24.8, END_DIM: 0.62,
  LAYOUT: { x: 32, y: 230, w: 1016, h: 400, gap: 50, r: 12, hud: true, outer: true },
  LANES: [{ name: 'AGGRESSION', color: RED }, { name: 'EGO', color: GOLD }, { name: 'DISCIPLINE', color: CYAN }],
  FS_WIN: [],
  END: [['BLEED. FALL. KEEP MOVING.', '#FFFFFF', 880, 58]],
  STILLS: { 60: 'motivation_00_hook.png', 390: 'motivation_06_fall.png', 480: 'motivation_08_ego_slip.png', 1100: 'motivation_18_zoom.png', 1470: 'motivation_24_finish.png' },
  progress(i, t) {
    const p = Math.min(100, pct(i, t));
    return { label: Math.floor(p) + '%', frac: p / 100, flash: i === 2 && t >= T_FIN ? Math.exp(-(t - T_FIN) * 2) : 0 };
  },
  cam(i, t) { // static wide shot, punch-ins on the big falls and the vault, a long push-in on DISCIPLINE's collapse
    const x = xOf(i, t), w = (a, b, e = 0.3) => win(t, a, b, e);
    const k = [Math.max(w(5.9, 7.7), w(13.9, 15.6)), Math.max(w(7.9, 9.6), w(13.3, 15.4)), Math.max(w(6.5, 7.6, 0.25) * 0.8, w(17.2, 19.5, 0.5), w(D_COLLAPSE - 0.4, 17.2, 0.2))][i];
    const zz = i === 2 && t > 17 ? 1.8 : 1.6;
    return [lerp(1, zz, k), lerp(540, x + 24, k), lerp(FLOOR, FLOOR - terH(x) - 55, k), lerp(0.8875, 0.62, k)];
  },
  fcam(i, t) { return SC.cam(i, t); },
  shake(i, t) {
    const th = THUNDER.reduce((m, T) => Math.max(m, kick(t, T, 3, 8)), 0);
    if (i === 0) return th + kick(t, A_FALL + 0.55, 9) + kick(t, A_SMASH, 8) + kick(t, A_KNEE, 6) + 1.5 * win(t, A_CRAWL, 24.8, 0.4);
    if (i === 1) return th + kick(t, E_SLIP + 0.55, 10) + kick(t, E_SLIP2 + 0.45, 7) + 1.4 * win(t, E_CRAWL, 24.8, 0.4);
    return th + kick(t, D_COLLAPSE + 0.72, 12, 4) + 1.2 * win(t, D_CHAIN, D_COLLAPSE, 0.4) + kick(t, T_FIN, 5);
  },
  flash(i, t) { return ['#DCE8FF', thunderK(t)]; },
  dim() { return 0; },
  drawWorld(i, t, cam, v) {
    const L = LL[i], col = L.color;
    const vis = drawBackdrop(cam, v, t, col, 0.55, i * 17 + 5);
    drawGround(vis, terH, mixc(col, '#3A2E28', 0.7), 0.6, { seed: i + 7 });
    drawMudBed(vis, col, i); drawPuddles(vis, col, i * 5); drawLines(col);
    if (i === 0) drawBarricade(xOfPct(64), t);
    if (i === 1) { const sx = xOfPct(42); ctx.fillStyle = 'rgba(12,8,6,0.9)'; ctx.beginPath(); ctx.ellipse(sx, FLOOR - terH(sx) + 5, 50, 5, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = rgba('#FFFFFF', 0.2); ctx.beginPath(); ctx.ellipse(sx - 10, FLOOR - terH(sx) + 3.5, 24, 1.4, 0, 0, Math.PI * 2); ctx.fill(); }
    if (i === 2) drawBarbed(xOfPct(32));
    if (i === 0 && t > A_KNEE - 1) { const sx = xOfPct(72); ctx.fillStyle = 'rgba(30,22,18,0.95)'; ctx.beginPath(); ctx.ellipse(sx, FLOOR - terH(sx) + 6, 56, 6, 0, 0, Math.PI * 2); ctx.fill(); }
    const S = STATE[i](t), tail = Math.min(xOf(i, t - 0.45) - 82, S.x - 56);
    drawPool(S.x, FLOOR - terH(S.x), col, i === 0 ? 0.9 : 0.7);
    if (i === 0) drawRage(S.R, t, S.mode === 'run' ? 0.85 : 0.35, 0.3, 0.3);
    drawChain(S.chainHand ? S.R.hand[0] : lerpV(S.R.pel, S.R.sc, 0.1), tail, t, col);
    drawFigure(S.P, S.R, { shadowY: FLOOR - terH(S.x) });
    drawStains(S.R, mudK(i, t), bloodK(i, t), t, i);
    drawStars(S.R.head[0], S.R.head[1] - 24, t, i === 0 ? 0.8 * win(t, A_FALL + 0.7, A_UP[0] + 0.3, 0.25) : i === 1 ? 0.8 * win(t, E_SLIP + 0.7, E_UP[0] + 0.3, 0.25) : 0);
    if (i === 0) drawBarricadeFront(t);
    drawBursts(BURSTS[i], t);
    drawMotes(vis, t, col, 0.5, i * 5 + 3);
  },
  drawScreen(i, t, cam, v) {
    drawRain(v, t, 1);
    drawRain(v, t * 1.37 + 3, 0.7);
    if (i === 2 && t > T_FIN + 0.1) { const S = discState(t), [x, y] = camXY(cam, S.R.head[0], S.R.head[1] - 40); punch('1ST', x, y, 46, CYAN, ramp(t, T_FIN + 0.1, T_FIN + 0.25), { glow: CYAN, core: '#FFFFFF', from: 2 }); }
  },
  drawTop(t) {
    if (t >= 24.8 && t < 24.95) { ctx.fillStyle = `rgba(255,255,255,${0.85 * (1 - ramp(t, 24.8, 24.92))})`; ctx.fillRect(0, 0, W, H); }
  },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    add(0, 'bed', 0, 1, { end: SC.DUR - 0.2, keys: [[0, 0.11], [6, 0.13], [13, 0.12], [D_COLLAPSE - 0.1, 0.1], [D_COLLAPSE, 0.16], [T_FIN, 0.18], [T_FIN + 0.05, 0.05], [24.8, 0.14]], tens: [[D_COLLAPSE, T_FIN]], endT: SC.END_T });
    for (let s = 0; s < 25.6; s += 5.7) smp(s, 'rain', 0, 0.6, { dur: 6 });
    THUNDER.forEach((T, k) => { add(T, 'sub', 0, 1.0); smp(T, k % 2 ? 'rock_rumble' : 'crack', 0, 0.7, { dur: 2.2 }); add(T + 0.02, 'whoomp', 0, 0.6); });
    // running steps and chain clanks
    for (let i = 0; i < 3; i++) {
      const pan = (i - 1) * 0.5; let n0 = null;
      for (let s = 0.05; s < 25; s += 1 / 120) {
        const S = STATE[i](s);
        if (S.mode !== 'run') { n0 = null; continue; }
        const n = Math.floor((S.x * 3 / 18 - Math.PI / 2) / Math.PI);
        if (n0 !== null && n !== n0) { add(s, 'step', pan, 0.38, {}); add(s + 0.02, 'thud', pan, 0.18); if (n % 2) add(s + 0.04, 'clank', pan, 0.22); }
        n0 = n;
      }
    }
    // AGGRESSION
    smp(A_FALL - 0.05, 'scream_a', -0.5, 0.5, { dur: 0.8 }); add(A_FALL + 0.58, 'thud', -0.5, 1.0); add(A_FALL + 0.6, 'puff', -0.5, 0.9); smp(A_FALL + 0.6, 'bonk', -0.5, 0.45); add(A_FALL + 0.6, 'sub', -0.5, 0.8);
    smp(A_UP[0], 'strain', -0.5, 0.5, { dur: 1.1 });
    add(A_SMASH, 'slam', -0.5, 0.9); smp(A_SMASH, 'crack', -0.5, 0.8); smp(A_SMASH - 0.2, 'scream_e', -0.5, 0.5, { dur: 0.6 }); add(A_SMASH, 'sub', -0.5, 0.8);
    add(A_KNEE, 'thud', -0.5, 0.9); add(A_KNEE, 'puff', -0.5, 0.7); smp(A_KNEE + 0.1, 'strain', -0.5, 0.5, { dur: 1.3 });
    for (let s = A_CRAWL; s < 24.6; s += 0.55) add(s, 'puff', -0.5, 0.3);
    smp(A_CRAWL + 1, 'panting', -0.5, 0.5, { dur: 5 }); smp(A_CRAWL + 6, 'panting', -0.5, 0.45, { dur: 5 });
    // EGO
    smp(E_LAUGH, 'laugh_bros', 0, 0.55, { dur: 1.6 }); add(E_SLIP + 0.68, 'thud', 0, 1.0); add(E_SLIP + 0.7, 'puff', 0, 0.9); smp(E_SLIP + 0.7, 'bonk', 0, 0.35); smp(E_SLIP + 0.1, 'scream_e', 0, 0.4, { dur: 0.6 });
    add(E_SLIP2 + 0.5, 'thud', 0, 0.8); add(E_SLIP2 + 0.5, 'puff', 0, 0.8); smp(E_SLIP2 + 0.2, 'scream_a', 0, 0.35, { dur: 0.6 }); smp(E_SLIP2 + 0.9, 'wheeze', 0, 0.45, { dur: 1.5 });
    for (let s = E_CRAWL; s < 24.6; s += 0.5) add(s, 'puff', 0, 0.28);
    smp(E_CRAWL + 2, 'wheeze', 0, 0.45, { dur: 2 }); smp(E_CRAWL + 6, 'panting', 0, 0.4, { dur: 4 });
    // DISCIPLINE
    add(D_VAULT[0] + 0.1, 'flick', 0.5, 0.5); add(D_VAULT[1], 'thud', 0.5, 0.5); add(D_CHAIN, 'clank', 0.5, 0.9); smp(D_CHAIN + 0.1, 'strain', 0.5, 0.4, { dur: 1 });
    add(D_COLLAPSE + 0.72, 'thud', 0.5, 1.1); add(D_COLLAPSE + 0.74, 'puff', 0.5, 1.0); smp(D_COLLAPSE + 0.74, 'bonk', 0.5, 0.5); add(D_COLLAPSE + 0.72, 'sub', 0.5, 1.0); smp(D_COLLAPSE + 1.0, 'wheeze', 0.5, 0.6, { dur: 1.8 });
    for (let s = D_COLLAPSE + 0.9, b = 0.85; s < T_FIN; s += b, b = Math.max(0.55, b - 0.012)) add(s, 'heart', 0, 0.9);
    smp(18.5, 'strain', 0.5, 0.55, { dur: 1.2 }); add(D_UP[1], 'creak', 0.5, 0.5, { dur: 0.4 });
    add(T_FIN, 'lock', 0, 1.0, { tone: 'gold' }); smp(T_FIN, 'victory_hit', 0, 0.8); add(T_FIN + 0.03, 'whoomp', 0, 0.8); add(T_FIN, 'sub', 0, 0.9);
    add(SC.END_T, 'whoomp', 0, 0.9); add(SC.END_T, 'sub', 0, 0.9); add(SC.END_T + 0.05, 'shimmer', 0, 0.5); add(SC.END_T + 0.12, 'tick', 0, 0.5);
    return ev;
  },
};
function drawBarricadeFront(t) { /* splinters are drawn in drawBarricade; kept for layering hooks */ }

/* PIT — "MUD" (33 s, one 9:16 hero frame): face-down in a pit under the storm; EGO (crown, phone) and FEAR (small, trembling) laugh from the rim
   and throw stones with words; a stone splits his brow; he digs his fingers into the clay and climbs, every lunge a sub-bass hit; slips, climbs again,
   slaps a palm over the edge, stands up in silence; the rim under them gives way and the mud and their own stones carry them into the pit.
   Scene object SC is read by engine.js. */
'use strict';
const ICE = '#8EEBFF', CLAY = '#3A2A1E';
const kfv = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], (t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]));
  return keys[keys.length - 1][1];
};
// ------------------------------------------------------------------ the pit: floor -60..300, clay wall (slope 1.4) up to the right rim at 800, a sheer left wall at -60
const XL = -60, XW = 300, SL = 1.4, HT = 700, XR = XW + HT / SL, RC = Math.PI / 2 - Math.atan(SL);
const sclamp = (v, lo, hi, r) => (v < lo - r ? lo : v < lo + r ? lo + (v - lo + r) * (v - lo + r) / (4 * r) : v < hi - r ? v : v < hi + r ? hi - (hi + r - v) * (hi + r - v) / (4 * r) : hi);
const T_FALLIN = 30.2;
function pitH(x, t = 0) {
  const right = sclamp(SL * (x - XW), 0, HT, 36);
  const leftWall = sclamp((XL - x) * 9, 0, HT, 26);
  const c = sine(ramp(t, T_FALLIN, T_FALLIN + 0.8));
  const slump = clamp(HT * (90 - x) / 650, 0, HT), mound = 80 * Math.exp(-Math.pow((x - 90) / 120, 2));
  const left = lerp(leftWall, slump, c) + mound * sine(ramp(t, T_FALLIN + 0.3, T_FALLIN + 1.3));
  return Math.max(right, left);
}
const gy = (x, t) => FLOOR - pitH(x, t);

// ------------------------------------------------------------------ beat sheet
const J = [13.0, 13.9, 14.8, 15.6, 16.6, 17.5, 18.4, 20.3, 21.1, 21.9, 22.7, 23.4]; // climbing lunges: each one a sub-bass hit
const T_SLIP = 19.2, T_EDGE = 24.0, T_UP = 26.2, T_DIG = 12.6, T_BROW = 10.4;
const STONES = [ // thrower 0 = EGO, 1 = FEAR; the stones that miss stay in the clay wall and become his steps
  { rel: 8.4, hit: 9.0, th: 0, x: 345, word: 'WEAKLING' },
  { rel: 9.8, hit: T_BROW, th: 1, x: 318, head: true, word: "YOU CAN'T" },
  { rel: 11.3, hit: 11.9, th: 0, x: 455, word: 'GIVE UP' },
  { rel: 13.9, hit: 14.5, th: 1, x: 570 },
  { rel: 15.3, hit: 15.9, th: 0, x: 672 },
];
const IMPACTS = [
  [0.0, 1.0, '#FFFFFF', 'slam'], [2.6, 0.55, ICE, 'mud'], [4.6, 0.85, '#CFEFFF', 'thunder'], [6.4, 0.65, ICE, 'mud'],
  [9.0, 0.6, GOLD, 'rock'], [T_BROW, 0.95, RED, 'crush'], [11.9, 0.6, GOLD, 'rock'], [T_DIG, 0.7, ICE, 'mud'],
  ...J.map((tj, n) => [tj, 0.5 + 0.25 * n / (J.length - 1), ICE, 'step']), [14.5, 0.45, GOLD, 'rock'], [15.9, 0.45, GOLD, 'rock'],
  [T_SLIP, 0.9, ICE, 'mudslide'], [T_EDGE, 1.0, ICE, 'slam'], [25.6, 0.7, ICE, 'step'], [27.2, 0.9, '#DFF8FF', 'thunder'], [28.8, 0.6, '#DFF8FF', 'thunder'],
  [T_FALLIN, 1.0, '#FFFFFF', 'crush'], [31.6, 0.5, '#FFFFFF', 'rock'],
];
const THUNDER_T = IMPACTS.filter((m) => m[3] === 'thunder').map((m) => m[0]);

// ------------------------------------------------------------------ characters
const HERO = { i: 0, C: CH_PAT, x: 0, color: ICE }, EGO = { i: 1, C: CH_EGO, x: 0, color: GOLD }, FEAR = { i: 2, C: CH_EGO, x: 0, color: '#AEB4C6' };
const REACH = (sg) => [sg * 9, 44, 10], PULL = (sg) => [sg * 9, 27, 24], PUSH = (sg) => [sg * 6, -30, 30], FLAT = (sg) => [sg * 9, 38, 10];
const X_EGO = -250, X_FEAR = -150;
function heroX(t) {
  if (t < 7.0) return 60;
  if (t < 8.0) return lerp(60, 200, sine(ramp(t, 7.0, 8.0)));
  let x = 200; for (const tj of J) x += 52.5 * eout(ramp(t, tj, tj + 0.2));
  return x - 110 * sine(ramp(t, T_SLIP, T_SLIP + 0.4));
}
function laughMod(P, t, k, ph) {
  if (k <= 0) return;
  const sh = Math.abs(Math.sin(2 * Math.PI * 4.2 * t + ph));
  P.bob += 2.2 * sh * k; P.lean -= 0.2 * k * (0.55 + 0.45 * sh); P.headPitch -= 0.34 * k;
  P.mouth = Math.max(P.mouth, k * (0.45 + 0.55 * sh));
  if (k > 0.5) P.eyes = 'laugh';
}
const HC = new Map();
function heroPose(t) {
  const key = Math.round(t * 600); if (HC.has(key)) return HC.get(key); if (HC.size > 4000) HC.clear();
  const L = HERO, C = L.C, P = basePose(L);
  P.bar = 'none'; P.handW = [1, 1]; P.kneeOut = 0.35; P.pivot = 'feet'; P.yaw = SIDE; P.eyes = 'slit'; P.mouth = 0.2;
  const br = Math.abs(Math.sin(t * 2.7)); // heaving breath
  let x = heroX(Math.min(t, T_EDGE)), rot = 0;
  P.x = x; P.yo = -pitH(x, t); walkLegs(P, C, 0, 0);
  if (t < 8.0) { // face-down in the mud; two attempts to push up, the hands slide out, he slaps back down; then crawls to the wall
    const k1 = sine(ramp(t, 1.6, 2.4)) * (1 - sine(ramp(t, 2.6, 2.8))), k2 = sine(ramp(t, 4.0, 5.4)) * (1 - sine(ramp(t, 6.4, 6.62))), k = Math.max(0.55 * k1, 0.95 * k2);
    const tr = 1.4 * Math.sin(t * 41) * Math.max(k1, k2);
    rot = Math.PI / 2 - k;
    P.d = 0.05 + 0.5 * k; P.lean = -0.04; slopeFeet(P, C, 0);
    const cr = t > 7.0 ? Math.sin((t - 7.0) * 2 * Math.PI * 1.6) : 0; // crawl: alternating reaches
    P.handAlt = [0, 1].map((i) => { const sg = i ? 1 : -1; const base = arcLerp(FLAT(sg), PUSH(sg), Math.max(k1, k2)); return t > 7.0 ? arcLerp(PULL(sg), REACH(sg), 0.5 + 0.5 * cr * sg) : vadd(base, [0, tr, 0]); });
    P.headPitch = t < 1.8 ? 0.25 : -0.35 * Math.max(k1, k2) - 0.15; P.eyes = t < 1.4 ? 'dull' : 'slit'; P.mouth = 0.3 + 0.2 * br; P.shrug = 1.5 + 1.5 * br;
  } else if (t < 11.0) { // rises to his knees, turns to face them, stares up; the stone splits his brow
    const up = sine(ramp(t, 8.0, 8.6)), hit = t > T_BROW ? Math.exp(-(t - T_BROW) * 5) : 0;
    rot = lerp(Math.PI / 2 - 0.95, 0, up); P.yaw = lerp(SIDE, -SIDE, sine(ramp(t, 8.15, 8.6)));
    P.d = lerp(0.5, 1, up); P.lean = lerp(0.6, 0.1, up) + 0.25 * hit; P.feet = [[-6, 5, -30], [6, 5, 10]]; slopeFeet(P, C, 0);
    P.handAlt = [0, 1].map((i) => arcLerp(PUSH(i ? 1 : -1), hangOff(C, i ? 1 : -1), up));
    P.headPitch = -0.45 * up + 0.6 * hit; P.headRoll = 0.3 * hit; P.eyes = hit > 0.3 ? 'scream' : 'angry'; P.mouth = 0.15 + 0.5 * hit; P.shrug = 1.4 + 1.6 * br;
    if (t > T_BROW + 0.15) { P.eyes = 'slit'; P.mouth = 0.25; }
  } else if (t < T_EDGE) { // turns to the wall, digs his fingers into the clay and climbs: a lunge on every hit, one slip at 19.2
    const tw = sine(ramp(t, 11.0, 11.6)), dg = sine(ramp(t, 11.6, T_DIG));
    P.yaw = lerp(-SIDE, SIDE, tw); rot = lerp(0, RC - 0.12, dg);
    let n = -1; for (let q = 0; q < J.length; q++) if (t >= J[q]) n = q;
    const sl = sine(ramp(t, T_SLIP, T_SLIP + 0.12)) * (1 - sine(ramp(t, T_SLIP + 0.5, 20.1)));
    P.handAlt = [0, 1].map((i) => {
      const sg = i ? 1 : -1;
      if (t < T_DIG + 0.3 || n < 0) return arcLerp(hangOff(C, sg), REACH(sg), dg);
      const a = n % 2, tn = J[n], tn1 = n + 1 < J.length ? J[n + 1] : T_EDGE;
      const h = i === a ? arcLerp(REACH(sg), PULL(sg), sine(ramp(t, tn, tn + 0.14))) : arcLerp(PULL(sg), REACH(sg), sine(ramp(t, tn + 0.15, tn1 - 0.08)));
      return arcLerp(h, [sg * 9, 33, 10], sl);
    });
    const ph = n >= 0 ? Math.exp(-(t - J[n]) * 6) : 0;
    P.d = lerp(0.5, 0.22 + 0.25 * ph, dg); P.feet = dg < 0.5 ? [[-6, 5, -30], [6, 5, 10]] : null; walkLegs(P, C, 0, 0); slopeFeet(P, C, dg > 0.5 ? SL * 0.6 : 0);
    rot += 0.18 * sl - 0.04 * ph; P.lean = 0.05;
    P.headPitch = -0.35 - 0.15 * ph; P.eyes = sl > 0.3 ? 'scream' : 'angry'; P.mouth = 0.22 + 0.4 * sl; P.shrug = 1.5 + 2.2 * ph + 1.2 * br;
    P.roll = 0.02 * Math.sin(t * 47) * ramp(t, 15, 23);
  } else { // palm slaps over the rim; he hauls himself up and stands, silent, facing them across the pit
    const up = sine(ramp(t, 24.8, 26.0)), lift = sine(ramp(t, 24.8, 25.6)), turn = sine(ramp(t, 26.0, 26.6));
    x = lerp(heroX(T_EDGE), 850, up); P.x = x; P.yo = -lerp(pitH(heroX(T_EDGE)), HT, lift);
    rot = lerp(RC - 0.12, 0, up); P.yaw = lerp(SIDE, -SIDE, turn);
    P.d = lerp(0.3, 0.05, sine(ramp(t, 25.8, 26.4))) + 0.5 * win(t, 25.0, 25.9, 0.3);
    walkLegs(P, C, 0, 0); slopeFeet(P, C, 0);
    const lead = J.length % 2;
    P.handAlt = [0, 1].map((i) => { const sg = i ? 1 : -1; const a = i === lead ? [sg * 9, 46, 4] : REACH(sg); return arcLerp(arcLerp(a, PUSH(sg), sine(ramp(t, 24.8, 25.5))), hangOff(C, sg), sine(ramp(t, 25.6, 26.3))); });
    P.headPitch = lerp(-0.4, 0.12, up); P.eyes = t > 26.3 ? 'slit' : 'angry'; P.mouth = t > 26.3 ? 0.04 : 0.3; P.shrug = 1.4 + 1.4 * br; P.lean = lerp(0.1, 0.06, up);
  }
  P.rot = rot;
  const out = { P, R: rig(L, C, P), x };
  HC.set(key, out); return out;
}
function rimPose(L, x0, t, fear) {
  const C = L.C, P = basePose(L);
  P.bar = 'none'; P.handW = [1, 1]; P.kneeOut = 0.35; P.pivot = 'feet'; P.yaw = SIDE; P.s = fear ? 0.74 : 1.02;
  const back = sine(ramp(t, 26.5, 27.4)) * (fear ? 40 : 26), x = x0 - back + (fear ? 1.4 * Math.sin(t * 37) : 0);
  P.x = x; P.yo = -pitH(x, t); walkLegs(P, C, 0, 0); slopeFeet(P, C, 0);
  P.handAlt = [hangOff(C, -1), hangOff(C, 1)];
  P.eyes = fear ? 'wide' : 'slit'; P.mouth = 0.1; P.headPitch = 0.3; P.lean = fear ? 0.12 : -0.06; P.blink = blinkAt(t, 3.3, fear ? 1.1 : 0.4);
  if (!fear) P.handAlt[1] = [10, 24, 30]; // EGO films it on his phone
  else { P.shrug = 1.5 + 1.6 * Math.abs(Math.sin(t * 23)); P.handAlt = [[-8, -14, 34], [8, -10, 36]]; P.kneeOut = 0.5; P.d = 0.25; }
  const lk = fear ? Math.max(win(t, 2.3, 3.6, 0.3), win(t, 4.8, 6.6, 0.3)) * 0.7 : Math.max(win(t, 2.0, 3.8, 0.3), win(t, 4.6, 6.8, 0.3));
  laughMod(P, t, lk, fear ? 1.7 : 0.3);
  for (const S of STONES) if (S.th === (fear ? 1 : 0)) { // wind-up and throw
    const tt = t - S.rel, w = sine(ramp(tt, -0.4, 0)) * (1 - sine(ramp(tt, 0, 0.12))), r = sine(ramp(tt, 0, 0.12)) * (1 - sine(ramp(tt, 0.12, 0.5)));
    if (w > 0.01 || r > 0.01) { P.handAlt[0] = arcLerp(arcLerp(P.handAlt[0], [-6, 52, 12], w), [30, 12, 26], r); P.eyes = 'angry'; P.mouth = 0.6; P.lean += 0.15 * r; }
  }
  if (t > 26.4) { const k = sine(ramp(t, 26.4, 27.0)); P.eyes = fear ? 'scream' : 'wide'; P.mouth = fear ? 0.6 : 0.35; P.headPitch = 0.05; if (!fear) P.handAlt[1] = arcLerp([10, 24, 30], hangOff(C, 1), k); }
  let rot = 0;
  if (t > T_FALLIN) { // the rim gives way: they pitch forward and slide down into the pit with the mud and the stones
    const a = t - T_FALLIN - 0.05, sx = x + 250 * eout(ramp(t, T_FALLIN + 0.1, T_FALLIN + 1.1));
    P.x = sx; P.yo = -pitH(sx, t); rot = fallPose(P, C, a, 0.45, false, 1.25); P.eyes = 'scream'; P.mouth = 0.9;
  }
  P.rot = rot;
  return { P, R: rig(L, C, P) };
}
const egoPose = (t) => rimPose(EGO, X_EGO, t, false), fearPose = (t) => rimPose(FEAR, X_FEAR, t, true);
function stonePos(S, t) { // in flight, or lying in the clay wall
  const from = (S.th ? fearPose : egoPose)(S.rel).R.hand[0];
  const land = [S.x, gy(S.x) - 10];
  const tgt = S.head ? heroPose(S.hit).R.head : land;
  if (t < S.rel) return null;
  if (t < S.hit) { const u = (t - S.rel) / (S.hit - S.rel); return [lerp(from[0], tgt[0], u), lerp(from[1], tgt[1], u) - 120 * Math.sin(Math.PI * u), u * 12]; }
  if (S.head && t < S.hit + 0.4) { const u = (t - S.hit) / 0.4; return [lerp(tgt[0], land[0], u), lerp(tgt[1], land[1], u * u) - 30 * Math.sin(Math.PI * u), 12 + u * 6]; }
  return [land[0], land[1], hash(S.x) * 6];
}
function drawStone(p, glowK = 0) {
  ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(p[2]); ctx.fillStyle = '#1C1A1E'; ctx.beginPath();
  for (let k = 0; k < 7; k++) { const an = k / 7 * 6.283, rr = 11 * (0.8 + 0.35 * hash(k * 2.7 + p[0] * 0.01)); ctx.lineTo(Math.cos(an) * rr, Math.sin(an) * rr * 0.8); }
  ctx.closePath(); ctx.fill(); ctx.strokeStyle = rgba(glowK > 0 ? ICE : '#C8B8A0', 0.35 + 0.6 * glowK); ctx.lineWidth = 1.5; if (glowK > 0) glow(ICE, 14, glowK); ctx.stroke(); noGlow(); ctx.restore();
}
function drawPhone(h, ang, lit) {
  ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(ang);
  ctx.fillStyle = '#0D0D12'; ctx.beginPath(); ctx.roundRect(-4, -9, 8, 16, 2); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 1; ctx.stroke();
  if (lit) { ctx.fillStyle = 'rgba(190,220,255,0.6)'; ctx.fillRect(-3, -8, 6, 13); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(160,200,255,0.12)'; ctx.beginPath(); ctx.arc(0, 0, 26, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
  ctx.restore();
}
function drawCrown(R) {
  const h = R.head, r = R.C.R * R.s, y = h[1] - r * 0.95;
  ctx.save(); ctx.fillStyle = '#E8B820'; glow(GOLD, 12, 0.8); ctx.beginPath();
  ctx.moveTo(h[0] - r * 0.85, y); ctx.lineTo(h[0] - r * 0.95, y - r * 0.8); ctx.lineTo(h[0] - r * 0.45, y - r * 0.35); ctx.lineTo(h[0], y - r * 0.95); ctx.lineTo(h[0] + r * 0.45, y - r * 0.35); ctx.lineTo(h[0] + r * 0.95, y - r * 0.8); ctx.lineTo(h[0] + r * 0.85, y); ctx.closePath(); ctx.fill(); noGlow();
  ctx.fillStyle = '#B3121B'; ctx.beginPath(); ctx.arc(h[0], y - r * 0.3, 1.8, 0, Math.PI * 2); ctx.fill(); ctx.restore();
}
// his own blood: from the mouth at the start, the split brow from 10.4, the raw fingers on the clay
function drawHeroBlood(R, t) {
  const h = R.head, dir = Math.sin(R.P.yaw) >= 0 ? 1 : -1, r = R.C.R * R.s;
  if (t < 9) { const a = 1 - ramp(t, 7.5, 9); ctx.strokeStyle = rgba('#9A0E16', 0.9 * a); ctx.lineWidth = 2.2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(h[0] + dir * r * 0.6, h[1] + r * 0.55); ctx.lineTo(h[0] + dir * r * 0.7, h[1] + r * 0.55 + 6 + 3 * Math.sin(t * 3)); ctx.stroke();
    for (let n = 0; n < 3; n++) { const u = ((t * 1.3 + n / 3) % 1); ctx.fillStyle = rgba('#B3121B', 0.85 * (1 - u) * a); ctx.beginPath(); ctx.ellipse(h[0] + dir * r * 0.7, h[1] + r * 0.6 + 8 + 26 * u * u, 1.3, 2.4, 0, 0, Math.PI * 2); ctx.fill(); } }
  if (t > T_BROW) { const k = ramp(t, T_BROW, T_BROW + 0.6);
    ctx.save(); ctx.strokeStyle = rgba('#B3121B', 0.95); ctx.lineWidth = 2.4; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(h[0] + dir * r * 0.05, h[1] - r * 0.45); ctx.lineTo(h[0] + dir * r * 0.75, h[1] - r * 0.3); ctx.stroke();
    ctx.fillStyle = rgba('#8C0B12', 0.55 * k); ctx.beginPath(); ctx.ellipse(h[0] + dir * r * 0.45, h[1] - r * 0.05, r * 0.42, r * 0.36 * (0.5 + 0.5 * k), 0, 0, Math.PI * 2); ctx.fill(); // blood over the eye
    ctx.strokeStyle = rgba('#9A0E16', 0.85 * k); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(h[0] + dir * r * 0.55, h[1] - r * 0.2); ctx.lineTo(h[0] + dir * r * 0.62, h[1] + r * (0.3 + 0.5 * k)); ctx.stroke(); ctx.restore(); }
}
const MARKS = []; // red finger drags left on the clay at every grab
for (let n = 0; n < J.length; n++) { const R = heroPose(J[n] + 0.02).R, a = n % 2; MARKS.push({ t0: J[n], p: R.hand[a] }); }
{ const R = heroPose(T_SLIP + 0.3).R; MARKS.push({ t0: T_SLIP + 0.1, p: R.hand[0], long: 1 }, { t0: T_SLIP + 0.1, p: R.hand[1], long: 1 }); }
{ const R = heroPose(T_DIG + 0.1).R; MARKS.push({ t0: T_DIG, p: R.hand[0] }, { t0: T_DIG, p: R.hand[1] }); }
function drawMarks(t) {
  ctx.save(); ctx.lineCap = 'round';
  for (const m of MARKS) { if (t < m.t0) continue; const L = (m.long ? 60 : 14) * Math.min(1, (t - m.t0) / 0.25 + 0.3);
    for (let f = 0; f < 3; f++) { ctx.strokeStyle = rgba(f === 1 ? '#9A0E16' : '#7A0A10', 0.85); ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(m.p[0] - 4 + 4 * f, m.p[1] + 2); ctx.lineTo(m.p[0] - 4 + 4 * f - L * 0.55, m.p[1] + 2 + L * 0.8); ctx.stroke(); } }
  ctx.restore();
}

// ------------------------------------------------------------------ bursts
const BURSTS = [[], [], []];
{
  const B = BURSTS[0], mud = (t0, x, y, n, seed, sp = 380) => { B.push({ t0, x, y: y - 6, n, kind: 'chip', sp, life: 1.0, size: 4.5, seed, g: 1000, c: MUD }); B.push({ t0, x, y: y - 4, n: 12, kind: 'dust', sp: 170, life: 0.9, size: 12, seed: seed + 1, g: 0, up: 30 }); };
  mud(0.0, 120, gy(120), 40, 1, 420); mud(2.6, 190, gy(190), 26, 3); mud(6.4, 190, gy(190), 30, 5);
  for (const S of STONES) { const p = S.head ? heroPose(S.hit).R.head : [S.x, gy(S.x) - 8]; B.push({ t0: S.hit, x: p[0], y: p[1], n: S.head ? 22 : 16, kind: 'chip', sp: 320, life: 0.8, size: 3.6, seed: 20 + S.x, g: 900, c: S.head ? '#B3121B' : CLAY }); B.push({ t0: S.hit, x: p[0], y: p[1], n: 8, kind: 'spark', sp: 380, life: 0.35, size: 1.4, seed: 30 + S.x, c: '#FFE0B0' }); }
  J.forEach((tj, n) => { const R = heroPose(tj + 0.05).R; mud(tj, R.an[0][0], R.an[0][1], 12, 40 + n * 3, 300); });
  { const R = heroPose(T_SLIP + 0.2).R; mud(T_SLIP, R.an[0][0], R.an[0][1], 50, 90, 520); }
  mud(T_EDGE, XR + 20, gy(XR + 20), 30, 95, 420);
  for (let k = 0; k < 6; k++) mud(T_FALLIN + 0.1 * k, -320 + 70 * k, FLOOR - HT, 30, 100 + k * 3, 480);
  mud(T_FALLIN + 1.0, 80, gy(80), 60, 120, 520);
}

// ------------------------------------------------------------------ camera: hard cuts every 0.5-2.5 s
function shot(t) {
  const H = heroPose(t).R, mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const hands = mid(H.hand[0], H.hand[1]), torso = mid(H.head, H.pel), E = egoPose(t).R, F = fearPose(t).R, rim = mid(E.head, F.head);
  const S = (a, b) => t >= a && t < b;
  if (t < 2.0) return [3.0 - 0.4 * ramp(t, 0, 2), H.head[0] + 10, H.head[1], 0.55];
  if (S(2.0, 4.4)) return [0.95 + 0.06 * ramp(t, 2, 4.4), 250, FLOOR - 380, 0.5];
  if (S(4.4, 5.1)) return [2.2, rim[0] + 20, rim[1] + 10, 0.5];
  if (S(5.1, 7.2)) return [1.9, torso[0], torso[1], 0.5];
  if (S(7.2, 8.0)) return [1.0, 230, FLOOR - 360, 0.5];
  if (S(8.0, 8.5)) return [2.1, E.head[0] + 30, E.head[1] + 20, 0.5];
  if (S(9.4, 9.9)) return [2.5, F.head[0] + 20, F.head[1] + 16, 0.5];
  if (S(T_BROW - 0.1, 11.0)) return [3.4, H.head[0], H.head[1] + 4, 0.5];
  if (S(11.0, 11.4)) return [2.0, E.head[0] + 30, E.head[1] + 20, 0.5];
  if (S(T_DIG - 0.1, 13.6)) return [3.3, hands[0], hands[1], 0.5];
  if (S(16.6, 17.6)) return [3.6, hands[0], hands[1], 0.5];
  if (S(21.0, 22.2)) return [3.6, H.head[0], H.head[1] + 4, 0.5];
  if (S(T_EDGE, 24.8)) { const hl = H.hand[J.length % 2]; return [3.1, hl[0] - 10, hl[1] + 10, 0.5]; }
  if (S(27.0, 28.4)) return [3.2, H.head[0], H.head[1] + 6, 0.5];
  if (S(28.4, 30.0)) return [2.0, rim[0] + 10, rim[1] + 30, 0.5];
  if (t >= 30.0) return [0.84 + 0.04 * ramp(t, 30, 33), 400, FLOOR - 430, 0.5];
  if (t >= 24.8) return [1.45, torso[0] - 40, torso[1] + 10, 0.5];
  if (t < 13.6) return [1.6, torso[0] - 30, torso[1] - 40, 0.5];
  return [1.32, torso[0] - 10, torso[1] - 30, 0.5];
}

// ------------------------------------------------------------------ scene
const RECT0 = { x: 32, y: 236, w: 1016, h: 1220, r: 12, a: 1, ah: 1220 }, RECTX = { x: 32, y: 846, w: 1016, h: 0, r: 12, a: 0, ah: 0 };
const SC = {
  NAME: 'video_3_mud', DUR: 33.0, GRAIN: true, END_T: 9999, END: [], END_DIM: 0, noStrike: true,
  IMPACTS,
  CAPTIONS: [[0.35, 2.4, "LIE THERE. YOU'RE NOBODY.", 312], [30.8, 33.0, 'EVERY STONE THROWN AT YOU\nIS A STEP.', 312]],
  LAYOUT: { x: 32, y: 236, w: 1016, h: 1220, gap: 0, r: 12, hud: true, outer: true },
  RECTS: (i) => (i === 0 ? RECT0 : RECTX),
  LANES: [{ name: '', color: ICE }, { name: '', color: GOLD }, { name: '', color: GOLD }],
  FS_WIN: [], hudAlpha: () => 0,
  STILLS: { 30: 'm_00_face_mud.png', 190: 'm_03_rim_laugh.png', 330: 'm_05_attempt.png', 500: 'm_08_throw.png', 640: 'm_10_brow.png', 780: 'm_13_dig.png', 1020: 'm_17_hands.png', 1160: 'm_19_slip.png', 1300: 'm_21_teeth.png', 1450: 'm_24_edge.png', 1600: 'm_26_stand.png', 1860: 'm_31_fallin.png', 1960: 'm_32_alone.png' },
  progress() { return { label: '', frac: 0 }; },
  cam(i, t) { return shot(t); },
  fcam(i, t) { return shot(t); },
  shake(i, t) { return 1.2 + 1.6 * win(t, 13, T_EDGE, 0.5); },
  flash() { return ['#FFFFFF', 0]; },
  border() { return null; },
  dim(i, t) { return 1 - 0.97 * sine(ramp(t, 0.1, 1.5)); },
  drawWorld(i, t, cam, v) {
    if (i !== 0) return;
    const h = (x) => pitH(x, t);
    const vis = drawBackdrop(cam, v, t, ICE, 0.7, 7);
    drawDepth(cam, vis, ICE, t, 3, 1);
    drawGround(vis, h, ICE, 0.7, { seed: 2 });
    drawMudBed(vis, ICE, 4, h); drawPuddles(vis, ICE, 9, h, XL);
    // clay wall texture: wet streaks running down the slope
    ctx.save(); ctx.strokeStyle = 'rgba(120,90,60,0.16)'; ctx.lineWidth = 2; ctx.beginPath();
    for (let k = 0; k < 26; k++) { const x0 = XW + 20 + k * 19, y0 = gy(x0, t) + 4; ctx.moveTo(x0, y0); ctx.lineTo(x0 - 10 - 8 * hash(k), y0 + 30 + 40 * hash(k * 3.1)); } ctx.stroke(); ctx.restore();
    drawMarks(t);
    // the stones: flying, then embedded in the wall; at the end they glow as steps
    const stepK = ramp(t, 30.9, 31.8);
    for (const S of STONES) { const p = stonePos(S, t); if (p) drawStone(p, t > S.hit + 0.4 ? stepK : 0); }
    const H = heroPose(t), E = egoPose(t), F = fearPose(t);
    drawPool(H.R.pel[0], FLOOR - pitH(H.R.pel[0], t), ICE, 0.7);
    for (const [Q, L] of [[E, EGO], [F, FEAR]]) {
      drawFigure(Q.P, Q.R, { shadowY: FLOOR - pitH(Q.P.x, t) });
      if (L === EGO) { drawCrown(Q.R); if (t < 26.9) drawPhone(Q.R.hand[1], -0.2, true); }
      drawStains(Q.R, t > T_FALLIN ? 0.8 : 0, 0, t, L.i);
    }
    drawFigure(H.P, H.R, { shadowY: FLOOR - pitH(H.x, t) });
    drawStains(H.R, clamp(0.55 + 0.3 * ramp(t, 8, 20), 0, 1), clamp(0.2 + 0.3 * ramp(t, T_BROW, 14) + 0.4 * ramp(t, 15, 24), 0, 1), t, 0);
    drawHeroBlood(H.R, t);
    drawBreath(H.R, t, lerp(1.2, 2.4, ramp(t, 12, 24)), 0.6, 5);
    drawBreath(E.R, t, 0.9, 0.3, 6); drawBreath(F.R, t, 1.6, 0.4, 7);
    drawBursts(BURSTS[0], t);
    if (t > T_FALLIN) { // the mud mound that swallows them
      const k = sine(ramp(t, T_FALLIN + 0.5, T_FALLIN + 1.4)); ctx.fillStyle = rgba('#140F0B', 0.96 * k); ctx.beginPath(); ctx.moveTo(-120, FLOOR + 10);
      for (let x = -120; x <= 300; x += 12) ctx.lineTo(x, FLOOR - (110 * Math.exp(-Math.pow((x - 90) / 120, 2)) + 10 * hash(x * 0.2)) * k);
      ctx.lineTo(300, FLOOR + 10); ctx.closePath(); ctx.fill(); }
    drawMotes(vis, t, ICE, 1.2, 3);
  },
  drawScreen(i, t, cam, v) {
    if (i !== 0) return;
    drawRain(v, t, 1.2); drawRain(v, t * 1.4 + 2, 0.9);
    for (const T of THUNDER_T) { const a = t - T; if (a < 0 || a > 0.13) continue; // the bolt itself
      const x0 = v.x + v.w * (0.25 + 0.5 * hash(T * 3.3)); ctx.save(); ctx.strokeStyle = `rgba(235,248,255,${1 - a / 0.13})`; ctx.lineWidth = 3; glow('#CFEFFF', 22, 1);
      ctx.beginPath(); let x = x0, y = v.y; ctx.moveTo(x, y); for (let k = 0; k < 12; k++) { x += (hash(T * 7 + k) - 0.5) * 70; y += v.h * 0.05; ctx.lineTo(x, y); if (k === 5) { ctx.moveTo(x, y); ctx.lineTo(x + 80, y + 60); ctx.moveTo(x, y); } } ctx.stroke(); noGlow(); ctx.restore(); }
    for (const S of STONES) if (S.word) { // the word that comes with the stone
      const k = sine(ramp(t, S.rel - 0.5, S.rel - 0.3)) * (1 - sine(ramp(t, S.hit + 0.1, S.hit + 0.5)));
      if (k <= 0.01) continue; const R = (S.th ? fearPose : egoPose)(Math.min(t, S.rel)).R, [x, y] = camXY(cam, R.head[0], R.head[1] - 46);
      ctx.save(); ctx.globalAlpha = k; ctx.font = '700 34px Outfit'; ctx.letterSpacing = '6px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      const cx = clamp(x, v.x + 190, v.x + v.w - 190), cy = clamp(y, v.y + 90, v.y + v.h - 60);
      ctx.shadowColor = 'rgba(0,0,0,0.95)'; ctx.shadowBlur = 16; ctx.fillStyle = S.th ? '#E6E8F0' : '#FFE27A'; ctx.fillText(S.word, cx, cy); ctx.shadowBlur = 0; ctx.letterSpacing = '0px'; ctx.restore(); }
    drawGodRay(v, t, 0.6 * ramp(t, 30.9, 32.0));
    drawTunnel(v, t, 0.55 * win(t, 15, T_EDGE, 0.6) + 0.35 * win(t, 0, 2.0, 0.3), 1.2);
  },
  audio() {
    // foley only + a sub-bass BAM on every impact; no music.
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    impactAudio(add, smp);
    for (let s = 0; s < SC.DUR; s += 5.7) smp(s, 'rain', 0, 0.62, { dur: Math.min(6, SC.DUR - s) });
    smp(0.15, 'wheeze', 0, 0.9, { dur: 1.8 }); smp(1.9, 'panting', 0, 0.5, { dur: 1.6 }); smp(2.6, 'strain', 0, 0.6, { dur: 0.7 }); smp(4.2, 'strain', 0, 0.7, { dur: 1.2 }); smp(6.5, 'wheeze', 0, 0.7, { dur: 1.4 });
    smp(2.1, 'laugh_group', -0.4, 0.55, { dur: 3.0 }); smp(4.8, 'laugh_group', -0.4, 0.5, { dur: 2.2 });
    for (let s = 7.0; s < 8.0; s += 0.32) add(s, 'step', 0, 0.35);
    for (const S of STONES) smp(S.rel, 'strain', -0.4, 0.25, { dur: 0.3 });
    smp(T_BROW + 0.05, 'scream_e', 0, 0.45, { dur: 0.8 });
    J.forEach((tj) => smp(tj - 0.05, 'strain', 0, 0.45, { dur: 0.45 }));
    for (let s = 12.6; s < T_EDGE; s += 2.4) smp(s, 'wheeze', 0, 0.35 + 0.2 * ramp(s, 12, 23), { dur: 1.6 });
    { let s = 12.6; while (s < T_EDGE + 0.6) { add(s, 'heart', 0, 0.6 + 0.4 * ramp(s, 12.6, 23)); s += lerp(0.78, 0.42, ramp(s, 12.6, 23.5)); } } // heartbeat builds with the climb
    smp(T_SLIP + 0.05, 'scream_a', 0, 0.4, { dur: 0.6 });
    smp(25.0, 'strain', 0, 0.8, { dur: 1.2 }); smp(26.3, 'wheeze', 0, 0.6, { dur: 2 });
    for (let s = 26.4; s < 30.2; s += 0.95) add(s, 'heart', 0, 0.9);
    smp(T_FALLIN, 'rock_crash', -0.3, 0.9, { dur: 1.8 }); smp(T_FALLIN + 0.05, 'rock_rumble', -0.3, 0.9, { dur: 2.6 }); smp(T_FALLIN + 0.15, 'scream_a', -0.4, 0.35, { dur: 0.7 });
    return ev;
  },
};

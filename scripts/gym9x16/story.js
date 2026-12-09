/* gym short v3 — story: rep schedules and poses of the three lifters. */
'use strict';
function repPhase(reps, t) {
  for (const p of reps) {
    if (t < p.t0) return { ph: 'top', p, u: 0 };
    if (t < p.tb) return { ph: 'down', p, u: (t - p.t0) / (p.tb - p.t0) };
    if (t < p.tb2) return { ph: 'hold', p, u: (t - p.tb) / (p.tb2 - p.tb) };
    if (t < p.t1) return { ph: 'up', p, u: (t - p.tb2) / (p.t1 - p.tb2) };
  }
  return { ph: 'done', p: reps[reps.length - 1], u: 0 };
}
function fitReps(seed, tA, tB, n, rest, down, hold, up, depth) {
  const r = rng(seed), raw = [], pick = (q) => q[0] + r() * (q[1] - q[0]);
  for (let i = 0; i < n; i++) raw.push({ rest: pick(rest), down: pick(down), hold: pick(hold), up: pick(up), depth: pick(depth) });
  const total = raw.reduce((s, q) => s + q.rest + q.down + q.hold + q.up, 0), k = (tB - tA) / total;
  let t = tA; const reps = [];
  for (const q of raw) { const t0 = t + q.rest * k, tb = t0 + q.down * k, tb2 = tb + q.hold * k, t1 = tb2 + q.up * k; reps.push({ t0, tb, tb2, t1, depth: q.depth }); t = t1; }
  reps[reps.length - 1].t1 = tB;
  return reps;
}

// ------------------------------------------------------------------ timeline
const AGG_RACK = 8.3, AGG_SCREAM = 11.95, AGG_SLAM = [14.05, 14.45], AGG_UNRACK = 15.95, AGG_DONE = 31.0;
const AGG_R1 = [{ t0: -0.42, tb: -0.06, tb2: 0.0, t1: 0.24, depth: 1.02 }].concat(fitReps(17, 0.24, AGG_RACK, 7, [0.16, 0.5], [0.25, 0.35], [0.03, 0.08], [0.2, 0.3], [1.0, 1.07]));
const AGG_R2 = fitReps(29, 16.45, AGG_DONE, 17, [0.1, 0.18], [0.34, 0.42], [0.02, 0.04], [0.2, 0.27], [1.0, 1.06]);
const AGG_REPS = AGG_R1.concat(AGG_R2);
const AGG_LOCKS1 = AGG_R1.map((p) => p.t1).filter((x) => x > 0), AGG_LOCKS2 = AGG_R2.map((p) => p.t1);
const FLEX_SQ = []; for (let q = AGG_DONE + 1.9; q < DUR - 0.3; q += 1) FLEX_SQ.push(q);

const DISC_T1 = 32.2, DISC_N = 26, DISC_P = (DISC_T1 - 0.55) / DISC_N;
const DISC_REPS = [];
for (let k = 0; k <= DISC_N; k++) { const t1 = 0.55 + k * DISC_P, tb2 = t1 - 0.45, tb = tb2 - 0.06, t0 = tb - 0.47; DISC_REPS.push({ t0, tb, tb2, t1, depth: 1 }); }
const DISC_LOCKS = DISC_REPS.map((p) => p.t1), DISC_BOTTOMS = DISC_REPS.map((p) => p.tb + 0.03).filter((x) => x >= 0);
const DISC_WALK = DISC_T1 + 1.35;

const EGO_R1 = [{ t0: -0.6, tb: 0.4, tb2: 0.6, t1: 1.65, depth: 0.62 }, { t0: 2.05, tb: 2.9, tb2: 3.1, t1: 4.1, depth: 0.66 }];
const EGO_REL = 5.22, EGO_KICK = 17.95, EGO_RISE = 19.9, EGO_BARUP = [21.45, 22.1], EGO_PL = [22.25, 22.55], EGO_LAND = 23.0, EGO_REPS0 = 23.2;
const EGO_R2 = [];
for (let k = 0; k < 10; k++) { const t0 = EGO_REPS0 + 0.7 * k, tb = t0 + 0.3; EGO_R2.push({ t0, tb, tb2: tb + 0.04, t1: tb + 0.34, depth: 1 }); }
const EGO_BREAK = EGO_R2[9].tb, EGO_LOCKS = EGO_R2.slice(0, 9).map((p) => p.t1);
const LOCK_T = [AGG_DONE, DISC_T1, null];
const END_T = 35.3;
// full-screen windows: [column, zoom-in start, zoom-out start]; each transition takes FS_TR s
const FS_TR = 0.45, FS_WIN = [[2, -1, 3.0], [0, 10.3, 14.7], [2, 17.35, 23.3]];
function fsAt(i, t) {
  let f = 0;
  for (const [c, a, b] of FS_WIN) if (c === i) f = Math.max(f, sine(ramp(t, a, a + FS_TR)) * (1 - sine(ramp(t, b, b + FS_TR))));
  return f;
}

// paper balls: thrower (0, 1 = bullies at the back, 2 = the third guy), throw t, hit t
const THROWS = [
  { who: 0, tt: 0.45, th: 0.95 }, { who: 1, tt: 1.4, th: 1.9 }, { who: 0, tt: 2.45, th: 2.95 },
  { who: 1, tt: 3.35, th: 3.85 }, { who: 0, tt: 4.25, th: 4.75 }, { who: 2, tt: 16.3, th: 16.75 },
];
const HITS = THROWS.map((q) => q.th);
function hitImpulse(t) {
  let s = 0;
  for (const th of HITS) if (t >= th && t < th + 1.2) s += Math.exp(-(t - th) * 6) * Math.sin((t - th) * 24);
  return s;
}

// percentage counters: keyframes, progress weighted toward the drive-up of each rep
function makePct(keys, reps) {
  const N = DUR * 600 + 1, cum = new Float64Array(N);
  let acc = 0;
  for (let i = 0; i < N; i++) { cum[i] = acc; const ph = repPhase(reps, i / 600).ph; acc += (ph === 'up' ? 1.8 : ph === 'down' ? 0.5 : 1.0) / 600; }
  const Rf = (t) => cum[clamp(Math.round(t * 600), 0, N - 1)];
  return (t) => {
    if (t >= keys[keys.length - 1][0]) return keys[keys.length - 1][1];
    for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) {
      const [ta, pa] = keys[i - 1], [tb, pb] = keys[i];
      return pa + (pb - pa) * (Rf(t) - Rf(ta)) / Math.max(1e-9, Rf(tb) - Rf(ta));
    }
    return keys[keys.length - 1][1];
  };
}
const PCT = [
  makePct([[0, 0], [AGG_RACK, 26], [16.45, 26], [AGG_DONE, 100]], AGG_REPS),
  makePct([[0, 0], [DISC_T1, 100]], DISC_REPS),
  makePct([[0, 0], [4.1, 9], [EGO_REPS0, 9], [EGO_R2[8].t1, 94.5], [EGO_BREAK, 95.5]], EGO_R1.concat(EGO_R2)),
];

// ------------------------------------------------------------------ AGGRESSION
const aggAnger = (t) => clamp(0.32 + 0.38 * sine(ramp(t, 2.2, AGG_RACK)) + 0.12 * ramp(t, 8.6, 11.9) + 0.25 * ramp(t, AGG_SCREAM, AGG_SCREAM + 0.2), 0, 1) * (1 - 0.3 * ramp(t, AGG_DONE + 0.3, AGG_DONE + 1.5));
function aggMuscle(t) {
  let m = 0.15 * sine(ramp(t, AGG_SCREAM + 0.1, 13.4));
  for (const l of AGG_LOCKS2) m += 0.85 / AGG_LOCKS2.length * eout(ramp(t, l - 0.05, l + 0.3));
  return m;
}
function aggPump(t) {
  let s = 0;
  for (const l of AGG_LOCKS2) if (t >= l && t < l + 0.8) s += Math.exp(-(t - l) * 7);
  for (const p of FLEX_SQ) s += 0.9 * win(t, p, p + 0.55, 0.15);
  return Math.min(1, s);
}
function aggC(t) {
  const m = aggMuscle(t), pu = aggPump(t), C0 = CH[0], C = Object.assign({}, C0);
  C.shW = C0.shW + 13 * m; C.armW = C0.armW + 4.5 * m + 1.5 * pu * m; C.foreW = C0.foreW + 2.6 * m; C.thighW = C0.thighW + 4 * m;
  C.calfW = C0.calfW + 2.4 * m; C.fist = C0.fist + 1.3 * m; C.grip = C0.grip + 3 * m;
  C.bulge = 0.25 + 0.85 * m + 0.35 * pu; C.chest = 1.5 + 6 * m; C.m = m;
  return C;
}
function aggRepD(reps, locks, t) {
  const r = repPhase(reps, t);
  if (r.ph === 'down') return Math.pow(r.u, 1.6) * r.p.depth;
  if (r.ph === 'hold') return r.p.depth + 0.04 * Math.sin(r.u * Math.PI);
  if (r.ph === 'up') return r.p.depth * Math.pow(1 - r.u, 2.4);
  return -0.06 * Math.exp(-(t - lastBefore(locks, t)) * 9);
}
// rack the bar (dip, hooks catch it, let go, stand tall), shared by the first and the final rack
function rackSeq(v, P, a, sTo) {
  P.rackCatch = true;
  let d = -0.05 * Math.exp(-Math.max(0, a) * 9);
  if (a > 0.08) d = 0.28 * sine(ramp(a, 0.08, 0.26));
  if (a > 0.32) d = 0.28 * (1 - sine(ramp(a, 0.32, 0.66)));
  v.d = d;
  if (a > 0.27) { P.bar = 'rack'; const w = sine(ramp(a, 0.27, 0.5)); P.handW = [w, w]; }
  v.s = 1 + (sTo - 1) * sine(ramp(a, 0.36, 0.7));
}
function aggPose(t) {
  const L = LANES[0], C = CH[0], P = basePose(L);
  P.eyes = 'angry'; P.kneeOut = 0.7; P.blink = blinkAt(t, 3.1, 0.4);
  if (t < AGG_RACK) {
    const irr = ramp(t, 2.2, AGG_RACK);
    P.d = aggRepD(AGG_R1, AGG_LOCKS1, t) + 0.018 * irr * noise(t * 11);
    P.roll = (0.05 + 0.05 * irr) * noise(t * 2.3 + 4) + 0.03 * noise(t * 7.1);
    P.lean = 0.03 * noise(t * 1.7);
    P.headPitch = 0.16 + 0.05 * noise(t * 1.3 + 9);
    P.shrug = 2 + 1.2 * Math.sin(t * 2 * Math.PI * 1.7);
    P.headYaw = 0.55 * (win(t, 3.1, 3.9) - win(t, 5.0, 5.8) + win(t, 6.9, 7.6));
    return P;
  }
  const v = { d: 0, s: 1.06, lean: 0.1, pitch: 0.4, shrug: 1.5, mouth: 0 };
  let hA = [hangOff(C, -1), hangOff(C, 1)], roll = 0.03 * noise(t * 1.3), tremble = 0;
  if (t < 9.0) { // rack it, step forward toward the camera
    const a = t - AGG_RACK;
    rackSeq(v, P, a, 1.06);
    v.pitch = lerp(0.16, 0.4, sine(ramp(a, 0.2, 0.7))); v.shrug = lerp(2, 1.5, ramp(a, 0, 0.7)); v.lean = 0.1 * sine(ramp(a, 0.3, 0.7));
    roll = 0.05 * noise(t * 2.3 + 4) * (1 - ramp(a, 0, 0.5));
    P.d = v.d; P.s = v.s; P.lean = v.lean; P.headPitch = v.pitch; P.shrug = v.shrug; P.roll = roll;
    return P;
  }
  P.bar = 'rack'; P.handW = [1, 1]; P.blink = 0;
  // head dropped, panting
  const br = Math.sin(2 * Math.PI * 1.9 * t), k = sine(ramp(t, 9.0, 9.45));
  v.lean = lerp(0.1, 0.22, k); v.pitch = lerp(0.4, 0.68, k) + 0.04 * br * k; v.d = 0.07 * k; v.shrug = 1.5 + 2.6 * br * k;
  v.mouth = (0.22 + 0.22 * (0.5 + 0.5 * br)) * k;
  hA = [hangOff(C, -1, 6 * k), hangOff(C, 1, 6 * k)];
  if (t >= AGG_SCREAM) { // head and arms up: AAAAAAA
    const up = sine(ramp(t, AGG_SCREAM, AGG_SCREAM + 0.27)), dn = sine(ramp(t, 13.62, 13.95));
    tremble = up * (1 - dn);
    v.lean = lerp(v.lean, -0.34, up); v.pitch = lerp(v.pitch, -0.42, up); v.d = lerp(v.d, 0.14, up); v.mouth = lerp(v.mouth, 1, up); v.shrug = lerp(v.shrug, 3, up);
    hA = [arcLerp(hA[0], [-17, 58, 8], up), arcLerp(hA[1], [17, 58, 8], up)];
    v.lean = lerp(v.lean, 0.04, dn); v.pitch = lerp(v.pitch, 0.18, dn); v.d = lerp(v.d, 0.05, dn); v.mouth = lerp(v.mouth, 0.15, dn); v.shrug = lerp(v.shrug, 2, dn);
    hA = [arcLerp(hA[0], [-12, -34, 22], dn), arcLerp(hA[1], [12, -34, 22], dn)];
    if (up > 0.3 && dn < 0.7) P.eyes = 'scream';
    for (const [i, ts] of [[0, AGG_SLAM[0]], [1, AGG_SLAM[1]]]) { // slaps each new plate on
      const g = sine(ramp(t, ts - 0.2, ts - 0.04)) * (1 - sine(ramp(t, ts, ts + 0.3)));
      if (g > 0) { hA[i] = arcLerp(hA[i], [(i ? 1 : -1) * 14, 38, 16], g); P.headYaw += (i ? 1 : -1) * 0.45 * g; roll += (i ? 0.05 : -0.05) * g; }
    }
  }
  if (t >= 14.6) { // back under the bar, unrack with the extra weight
    const b1 = sine(ramp(t, 14.6, 14.95)), b2 = sine(ramp(t, 14.85, 15.2));
    v.s = lerp(1.06, 1, b1);
    v.d = lerp(v.d, 0.3, b2); v.pitch = lerp(v.pitch, 0.3, b2); v.lean = lerp(v.lean, 0.05, b2); v.mouth = lerp(v.mouth, 0.2, b2);
    P.rackCatch = true; if (t >= 15.15) P.bar = 'back';
    const hw = 1 - sine(ramp(t, 14.95, 15.3)); P.handW = [hw, hw];
    const u = eout(ramp(t, AGG_UNRACK, AGG_UNRACK + 0.28));
    v.d = lerp(v.d, -0.03, u); v.mouth = Math.max(v.mouth, 0.75 * win(t, AGG_UNRACK - 0.05, AGG_UNRACK + 0.45, 0.1));
    if (t >= AGG_UNRACK + 0.45) P.rackCatch = false;
  }
  if (t >= 16.45 && t < AGG_DONE + 0.05) { // fast, explosive reps; the muscles grow on every lockout
    const k6 = sine(ramp(t, 16.3, 16.65)), r = repPhase(AGG_R2, t);
    P.bar = 'back'; P.handW = [0, 0]; P.rackCatch = false; v.s = 1;
    v.d = aggRepD(AGG_R2, AGG_LOCKS2, t) + 0.012 * noise(t * 15);
    v.lean = lerp(v.lean, 0.03 * noise(t * 1.7), k6); v.pitch = lerp(v.pitch, 0.1 + 0.05 * noise(t * 1.3 + 9), k6);
    v.shrug = lerp(v.shrug, 2.2 + 1.2 * Math.sin(t * 2 * Math.PI * 1.7), k6);
    v.mouth = 0.18 + 0.67 * (r.ph === 'up' ? Math.sin(Math.PI * r.u) : 0);
    roll = 0.04 * noise(t * 2.3 + 4) + 0.025 * noise(t * 7.1);
  }
  if (t >= AGG_DONE + 0.05) { // 100 %: rack, step forward, double-biceps flex
    const a = t - AGG_DONE - 0.05;
    P.bar = 'back'; P.handW = [0, 0];
    rackSeq(v, P, a, 1.07);
    const fx = sine(ramp(t, AGG_DONE + 0.75, AGG_DONE + 1.1));
    hA = [arcLerp(hangOff(C, -1), [-(C.Lu - 6), 26, 6], fx), arcLerp(hangOff(C, 1), [C.Lu - 6, 26, 6], fx)];
    P.armPole = [vlerp([-0.6, -0.6, -0.5], [-1, -0.35, 0.15], fx), vlerp([0.6, -0.6, -0.5], [1, -0.35, 0.15], fx)];
    let sq = 0; for (const p of FLEX_SQ) sq += win(t, p, p + 0.55, 0.15);
    v.pitch = lerp(0.1, -0.14, fx); v.lean = lerp(0.03, -0.12, fx); v.shrug = 2 + 1.5 * fx + 2.5 * sq;
    v.mouth = 0.12 + 0.8 * win(t, AGG_DONE + 0.8, AGG_DONE + 1.55, 0.12) + 0.3 * sq;
    roll = 0.02 * noise(t * 1.1);
  }
  P.d = v.d; P.s = v.s; P.lean = v.lean; P.headPitch = v.pitch; P.mouth = v.mouth; P.handAlt = hA;
  P.shrug = v.shrug + tremble * 1.4 * noise(t * 40);
  P.roll = roll + tremble * 0.03 * noise(t * 37); P.headRoll = tremble * 0.07 * noise(t * 31);
  return P;
}

// ------------------------------------------------------------------ DISCIPLINE: 100 KG, steady, then walks away
function discPose(t) {
  const L = LANES[1], C = CH[1], P = basePose(L);
  const r = repPhase(DISC_REPS, t);
  let d = 0;
  if (r.ph === 'down') d = sine(r.u); else if (r.ph === 'hold') d = 1; else if (r.ph === 'up') d = 1 - sine(r.u);
  P.d = d; P.kneeOut = 0.5; P.eyes = 'flat'; P.shrug = 0.6; P.blink = blinkAt(t, 3.7, 2.2);
  if (t >= DISC_T1) {
    const a = t - DISC_T1;
    P.rackCatch = true;
    d = -0.05 * Math.exp(-a * 9);
    if (a > 0.32) d = 0.3 * sine(ramp(a, 0.32, 0.6));
    if (a > 0.7) d = 0.3 * (1 - sine(ramp(a, 0.7, 1.15)));
    P.d = d;
    if (a > 0.66) { P.bar = 'rack'; const w = sine(ramp(a, 0.66, 1.0)); P.handW = [w, w]; }
    P.s = 1 + 0.05 * sine(ramp(a, 0.7, 1.15));
    const k = sine(ramp(a, 0.8, 1.4));
    P.lean = lerp(0, -0.05, k); P.headPitch = lerp(0, -0.06, k);
    P.yaw = -Math.PI / 2 * sine(ramp(t, DISC_T1 + 1.05, DISC_WALK));
    if (t > DISC_T1 + 1.05) {
      const tw = Math.max(0, t - DISC_WALK), dist = 150 * tw, ws = sine(ramp(t, DISC_T1 + 1.05, DISC_WALK));
      P.x = L.x - dist;
      walkLegs(P, C, dist, ws);
      if (tw <= 0) { P.bob = 0; P.feet.forEach((f) => { f[1] = 5; f[2] = 0; }); }
      P.d = Math.max(P.d, 0) * (1 - ws) + 0.04 * ws;
    }
  }
  return P;
}

// ------------------------------------------------------------------ EGO
const pelY = (C, d) => lerp(C.hipY0, C.hipYpar, Math.max(0, d));
function egoLook(t) {
  let c = mixc(GOLD, '#8A8270', 0.55), g = 0.3;
  const ang = ramp(t, 5.0, 5.2) * (1 - ramp(t, EGO_KICK + 0.05, EGO_KICK + 0.95));
  c = mixc(c, GOLD, ang * 0.6); g = lerp(g, 0.7, ang);
  const desp = ramp(t, EGO_KICK + 0.05, EGO_KICK + 0.95) * (1 - ramp(t, EGO_RISE - 0.05, EGO_RISE + 0.35));
  c = mixc(c, mixc(GOLD, '#8C8C98', 0.7), desp); g = lerp(g, 0.06, desp);
  const reb = ramp(t, EGO_RISE - 0.05, EGO_RISE + 0.45) * (1 - ramp(t, EGO_BREAK + 0.05, EGO_BREAK + 0.6));
  c = mixc(c, GOLD, reb); g = lerp(g, 1.35, reb);
  const brk = ramp(t, EGO_BREAK + 0.05, EGO_BREAK + 0.6);
  c = mixc(c, '#8C8C98', brk); g = lerp(g, 0.05, brk);
  return [c, g];
}
const egoFlare = (t) => clamp(0.25 + 0.35 * ramp(t, 5.0, 5.2) - 0.6 * ramp(t, EGO_KICK, EGO_KICK + 0.35) + ramp(t, EGO_RISE + 0.05, EGO_RISE + 0.55) - ramp(t, EGO_BREAK, EGO_BREAK + 0.3), 0, 1);
const egoDroop = (t) => ramp(t, EGO_KICK + 0.25, EGO_KICK + 0.65) * (1 - ramp(t, EGO_RISE + 0.05, EGO_RISE + 0.45)) + ramp(t, EGO_BREAK + 0.2, EGO_BREAK + 0.6);
const CLUTCH = [[-2, -50, 12], [6, -50, 12]], SPREAD = [[-52, 16, 10], [52, 16, 10]];
function egoPoseRaw(t) {
  const L = LANES[2], C = CH[2], P = basePose(L);
  [P.color, P.glow] = egoLook(t);
  P.kneeOut = lerp(-0.32, 0.55, ramp(t, 4.9, 5.3));
  const imp = hitImpulse(t), hang = [hangOff(C, -1), hangOff(C, 1)];
  if (t < 5.0) { // awkward light reps while paper balls fly in
    const r = repPhase(EGO_R1, t);
    let d = 0;
    if (r.ph === 'down') d = sine(r.u) * r.p.depth;
    else if (r.ph === 'hold') d = r.p.depth + 0.03 * noise(t * 6);
    else if (r.ph === 'up') d = r.p.depth * (1 - sine(r.u)) + 0.05 * Math.sin(r.u * Math.PI) * noise(t * 3);
    P.d = d;
    P.roll = 0.08 * noise(t * 2.7 + 1) + 0.04 * noise(t * 6.3);
    P.lean = 0.07; P.headPitch = 0.22 + 0.08 * noise(t * 1.1); P.blink = blinkAt(t, 2.6, 1.1); P.eyes = t > 4.8 ? 'angry' : 'sad';
    const an = ramp(t, 4.75, 5.0); P.shrug = lerp(-2, 0, an); P.shIn = 1 - an;
  } else if (t < 5.45) { // throws the bar off his back onto the floor
    const a = t - 5.0;
    P.d = a < 0.1 ? 0.2 * sine(a / 0.1) : lerp(0.2, -0.06, eout(ramp(a, 0.1, 0.22)));
    P.shrug = lerp(0, 4, ramp(a, 0.06, 0.2)); P.eyes = 'angry'; P.mouth = 0.5 * ramp(a, 0.05, 0.2);
    P.headPitch = lerp(0.22, -0.05, sine(ramp(a, 0, 0.2))); P.lean = lerp(0.07, -0.06, sine(ramp(a, 0.06, 0.22)));
    P.roll = 0.08 * noise(t * 2.7 + 1) * (1 - ramp(a, 0, 0.2));
    P.barLift = 26 * sine(ramp(t, 5.1, EGO_REL));
    if (t >= EGO_REL) {
      const w = sine(ramp(t, EGO_REL, EGO_REL + 0.12)), k2 = sine(ramp(t, 5.3, 5.45)), upA = [[-16, 44, -8], [16, 44, -8]];
      P.handW = [w, w]; P.handAlt = [arcLerp(upA[0], hang[0], k2), arcLerp(upA[1], hang[1], k2)];
    }
  } else if (t < 7.6) { // turns to the bullies and screams
    const k = sine(ramp(t, 5.45, 5.9)), sc = sine(ramp(t, 6.15, 6.35)) * (1 - sine(ramp(t, 7.3, 7.6)));
    P.yaw = 1.2 * k; P.eyes = 'angry'; P.handW = [1, 1];
    P.d = lerp(-0.06, 0.04, k) + 0.06 * sc;
    P.shrug = lerp(4, 1.5, k) + 2.2 * sc + 1.2 * sc * noise(t * 40);
    P.headPitch = lerp(-0.05, 0.05, k) - 0.17 * sc; P.lean = lerp(-0.06, 0.02, k) + 0.12 * sc;
    P.mouth = lerp(0.5, 0.1, k) * (1 - sc) + sc;
    P.handAlt = [arcLerp(hang[0], [-8, -50, -14], sc), arcLerp(hang[1], [8, -50, -14], sc)];
    P.roll = 0.02 * sc * noise(t * 33); P.headRoll = 0.05 * sc * noise(t * 29);
    if (sc > 0.3) P.eyes = 'scream';
  } else if (t < EGO_KICK) { // fumes at the camera, then watches the third guy walk up
    const k = sine(ramp(t, 7.6, 8.2)), k2 = sine(ramp(t, 15.5, 16.1)), bc = sine(ramp(t, EGO_KICK - 0.45, EGO_KICK - 0.1));
    const fume = ramp(t, 7.6, 8.4) * (1 - k2), br = Math.sin(2 * Math.PI * 1.3 * t);
    P.yaw = lerp(lerp(1.2, 0.25, k), 0.85, k2); P.eyes = 'angry'; P.handW = [1, 1]; P.handAlt = hang;
    P.headYaw = 0.35 * (win(t, 8.9, 9.7, 0.2) - win(t, 15.0, 15.45, 0.15)) * (1 - k2);
    P.d = 0.04 + 0.06 * bc; P.shrug = 1.5 + 1.5 * bc + 1.4 * fume * br; P.headPitch = 0.05 - 0.04 * bc + 0.03 * fume * br; P.lean = 0.02;
    P.mouth = 0.1 + 0.12 * fume * (0.5 + 0.5 * br); P.blink = blinkAt(t, 2.9, 0.8);
  } else if (t < EGO_KICK + 0.6) { // kicked in the shin, collapses onto his side
    const a = t - EGO_KICK, f = ein(ramp(t, EGO_KICK + 0.05, EGO_KICK + 0.55));
    P.yaw = lerp(0.85, 0.1, sine(ramp(a, 0, 0.3))); P.eyes = a < 0.42 ? 'wide' : 'sad'; P.kneeOut = 0.4;
    P.mouth = lerp(0.1, 0.9, ramp(a, 0, 0.06)) * (1 - 0.85 * ramp(a, 0.45, 0.6));
    P.d = lerp(0.1, 0.5, sine(ramp(a, 0, 0.4))); P.lean = lerp(0.02, 0.85, sine(ramp(a, 0.12, 0.6)));
    P.headPitch = lerp(0.01, 0.35, sine(ramp(a, 0.2, 0.6))); P.shrug = lerp(3, 1, ramp(a, 0, 0.5));
    P.rot = -1.45 * f; P.pivot = 'pel'; P.off = [-4 * f, (pelY(C, P.d) - 12) * f];
    const fl = [[-30, 24, 10], [30, 24, 10]], k1 = sine(ramp(a, 0.02, 0.2)), k2 = sine(ramp(a, 0.35, 0.6));
    P.handW = [1, 1]; P.handAlt = [0, 1].map((i) => arcLerp(arcLerp(hang[i], fl[i], k1), CLUTCH[i], k2));
  } else if (t < EGO_RISE) { // lying curled up: despair
    P.d = 0.5; P.lean = 0.85; P.headPitch = 0.35; P.kneeOut = 0.4; P.yaw = 0.1;
    P.rot = -1.45 + 0.015 * Math.sin(t * 2.3); P.pivot = 'pel'; P.off = [-4, pelY(C, 0.5) - 12];
    P.eyes = 'sad'; P.blink = blinkAt(t, 1.9, 0.3); P.mouth = 0.12;
    P.handW = [1, 1]; P.handAlt = CLUTCH;
    P.shrug = 1 + 0.9 * Math.sin(t * 2 * Math.PI * 0.7) * ramp(t, EGO_KICK + 0.6, EGO_KICK + 1.05);
  } else if (t < EGO_RISE + 1.25) { // reborn: rises back up and leaves the floor
    const R0 = EGO_RISE, k = sine(ramp(t, R0 + 0.05, R0 + 1.15)), sp = sine(ramp(t, R0 + 0.4, R0 + 1.2));
    P.d = lerp(0.5, 0, k); P.lean = lerp(0.85, -0.08, k); P.headPitch = lerp(0.35, -0.25, k); P.kneeOut = lerp(0.4, 0.55, k); P.yaw = lerp(0.1, 0, k);
    P.rot = (-1.45 + 0.015 * Math.sin(t * 2.3)) * (1 - k); P.pivot = 'pel'; P.off = [-4 * (1 - k), (pelY(C, P.d) - 12) * (1 - k)];
    P.yo = -18 * sine(ramp(t, R0 + 0.85, R0 + 1.55));
    P.eyes = k > 0.25 ? 'slit' : 'sad'; P.mouth = 0.12 * (1 - k);
    P.handW = [1, 1]; P.handAlt = [arcLerp(CLUTCH[0], SPREAD[0], sp), arcLerp(CLUTCH[1], SPREAD[1], sp)];
    P.shrug = lerp(1, 2.5, k);
  } else if (t < EGO_REPS0) { // hovers, the bar flies to his back, 250 KG plates appear, lands
    const R0 = EGO_RISE, g = sine(ramp(t, EGO_BARUP[1] - 0.3, EGO_BARUP[1]));
    P.yaw = 0; P.kneeOut = 0.55; P.eyes = 'slit';
    const hover = -18 * sine(ramp(t, R0 + 0.85, R0 + 1.55)) + 3 * Math.sin((t - R0 - 1.25) * 2 * Math.PI * 0.8) * (1 - ramp(t, EGO_LAND - 0.6, EGO_LAND - 0.4));
    P.yo = hover * (1 - ein(ramp(t, EGO_LAND - 0.35, EGO_LAND)));
    P.d = 0.25 * Math.sin(Math.PI * ramp(t, EGO_LAND, EGO_REPS0));
    P.headPitch = lerp(-0.25, 0.12, g); P.shrug = 2.5 - 1.3 * g; P.lean = lerp(-0.08, 0.04, g);
    P.handW = [1 - g, 1 - g]; P.handAlt = SPREAD;
  } else if (t < EGO_BREAK) { // ten smooth reps, no tremble
    const r = repPhase(EGO_R2, t);
    let d = 0;
    if (r.ph === 'down') d = sine(r.u); else if (r.ph === 'hold') d = 1; else if (r.ph === 'up') d = 1 - sine(r.u);
    P.d = d; P.lean = 0.04; P.headPitch = 0.12; P.shrug = 1.2; P.eyes = 'slit';
  } else { // the shin cracks at the bottom of rep 10: drops the bar, falls, wheezes
    const a = t - EGO_BREAK, f = ein(ramp(a, 0.06, 0.5)), wz = Math.abs(Math.sin(a * 2 * Math.PI * 1.15));
    P.d = lerp(1, 0.5, sine(ramp(a, 0.05, 0.5))); P.lean = lerp(0.04, 0.8, sine(ramp(a, 0.1, 0.6)));
    P.headPitch = lerp(0.12, 0.3, ramp(a, 0, 0.5)) - 0.25 * win(a, 0, 0.4, 0.05);
    P.eyes = a < 0.4 ? 'wide' : 'dull'; P.blink = a > 1 ? blinkAt(t, 2.2, 0.7) : 0;
    P.mouth = a < 0.6 ? ramp(a, 0, 0.05) : 0.45 + 0.35 * wz;
    P.rot = 1.45 * f + (a > 0.5 ? 0.012 * noise(t * 9) : 0); P.pivot = 'pel'; P.off = [4 * f, (pelY(C, P.d) - 12) * f];
    P.shrug = lerp(1.2, 0.5, f) + (a > 0.6 ? 1.6 * wz : 0);
    const hw = sine(ramp(a, 0.05, 0.16)), fl = [[-30, 24, 10], [30, 24, 10]], cl = [[-6, -50, 12], [2, -50, 12]];
    P.handW = [hw, hw]; P.handAlt = [0, 1].map((i) => arcLerp(fl[i], cl[i], sine(ramp(a, 0.35, 0.65))));
  }
  P.headRoll += -0.3 * imp; P.headPitch += 0.14 * imp; P.roll += 0.03 * imp;
  return P;
}
// free bar: thrown or dropped, falls to the floor and bounces once
function freeBar(c0, t0, vy, restY, t, g = 2600) {
  const tau = Math.max(0, t - t0), A = 0.5 * g, Cc = c0[1] - restY;
  const ti = (-vy + Math.sqrt(vy * vy - 4 * A * Cc)) / (2 * A);
  let y, ang;
  if (tau < ti) { y = c0[1] + vy * tau + A * tau * tau; ang = 0.08 * Math.sin(tau * 9); }
  else {
    const vi = vy + g * ti, tb = tau - ti, v2 = vi * 0.18, tb2 = 2 * v2 / g;
    y = tb < tb2 ? restY - (v2 * tb - A * tb * tb) : restY; ang = 0.08 * Math.sin(ti * 9) * Math.exp(-tb * 6) * Math.cos(tb * 25);
  }
  return { c: [c0[0], y], dir: [Math.cos(ang), Math.sin(ang)], ti: t0 + ti };
}
const attachedBarAt = (t) => rig(LANES[2], CH[2], egoPoseRaw(t)).bar.c;
const EGO_B = { rel: attachedBarAt(EGO_REL), brk: attachedBarAt(EGO_BREAK + 0.05) };
EGO_B.relImpact = freeBar(EGO_B.rel, EGO_REL, -260, FLOOR - 30, 99).ti;
EGO_B.brkImpact = freeBar(EGO_B.brk, EGO_BREAK + 0.05, 0, FLOOR - 82, 99).ti;
function egoPose(t) {
  const P = egoPoseRaw(t);
  if (t >= EGO_REL && t < EGO_BARUP[1]) {
    const fb = freeBar(EGO_B.rel, EGO_REL, -260, FLOOR - 30, t);
    if (t < EGO_BARUP[0]) P.barOv = { c: fb.c, dir: fb.dir, w: 1 };
    else {
      const u = ramp(t, EGO_BARUP[0], EGO_BARUP[1]), w = 1 - sine(u);
      P.barOv = { c: [fb.c[0] + 6 * Math.sin((t - EGO_BARUP[0]) * 9) * w, fb.c[1] - 14 * Math.sin(Math.PI * u)], dir: [1, 0], w };
    }
  } else if (t >= EGO_BREAK + 0.05) {
    const fb = freeBar(EGO_B.brk, EGO_BREAK + 0.05, 0, FLOOR - 82, t);
    P.barOv = { c: fb.c, dir: fb.dir, w: 1 };
  }
  return P;
}

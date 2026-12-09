/* 9:16 gym short renderer: HTML5 Canvas, deterministic, stepped frame by frame from Playwright.
   window.renderAtTime(t) draws the frame at time t (dt = 1/60). Simulation state (particles, ropes, paper balls)
   is stepped at a fixed 60 Hz, so the result does not depend on how the frames are requested. */
'use strict';
(function () {
  const W = 1080, H = 1920, FPS = 60, DT = 1 / FPS, DUR = 28, NF = 1680;
  const FLOOR = 1480, CY0 = 220, CY1 = 1520, CW = 300;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');

  // ------------------------------------------------------------------ math
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, u) => a + (b - a) * u;
  const sat = (x) => clamp(x, 0, 1);
  const ramp = (t, a, b) => sat((t - a) / (b - a));
  const sine = (u) => 0.5 - 0.5 * Math.cos(Math.PI * sat(u));
  const eout = (u) => 1 - Math.pow(1 - sat(u), 3);
  const ein = (u) => Math.pow(sat(u), 3);
  const hash = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const noise = (x) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; };
  function rng(seed) {
    let s = seed >>> 0;
    return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  const lastBefore = (arr, t) => { let r = -Infinity; for (const x of arr) if (x <= t) r = x; return r; };

  const vadd = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const vsub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const vmul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
  const vdot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const vlen = (a) => Math.sqrt(vdot(a, a));
  const vnorm = (a) => { const l = vlen(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const vcross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const vlerp = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
  // blend two shoulder-relative hand offsets along an arc (keeps the reach, so the elbow never folds shut)
  const arcLerp = (a, b, u) => { const m = vlerp(a, b, u), l = vlen(m); return l < 1e-6 ? m : vmul(m, lerp(vlen(a), vlen(b), u) / l); };
  function pathAt(keys, a) { // keys: [[time, offset], ...]
    if (a <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (a < keys[i][0]) return arcLerp(keys[i - 1][1], keys[i][1], sine((a - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])));
    return keys[keys.length - 1][1];
  }
  function rotAxis(v, k, ang) {
    const c = Math.cos(ang), s = Math.sin(ang), kv = vcross(k, v), kd = vdot(k, v) * (1 - c);
    return [v[0] * c + kv[0] * s + k[0] * kd, v[1] * c + kv[1] * s + k[1] * kd, v[2] * c + kv[2] * s + k[2] * kd];
  }
  // two-bone IK: joint between a and b, bending toward the pole direction (never the other way)
  function ik2(a, b, L1, L2, pole) {
    const dv = vsub(b, a);
    let dist = vlen(dv);
    const dn = dist > 1e-6 ? vmul(dv, 1 / dist) : [0, -1, 0];
    dist = clamp(dist, Math.abs(L1 - L2) + 0.5, L1 + L2 - 0.05);
    const p = vnorm(vsub(pole, vmul(dn, vdot(pole, dn))));
    const x = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist);
    const h = Math.sqrt(Math.max(0, L1 * L1 - x * x));
    return [vadd(vadd(a, vmul(dn, x)), vmul(p, h)), vadd(a, vmul(dn, dist))];
  }
  const flexDeg = (a, m, e) => Math.acos(clamp(vdot(vnorm(vsub(m, a)), vnorm(vsub(e, m))), -1, 1)) * 180 / Math.PI;

  // ------------------------------------------------------------------ colour
  const hex = (c) => { c = c.replace('#', ''); return [parseInt(c.slice(0, 2), 16), parseInt(c.slice(2, 4), 16), parseInt(c.slice(4, 6), 16)]; };
  const toRgb = (c) => (typeof c === 'string' ? hex(c) : c);
  const mixc = (a, b, u) => { const A = toRgb(a), B = toRgb(b); return [lerp(A[0], B[0], u), lerp(A[1], B[1], u), lerp(A[2], B[2], u)]; };
  const rgba = (c, a = 1) => { const C = toRgb(c); return `rgba(${C[0] | 0},${C[1] | 0},${C[2] | 0},${a})`; };
  const RED = '#FF1744', CYAN = '#00F0FF', GOLD = '#FFD700', GRAY = '#52525E';
  const BLOOD = '#7A0A14', BLOOD_D = '#4E050C', BLOOD_H = '#C2283A';

  // glow sprites (drawn with drawImage, far cheaper than shadowBlur per particle)
  function sprite(c, hard) {
    const s = document.createElement('canvas'); s.width = s.height = 64;
    const g = s.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    const C = toRgb(c);
    gr.addColorStop(0, `rgba(${C},1)`); gr.addColorStop(hard ? 0.25 : 0.12, `rgba(${C},${hard ? 0.9 : 0.55})`);
    gr.addColorStop(0.5, `rgba(${C},0.14)`); gr.addColorStop(1, `rgba(${C},0)`);
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    return s;
  }
  const SPR = { ember: sprite('#FF3B3B', true), emberO: sprite('#FF8A3D', true), gold: sprite('#FFD34A', true),
    chalk: sprite('#F4F4F8', false), dust: sprite('#B9B3A6', false), cyan: sprite('#7FF8FF', true) };

  // ------------------------------------------------------------------ layout
  const COLS = [
    { name: 'AGGRESSION', x0: 45, color: RED },
    { name: 'OBSESSION', x0: 390, color: CYAN },
    { name: 'EGO', x0: 735, color: GOLD },
  ];
  COLS.forEach((c) => { c.x1 = c.x0 + CW; c.cx = c.x0 + CW / 2; });

  function mkChar(o) {
    const off = o.stance - o.hipW / 2;
    o.hipY0 = 5 + Math.sqrt(Math.pow(0.985 * (o.Lth + o.Lsh), 2) - off * off);
    o.hipYpar = 5 + o.Lsh * 0.84 + 3;
    return o;
  }
  const CH = [
    mkChar({ shW: 32, hipW: 18, Lt: 60, Lu: 33, Lf: 31, Lth: 54, Lsh: 52, stance: 38, grip: 56, R: 13, thighW: 8, armW: 7.5, foreW: 5.5, calfW: 5.5, fist: 5.2, lean0: 0.22, leanD: 0.46 }),
    mkChar({ shW: 25, hipW: 15, Lt: 64, Lu: 34, Lf: 32, Lth: 55, Lsh: 53, stance: 33, grip: 51, R: 13, thighW: 7, armW: 6.5, foreW: 5, calfW: 5, fist: 4.6, lean0: 0.0, leanD: 0.44 }),
    mkChar({ shW: 23, hipW: 14, Lt: 62, Lu: 32, Lf: 30, Lth: 54, Lsh: 52, stance: 30, grip: 50, R: 13, thighW: 6.5, armW: 6, foreW: 4.6, calfW: 4.6, fist: 4.4, lean0: 0.08, leanD: 0.46 }),
  ];
  const BULLY = mkChar({ shW: 22, hipW: 15, Lt: 54, Lu: 28, Lf: 26, Lth: 46, Lsh: 44, stance: 11, grip: 0, R: 13, thighW: 7, armW: 6.5, foreW: 6, calfW: 6, fist: 4.5, lean0: 0.2, leanD: 0.4 });

  // ------------------------------------------------------------------ rep schedules
  function makeAggReps() {
    const r = rng(17), reps = [{ t0: -0.42, tb: -0.06, tb2: 0.0, t1: 0.24, depth: 1.02 }];
    const N = 17, raw = [];
    for (let i = 0; i < N; i++) {
      const late = i / (N - 1);
      raw.push({ rest: 0.16 + r() * 0.34, down: 0.25 + r() * 0.1, hold: 0.03 + r() * 0.05, up: 0.18 + r() * 0.06 + late * 0.12, depth: 1.0 + r() * 0.07 });
    }
    const total = raw.reduce((s, q) => s + q.rest + q.down + q.hold + q.up, 0), k = (20.2 - 0.24) / total;
    let t = 0.24;
    for (const q of raw) {
      const t0 = t + q.rest * k, tb = t0 + q.down * k, tb2 = tb + q.hold * k, t1 = tb2 + q.up * k;
      reps.push({ t0, tb, tb2, t1, depth: q.depth }); t = t1;
    }
    reps[reps.length - 1].t1 = 20.2;
    return reps;
  }
  const OBS_T = (21.8 - 0.65) / 20;
  function makeObsReps() {
    const reps = [];
    for (let k = 0; k <= 20; k++) { const t1 = 0.65 + k * OBS_T, tb2 = t1 - 0.43, tb = tb2 - 0.06, t0 = tb - 0.43; reps.push({ t0, tb, tb2, t1, depth: 1 }); }
    return reps;
  }
  const EGO_LIGHT = [
    { t0: -0.75, tb: 0.3, tb2: 0.5, t1: 1.6, depth: 0.62 },
    { t0: 2.0, tb: 2.85, tb2: 3.05, t1: 4.05, depth: 0.66 },
    { t0: 4.4, tb: 5.15, tb2: 5.35, t1: 6.3, depth: 0.6 },
  ];
  const EGO_HEAVY = [
    { t0: 11.5, tb: 12.7, tb2: 12.9, t1: 14.3, depth: 1.0 },
    { t0: 14.65, tb: 15.55, tb2: 15.7, t1: 16.95, depth: 1.0 },
    { t0: 17.3, tb: 18.2, tb2: 18.35, t1: 19.65, depth: 1.0 },
    { t0: 20.0, tb: 20.9, tb2: 21.05, t1: 22.35, depth: 1.0 },
    { t0: 22.6, tb: 23.45, tb2: 23.55, t1: 25.2, depth: 1.0, stick: true },
  ];
  function repPhase(reps, t) {
    for (const p of reps) {
      if (t < p.t0) return { ph: 'top', p, u: 0 };
      if (t < p.tb) return { ph: 'down', p, u: (t - p.t0) / (p.tb - p.t0) };
      if (t < p.tb2) return { ph: 'hold', p, u: (t - p.tb) / (p.tb2 - p.tb) };
      if (t < p.t1) return { ph: 'up', p, u: (t - p.tb2) / (p.t1 - p.tb2) };
    }
    return { ph: 'done', p: reps[reps.length - 1], u: 0 };
  }
  const AGG_REPS = makeAggReps(), OBS_REPS = makeObsReps(), EGO_REPS = EGO_LIGHT.concat(EGO_HEAVY);
  const AGG_LOCKS = AGG_REPS.map((p) => p.t1), OBS_LOCKS = OBS_REPS.map((p) => p.t1);
  const OBS_BOTTOMS = OBS_REPS.map((p) => p.tb + 0.03).filter((x) => x >= 0);
  const EGO_LOCKS = EGO_HEAVY.map((p) => p.t1);
  const LOCK_T = [20.2, 21.8, 25.2];

  // percentage counters: storyboard keyframes, with progress weighted toward the drive-up of each rep
  function makePct(keys, reps) {
    const N = 16801, cum = new Float64Array(N);
    let acc = 0;
    for (let i = 0; i < N; i++) {
      cum[i] = acc;
      const ph = repPhase(reps, i / 600).ph;
      acc += (ph === 'up' ? 1.8 : ph === 'down' ? 0.5 : 1.0) / 600;
    }
    const Rf = (t) => cum[clamp(Math.round(t * 600), 0, N - 1)];
    return (t) => {
      if (t >= keys[keys.length - 1][0]) return 100;
      for (let i = 1; i < keys.length; i++) {
        if (t < keys[i][0]) {
          const [ta, pa] = keys[i - 1], [tb, pb] = keys[i];
          return pa + (pb - pa) * (Rf(t) - Rf(ta)) / Math.max(1e-9, Rf(tb) - Rf(ta));
        }
      }
      return 100;
    };
  }
  const PCT = [
    makePct([[0, 0], [4.5, 24], [9.5, 52], [13.5, 72], [16.5, 84], [20.2, 100]], AGG_REPS),
    makePct([[0, 0], [4.5, 20], [9.5, 46], [15.0, 74], [16.5, 78], [21.8, 100]], OBS_REPS),
    makePct([[0, 0], [4.5, 11], [7.2, 13], [9.5, 14], [10.0, 14], [16.5, 48], [22.5, 82], [25.2, 100]], EGO_REPS),
  ];

  // ------------------------------------------------------------------ paper-ball schedule (bully, throw t, hit t)
  const THROWS = [
    { b: 0, tt: 0.45, th: 0.95, hit: true }, { b: 1, tt: 1.35, th: 1.85, hit: true },
    { b: 0, tt: 2.45, th: 2.95, hit: true }, { b: 1, tt: 3.35, th: 3.85, hit: true },
    { b: 0, tt: 4.3, th: 4.82, hit: false },
    { b: 1, tt: 5.05, th: 5.5, hit: true }, { b: 0, tt: 5.28, th: 5.72, hit: true }, { b: 1, tt: 5.5, th: 5.95, hit: true },
  ];
  const HITS = THROWS.filter((q) => q.hit).map((q) => q.th);
  function hitImpulse(t) {
    let s = 0;
    for (const th of HITS) if (t >= th && t < th + 1.2) s += Math.exp(-(t - th) * 6) * Math.sin((t - th) * 24);
    return s;
  }

  // ------------------------------------------------------------------ poses
  function basePose(L) {
    return { x: L.cx, s: 1, yo: 0, yaw: 0, px: 0, d: 0, bob: 0, hipZ: 0, lean: 0, roll: 0, shrug: 0, shIn: 0,
      headPitch: 0, headRoll: 0, headYaw: 0, kneeOut: 0.55, kneeJit: 0, stance: L.C.stance, feet: null, walk: false,
      bar: 'back', rackCatch: false, handW: [0, 0], handAlt: ['hang', 'hang'], swing: [0, 0], eyes: 'angry', blink: 0,
      color: L.color, glow: 1 };
  }
  function blinkAt(t, period, seed) {
    const k = Math.floor((t + seed) / period), ph = (t + seed) - k * period, jit = hash(k * 3.7 + seed) * 0.6;
    const u = (ph - jit) / 0.14;
    return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0;
  }
  // rack the bar, step forward out from under it, stand tall: shared by AGGRESSION and OBSESSION
  function finishSeq(P, t, tl, calm) {
    if (t < tl) return;
    const a = t - tl;
    P.rackCatch = true;
    let d = -0.05 * Math.exp(-a * 9);
    if (a > 0.32) d = 0.3 * sine(ramp(a, 0.32, 0.6));
    if (a > 0.7) d = 0.3 * (1 - sine(ramp(a, 0.7, 1.15)));
    P.d = d;
    if (a > 0.66) { P.bar = 'rack'; const w = sine(ramp(a, 0.66, 1.0)); P.handW = [w, w]; P.handAlt = ['hang', 'hang']; }
    P.s = 1 + 0.05 * sine(ramp(a, 0.7, 1.15));
    const k = sine(ramp(a, 0.8, 1.4));
    P.roll *= 1 - k * calm; P.lean = lerp(P.lean, -0.07, k); P.headPitch = lerp(P.headPitch, -0.06, k);
    if (a > 1.0) P.shrug = lerp(P.shrug, 1.5 + 2.2 * Math.sin(t * 2 * Math.PI * 0.9), k);
  }

  function aggPose(t) {
    const L = LANES[0], P = basePose(L);
    const r = repPhase(AGG_REPS, t), lt = t - lastBefore(AGG_LOCKS, t);
    let d;
    if (r.ph === 'down') d = Math.pow(r.u, 1.6) * r.p.depth;
    else if (r.ph === 'hold') d = r.p.depth + 0.04 * Math.sin(r.u * Math.PI);
    else if (r.ph === 'up') d = r.p.depth * Math.pow(1 - r.u, 2.4);
    else d = -0.06 * Math.exp(-lt * 9);
    P.d = d;
    P.roll = 0.05 * noise(t * 2.3 + 4) + 0.03 * noise(t * 7.1);
    P.lean = 0.03 * noise(t * 1.7);
    P.headPitch = 0.16 + 0.05 * noise(t * 1.3 + 9);
    P.shrug = 2 + 1.2 * Math.sin(t * 2 * Math.PI * 1.7);
    P.kneeOut = 0.7;
    P.eyes = 'angry';
    P.blink = blinkAt(t, 3.1, 0.4);
    finishSeq(P, t, 20.2, 0.8);
    return P;
  }
  function obsPose(t) {
    const L = LANES[1], P = basePose(L);
    const r = repPhase(OBS_REPS, t);
    let d = 0;
    if (r.ph === 'down') d = sine(r.u);
    else if (r.ph === 'hold') d = 1;
    else if (r.ph === 'up') d = 1 - sine(r.u);
    P.d = d;
    P.kneeOut = 0.5;
    P.eyes = 'flat';
    P.shrug = 0.6;
    finishSeq(P, t, 21.8, 1);
    if (t > 21.8 + 1.4) P.shrug = 0.6 + 0.6 * Math.sin(t * 2 * Math.PI * 0.5);
    return P;
  }
  const WALK_T0 = 26.05, WALK_V = 150, WALK_R = 18;
  function egoPose(t) {
    const L = LANES[2], P = basePose(L);
    const snap = ramp(t, 7.2, 7.55), off = ramp(t, 25.55, 25.85);
    P.color = mixc(mixc(mixc(GOLD, '#8A8270', 0.5), GOLD, snap), GRAY, off);
    P.glow = lerp(lerp(0.3, 1.0, snap), 0, off);
    P.eyes = t < 7.2 ? 'sad' : t < 25.55 ? 'slit' : 'dull';
    P.kneeOut = lerp(-0.32, 0.55, ramp(t, 9.4, 10.0));
    const imp = hitImpulse(t);
    const r = repPhase(EGO_REPS, t);
    let d = 0;
    if (t < 6.32) { // awkward light reps
      if (r.ph === 'down') d = sine(r.u) * r.p.depth;
      else if (r.ph === 'hold') d = r.p.depth + 0.03 * noise(t * 6);
      else if (r.ph === 'up') d = r.p.depth * (1 - sine(r.u)) + 0.05 * Math.sin(r.u * Math.PI) * noise(t * 3);
      P.roll = 0.08 * noise(t * 2.7 + 1) + 0.04 * noise(t * 6.3);
      P.lean = 0.07; P.headPitch = 0.22 + 0.08 * noise(t * 1.1); P.shrug = -2; P.shIn = 1;
      P.blink = blinkAt(t, 2.6, 1.1);
    } else if (t < 7.2) { // racks the bar, deflates under it
      d = t < 6.58 ? 0.26 * sine(ramp(t, 6.32, 6.58)) : lerp(0.26, 0.22, ramp(t, 6.58, 6.9));
      P.rackCatch = true;
      P.lean = lerp(0.07, 0.16, ramp(t, 6.3, 6.9)); P.headPitch = lerp(0.22, 0.34, ramp(t, 6.3, 6.9));
      P.shrug = -3; P.shIn = 2; P.roll = 0.03 * noise(t * 2);
      P.blink = blinkAt(t, 2.6, 1.1);
    } else if (t < 10.0) { // the snap: freeze, then slam the 250 KG plates on, then set under the bar
      const k = ramp(t, 7.2, 7.45);
      d = t < 9.5 ? lerp(0.22, 0.3, sine(ramp(t, 7.2, 7.5))) : lerp(0.3, 0.4, sine(ramp(t, 9.5, 9.85)));
      P.rackCatch = true;
      P.lean = lerp(0.16, 0.06, k); P.headPitch = lerp(0.34, 0.46, k);
      P.shrug = lerp(-3, 2, k) + (t > 7.6 ? 1.2 * Math.sin(t * 2 * Math.PI * 1.3) : 0); P.shIn = lerp(2, 0, k);
      for (const [i, a, b] of [[0, 7.55, 7.85], [1, 8.55, 8.85]]) {
        const up = sine(ramp(t, a, a + 0.18)), down = ein(ramp(t, b - 0.09, b));
        P.handW[i] = up * (1 - down); P.handAlt[i] = [(i ? 1 : -1) * 12, 36, 16];
        P.roll += (i ? 0.06 : -0.06) * up * (1 - ramp(t, b, b + 0.3));
      }
      if (t > 9.5) P.headPitch = lerp(0.46, 0.3, ramp(t, 9.5, 9.9));
    } else if (t < 11.5) { // unrack: drive up, bar lifts off the hooks and bends
      d = 0.4 * (1 - eout(ramp(t, 10.0, 10.28)));
      P.rackCatch = t < 10.4;
      P.lean = 0.05; P.headPitch = 0.3; P.shrug = 1 + 1.5 * Math.sin(t * 2 * Math.PI * 1.4);
      P.roll = 0.03 * Math.exp(-(t - 10) * 3) * Math.sin((t - 10) * 30);
    } else if (t < 25.2) { // heavy 250 KG reps
      const p = r.p;
      if (r.ph === 'down') d = sine(r.u) * p.depth;
      else if (r.ph === 'hold') d = p.depth;
      else if (r.ph === 'up') {
        if (p.stick) { // sticking point grind 23.5-25.0
          const u = r.u;
          d = u < 0.22 ? lerp(1, 0.6, sine(u / 0.22)) : u < 0.8 ? lerp(0.6, 0.5, (u - 0.22) / 0.58) : lerp(0.5, 0, sine((u - 0.8) / 0.2));
        } else d = 1 - (0.5 - 0.5 * Math.cos(Math.PI * Math.pow(r.u, 1.25)));
      }
      const work = r.ph === 'down' || r.ph === 'hold' || r.ph === 'up';
      const tr = work ? (r.ph === 'up' && p.stick && r.u > 0.2 && r.u < 0.82 ? 2.4 : 1) : 0.2;
      d += 0.012 * tr * noise(t * 17);
      P.roll = 0.015 * tr * noise(t * 13 + 3);
      P.kneeJit = (t > 11.5 && t < 12.9 ? 0.3 : 0.08 * tr) * noise(t * 19);
      P.lean = 0.04; P.headPitch = 0.28 + 0.04 * noise(t * 0.9); P.shrug = 1.2;
    } else { // lock-out, dump the bar onto the hooks, go gray, turn and walk away
      P.lean = 0.04; P.headPitch = 0.28;
      d = t < 25.42 ? -0.03 : t < 25.6 ? 0.34 * ein(ramp(t, 25.42, 25.54)) : lerp(0.34, 0.06, sine(ramp(t, 25.6, 25.95)));
      if (t >= 25.42) { P.rackCatch = true; P.bar = t >= 25.55 ? 'rack' : 'back'; }
      if (t >= 25.55) { const w = sine(ramp(t, 25.55, 25.85)); P.handW = [w, w]; P.handAlt = ['hang', 'hang']; }
      const sl = sine(ramp(t, 25.55, 26.0));
      P.s = 1 + 0.04 * sine(ramp(t, 25.6, 25.95));
      P.shrug = lerp(1.2, -5, sl); P.shIn = 3 * sl; P.lean = lerp(0.04, 0.17, sl); P.headPitch = lerp(0.28, 0.42, sl);
      P.yaw = -Math.PI / 2 * sine(ramp(t, 25.8, WALK_T0));
      if (t > 25.8) { // narrow the stance while turning, then walk off to the left
        const tw = Math.max(0, t - WALK_T0), dist = WALK_V * tw, th = dist / WALK_R, ws = sine(ramp(t, 25.8, WALK_T0));
        P.x = L.cx - dist;
        P.walk = true;
        P.feet = [0, 1].map((i) => {
          const ph = th + i * Math.PI, sg = i ? 1 : -1;
          const z = tw > 0 ? WALK_R * Math.sin(ph) : 0, y = 5 + (tw > 0 ? 6 * Math.max(0, Math.cos(ph)) : 0);
          return [lerp(sg * L.C.stance, sg * 7, ws), y, z];
        });
        P.bob = tw > 0 ? -1.5 * Math.abs(Math.cos(th)) : 0;
        P.swing = [-10 * Math.sin(th) * ws, 10 * Math.sin(th) * ws];
        d = Math.max(d, 0) * (1 - ws) + 0.04 * ws;
      }
    }
    if (t < 25.42 && t >= 25.2) d = -0.03 + 0.01 * noise(t * 20);
    P.d = d;
    P.headRoll = -0.3 * imp; P.headPitch += 0.14 * imp; P.roll += 0.03 * imp;
    return P;
  }

  // bullies: two small gray silhouettes at x ~ 975
  const BX = [958, 994];
  const BLANE = { cx: 0, hookY: 0, C: BULLY };
  function bullyStep(i, t) {
    let x = 0;
    x += (i ? 11 : 9) * sine(ramp(t, 10.05, 10.55));
    x += (i ? 12 : 10) * eout(ramp(t, 25.2, 25.34));
    return x;
  }
  function bullyPose(i, t) {
    const P = basePose({ cx: BX[i], C: BULLY, color: '#4A4A55' });
    P.s = 0.72; P.x = BX[i] + bullyStep(i, t); P.bar = 'none';
    P.headYaw = -0.62; P.lean = 0.06; P.eyes = 'dot'; P.kneeOut = 0.3;
    const laugh = 1 - ramp(t, 6.8, 7.35);
    if (laugh > 0) {
      const sh = Math.abs(Math.sin(2 * Math.PI * 4.2 * t + i * 1.3));
      P.bob = 2.4 * sh * laugh; P.lean -= 0.22 * laugh * (0.55 + 0.45 * sh); P.headPitch = -0.38 * laugh;
      P.handW = [1, 1]; P.handAlt = [[-4, -30, 14], [5, -30, 14]];
      if (i === 0) P.handAlt[1] = [-8, -30, 13];
      if (laugh > 0.5) P.eyes = 'laugh';
    } else {
      P.handW = [1, 1]; P.handAlt = [[5, -30, 11], [-5, -30, 11]];
    }
    for (const q of THROWS) if (q.b === i) {
      const a = t - q.tt;
      if (a > -0.3 && a < 0.5) {
        const off = pathAt([[-0.3, [-4, -30, 14]], [-0.22, [-16, -4, 28]], [-0.15, [0, 30, 14]], [-0.08, [10, 26, -14]], [0, [-30, 12, 10]], [0.18, [-22, -18, 12]], [0.5, [-4, -30, 14]]], a);
        P.handAlt[0] = off; P.handW[0] = 1;
      }
    }
    if (i === 1 && t > 5.3 && t < 6.6) { const k = sine(ramp(t, 5.3, 5.5)) * (1 - sine(ramp(t, 6.3, 6.6))); P.handAlt[1] = arcLerp(P.handAlt[1], [-46, 6, 10], k); P.handW[1] = 1; }
    if (t > 6.6 && t < 25.2) P.handAlt[0] = arcLerp(P.handAlt[0], [-6, -28, 16], sine(ramp(t, 6.6, 7.0)));
    for (const ts of [7.85, 8.85]) if (t >= ts && t < ts + 0.8) { const e = Math.exp(-(t - ts) * 7); P.lean -= 0.12 * e; P.shrug += 3 * e; }
    if (t >= 25.2) {
      const k = eout(ramp(t, 25.2, 25.32));
      P.lean = lerp(P.lean, -0.2, k); P.headPitch = lerp(P.headPitch, -0.12, k); P.eyes = 'wide';
      P.handAlt = [arcLerp(P.handAlt[0], [-18, 22, 16], k), arcLerp(P.handAlt[1], [18, 22, 16], k)];
      P.shrug = 3 * k;
    }
    if (t > 7.4 && t < 25.2) P.shrug += 0.5 * Math.sin(t * 2 * Math.PI * 0.4 + i);
    return P;
  }

  // ------------------------------------------------------------------ rig: 3D skeleton, orthographic projection
  const STATS = { maxElbow: 0, minKneeFwd: 1, frames: 0 };
  let CUR_T = 0;
  function rig(L, C, P) {
    const s = P.s, cyw = Math.cos(P.yaw), syw = Math.sin(P.yaw);
    const S = (v) => { const x = v[0] * cyw + v[2] * syw, z = -v[0] * syw + v[2] * cyw; return [P.x + x * s, FLOOR - v[1] * s + P.yo, z]; };
    const dd = Math.max(0, P.d);
    const pel = [P.px, lerp(C.hipY0, C.hipYpar, dd) + (P.d < 0 ? -P.d * 10 : 0) + P.bob, -34 * dd + P.hipZ];
    const lean = C.lean0 + C.leanD * dd + P.lean, Z = [0, 0, 1];
    const spine = rotAxis([0, Math.cos(lean), Math.sin(lean)], Z, -P.roll);
    const lat = rotAxis([1, 0, 0], Z, -P.roll), plat = rotAxis([1, 0, 0], Z, -P.roll * 0.4);
    const fwd = vnorm(vcross(lat, spine));
    const neck = vadd(pel, vmul(spine, C.Lt));
    const sc = vadd(vadd(pel, vmul(spine, C.Lt - 5)), [0, P.shrug, 0]);
    const half = C.shW / 2 - P.shIn;
    const sh = [vadd(sc, vmul(lat, -half)), vadd(sc, vmul(lat, half))];
    const hp = [vadd(pel, vmul(plat, -C.hipW / 2)), vadd(pel, vmul(plat, C.hipW / 2))];
    let hu = vadd(vmul(spine, Math.cos(P.headPitch)), vmul(fwd, Math.sin(P.headPitch)));
    let hf = vadd(vmul(fwd, Math.cos(P.headPitch)), vmul(spine, -Math.sin(P.headPitch)));
    let hl = lat;
    if (P.headRoll) { hu = rotAxis(hu, hf, P.headRoll); hl = rotAxis(hl, hf, P.headRoll); }
    if (P.headYaw) { hf = rotAxis(hf, hu, P.headYaw); hl = rotAxis(hl, hu, P.headYaw); }
    const head = vadd(neck, vmul(hu, 15)); // headCenter = neck + up * 15, never detached
    let bar = null;
    if (P.bar !== 'none') {
      const bc = vadd(vadd(sc, vmul(spine, 3.5)), vmul(fwd, -8));
      let c = S(bc); const e = S(vadd(bc, lat));
      let dir = [e[0] - c[0], e[1] - c[1]]; const dl = Math.hypot(dir[0], dir[1]) || 1; dir = [dir[0] / dl, dir[1] / dl];
      let onHooks = false;
      if (P.bar === 'rack' || (P.rackCatch && c[1] >= L.hookY)) { c = [L.cx, L.hookY]; dir = [1, 0]; onHooks = true; }
      bar = { c, dir, onHooks, z: bc[2] };
    }
    const elbow = [], hand = [], knee = [], ank = [], toe = [], grip = [];
    for (let i = 0; i < 2; i++) {
      const sg = i ? 1 : -1;
      let tB = null;
      if (bar && P.handW[i] < 1) {
        const X = bar.c[0] + bar.dir[0] * sg * C.grip * s, Y = bar.c[1] + bar.dir[1] * sg * C.grip * s;
        tB = [(X - P.x) / s, (FLOOR + P.yo - Y) / s, bar.z];
      }
      const alt = P.handAlt[i];
      const tA = alt === 'hang' ? vadd(sh[i], [sg * 4, -(C.Lu + C.Lf) * 0.93, 5 + P.swing[i]]) : vadd(sh[i], alt);
      const w = tB ? P.handW[i] : 1;
      const tgt = tB ? vadd(sh[i], arcLerp(vsub(tB, sh[i]), vsub(tA, sh[i]), w)) : tA;
      const poleA = alt === 'hang' ? [sg * 0.15, -0.35, -1] : [sg * 0.6, -0.6, -0.5];
      const pole = vnorm(vlerp([sg * 0.4, -1, -0.5], poleA, w));
      const [el, hd] = ik2(sh[i], tgt, C.Lu, C.Lf, pole);
      elbow.push(el); hand.push(hd); grip.push(w < 0.5);
      { const fx = flexDeg(sh[i], el, hd); if (fx > STATS.maxElbow) { STATS.maxElbow = fx; STATS.at = [CUR_T, CH.indexOf(C), i, P.handW[i]]; } }
      const A = P.feet ? P.feet[i] : [sg * P.stance, 5, 0];
      const kpole = vnorm(P.walk ? [sg * 0.12, 0.05, 1] : [sg * P.kneeOut + P.kneeJit, 0.05, 1]);
      const [kn, an] = ik2(hp[i], A, C.Lth, C.Lsh, kpole);
      knee.push(kn); ank.push(an); toe.push(vadd(an, P.walk ? [0, -3.5, 12] : [sg * 5, -3.5, 11]));
      const mid = vlerp(hp[i], an, 0.5), bend = vsub(kn, mid);
      if (vlen(bend) > 1) STATS.minKneeFwd = Math.min(STATS.minKneeFwd, vdot(vnorm(bend), kpole));
    }
    return { S, s, P, C, pel: S(pel), neck: S(neck), sc: S(sc), sh: sh.map(S), hp: hp.map(S), head: S(head), headL: head,
      hu, hf, hl, el: elbow.map(S), hand: hand.map(S), kn: knee.map(S), an: ank.map(S), toe: toe.map(S), bar, grip, cyw, syw };
  }

  // ------------------------------------------------------------------ lanes
  const LANES = [
    { i: 0, C: CH[0], col: COLS[0], cx: COLS[0].cx, color: RED, poseAt: aggPose },
    { i: 1, C: CH[1], col: COLS[1], cx: COLS[1].cx, color: CYAN, poseAt: obsPose },
    { i: 2, C: CH[2], col: COLS[2], cx: 848, color: GOLD, poseAt: egoPose },
  ];
  for (const L of LANES) {
    L.hookY = 0;
    const R = rig(L, L.C, basePose(L));
    L.hookY = R.bar.c[1] + 12; // hooks sit 12 px below the standing bar height
  }
  STATS.maxElbow = 0; STATS.minKneeFwd = 1;

  // plates per side, inner to outer: [thickness, height, kind]
  const PLATES = {
    0: () => [[10, 104, 'iron'], [10, 104, 'iron'], [9, 92, 'iron']],
    1: () => [[10, 100, 'iron'], [10, 100, 'iron'], [8, 86, 'iron']],
  };
  const SLAM = [7.85, 8.85];
  function egoPlates(t, side) {
    const p = [[9, 60, 'light']];
    if (t >= SLAM[side]) p.push([26, 172, 'p250']);
    return p;
  }
  function platesAt(L, t, side) { return L.i === 2 ? egoPlates(t, side) : PLATES[L.i](); }
  function whip(events, t, amp, w, k) {
    let s = 0;
    for (const te of events) if (t >= te && t < te + 1.5) s += amp * Math.exp(-(t - te) * k) * Math.sin((t - te) * w);
    return s;
  }
  function sagAt(L, t) {
    if (L.i === 0) { const v = 2.5 + whip(AGG_LOCKS, t, 3.5, 2 * Math.PI * 9, 6); return [v, v]; }
    if (L.i === 1) { const v = 2.5 + whip(OBS_LOCKS, t, 1.6, 2 * Math.PI * 8, 8); return [v, v]; }
    const hvy = [7 * ramp(t, SLAM[0], SLAM[0] + 0.05), 7 * ramp(t, SLAM[1], SLAM[1] + 0.05)];
    const ev = [10.02, 25.52].concat(EGO_LOCKS), wv = whip(ev, t, 3.5, 2 * Math.PI * 4.5, 3.2);
    return [0.6 + hvy[0] + wv + whip([SLAM[0]], t, 4.5, 2 * Math.PI * 5, 4), 0.6 + hvy[1] + wv + whip([SLAM[1]], t, 4.5, 2 * Math.PI * 5, 4)];
  }
  // per-column damped camera shake (x0.86 per frame)
  const KICKS = [AGG_LOCKS.map((t) => [t, 1.6]), [], [[7.85, 5], [8.85, 5], [10.05, 6], [25.52, 8]].concat(EGO_LOCKS.map((t) => [t, 2]))];
  function shakeAt(i, t) {
    let x = 0, y = 0;
    KICKS[i].forEach(([tk, a], k) => {
      const dt = t - tk;
      if (dt >= 0 && dt < 1.2) { const m = a * Math.pow(0.86, dt * 60); x += m * noise(t * 31 + k * 3.3); y += m * noise(t * 29 + k * 7.1 + 50); }
    });
    return [x, y];
  }

  // ------------------------------------------------------------------ simulation state
  let SIM = null;
  const egoHeadAt = (t) => { const R = rig(LANES[2], CH[2], egoPose(t)); return R.head; };
  const bullyHandAt = (b, t) => { const P = bullyPose(b, t); return rig(BLANE, BULLY, P).hand[0]; };
  const PAPER_G = 1100;
  const PAPERS = THROWS.map((q, k) => {
    const p0 = bullyHandAt(q.b, q.tt);
    const hd = egoHeadAt(q.th);
    const p1 = q.hit ? [hd[0] + 6, hd[1] - 7] : [LANES[2].cx + 24, FLOOR - 4];
    const T = q.th - q.tt;
    const v0 = [(p1[0] - p0[0]) / T, (p1[1] - p0[1]) / T - 0.5 * PAPER_G * T];
    const r = rng(500 + k), verts = [];
    for (let j = 0; j < 9; j++) verts.push(5 + r() * 3.2);
    return { ...q, p0, p1, v0, verts, spin: (r() - 0.5) * 30, crease: r() };
  });
  function resetSim() {
    SIM = { f: -1, parts: [], decals: [], rings: [], rnd: rng(1234), acc: { ember: 0, gold: 0, dripA: 0, dripO: 0 }, audio: [],
      papers: PAPERS.map((p) => ({ st: 'wait', x: p.p0[0], y: p.p0[1], vx: 0, vy: 0, ang: 0, spin: p.spin, src: p })),
      held: [0, 1].map((b) => ({ b, st: 'held', x: 0, y: 0, vx: 0, vy: 0, ang: 0, spin: 9 * (b ? 1 : -1), src: { verts: PAPERS[b].verts, crease: 0.3 } })),
      rope: [0, 1].map(() => ({ pts: null })) };
  }
  function addPart(o) { SIM.parts.push(o); }
  function bloodDrop(lane, x, y, vx, vy) { addPart({ k: 'blood', lane, x, y, vx, vy, age: 0, life: 3, size: 1.6 + SIM.rnd() * 1.6 }); }
  function burst(kind, lane, x, y, n, sp, life, size) {
    const r = SIM.rnd;
    for (let j = 0; j < n; j++) {
      const a = r() * Math.PI * 2, v = sp * (0.35 + r() * 0.65);
      addPart({ k: kind, lane, x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.7 - sp * 0.25, age: 0, life: life * (0.6 + r() * 0.6), size: size * (0.6 + r() * 0.8) });
    }
  }
  const inWin = (te, t) => te > t - DT - 1e-9 && te <= t + 1e-9;

  function stepSim(f) {
    const t = f * DT, r = SIM.rnd;
    CUR_T = t;
    const RA = rig(LANES[0], CH[0], aggPose(t)), RO = rig(LANES[1], CH[1], obsPose(t)), RE = rig(LANES[2], CH[2], egoPose(t));
    // AGGRESSION: embers, chalk on lockouts, blood from 13.5 s
    SIM.acc.ember += lerp(14, 42, ramp(t, 0, 16)) * (t > 21 ? 0.35 : 1) * DT;
    while (SIM.acc.ember >= 1) {
      SIM.acc.ember -= 1;
      const u = r(), base = [lerp(RA.sh[0][0], RA.sh[1][0], u), lerp(RA.sh[0][1], RA.sh[1][1], u)];
      addPart({ k: r() < 0.7 ? 'ember' : 'emberO', lane: 0, x: base[0] + (r() - 0.5) * 34, y: base[1] + (r() - 0.5) * 22, vx: (r() - 0.5) * 30, vy: -(60 + r() * 95), age: 0, life: 1.0 + r() * 1.3, size: 2 + r() * 3.5, ph: r() * 9 });
    }
    for (const te of AGG_LOCKS) if (inWin(te, t)) {
      for (const h of RA.hand) burst('chalk', 0, h[0], h[1], 12, 150, 0.8, 9);
      if (t >= 13.5) for (const h of RA.hand) { const n = 2 + Math.floor(r() * 4 * (0.5 + ramp(t, 13.5, 20))); for (let j = 0; j < n; j++) bloodDrop(0, h[0] + (r() - 0.5) * 8, h[1] + 3, (r() - 0.5) * 90, -r() * 80); }
    }
    if (t >= 13.5) {
      SIM.acc.dripA += lerp(1.5, 5, ramp(t, 13.5, 20)) * DT;
      while (SIM.acc.dripA >= 1) { SIM.acc.dripA -= 1; const h = RA.hand[r() < 0.5 ? 0 : 1]; bloodDrop(0, h[0] + (r() - 0.5) * 6, h[1] + 4, (r() - 0.5) * 10, 10); }
    }
    // OBSESSION: HUD rings on every bottom beat, chalk, callus blood from 15 s
    for (const te of OBS_BOTTOMS) if (inWin(te, t)) SIM.rings.push({ t0: t, x: RO.sc[0], y: (RO.sc[1] + RO.pel[1]) / 2 });
    for (const te of OBS_LOCKS) if (inWin(te, t)) {
      for (const h of RO.hand) burst('chalk', 1, h[0], h[1], 9, 120, 0.7, 7);
      if (t >= 15) bloodDrop(1, RO.hand[r() < 0.5 ? 0 : 1][0], RO.hand[0][1] + 4, (r() - 0.5) * 30, -20);
    }
    if (t >= 15) {
      SIM.acc.dripO += lerp(0.5, 1.3, ramp(t, 15, 21.8)) * DT;
      while (SIM.acc.dripO >= 1) { SIM.acc.dripO -= 1; const h = RO.hand[r() < 0.5 ? 0 : 1]; bloodDrop(1, h[0], h[1] + 4, 0, 10); }
    }
    // EGO: gold sparks after the snap, dust on the plate slams and the dump
    if (t >= 7.2 && t < 25.55) {
      const rp = repPhase(EGO_REPS, t), hard = rp.ph === 'up' && t > 11.5;
      SIM.acc.gold += (hard ? 22 : 9) * ramp(t, 7.2, 7.6) * DT;
      while (SIM.acc.gold >= 1) {
        SIM.acc.gold -= 1;
        const u = r(), base = [lerp(RE.sh[0][0], RE.sh[1][0], u), lerp(RE.sh[0][1], RE.pel[1], r())];
        addPart({ k: 'gold', lane: 2, x: base[0] + (r() - 0.5) * 30, y: base[1], vx: (r() - 0.5) * 40, vy: -(50 + r() * 110), age: 0, life: 0.8 + r() * 1.1, size: 1.6 + r() * 3, ph: r() * 9 });
      }
    }
    for (const [ts, side] of [[SLAM[0], 0], [SLAM[1], 1]]) if (inWin(ts, t)) {
      const x = RE.bar.c[0] + (side ? 1 : -1) * 91, y = RE.bar.c[1];
      burst('dust', 2, x, y + 70, 26, 260, 1.0, 14); burst('dust', 2, x, y - 40, 14, 200, 0.8, 10); burst('gold', 2, x, y, 18, 380, 0.5, 3);
    }
    if (inWin(25.52, t)) { const y = LANES[2].hookY; for (const sg of [-1, 1]) burst('dust', 2, LANES[2].cx + sg * 91, y + 60, 20, 220, 1.0, 12); }
    // paper balls
    for (const b of SIM.papers) {
      const q = b.src;
      if (b.st === 'wait' && t >= q.tt) b.st = 'fly';
      if (b.st === 'fly') {
        const a = t - q.tt;
        b.x = q.p0[0] + q.v0[0] * a; b.y = q.p0[1] + q.v0[1] * a + 0.5 * PAPER_G * a * a; b.ang = q.spin * a;
        if (t >= q.th) {
          b.st = 'free'; b.x = q.p1[0]; b.y = q.p1[1];
          if (q.hit) { b.vx = 70 + r() * 50; b.vy = -230 - r() * 60; } else { b.vx = 90; b.vy = -170; }
        }
      } else if (b.st === 'free') physPaper(b, 2);
    }
    for (const b of SIM.held) {
      if (b.st === 'held') {
        const h = rig(BLANE, BULLY, bullyPose(b.b, t)).hand[0];
        b.x = h[0]; b.y = h[1] - 3;
        if (t >= 25.26 + b.b * 0.05) { b.st = 'free'; b.vx = (r() - 0.3) * 50; b.vy = -60; }
      } else if (b.st === 'free') physPaper(b, 2);
    }
    // particles
    for (const p of SIM.parts) {
      p.age += DT;
      if (p.k === 'ember' || p.k === 'emberO' || p.k === 'gold') {
        p.vx += Math.sin(p.age * 3 + p.ph) * 40 * DT; p.vy -= 12 * DT; p.x += p.vx * DT; p.y += p.vy * DT;
      } else if (p.k === 'chalk' || p.k === 'dust') {
        p.vx *= 0.9; p.vy = p.vy * 0.9 + (p.k === 'dust' ? -10 : 40) * DT; p.x += p.vx * DT; p.y += p.vy * DT; p.size += DT * 10;
      } else if (p.k === 'blood' || p.k === 'mist') {
        p.vy += 1500 * DT; p.x += p.vx * DT; p.y += p.vy * DT;
        if (p.y >= FLOOR - 0.5) {
          p.age = p.life;
          if (p.k === 'blood') {
            SIM.decals.push({ lane: p.lane, x: p.x, w: 3.5 + r() * 7 * (p.size / 2.4), h: 1.4 + r() * 1.6, a: 0.95 });
            if (r() < 0.6) SIM.decals.push({ lane: p.lane, x: p.x + (r() - 0.5) * 16, w: 1 + r() * 1.5, h: 0.9, a: 0.85 });
            if (r() < 0.35) SIM.audio.push({ t, k: 'drip', pan: [-0.55, 0, 0.55][p.lane], g: 0.5 + r() * 0.5 });
          }
        }
      }
    }
    SIM.parts = SIM.parts.filter((p) => p.age < p.life);
    SIM.rings = SIM.rings.filter((g) => t - g.t0 < 1.3);
    stepRopes(t, RE);
    SIM.f = f;
  }
  function physPaper(b, lane) {
    b.vy += PAPER_G * DT; b.x += b.vx * DT; b.y += b.vy * DT; b.ang += b.spin * DT;
    if (b.y >= FLOOR - 4) {
      b.y = FLOOR - 4;
      if (Math.abs(b.vy) > 60) SIM.audio.push({ t: SIM.f * DT + DT, k: 'tick', pan: 0.6, g: Math.min(1, Math.abs(b.vy) / 400) });
      b.vy = -b.vy * 0.36; b.vx *= 0.55; b.spin *= 0.6;
      if (Math.abs(b.vy) < 45) { b.vy = 0; b.vx *= 0.86; b.spin = b.vx * 0.15; if (Math.abs(b.vx) < 3) b.st = 'rest'; }
    }
  }
  // headband ribbon tails: verlet ropes anchored at the knot
  function knotOf(R) {
    const r = R.C.R, dir = vnorm(vadd(vmul(R.hf, -0.8), vmul(R.hl, 0.6)));
    return R.S(vadd(vadd(R.headL, vmul(dir, r * 0.93)), vmul(R.hu, r * 0.35)));
  }
  function stepRopes(t, RE) {
    const k = knotOf(RE), flare = ramp(t, 7.2, 7.5) * (1 - ramp(t, 25.5, 25.75)), droop = ramp(t, 25.55, 25.9);
    SIM.rope.forEach((rp, j) => {
      const n = 8, seg = (j ? 4.2 : 4.8) * RE.s;
      if (!rp.pts) { rp.pts = []; for (let i = 0; i < n; i++) rp.pts.push({ x: k[0] + i * 0.5, y: k[1] + i * seg, px: k[0] + i * 0.5, py: k[1] + i * seg }); }
      const P = rp.pts;
      P[0].x = k[0]; P[0].y = k[1]; P[0].px = k[0]; P[0].py = k[1];
      for (let i = 1; i < n; i++) {
        const q = P[i], damp = lerp(0.9, 0.8, droop);
        const vx = (q.x - q.px) * damp, vy = (q.y - q.py) * damp;
        q.px = q.x; q.py = q.y;
        const ax = 220 * (1 - droop) * (0.4 + 0.6 * flare) + flare * 900 * noise(t * 7 + i * 0.7 + j * 5);
        const ay = lerp(lerp(650, -1600, flare), 950, droop);
        q.x += vx + ax * DT * DT; q.y += vy + ay * DT * DT;
      }
      for (let it = 0; it < 6; it++) for (let i = 1; i < n; i++) {
        const a = P[i - 1], b = P[i], dx = b.x - a.x, dy = b.y - a.y, dl = Math.hypot(dx, dy) || 1, diff = (dl - seg) / dl;
        if (i === 1) { b.x -= dx * diff; b.y -= dy * diff; } else { a.x += dx * diff * 0.5; a.y += dy * diff * 0.5; b.x -= dx * diff * 0.5; b.y -= dy * diff * 0.5; }
      }
    });
  }

  // ------------------------------------------------------------------ drawing helpers
  function seg(a, b, w, c) { ctx.lineWidth = w; ctx.strokeStyle = c; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
  function glow(c, blur, a = 0.7) { ctx.shadowColor = rgba(c, a); ctx.shadowBlur = blur; }
  function noGlow() { ctx.shadowBlur = 0; ctx.shadowColor = 'rgba(0,0,0,0)'; }
  function spr(img, x, y, size, a) { ctx.globalAlpha = a; ctx.drawImage(img, x - size, y - size, size * 2, size * 2); }
  function txt(s, x, y, font, color, spacing) {
    ctx.font = font; ctx.letterSpacing = spacing || '0px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = color; ctx.fillText(s, x + (spacing ? parseFloat(spacing) / 2 : 0), y);
    ctx.letterSpacing = '0px';
  }

  function drawBackdrop(L, t, i) {
    const c = COLS[i];
    const g = ctx.createLinearGradient(0, CY0, 0, CY1);
    g.addColorStop(0, '#000000'); g.addColorStop(0.75, '#040406'); g.addColorStop(1, '#09090C');
    ctx.fillStyle = g; ctx.fillRect(c.x0, CY0, CW, CY1 - CY0);
    ctx.strokeStyle = 'rgba(255,255,255,0.035)'; ctx.lineWidth = 1;
    ctx.beginPath();
    for (let x = c.x0 + 15; x < c.x1; x += 30) { ctx.moveTo(x + 0.5, 410); ctx.lineTo(x + 0.5, FLOOR); }
    ctx.stroke();
    // soft overhead light cone (diffuse)
    let la = 0.07, lc = c.color;
    if (i === 0) la = 0.065 + 0.02 * noise(t * 9);
    if (i === 2) { la = lerp(lerp(0.03, 0.08, ramp(t, 7.2, 7.6)), 0.012, ramp(t, 25.55, 25.85)); lc = mixc(mixc('#8A8270', GOLD, ramp(t, 7.2, 7.6)), GRAY, ramp(t, 25.55, 25.85)); }
    const lx = L.cx;
    const cg = ctx.createLinearGradient(0, 410, 0, FLOOR);
    cg.addColorStop(0, rgba(lc, la * 1.6)); cg.addColorStop(1, rgba(lc, la * 0.5));
    ctx.globalCompositeOperation = 'lighter';
    ctx.fillStyle = cg;
    ctx.beginPath(); ctx.moveTo(lx - 12, 410); ctx.lineTo(lx + 12, 410); ctx.lineTo(lx + 130, FLOOR); ctx.lineTo(lx - 130, FLOOR); ctx.closePath(); ctx.fill();
    const fg = ctx.createRadialGradient(lx, FLOOR, 4, lx, FLOOR, 140);
    fg.addColorStop(0, rgba(lc, la * 2.2)); fg.addColorStop(1, rgba(lc, 0));
    ctx.fillStyle = fg; ctx.save(); ctx.translate(lx, FLOOR); ctx.scale(1, 0.16); ctx.translate(-lx, -FLOOR);
    ctx.beginPath(); ctx.arc(lx, FLOOR, 140, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    ctx.globalCompositeOperation = 'source-over';
    // lamp fixture
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(lx - 16, 404, 32, 3);
    // floor
    ctx.fillStyle = '#07070A'; ctx.fillRect(c.x0, FLOOR, CW, CY1 - FLOOR);
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(c.x0, FLOOR + 0.75); ctx.lineTo(c.x1, FLOOR + 0.75); ctx.stroke();
    for (const d of SIM.decals) if (d.lane === i) {
      ctx.fillStyle = rgba(BLOOD, d.a);
      ctx.beginPath(); ctx.ellipse(d.x, FLOOR + 1, d.w, d.h, 0, 0, Math.PI * 2); ctx.fill();
    }
  }
  function contactShadow(x, w) {
    const g = ctx.createRadialGradient(x, FLOOR, 2, x, FLOOR, w);
    g.addColorStop(0, 'rgba(0,0,0,0.75)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.save(); ctx.translate(x, FLOOR); ctx.scale(1, 0.14); ctx.translate(-x, -FLOOR);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, FLOOR, w, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  }
  function drawRack(L, front) {
    const cx = L.cx, top = FLOOR - 330, hy = L.hookY;
    for (const sg of [-1, 1]) {
      const x = cx + sg * 62;
      if (!front) {
        ctx.fillStyle = '#0F0F14'; ctx.fillRect(x - 4.5, top, 9, FLOOR - top);
        ctx.strokeStyle = 'rgba(255,255,255,0.11)'; ctx.lineWidth = 1; ctx.strokeRect(x - 4.5 + 0.5, top + 0.5, 8, FLOOR - top - 1);
        ctx.fillStyle = 'rgba(255,255,255,0.09)';
        for (let y = top + 14; y < FLOOR - 20; y += 16) { ctx.beginPath(); ctx.arc(x, y, 1.3, 0, Math.PI * 2); ctx.fill(); }
        ctx.fillStyle = '#121218'; ctx.fillRect(x - 20, FLOOR - 5, 40, 5);
        ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fillRect(x - 6, FLOOR - 70, 12, 6);
      } else {
        const xi = x - sg * 4.5;
        ctx.fillStyle = '#24242C'; ctx.strokeStyle = 'rgba(255,255,255,0.20)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(xi, hy + 2); ctx.lineTo(xi - sg * 10, hy + 2); ctx.lineTo(xi - sg * 10, hy - 3); ctx.lineTo(xi - sg * 12, hy - 3);
        ctx.lineTo(xi - sg * 12, hy + 6); ctx.lineTo(xi, hy + 9); ctx.closePath(); ctx.fill(); ctx.stroke();
      }
    }
    if (!front) { ctx.fillStyle = '#0F0F14'; ctx.fillRect(cx - 66, top - 6, 132, 8); ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.strokeRect(cx - 65.5, top - 5.5, 131, 7); }
  }

  // barbell with parabolic end flex and plates that follow the bar's tangent
  function drawBar(L, t, R, col, gl) {
    const b = R.bar, s = b.onHooks ? 1 : R.s;
    const stack = [0, 1].map((side) => platesAt(L, t, side));
    const ext = stack.map((st) => 68 + st.reduce((a, p) => a + p[0] + 1, 0) + 5);
    const sup = b.onHooks ? 62 : L.C.grip, sag = sagAt(L, t);
    const pt = (u) => {
      const sd = u < 0 ? 0 : 1, a = Math.abs(u), k = a > sup ? Math.pow((a - sup) / (ext[sd] - sup), 2) : 0, dy = sag[sd] * k * s;
      return [b.c[0] + b.dir[0] * u * s - b.dir[1] * dy, b.c[1] + b.dir[1] * u * s + b.dir[0] * dy];
    };
    const line = (u0, u1, w, c) => {
      ctx.lineWidth = w; ctx.strokeStyle = c; ctx.beginPath();
      for (let j = 0; j <= 16; j++) { const p = pt(lerp(u0, u1, j / 16)); if (j) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }
      ctx.stroke();
    };
    ctx.lineCap = 'round';
    line(-ext[0], ext[1], 3.6 * s, '#80808C');
    line(-ext[0], -66, 6 * s, '#9A9AA6'); line(66, ext[1], 6 * s, '#9A9AA6');
    ctx.lineCap = 'butt';
    line(-ext[0] + 2, ext[1] - 2, 1, 'rgba(255,255,255,0.28)');
    // knurling
    ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 0.8; ctx.beginPath();
    for (const sg of [-1, 1]) for (let u = L.C.grip - 12; u <= L.C.grip + 12; u += 3) { const p = pt(sg * u); ctx.moveTo(p[0], p[1] - 1.8); ctx.lineTo(p[0], p[1] + 1.8); }
    ctx.stroke();
    if (L.i === 0 && t >= 13.5) { // blood soaked into the knurling
      const k = ramp(t, 13.5, 19);
      for (const sg of [-1, 1]) { line(sg * (L.C.grip - 9 - 8 * k), sg * (L.C.grip + 9 + 8 * k), 5 * s, rgba(BLOOD_D, 0.7 + 0.3 * k)); line(sg * (L.C.grip - 5), sg * (L.C.grip + 5 + 6 * k), 2.2 * s, rgba(BLOOD, 0.9)); }
    }
    // plates
    for (const side of [0, 1]) {
      const sg = side ? 1 : -1;
      let u = 68;
      for (const [th, h, kind] of stack[side]) {
        const uc = sg * (u + th / 2); u += th + 1;
        const p = pt(uc), p2 = pt(uc + 0.5), base = Math.atan2(b.dir[1], b.dir[0]), ang = base + 0.6 * (Math.atan2(p2[1] - p[1], p2[0] - p[0]) - base);
        let jx = 0, jy = 0;
        if (L.i === 0) { const v = Math.abs(whip(AGG_LOCKS, t, 1, 70, 7)); jx = v * noise(t * 90 + u) * 0.9; jy = v * noise(t * 83 + u + 7) * 0.9; }
        drawPlate(p[0] + jx, p[1] + jy, ang, th * s, h * s, kind, col, gl);
      }
    }
    // collars
    for (const sg of [-1, 1]) { const p = pt(sg * 66); ctx.fillStyle = '#B4B4C0'; ctx.save(); ctx.translate(p[0], p[1]); ctx.fillRect(-2 * s, -6 * s, 4 * s, 12 * s); ctx.restore(); }
    // 100% lock flash
    const lt = t - LOCK_T[L.i];
    if (lt >= 0 && lt < 0.9) {
      const a = Math.exp(-lt * 4.5);
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; glow(L.color, 30, a);
      line(-ext[0], ext[1], 6 * s, rgba(mixc(L.color, '#FFFFFF', 0.35), a)); ctx.restore(); noGlow();
    }
    return pt;
  }
  function drawPlate(x, y, ang, w, h, kind, col, gl) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, Math.min(3.5, w / 3));
    if (kind === 'p250') {
      ctx.fillStyle = '#14120C'; ctx.fill();
      glow(col, 10 * gl, 0.7); ctx.lineWidth = 2; ctx.strokeStyle = rgba(col, 0.95); ctx.stroke(); noGlow();
      ctx.strokeStyle = rgba(col, 0.25); ctx.lineWidth = 1; ctx.beginPath(); ctx.roundRect(-w / 2 + 4, -h / 2 + 6, w - 8, h - 12, 2); ctx.stroke();
      ctx.rotate(-Math.PI / 2);
      glow(col, 6 * gl, 0.6);
      txt('250 KG', 0, 0.5, '700 17px Outfit', rgba(col, 1), '1px'); noGlow();
    } else {
      ctx.fillStyle = kind === 'light' ? '#16161B' : '#0E0E12'; ctx.fill();
      ctx.lineWidth = 1.2; ctx.strokeStyle = rgba(col, kind === 'light' ? 0.35 : 0.55); ctx.stroke();
      ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.fillRect(-w / 2 + 2, -h / 2 + 4, 1.2, h - 8);
    }
    ctx.restore();
  }

  function drawEye(R, sg, style, col, blink) {
    const C = R.C, r = C.R, a = 0.5;
    const dir = vadd(vmul(R.hf, Math.cos(a)), vmul(R.hl, sg * Math.sin(a)));
    const facing = -dir[0] * R.syw + dir[2] * R.cyw;
    if (facing < 0.12) return;
    const p = R.S(vadd(vadd(R.headL, vmul(dir, r * 0.8)), vmul(R.hu, -r * 0.06)));
    const hl = R.S(vadd(R.headL, R.hl)), hc = R.S(R.headL);
    const roll = Math.atan2(hl[1] - hc[1], hl[0] - hc[0]);
    const s = R.s, sq = clamp(facing * 1.15, 0.35, 1);
    let w = 4.4, h = 2.6, tilt = 0, shape = 'poly';
    if (style === 'angry') { w = 4.8; h = 2.6; tilt = -sg * 0.42; }
    else if (style === 'flat') { w = 5.4; h = 1.5; }
    else if (style === 'sad') { w = 4.4; h = 2.4; tilt = sg * 0.32; }
    else if (style === 'slit') { w = 5.8; h = 1.3; tilt = -sg * 0.45; }
    else if (style === 'dull') { w = 4.2; h = 1.15; tilt = sg * 0.12; }
    else if (style === 'wide') shape = 'circle';
    else if (style === 'laugh') shape = 'chev';
    else if (style === 'dot') shape = 'dot';
    h *= 1 - 0.85 * blink;
    ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(roll); ctx.scale(s * sq, s);
    ctx.fillStyle = col; ctx.strokeStyle = col;
    if (shape === 'poly') {
      ctx.rotate(tilt);
      const k = sg; // pointed inner corner
      ctx.beginPath();
      ctx.moveTo(-k * w / 2, -h / 2); ctx.lineTo(k * w / 2, -h / 2 + (style === 'flat' || style === 'dull' ? 0 : h * 0.25));
      ctx.lineTo(k * w / 2, h / 2); ctx.lineTo(-k * w / 2 + k * 0.8, h / 2); ctx.closePath(); ctx.fill();
    } else if (shape === 'circle') { ctx.beginPath(); ctx.arc(0, 0, 2.5, 0, Math.PI * 2); ctx.fill(); }
    else if (shape === 'dot') { ctx.beginPath(); ctx.arc(0, 0, 1.4, 0, Math.PI * 2); ctx.fill(); }
    else { ctx.lineWidth = 1.3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-2.2, 1); ctx.lineTo(0, -1.2); ctx.lineTo(2.2, 1); ctx.stroke(); }
    ctx.restore();
  }

  function drawHead(R, col, gl, P) {
    const r = R.C.R * R.s, h = R.head;
    ctx.beginPath(); ctx.arc(h[0], h[1], r, 0, Math.PI * 2);
    ctx.fillStyle = '#0B0B0E'; ctx.fill();
    glow(col, 14 * gl, 0.85); ctx.lineWidth = 2.5; ctx.strokeStyle = rgba(col, 1); ctx.stroke(); noGlow();
    const ec = rgba(mixc(col, '#FFFFFF', P.eyes === 'dull' ? 0.05 : 0.45), P.eyes === 'dull' ? 0.7 : 1);
    if (gl > 0.05) glow(col, 6 * gl, 0.9);
    for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, ec, P.blink);
    noGlow();
  }
  function drawHeadband(R, col, gl, flare) {
    const r = R.C.R, rb = r * 0.94;
    ctx.lineWidth = 3 * R.s; ctx.lineCap = 'round'; ctx.strokeStyle = rgba(col, 1);
    glow(col, (8 + 10 * flare) * gl, 0.9);
    ctx.beginPath(); let on = false;
    for (let j = 0; j <= 40; j++) {
      const a = (j / 40) * Math.PI * 2, dv = vadd(vmul(R.hl, Math.cos(a)), vmul(R.hf, Math.sin(a)));
      const fz = -dv[0] * R.syw + dv[2] * R.cyw;
      const p = R.S(vadd(vadd(R.headL, vmul(dv, rb)), vmul(R.hu, r * 0.35)));
      if (fz > -0.05) { if (on) ctx.lineTo(p[0], p[1]); else { ctx.moveTo(p[0], p[1]); on = true; } } else on = false;
    }
    ctx.stroke(); noGlow();
  }
  function drawRibbons(col, gl, flare) {
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    glow(col, (6 + 16 * flare) * gl, 0.8);
    SIM.rope.forEach((rp) => {
      if (!rp.pts) return;
      for (let i = 1; i < rp.pts.length; i++) {
        const a = rp.pts[i - 1], b = rp.pts[i];
        ctx.lineWidth = lerp(3.2, 1.2, i / rp.pts.length); ctx.strokeStyle = rgba(col, 1 - i * 0.04);
        ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      }
    });
    noGlow();
    const k = SIM.rope[0].pts && SIM.rope[0].pts[0];
    if (k) { ctx.fillStyle = rgba(col, 1); ctx.beginPath(); ctx.arc(k.x, k.y, 2.6, 0, Math.PI * 2); ctx.fill(); }
  }
  function torsoPoly(R, col, padTop, padBot, fillTop, fillBot) {
    const tc = [(R.sh[0][0] + R.sh[1][0]) / 2, (R.sh[0][1] + R.sh[1][1]) / 2];
    const bc = [(R.hp[0][0] + R.hp[1][0]) / 2, (R.hp[0][1] + R.hp[1][1]) / 2];
    let ux = tc[0] - bc[0], uy = tc[1] - bc[1]; const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
    const nx = -uy, ny = ux;
    const wt = Math.max(Math.hypot(R.sh[1][0] - R.sh[0][0], R.sh[1][1] - R.sh[0][1]) / 2, 7.5 * R.s) + padTop;
    const wb = Math.max(Math.hypot(R.hp[1][0] - R.hp[0][0], R.hp[1][1] - R.hp[0][1]) / 2, 6 * R.s) + padBot;
    const wm = lerp(wt, wb, 0.72) * 0.94, mc = [lerp(tc[0], bc[0], 0.62), lerp(tc[1], bc[1], 0.62)];
    const top = [tc[0] + ux * 2.5, tc[1] + uy * 2.5];
    ctx.beginPath();
    ctx.moveTo(top[0] - nx * wt, top[1] - ny * wt);
    ctx.lineTo(top[0] + nx * wt, top[1] + ny * wt);
    ctx.quadraticCurveTo(mc[0] + nx * wm, mc[1] + ny * wm, bc[0] + nx * wb, bc[1] + ny * wb);
    ctx.lineTo(bc[0] - nx * wb, bc[1] - ny * wb);
    ctx.quadraticCurveTo(mc[0] - nx * wm, mc[1] - ny * wm, top[0] - nx * wt, top[1] - ny * wt);
    ctx.closePath();
    const g = ctx.createLinearGradient(top[0], top[1], bc[0], bc[1]);
    g.addColorStop(0, fillTop); g.addColorStop(1, fillBot);
    ctx.fillStyle = g;
  }

  // lifter: aura, palms, bar, body, head, fingers wrapped over the bar, blood
  function drawLifter(L, t) {
    const P = L.poseAt(t), R = rig(L, L.C, P), C = L.C, s = R.s;
    const col = toRgb(P.color), gl = P.glow;
    contactShadow(P.x, 70 * s);
    if (L.i === 0) drawRage(R, t);
    if (L.i === 2 && gl > 0.35) drawGoldAura(R, t, gl);
    if (L.i === 2) drawRibbons(col, gl, ramp(t, 7.2, 7.5) * (1 - ramp(t, 25.5, 25.75)));
    const gripping = [0, 1].map((i) => R.grip[i]);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (let i = 0; i < 2; i++) if (gripping[i]) { ctx.fillStyle = rgba(mixc(col, '#000000', 0.45), 1); ctx.beginPath(); ctx.arc(R.hand[i][0], R.hand[i][1], C.fist * s * 0.9, 0, Math.PI * 2); ctx.fill(); }
    if (R.bar) drawBar(L, t, R, col, gl);
    drawRack(L, true);
    const dark = mixc(col, '#000000', 0.32), farC = mixc(col, '#000000', 0.5);
    const order = Math.abs(P.yaw) > 0.8 ? (R.hp[0][2] < R.hp[1][2] ? [0, 1] : [1, 0]) : null;
    glow(col, 9 * gl, 0.55);
    const leg = (i, c) => { seg(R.hp[i], R.kn[i], C.thighW * s, c); seg(R.kn[i], R.an[i], C.calfW * s, c); seg(R.an[i], R.toe[i], 4.5 * s, c); };
    const arm = (i, c) => { seg(R.sh[i], R.el[i], C.armW * s, c); seg(R.el[i], R.hand[i], C.foreW * s, c); };
    const torso = () => {
      torsoPoly(R, col, 1.5 * s, 1 * s, rgba(col, 1), rgba(dark, 1)); ctx.fill();
      seg(R.sc, R.neck, 6 * s, rgba(col, 1));
    };
    if (order) {
      leg(order[0], rgba(farC, 1)); arm(order[0], rgba(farC, 1));
      torso();
      leg(order[1], rgba(col, 1)); arm(order[1], rgba(col, 1));
    } else {
      leg(0, rgba(col, 1)); leg(1, rgba(col, 1)); torso(); arm(0, rgba(col, 1)); arm(1, rgba(col, 1));
    }
    noGlow();
    // fists: fingers wrap over the bar (palm behind the bar, fingers in front)
    for (let i = 0; i < 2; i++) {
      const h = R.hand[i], f = C.fist * s;
      if (gripping[i]) {
        ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.15), 1); ctx.lineWidth = 3.6 * s;
        ctx.beginPath(); ctx.moveTo(h[0] - f * 0.85, h[1] - f * 0.2); ctx.quadraticCurveTo(h[0], h[1] - f * 1.05, h[0] + f * 0.85, h[1] - f * 0.2); ctx.stroke();
      } else { ctx.fillStyle = rgba(col, 1); ctx.beginPath(); ctx.arc(h[0], h[1], f * 0.85, 0, Math.PI * 2); ctx.fill(); }
    }
    drawBlood(L, t, R, gripping);
    drawHead(R, col, gl, P);
    if (L.i === 2) drawHeadband(R, col, gl, ramp(t, 7.2, 7.5) * (1 - ramp(t, 25.5, 25.75)));
    return R;
  }
  function drawBlood(L, t, R, gripping) {
    let k = 0;
    if (L.i === 0) k = ramp(t, 13.5, 14.2) * lerp(0.75, 1, ramp(t, 14.2, 20));
    if (L.i === 1) k = ramp(t, 15.0, 15.6) * lerp(0.6, 0.85, ramp(t, 15.6, 21.8));
    if (k <= 0) return;
    const s = R.s, f = R.C.fist * s;
    for (let i = 0; i < 2; i++) {
      const h = R.hand[i], e = R.el[i];
      if (L.i === 0) { // hands and wrists soaked, dark against the neon
        const cov = lerp(0.35, 0.62, ramp(t, 13.5, 20));
        const w0 = [lerp(h[0], e[0], cov), lerp(h[1], e[1], cov)];
        seg(w0, h, R.C.foreW * s + 1.6, rgba(BLOOD_D, 0.95 * k));
        seg([lerp(h[0], e[0], cov * 0.8), lerp(h[1], e[1], cov * 0.8)], h, R.C.foreW * s * 0.45, rgba(BLOOD_H, 0.55 * k));
        ctx.fillStyle = rgba(BLOOD_D, 0.97 * k); ctx.beginPath(); ctx.arc(h[0], h[1] - (gripping[i] ? f * 0.3 : 0), f * 1.3, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = rgba(BLOOD, 0.95 * k); ctx.beginPath(); ctx.arc(h[0] - f * 0.15, h[1] - f * 0.35, f * 0.8, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = rgba('#FF6B7A', 0.7 * k); ctx.beginPath(); ctx.arc(h[0] - f * 0.45, h[1] - f * 0.7, f * 0.22, 0, Math.PI * 2); ctx.fill();
        for (const dx of [-0.45, 0.4]) {
          const dl = (5 + 9 * Math.abs(noise(t * 1.7 + i * 7 + dx * 5))) * k, x = h[0] + dx * f;
          seg([x, h[1] + f * 0.7], [x, h[1] + f * 0.7 + dl], 1.8, rgba(BLOOD_D, 0.95 * k));
          ctx.fillStyle = rgba(BLOOD, 0.95 * k); ctx.beginPath(); ctx.arc(x, h[1] + f * 0.7 + dl, 1.5, 0, Math.PI * 2); ctx.fill();
        }
      } else { // torn calluses: stains on palms and knuckles
        ctx.fillStyle = rgba(BLOOD, 0.95 * k);
        for (const [dx, dy, rr] of [[-0.5, -0.6, 0.46], [0.35, -0.68, 0.42], [0.0, 0.2, 0.62], [-0.2, 0.75, 0.3]]) { ctx.beginPath(); ctx.arc(h[0] + dx * f, h[1] + dy * f, rr * f * (0.85 + 0.45 * k), 0, Math.PI * 2); ctx.fill(); }
        ctx.fillStyle = rgba(BLOOD_D, 0.9 * k); ctx.beginPath(); ctx.arc(h[0] + 0.1 * f, h[1] + 0.3 * f, 0.32 * f, 0, Math.PI * 2); ctx.fill();
        seg([h[0], h[1] + f * 0.6], [h[0], h[1] + f * 0.6 + 4 * k], 1.3, rgba(BLOOD_D, 0.9 * k));
      }
    }
  }
  function drawRage(R, t) {
    const amp = lerp(0.55, 1, ramp(t, 0, 9)) * (t > 20.6 ? lerp(1, 0.45, ramp(t, 20.6, 22)) : 1);
    const cx = (R.sc[0] + R.head[0]) / 2, cy = (R.sc[1] * 0.6 + R.head[1] * 0.4);
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (let layer = 0; layer < 2; layer++) {
      const rx = (layer ? 44 : 36) * R.s, ry = (layer ? 50 : 42) * R.s, n = 30;
      const flick = 0.65 + 0.35 * noise(t * 23 + layer * 9);
      ctx.beginPath();
      for (let j = 0; j < n; j++) {
        const a = (j / n) * Math.PI * 2, up = Math.max(0, -Math.sin(a));
        let k = 1 + 0.22 * noise(j * 1.7 + t * (9 + layer * 4)) + 0.55 * up * Math.max(0, noise(j * 3.1 + t * 14 + layer * 5));
        if (j % 2) k *= 0.8;
        const x = cx + Math.cos(a) * rx * k, y = cy + Math.sin(a) * ry * k * (1 + 0.35 * up);
        if (j) ctx.lineTo(x, y); else ctx.moveTo(x, y);
      }
      ctx.closePath();
      const g = ctx.createRadialGradient(cx, cy, 6, cx, cy, ry * 1.4);
      g.addColorStop(0, 'rgba(255,23,68,0)'); g.addColorStop(0.6, `rgba(255,23,68,${0.05 * amp * flick})`); g.addColorStop(1, `rgba(255,40,60,${0.2 * amp * flick})`);
      ctx.fillStyle = g; ctx.fill();
      glow(RED, 12, 0.8 * amp); ctx.lineWidth = layer ? 1.2 : 1.6; ctx.strokeStyle = `rgba(255,40,70,${(layer ? 0.3 : 0.55) * amp * flick})`; ctx.stroke(); noGlow();
    }
    ctx.restore();
  }
  function drawGoldAura(R, t, gl) {
    const cx = R.sc[0], cy = (R.sc[1] + R.pel[1]) / 2, rr = 95 + 8 * Math.sin(t * 5);
    const g = ctx.createRadialGradient(cx, cy, 10, cx, cy, rr);
    g.addColorStop(0, `rgba(255,215,0,${0.16 * gl})`); g.addColorStop(1, 'rgba(255,215,0,0)');
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, rr, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  }
  function drawRings(t) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const g of SIM.rings) {
      const a = (t - g.t0) / 1.3, r = 22 + 150 * eout(a), al = 0.5 * (1 - a);
      ctx.strokeStyle = `rgba(0,240,255,${al})`; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(g.x, g.y, r, 0, Math.PI * 2); ctx.stroke();
      ctx.lineWidth = 2;
      for (let q = 0; q < 4; q++) { const an = q * Math.PI / 2 + a * 0.6; ctx.beginPath(); ctx.moveTo(g.x + Math.cos(an) * (r - 5), g.y + Math.sin(an) * (r - 5)); ctx.lineTo(g.x + Math.cos(an) * (r + 5), g.y + Math.sin(an) * (r + 5)); ctx.stroke(); }
      ctx.lineWidth = 1; ctx.strokeStyle = `rgba(0,240,255,${al * 0.6})`;
      for (let q = 0; q < 3; q++) { const a0 = q * 2.1 - a * 1.2; ctx.beginPath(); ctx.arc(g.x, g.y, r * 0.82, a0, a0 + 0.7); ctx.stroke(); }
    }
    ctx.restore();
  }
  function drawPaper(b) {
    const q = b.src;
    ctx.save(); ctx.translate(b.x, b.y); ctx.rotate(b.ang);
    ctx.beginPath();
    q.verts.forEach((r, j) => { const a = (j / q.verts.length) * Math.PI * 2, x = Math.cos(a) * r * 0.95, y = Math.sin(a) * r * 0.95; if (j) ctx.lineTo(x, y); else ctx.moveTo(x, y); });
    ctx.closePath(); ctx.fillStyle = '#F1F1F4'; ctx.fill(); ctx.strokeStyle = '#A9A9B4'; ctx.lineWidth = 0.8; ctx.stroke();
    ctx.strokeStyle = 'rgba(120,120,135,0.8)'; ctx.beginPath(); ctx.moveTo(-3, -1 + q.crease * 2); ctx.lineTo(1, 1); ctx.lineTo(3, -2); ctx.moveTo(-1, 3); ctx.lineTo(1, 1); ctx.stroke();
    ctx.restore();
  }
  function drawBully(i, t) {
    const P = bullyPose(i, t), R = rig(BLANE, BULLY, P), s = R.s, C = BULLY;
    const body = '#4A4A55', dark = '#3A3A44';
    contactShadow(P.x, 26);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (let j = 0; j < 2; j++) { seg(R.hp[j], R.kn[j], C.thighW * s, dark); seg(R.kn[j], R.an[j], C.calfW * s, dark); seg(R.an[j], R.toe[j], 5 * s, '#2E2E36'); }
    torsoPoly(R, body, 4 * s, 4.5 * s, body, '#43434D'); ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = body; ctx.stroke();
    for (let j = 0; j < 2; j++) { seg(R.sh[j], R.el[j], C.armW * s, body); seg(R.el[j], R.hand[j], C.foreW * s, body); ctx.fillStyle = '#585864'; ctx.beginPath(); ctx.arc(R.hand[j][0], R.hand[j][1], 3.4 * s, 0, Math.PI * 2); ctx.fill(); }
    // hood around the head + face opening turned toward Ego
    const h = R.head, r = C.R * s;
    ctx.fillStyle = body; ctx.beginPath(); ctx.arc(h[0], h[1] - 1, r * 1.16, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.07)'; ctx.lineWidth = 1; ctx.stroke();
    const fx = h[0] + (R.S(vadd(R.headL, R.hf))[0] - h[0]) * r * 0.32;
    ctx.fillStyle = '#1E1E25'; ctx.beginPath(); ctx.ellipse(fx, h[1] + 1.5, r * 0.72, r * 0.8, 0, 0, Math.PI * 2); ctx.fill();
    for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, 'rgba(228,228,238,0.92)', 0);
    if (t >= 25.22) { // shock marks
      const k = eout(ramp(t, 25.22, 25.36)), fade = 1 - ramp(t, 26.5, 26.9), x = h[0] + (i ? 4 : -4), y = h[1] - r * 1.9 - 4 * k;
      ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.globalAlpha = fade;
      ctx.strokeStyle = '#F2F2F6'; ctx.lineWidth = 2.6; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(0, -9); ctx.lineTo(0, 1); ctx.stroke(); ctx.fillStyle = '#F2F2F6'; ctx.beginPath(); ctx.arc(0, 6, 1.7, 0, Math.PI * 2); ctx.fill();
      ctx.restore(); ctx.globalAlpha = 1;
    }
    return R;
  }
  function drawParts(lane) {
    ctx.save();
    for (const p of SIM.parts) {
      if (p.lane !== lane) continue;
      const u = p.age / p.life;
      if (p.k === 'ember' || p.k === 'emberO' || p.k === 'gold') {
        ctx.globalCompositeOperation = 'lighter';
        spr(SPR[p.k], p.x, p.y, p.size * 2.2, (1 - u) * (0.7 + 0.3 * noise(p.age * 20 + p.ph)));
      } else if (p.k === 'chalk' || p.k === 'dust') {
        ctx.globalCompositeOperation = 'source-over';
        spr(SPR[p.k], p.x, p.y, p.size, (p.k === 'dust' ? 0.38 : 0.5) * (1 - u));
      }
    }
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
    for (const p of SIM.parts) if (p.lane === lane && p.k === 'blood') {
      ctx.fillStyle = rgba(BLOOD, 0.95); ctx.beginPath(); ctx.ellipse(p.x, p.y, p.size * 0.8, p.size * 1.25, 0, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
  }

  function drawHeader(i, t, alpha) {
    const c = COLS[i], p = PCT[i](t), n = Math.min(100, Math.floor(p + 1e-6));
    const lt = t - LOCK_T[i], flash = lt >= 0 ? Math.exp(-lt * 3.2) : 0;
    let col = toRgb(c.color);
    if (i === 2) col = mixc(col, GRAY, 0.8 * ramp(t, 25.7, 26.5));
    ctx.save(); ctx.globalAlpha = alpha;
    glow(col, 12, 0.6); txt(c.name, c.cx, 265, '700 30px Outfit', rgba(col, 1), '4px'); noGlow();
    // tabular percentage: every digit in a fixed-width cell
    ctx.font = '700 64px Outfit'; const cw = ctx.measureText('0').width * 1.04;
    const ds = String(n), pw = 34, total = ds.length * cw + 4 + pw;
    let x = c.cx - total / 2;
    glow(col, 10 + 24 * flash, 0.55 + 0.4 * flash);
    const numC = rgba(mixc('#FFFFFF', col, 0.12 + 0.5 * flash), 1);
    for (const ch of ds) { txt(ch, x + cw / 2, 347, '700 64px Outfit', numC); x += cw; }
    txt('%', x + 4 + pw / 2, 355, '700 38px Outfit', rgba(col, 1)); noGlow();
    // progress bar
    const bx0 = c.x0 + 38, bx1 = c.x1 - 38, bw = (bx1 - bx0) * Math.min(1, p / 100);
    ctx.fillStyle = 'rgba(255,255,255,0.09)'; ctx.beginPath(); ctx.roundRect(bx0, 372, bx1 - bx0, 6, 3); ctx.fill();
    glow(col, 10 + 16 * flash, 0.9); ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.4 * flash), 1);
    ctx.beginPath(); ctx.roundRect(bx0, 372, Math.max(6, bw), 6, 3); ctx.fill();
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(bx0 + Math.max(3, bw - 3), 375, 3.2, 0, Math.PI * 2); ctx.fill(); noGlow();
    ctx.restore();
  }
  function drawFrames() {
    ctx.save(); ctx.lineWidth = 1.5;
    ctx.shadowColor = 'rgba(255, 255, 255, 0.28)'; ctx.shadowBlur = 8; ctx.strokeStyle = 'rgba(255, 255, 255, 0.50)';
    ctx.strokeRect(2, 2, 1076, 1916);
    ctx.shadowColor = 'rgba(255, 255, 255, 0.30)'; ctx.shadowBlur = 9; ctx.strokeStyle = 'rgba(255, 255, 255, 0.72)';
    for (const c of COLS) { ctx.beginPath(); ctx.roundRect(c.x0, CY0, CW, CY1 - CY0, 12); ctx.stroke(); }
    ctx.shadowBlur = 0; ctx.restore();
  }

  function drawFrame(t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; noGlow();
    ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 3; i++) {
      const L = LANES[i], c = COLS[i];
      ctx.save();
      ctx.beginPath(); ctx.roundRect(c.x0 + 0.75, CY0 + 0.75, CW - 1.5, CY1 - CY0 - 1.5, 11); ctx.clip();
      const [ox, oy] = shakeAt(i, t); ctx.translate(ox, oy);
      drawBackdrop(L, t, i);
      if (i === 1) drawRings(t);
      drawRack(L, false);
      if (i === 2) { drawBully(0, t); drawBully(1, t); }
      if (i === 2) { // 250 KG plates slamming down from above
        for (const [side, ts] of [[0, SLAM[0]], [1, SLAM[1]]]) {
          const u = ramp(t, ts - 0.3, ts);
          if (t >= ts - 0.3 && t < ts) {
            const R0 = rig(L, L.C, egoPose(t)), x = R0.bar.c[0] + (side ? 1 : -1) * 91, yEnd = R0.bar.c[1] + sagAt(L, t)[side] * 0.55;
            const y = lerp(yEnd - 760, yEnd, ein(u)), gl = egoPose(t).glow;
            for (let g = 3; g >= 1; g--) { ctx.globalAlpha = 0.12 * g; drawPlate(x, y - g * 26 * u, 0, 26, 172, 'p250', GOLD, gl); }
            ctx.globalAlpha = 1; drawPlate(x, y, 0, 26, 172, 'p250', GOLD, gl);
          }
        }
      }
      drawLifter(L, t);
      if (i === 2) { for (const b of SIM.papers) if (b.st !== 'wait' || t > b.src.tt - 0.7) drawPaperAt(b, t); for (const b of SIM.held) if (t > 6.7) drawPaper(b); }
      drawParts(i);
      ctx.restore();
      drawHeader(i, t, 1);
    }
    drawFrames();
    if (t >= 27.0) { // end card
      const a = 0.75 * eout(ramp(t, 27.0, 27.3));
      ctx.fillStyle = `rgba(0,0,0,${a})`; ctx.fillRect(0, 0, W, H);
      for (let i = 0; i < 3; i++) drawHeader(i, t, 0.55 * eout(ramp(t, 27.0, 27.3)));
      drawFrames();
      const k = eout(ramp(t, 27.05, 27.35));
      ctx.save(); ctx.globalAlpha = k; ctx.translate(W / 2, 960); ctx.scale(lerp(1.04, 1, k), lerp(1.04, 1, k));
      glow('#FFFFFF', 14, 0.25);
      txt('PROVED THEM WRONG.', 0, -42, '700 62px Outfit', '#FFFFFF', '2px');
      txt('LOST ALL INTEREST.', 0, 42, '700 62px Outfit', '#FFFFFF', '2px');
      noGlow(); ctx.restore();
    }
  }
  function drawPaperAt(b, t) {
    if (b.st === 'wait') { // waiting in the bully's hand
      const h = rig(BLANE, BULLY, bullyPose(b.src.b, t)).hand[0];
      drawPaper({ x: h[0], y: h[1] - 3, ang: 0, src: b.src });
    } else drawPaper(b);
  }

  // ------------------------------------------------------------------ public API
  function simulateTo(f) {
    if (!SIM || f < SIM.f) resetSim();
    while (SIM.f < f) stepSim(SIM.f + 1);
  }
  window.renderAtTime = (t) => {
    const f = clamp(Math.round(t * FPS), 0, NF - 1);
    simulateTo(f);
    drawFrame(f * DT);
    return f;
  };
  window.rigStats = () => ({ ...STATS });
  window.getAudioEvents = () => {
    resetSim(); simulateTo(NF - 1);
    const ev = SIM.audio.slice();
    const add = (t, k, pan, g, extra) => ev.push(Object.assign({ t, k, pan, g }, extra || {}));
    add(0, 'sub', 0, 1); add(0, 'clank', -0.2, 0.9, { w: 1.3 });
    AGG_LOCKS.forEach((t) => t >= 0 && add(t, 'clank', -0.55, 0.85, { w: 1.1 }));
    AGG_LOCKS.forEach((t) => t >= 0 && add(t + 0.01, 'puff', -0.55, 0.35));
    OBS_LOCKS.forEach((t) => t >= 0 && add(t, 'clank', 0.0, 0.55, { w: 0.85 }));
    OBS_BOTTOMS.forEach((t) => add(t, 'tick', 0.0, 0.18));
    EGO_LIGHT.forEach((p) => p.t1 > 0 && add(p.t1, 'clank', 0.55, 0.35, { w: 0.6 }));
    THROWS.forEach((q) => { add(q.tt, 'flick', 0.7, 0.55); if (q.hit) add(q.th, 'paper', 0.5, 0.75); });
    add(6.45, 'clank', 0.55, 0.45, { w: 0.7 });
    add(6.65, 'riser', 0.3, 0.6, { dur: 0.55 }); add(7.2, 'whoomp', 0.4, 0.9); add(7.25, 'shimmer', 0.55, 0.5);
    SLAM.forEach((t) => { add(t, 'plate', 0.55, 1.0); add(t, 'sub', 0.55, 0.55); });
    add(10.02, 'unrack', 0.55, 1.0); add(10.02, 'sub', 0.55, 0.6);
    EGO_HEAVY.forEach((p) => { add(p.tb2, 'creak', 0.55, 0.45, { dur: p.t1 - p.tb2 }); add(p.t1, 'clank', 0.55, 0.9, { w: 1.6 }); });
    add(20.2, 'lock', -0.55, 1.0, { tone: 'red' }); add(20.2 + 0.6, 'clank', -0.55, 0.6, { w: 1.0 });
    add(21.8, 'lock', 0.0, 0.9, { tone: 'cyan' }); add(21.8 + 0.6, 'clank', 0.0, 0.5, { w: 0.9 });
    add(25.2, 'lock', 0.55, 1.0, { tone: 'gold' }); add(25.2, 'sub', 0.55, 0.8);
    add(25.52, 'slam', 0.55, 1.0);
    let bt = 14.0;
    while (bt < 25.0) { const bpm = lerp(66, 112, ramp(bt, 14, 25)); add(bt, 'heart', 0, lerp(0.55, 1, ramp(bt, 14, 25))); bt += 60 / bpm; }
    add(0, 'bed', 0, 1, { end: 25.52 });
    resetSim();
    return ev.sort((a, b) => a.t - b.t);
  };
  window.META = { W, H, FPS, DUR, NF };
  window.ready = document.fonts.load('700 64px Outfit').then(() => document.fonts.ready).then(() => true);
})();

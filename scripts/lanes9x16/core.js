/* lanes 9x16 — core: constants, math, colours, sprites, characters and the 3D rig (shared by every scene).
   Classic scripts share one global scope: core -> figure -> <scene> -> engine -> audio. */
'use strict';
const W = 1080, H = 1920, FPS = 60, DT = 1 / FPS;
const FLOOR = 1480; // world ground baseline; terrain lifts it with P.yo = -height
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
const win = (t, a, b, e = 0.18) => sine(ramp(t, a, a + e)) * (1 - sine(ramp(t, b - e, b)));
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
const n2 = (a) => { const l = Math.hypot(a[0], a[1]) || 1; return [a[0] / l, a[1] / l]; };
// blend two shoulder-relative hand offsets along an arc (keeps the reach, so the elbow never folds shut)
const arcLerp = (a, b, u) => { const m = vlerp(a, b, u), l = vlen(m); return l < 1e-6 ? m : vmul(m, lerp(vlen(a), vlen(b), u) / l); };
function pathAt(keys, a) {
  if (a <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (a < keys[i][0]) return arcLerp(keys[i - 1][1], keys[i][1], sine((a - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])));
  return keys[keys.length - 1][1];
}
// camera / value keyframes: [[t, v1, v2, ...], ...] with sine easing between keys
function kf(keys, t) {
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) {
    const a = keys[i - 1], b = keys[i], u = sine((t - a[0]) / (b[0] - a[0]));
    return a.slice(1).map((v, j) => lerp(v, b[j + 1], u));
  }
  return keys[keys.length - 1].slice(1);
}
function rotAxis(v, k, ang) {
  const c = Math.cos(ang), s = Math.sin(ang), kv = vcross(k, v), kd = vdot(k, v) * (1 - c);
  return [v[0] * c + kv[0] * s + k[0] * kd, v[1] * c + kv[1] * s + k[1] * kd, v[2] * c + kv[2] * s + k[2] * kd];
}
// two-bone IK: the joint bends toward the pole direction, never the other way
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
const RED = '#FF1744', CYAN = '#00F0FF', GOLD = '#FFD700', GREEN = '#39FF88', GRAY = '#52525E';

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
  chalk: sprite('#F4F4F8', false), dust: sprite('#B9B3A6', false), cyan: sprite('#7FF8FF', true),
  white: sprite('#FFFFFF', true), breath: sprite('#D8DCE6', false), sweat: sprite('#CFE8FF', true),
  green: sprite('#5BFF9E', true), rain: sprite('#9FB8D8', false) };

// ------------------------------------------------------------------ characters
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
const hangOff = (C, sg, sw = 0) => [sg * 4, -(C.Lu + C.Lf) * 0.93, 5 + sw];

function basePose(L) {
  return { x: L.x, s: 1, yo: 0, yaw: 0, px: 0, d: 0, bob: 0, hipZ: 0, lean: 0, roll: 0, shrug: 0, shIn: 0,
    headPitch: 0, headRoll: 0, headYaw: 0, kneeOut: 0.55, kneeJit: 0, stance: L.C.stance, feet: null, walk: false,
    bar: 'back', rackCatch: false, barLift: 0, barOv: null, handW: [0, 0], handAlt: ['hang', 'hang'], armPole: null, swing: [0, 0],
    eyes: 'angry', blink: 0, mouth: 0, rot: 0, pivot: 'feet', off: [0, 0], color: L.color, glow: 1 };
}
function blinkAt(t, period, seed) {
  const k = Math.floor((t + seed) / period), ph = (t + seed) - k * period, jit = hash(k * 3.7 + seed) * 0.6;
  const u = (ph - jit) / 0.14;
  return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0;
}
function walkLegs(P, C, dist, ws, dir = 1) {
  const th = dist / 18 * dir;
  P.walk = true; P.walkW = ws;
  P.feet = [0, 1].map((i) => {
    const ph = th + i * Math.PI, sg = i ? 1 : -1;
    return [lerp(sg * C.stance, sg * Math.min(7, C.stance), ws), 5 + 6 * Math.max(0, Math.cos(ph)) * ws, 16 * Math.sin(ph) * ws];
  });
  P.bob = -1.5 * Math.abs(Math.cos(th)) * ws;
  P.swing = [-10 * Math.sin(th) * ws, 10 * Math.sin(th) * ws];
}

// ------------------------------------------------------------------ rig: 3D skeleton, orthographic projection
// x right, y up, z toward the camera; P.rot rotates the whole projected figure about its pelvis or feet (falls)
const STATS = { maxElbow: 0, minKneeFwd: 1, at: null };
let CUR_T = 0;
function rig(L, C, P) {
  const s = P.s, cyw = Math.cos(P.yaw), syw = Math.sin(P.yaw);
  const S0 = (v) => { const x = v[0] * cyw + v[2] * syw, z = -v[0] * syw + v[2] * cyw; return [P.x + x * s, FLOOR - v[1] * s + P.yo, z]; };
  const dd = Math.max(0, P.d);
  const pel = [P.px, lerp(C.hipY0, C.hipYpar, dd) + (P.d < 0 ? -P.d * 10 : 0) + P.bob, -34 * dd + P.hipZ];
  let S = S0;
  if (P.rot) {
    const pv = P.pivot === 'pel' ? S0(pel) : [P.x, FLOOR + P.yo];
    const cr = Math.cos(P.rot), sr = Math.sin(P.rot), ox = P.off[0], oy = P.off[1];
    S = (v) => { const p = S0(v), dx = p[0] - pv[0], dy = p[1] - pv[1]; return [pv[0] + dx * cr - dy * sr + ox, pv[1] + dx * sr + dy * cr + oy, p[2]]; };
  }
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
  const head = vadd(neck, vmul(hu, 15)); // head centre = neck + up * 15, never detached
  let bar = null;
  if (P.bar !== 'none') {
    const bc = vadd(vadd(sc, vmul(spine, 3.5)), vmul(fwd, -8));
    let c = S(bc); const e = S(vadd(bc, lat));
    let dir = n2([e[0] - c[0], e[1] - c[1]]);
    c = [c[0], c[1] - P.barLift];
    let onHooks = false, free = false;
    if (P.bar === 'rack' || (P.rackCatch && c[1] >= L.hookY)) { c = [L.rx, L.hookY]; dir = [1, 0]; onHooks = true; }
    if (P.barOv && P.barOv.w > 0) {
      const w = P.barOv.w;
      c = [lerp(c[0], P.barOv.c[0], w), lerp(c[1], P.barOv.c[1], w)];
      dir = n2([lerp(dir[0], P.barOv.dir[0], w), lerp(dir[1], P.barOv.dir[1], w)]);
      free = w > 0.999; onHooks = false;
    }
    bar = { c, dir, onHooks, free, z: bc[2] };
  }
  const elbow = [], hand = [], knee = [], ank = [], toe = [], grip = [];
  for (let i = 0; i < 2; i++) {
    const sg = i ? 1 : -1;
    let tB = null;
    if (bar && P.handW[i] < 1) {
      const gs = bar.onHooks || bar.free ? 1 : s;
      const X = bar.c[0] + bar.dir[0] * sg * C.grip * gs, Y = bar.c[1] + bar.dir[1] * sg * C.grip * gs;
      tB = [(X - P.x) / s, (FLOOR + P.yo - Y) / s, bar.z];
    }
    const alt = P.handAlt[i];
    const tA = alt === 'hang' ? vadd(sh[i], [sg * 4, -(C.Lu + C.Lf) * 0.93, 5 + P.swing[i]]) : vadd(sh[i], alt);
    const w = tB ? P.handW[i] : 1;
    const tgt = tB ? vadd(sh[i], arcLerp(vsub(tB, sh[i]), vsub(tA, sh[i]), w)) : tA;
    const poleA = alt === 'hang' ? [sg * 0.15, -0.35, -1] : (P.armPole && P.armPole[i]) || [sg * 0.6, -0.6, -0.5];
    const pole = vnorm(vlerp([sg * 0.4, -1, -0.5], poleA, w));
    const [el, hd] = ik2(sh[i], tgt, C.Lu, C.Lf, pole);
    elbow.push(el); hand.push(hd); grip.push(w < 0.5);
    { const fx = flexDeg(sh[i], el, hd); if (fx > STATS.maxElbow) { STATS.maxElbow = fx; STATS.at = [CUR_T, L.i, i]; } }
    const A = P.feet ? P.feet[i] : [sg * P.stance, 5, 0];
    const ww = P.walkW === undefined ? (P.walk ? 1 : 0) : P.walkW;
    const kpole = vnorm(vlerp([sg * P.kneeOut + P.kneeJit, 0.05, 1], [sg * 0.12, 0.05, 1], ww));
    const [kn, an] = ik2(hp[i], A, C.Lth, C.Lsh, kpole);
    knee.push(kn); ank.push(an); toe.push(vadd(an, vlerp([sg * 5, -3.5, 11], [0, -3.5, 12], ww)));
    const mid = vlerp(hp[i], an, 0.5), bend = vsub(kn, mid);
    if (vlen(bend) > 1) STATS.minKneeFwd = Math.min(STATS.minKneeFwd, vdot(vnorm(bend), kpole));
  }
  return { S, s, P, C, pel: S(pel), neck: S(neck), sc: S(sc), sh: sh.map(S), hp: hp.map(S), head: S(head), headL: head,
    hu, hf, hl, el: elbow.map(S), hand: hand.map(S), kn: knee.map(S), an: ank.map(S), toe: toe.map(S), bar, grip, cyw, syw };
}

// ------------------------------------------------------------------ side-view helpers
// heights are world units above FLOOR; a figure facing +x has yaw = PI / 2 (its forward axis z maps to screen x)
const SIDE = Math.PI / 2;
// lift each foot by the ground slope under it (feet are [lateral, height, forward] in the figure frame)
function slopeFeet(P, C, slope) {
  if (!P.feet) P.feet = [[-C.stance * 0.35, 5, -6], [C.stance * 0.35, 5, 6]];
  const dir = Math.sin(P.yaw) >= 0 ? 1 : -1;
  P.feet = P.feet.map((f) => [f[0], f[1] + f[2] * slope * dir, f[2]]);
}
// point both hands at screen-space targets (world units): solved from a first rig pass
function aimHands(L, C, P, tg) {
  const R0 = rig(L, C, P), s = P.s;
  P.handAlt = [0, 1].map((i) => {
    if (!tg[i]) return P.handAlt[i];
    const sh = R0.sh[i], sg = i ? 1 : -1, dir = Math.sin(P.yaw) >= 0 ? 1 : -1;
    const dz = (tg[i][0] - sh[0]) / s * dir, dy = (sh[1] - tg[i][1]) / s;
    return [sg * 3, dy, dz];
  });
  return rig(L, C, P);
}
const CH_AGG = CH[0], CH_PAT = CH[1], CH_EGO = CH[2], CH_DISC = CH[1];

// realistic fall (after the balance is lost): knees buckle, the hips fold, the arms brace toward the ground,
// an accelerating topple about the feet (inverted pendulum: slow start, then gravity), an impact bounce and a head whip.
// a = s since the fall began, dur = s until the body hits the ground, back = falls onto the back (arms flail up).
// Returns the rotation magnitude (the caller gives it the screen sign); P.d / lean / arms / face are set here.
function fallPose(P, C, a, dur = 0.5, back = false, R = 1.42, fold = 1) {
  if (a <= 0) return 0;
  const u = sat(a / dur), b = a - dur, hit = b > 0 ? Math.exp(-b * 6) : 0;
  let th = R * Math.pow(u, 2.3);
  if (b > 0) th = R - 0.09 * Math.exp(-b * 7) * Math.max(0, Math.sin(b * 17)); // bounces once off the ground
  const buck = Math.sin(Math.PI * Math.min(1, u * 1.15)); // knees give way mid-fall, straighten once lying
  P.d = lerp(lerp(P.d || 0, 0.6 * fold, buck), 0.12, b > 0 ? sine(ramp(b, 0, 0.35)) : 0);
  P.lean = back ? lerp(P.lean, -0.12, u) : lerp(P.lean, 0.4 * fold, buck * (b > 0 ? 1 - ramp(b, 0, 0.3) : 1));
  const br = sine(ramp(a, 0, dur * 0.7));
  if (back) { // arms fly up in front, then splay on the ground
    P.handAlt = [0, 1].map((i) => { const sg = i ? 1 : -1; return arcLerp(arcLerp(hangOff(C, sg), [sg * 18, 34, 30], br), [sg * 30, 4, 18], b > 0 ? sine(ramp(b, 0, 0.25)) : 0); });
    P.headPitch = lerp(P.headPitch || 0, 0.45, br) - 0.3 * hit * Math.sin(b * 14); // chin tucks, then the head snaps back
  } else { // face-first: half-bent knees, hands reach, head hits the ground, then the body stretches out along the slope
    const st = b > 0 ? sine(ramp(b, 0.05, 0.55)) : 0; // after the head strike: legs and spine straighten, arms stretch forward
    P.d = lerp(lerp(P.d || 0, 0.38, buck), 0.0, st);
    P.lean = lerp(lerp(P.lean, 0.18, buck), -0.04, st);
    P.handAlt = [0, 1].map((i) => { const sg = i ? 1 : -1; return arcLerp(arcLerp(hangOff(C, sg), [sg * 8, -10, 54], br), [sg * 9, 38, 10], st); });
    P.headPitch = lerp(P.headPitch || 0, -0.45, br) + 0.5 * hit * Math.sin(b * 16) - 0.15 * st; // head strikes, snaps back, settles
    P.feet = P.feet && P.feet.map((f) => [f[0], f[1] + 4 * Math.min(1, u) * (b > 0 ? 1 - st : 1), f[2]]);
  }
  P.handW = [1, 1]; P.walk = false; P.walkW = 0;
  if (u < 1) { P.eyes = 'wide'; P.mouth = Math.max(P.mouth || 0, 0.5 + 0.4 * u); }
  P.shrug = (P.shrug || 0) + 3 * buck;
  return th;
}

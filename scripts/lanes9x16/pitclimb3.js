/* PIT CLIMB — "EVERY STONE THROWN AT YOU IS A STEP" (27 s, 9:16, content y 220..1720, 60 fps).
   A sheer box shaft (x 230..850, rim y 300, floor y 1520) in true perspective (project3D about a moving eye), faceted rock lit by lightning.
   EGO (gold, crown) and ENVY (silver) heave boulders from the rim; every boulder lands on the one below it and the pile becomes a zig-zag
   staircase (each stone rests on the stone under it, nothing sticks to a wall). DISCIPLINE (ice cyan) dodges, leaps and climbs them,
   is pinned by "NO ONE BELIEVES IN YOU.", tears free before the monolith lands, vaults out, and the landing breaks the ledges under them. */
'use strict';
const ICE = '#00F0FF', EGO_C = '#FFD700', ENVY_C = '#9EA7B3';
const kfs = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], sine((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])));
  return keys[keys.length - 1][1];
};
const kfp = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1].slice();
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) { const u = sine((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])), a = keys[i - 1][1], b = keys[i][1]; return [lerp(a[0], b[0], u), lerp(a[1], b[1], u)]; }
  return keys[keys.length - 1][1].slice();
};

// ------------------------------------------------------------------ 3D: perspective about the eye (plane coords), eye at z = -D
const V3 = { ex: 540, ey: 760, D: 1700 };
let ZOOM = 1;
const kz = (z) => V3.D / (V3.D + z);
function project3D(x, y, z) { const k = V3.D / (V3.D + z); return [V3.ex + (x - V3.ex) * k, V3.ey + (y - V3.ey) * k]; }
const P3 = (p) => project3D(p[0], p[1], p[2]);
function planeAt(z) { const k = kz(z); ctx.translate(V3.ex * (1 - k), V3.ey * (1 - k)); ctx.scale(k, k); }
const LL = vnorm([-0.45, -0.8, -0.42]), LM = vnorm([0.4, -0.55, -0.7]);

// ------------------------------------------------------------------ the shaft
const PF = 1520, RIM = 850, SL = 230, SR = 850, ZB = 520, ZFAR = 1500, ZAP = -700;
const T_LAND = 22.0, T_SHAT = 22.45, T_FALL = 22.55, T_FINAL = 25.0, T_BREAK = 18.5, T_END = 26.0;
const LEDGE_TOP = 930, LEDGE = [];
const ZS_ROCK = [0, 22, 60, 120, 200, 300, 410, 520, 800, 1150, ZFAR];
const LIN = []; for (let y = RIM + 36; y < PF - 12; y += 36) LIN.push([SL + (hash(y * 0.37) - 0.5) * 13 + 4 * noise(y * 0.01), y]);
const RIN = []; for (let y = PF - 40; y > RIM + 30; y -= 36) { RIN.push([SR + (hash(y * 0.53) - 0.5) * 13 - 4 * noise(y * 0.012 + 3), y]); }
{ const k = RIN.findIndex((p) => p[1] < 1030); RIN.splice(k < 0 ? RIN.length : k, 0, ...LEDGE); }
const LTOP = []; for (let x = -760; x < 100; x += 70) LTOP.push([x, RIM + (hash(x * 0.3) - 0.5) * 1.2]);
const RTOP = []; for (let x = 1860; x > 950; x -= 70) RTOP.push([x, RIM + (hash(x * 0.7) - 0.5) * 1.2]);
const NOTCH_L = [[110, RIM], [118, RIM + 30], [152, RIM + 64], [196, RIM + 96], [SL, RIM + 120]];
const NOTCH_R = [[938, RIM], [926, RIM + 22], [902, RIM + 46], [874, RIM + 62], [SR, RIM + 72]];
const POLY_LA = [[-800, PF], [-800, RIM], ...LTOP, [110, RIM], [SL, RIM], ...LIN, [SL, PF]];
const POLY_LB = [[-800, PF], [-800, RIM], ...LTOP, ...NOTCH_L, ...LIN.filter((p) => p[1] > RIM + 126), [SL, PF]];
const POLY_RA = [[SR, PF], ...RIN, [SR, RIM], [938, RIM], ...RTOP, [1900, RIM], [1900, PF]];
const POLY_RB = [[SR, PF], ...RIN.filter((p) => p[1] > RIM + 75), ...NOTCH_R.slice().reverse(), ...RTOP, [1900, RIM], [1900, PF]];
const BTOP = []; for (let x = SL - 30; x <= SR + 30; x += 44) BTOP.push([x, RIM + (hash(x * 0.21) - 0.5) * 6]);
const POLY_BK = [...BTOP, [SR + 30, PF], [SL - 30, PF]];

function triOf(v, n, seed) {
  const c = [(v[0][0] + v[1][0] + v[2][0]) / 3, (v[0][1] + v[1][1] + v[2][1]) / 3, (v[0][2] + v[1][2] + v[2][2]) / 3];
  const h = hash(seed * 1.37 + c[0] * 0.013 + c[1] * 0.007 + c[2] * 0.011);
  return { v, n, c, amb: 0.12 + 0.13 * h + 0.22 * Math.max(0, vdot(n, LM)), lit: Math.max(0, vdot(n, LL)), fog: clamp((c[2] - 80) / 1100, 0, 1) * 0.8, up: n[1] < -0.7 };
}
// extrudes a 2D outline along z through the given slices (inner slices jittered into facets)
function extrude(poly, zs, seed, J, skip, capStep = 34) {
  const n = poly.length; let A = 0;
  for (let i = 0; i < n; i++) { const a = poly[i], b = poly[(i + 1) % n]; A += a[0] * b[1] - b[0] * a[1]; }
  const sg = A > 0 ? 1 : -1;
  const en = poly.map((a, i) => { const b = poly[(i + 1) % n], d = [b[0] - a[0], b[1] - a[1]], L = Math.hypot(d[0], d[1]) || 1; return [sg * d[1] / L, -sg * d[0] / L]; });
  const vn = poly.map((_, i) => { const a = en[(i - 1 + n) % n], b = en[i], m = [a[0] + b[0], a[1] + b[1]], L = Math.hypot(m[0], m[1]) || 1; return [m[0] / L, m[1] / L]; });
  const G = poly.map((p, i) => zs.map((z, s) => {
    const end = s === 0 || s === zs.length - 1, j = end ? 0 : (hash(i * 13.1 + s * 7.7 + seed) - 0.5) * J * Math.min(1, s / 2);
    const zj = end ? 0 : (hash(i * 3.3 + s * 5.1 + seed) - 0.5) * (zs[s] - zs[s - 1]) * 0.45;
    return [p[0] + vn[i][0] * j, p[1] + vn[i][1] * j, z + zj];
  }));
  const tris = [];
  for (let i = 0; i < n; i++) {
    const i1 = (i + 1) % n; if (skip && skip(poly[i], poly[i1])) continue;
    for (let s = 0; s < zs.length - 1; s++) {
      const A0 = G[i][s], B0 = G[i1][s], C0 = G[i1][s + 1], D0 = G[i][s + 1];
      for (const v of [[A0, B0, C0], [A0, C0, D0]]) {
        let nr = vnorm(vcross(vsub(v[1], v[0]), vsub(v[2], v[0])));
        if (nr[0] * en[i][0] + nr[1] * en[i][1] < 0) nr = vmul(nr, -1);
        tris.push(triOf(v, nr, seed + i * 31 + s * 7));
      }
    }
  }
  const cx = poly.reduce((s, p) => s + p[0], 0) / n, cy = poly.reduce((s, p) => s + p[1], 0) / n;
  return { poly, tris, cap: buildCap(poly, seed, capStep), z0: zs[0], cx, cy };
}
const NBK = 6;
function buildCap(poly, seed, step = 34) {
  const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]);
  const x0 = Math.min(...xs) - step, x1 = Math.max(...xs) + step, y0 = Math.min(...ys) - step, y1 = Math.max(...ys) + step;
  const nx = Math.ceil((x1 - x0) / step), ny = Math.ceil((y1 - y0) / step);
  const pt = (i, j) => [x0 + i * step + (i > 0 && i < nx ? (hash(i * 7.3 + j * 3.1 + seed) - 0.5) * step * 0.7 : 0), y0 + j * step + (j > 0 && j < ny ? (hash(i * 2.9 + j * 5.7 + seed) - 0.5) * step * 0.7 : 0)];
  const bk = Array.from({ length: NBK * NBK }, () => new Path2D());
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
    const a = pt(i, j), b = pt(i + 1, j), c = pt(i + 1, j + 1), d = pt(i, j + 1);
    for (const [q, tr] of [[0, [a, b, c]], [1, [a, c, d]]]) {
      const h1 = hash(i * 1.7 + j * 9.1 + q * 4.4 + seed), h2 = hash(i * 5.3 + j * 2.2 + q * 7.7 + seed);
      const nr = vnorm([(h1 - 0.5) * 1.3, (h2 - 0.5) * 1.3 - 0.25, -1]);
      const am = clamp(Math.floor((0.08 * hash(i + j * 3 + seed) + 0.3 * Math.max(0, vdot(nr, LM)) - 0.05) / 0.06), 0, NBK - 1);
      const li = clamp(Math.floor(Math.pow(Math.max(0, vdot(nr, LL)), 1.6) * NBK), 0, NBK - 1);
      const p = bk[am * NBK + li]; p.moveTo(tr[0][0], tr[0][1]); p.lineTo(tr[1][0], tr[1][1]); p.lineTo(tr[2][0], tr[2][1]); p.closePath();
    }
  }
  const clip = new Path2D(); poly.forEach((p, i) => (i ? clip.lineTo(p[0], p[1]) : clip.moveTo(p[0], p[1]))); clip.closePath();
  return { bk, clip };
}
const onFloor = (a, b) => a[1] >= PF - 0.5 && b[1] >= PF - 0.5;
const outerL = (a, b) => onFloor(a, b) || (a[0] <= -799 && b[0] <= -799);
const outerR = (a, b) => onFloor(a, b) || (a[0] >= 1899 && b[0] >= 1899);
const LEFT_A = extrude(POLY_LA, ZS_ROCK, 23, 11, outerL), LEFT_B = extrude(POLY_LB, ZS_ROCK, 23, 11, outerL);
const RIGHT_A = extrude(POLY_RA, ZS_ROCK, 11, 11, outerR), RIGHT_B = extrude(POLY_RB, ZS_ROCK, 11, 11, outerR);
const BACK = extrude(POLY_BK, [ZB, ZB + 70, 760, 1100, ZFAR], 41, 9, (a, b) => onFloor(a, b) || Math.abs(a[0] - b[0]) < 1);
function buildFloor() {
  const tris = [];
  const add = (x0, x1, nx, zs, seed) => {
    for (let i = 0; i < nx; i++) for (let s = 0; s < zs.length - 1; s++) {
      const xa = lerp(x0, x1, i / nx), xb = lerp(x0, x1, (i + 1) / nx), za = zs[s], zb = zs[s + 1];
      const j = (x, z) => [x, PF + (hash(x * 0.071 + z * 0.033 + seed) - 0.5) * 2.5, z];
      const A = j(xa, za), B = j(xb, za), C = j(xb, zb), D = j(xa, zb);
      for (const v of [[A, B, C], [A, C, D]]) {
        let nr = vnorm(vcross(vsub(v[1], v[0]), vsub(v[2], v[0]))); if (nr[1] > 0) nr = vmul(nr, -1);
        const T = triOf(v, nr, seed + i * 7 + s * 3); T.amb = 0.26 + 0.1 * noise(T.c[0] * 0.011 + seed) + 0.08 * noise(T.c[2] * 0.009 + 7) + 0.04 * hash(T.c[0] * 0.3 + T.c[2]); tris.push(T);
      }
    }
  };
  add(-800, 1900, 36, [ZAP, -480, -330, -220, -130, -60, 0], 1);
  add(SL - 14, SR + 14, 16, [0, 70, 150, 250, 380, ZB + 8], 5);
  return tris;
}
const FLOOR_T = buildFloor();

// ------------------------------------------------------------------ lightning
const BOLTS = [2.2, 6.05, 9.95, 12.55, 16.9, 19.35, 22.6, T_FINAL];
function LF(t) {
  let s = 0.05 + 0.03 * Math.max(0, noise(t * 3.1));
  for (const b of BOLTS) { const a = t - b, big = b === T_FINAL ? 1.0 : 0.5; if (a < 0 || a > 0.7) continue; s += big * Math.exp(-a * 7) * (0.6 + 0.4 * Math.cos(a * 70)) + (a > 0.09 && a < 0.15 ? 0.45 * big : 0); }
  if (t > T_FINAL) s += 0.22 * sine(ramp(t, T_FINAL + 0.3, T_FINAL + 1.2));
  return Math.min(1.6, s);
}

// ------------------------------------------------------------------ the stones: many small rocks, a red word on each; they stack into one column under him
const COLX = 540;
const COLW = ['WORTHLESS', 'LOSER', 'NEVER', 'QUIT', 'WEAK', "CAN'T", 'FAIL', 'NOBODY', 'NO ONE', 'BELIEVES', 'IN YOU', 'STAY', 'DOWN', 'TOO LATE'];
// [landing time, source: 0 = a broken word, 1 = EGO, 2 = ENVY, release time]
const COLT = [[3.42, 'W1', 3.05], [4.45, 2, 4.1], [4.85, 2, 4.15], [5.45, 1, 5.05], [5.8, 1, 5.1], [8.3, 'W2', 7.5], [8.6, 2, 8.2], [9.0, 1, 8.6],
  [19.2, 'W3', 18.6], [19.4, 'W3', 18.65], [19.6, 'W3', 18.7], [19.8, 'W4', 19.1], [20.0, 'W4', 19.15], [20.2, 1, 19.8]];
const STN = [], COL = [];
{ let y = PF;
  COLT.forEach(([tL, src, tR], k) => { const h = 44 + 10 * hash(k * 1.7 + 0.3), w = 100 + 26 * hash(k * 2.9 + 1.1), S = { id: 'C' + k, k, cx: COLX + (hash(k * 4.3) - 0.5) * 14, w, by: y, h, by_: src, tR, tL, seed: 300 + k * 7, spin: (hash(k * 5.5) - 0.5) * 3, word: COLW[k] };
    y -= h; COL.push(S); STN.push(S); });
  // the opening hail: one glances off his shoulder and drops behind him, the rest scatter in depth
  [[330, 0.0, 'LOSER', 240], [700, 0.08, 'FAIL', 0], [790, 0.16, 'JOKE', 0], [470, 0.22, 'WEAK', 330], [640, 0.05, 'NOBODY', 430]].forEach(([x, tL, word, zr], k) => { const h = 40 + 10 * hash(k * 3.3), w = 96 + 20 * hash(k * 6.1);
    STN.push({ id: 'H' + k, cx: x, w, by: PF, h, by_: 'sky', tR: tL - 0.5, tL, seed: 500 + k * 11, spin: (hash(k * 2.2) - 0.5) * 4, word, hail: true, zr }); });
  STN.push({ id: 'Z', cx: COLX + 72, w: 100, by: COL[12].by - COL[12].h - 62, h: 46, by_: 2, tR: 19.72, tL: 20.05, seed: 611, spin: 2, word: 'GIVE UP', deflect: true });
}
function stonePoly(S) { // a real rock: irregular outline, chipped corners, facets of different sizes; flat enough underneath and on top to stack
  const r = rng(S.seed), N = 12, a = S.w / 2, b = S.h / 2, cy = S.by - b, T = S.by - S.h, p = [];
  for (let k = 0; k < N; k++) {
    const an = (k + (r() - 0.5) * 0.5) / N * 2 * Math.PI, c = Math.cos(an), s = Math.sin(an);
    const rad = 0.86 + 0.16 * r() - (r() < 0.22 ? 0.13 : 0); // some vertices knocked in: chips
    let x = S.cx + Math.sign(c) * Math.pow(Math.abs(c), 0.72) * a * rad, y = cy + Math.sign(s) * Math.pow(Math.abs(s), 0.72) * b * rad;
    if (y > S.by - 4) y = S.by; if (y < T + 5) y = T + (r() - 0.5) * 2.5;
    p.push([x, y]);
  }
  return p;
}
for (const S of STN) { S.poly = stonePoly(S); S.M3 = extrude(S.poly, [0, 16, 38, 60, 78], S.seed, 5, null, 12); S.c = [S.cx, S.by - S.h / 2]; S.top = S.by - S.h;
  S.ph = [[S.word], S.word]; S.fs = Math.min(S.h * 0.42, S.w * 1.75 / Math.max(4, S.word.length)); }
const STONE = Object.fromEntries(STN.map((S) => [S.id, S]));
const GV = 2600;
function colTop(t) { let y = PF; for (const S of COL) if (t >= S.tL) y = Math.min(y, S.top); return y; }
function colTopS(t) { let y = PF, py = PF, tl = -9; for (const S of COL) if (t >= S.tL && S.top < y) { py = y; y = S.top; tl = S.tL; } return lerp(py, y, sine(ramp(t, tl, tl + 0.12))); }

// ------------------------------------------------------------------ the giant words: dripping red letters that fall into the pit and shatter
const WORDS = [
  { id: 'W1', lines: ['WORTHLESS'], size: 100, t0: 2.0, tL: 2.5, tB: 3.0, path: [[2.0, [610, RIM - 150]], [2.5, [610, PF - 54]]], ang: [[2.0, 0.12], [2.5, 0]], push: [520, -200] },
  { id: 'W2', lines: ["YOU CAN'T"], size: 96, t0: 6.0, tL: 7.45, tB: 7.45, path: [[6.0, [360, 640]], [6.6, [420, 1000]], [7.17, [COLX, COL[4].top - 52]], [7.45, [628, COL[4].top - 84]]], ang: [[6.0, -0.35], [7.17, 0.0], [7.45, 0.18]], neon: true, push: [-260, -150] },
  { id: 'W3', lines: ['NO ONE', 'BELIEVES', 'IN YOU.'], size: 62, by: 1, tR: 13.0, t0: 12.55, tL: 14.0, tB: 18.5, path: [[13.0, null], [14.0, [(COLX + 48 + SR) / 2, COL[7].top - 128]]], ang: [[13.0, 0.2], [14.0, -0.12]], push: [300, -350] },
  { id: 'W4', lines: ['STAY', 'DOWN.'], size: 72, by: 1, tR: 18.0, t0: 17.55, tL: 19.0, tB: 19.0, path: [[18.0, null], [19.0, [COLX - 92, COL[7].top - 150]]], ang: [[18.0, 0.1], [19.0, -0.25]], push: [-420, -260] },
];
const WORD = Object.fromEntries(WORDS.map((W) => [W.id, W]));
function wordHeld(W, t) { const R = egoPose(t).R; return [(R.hand[0][0] + R.hand[1][0]) / 2, (R.hand[0][1] + R.hand[1][1]) / 2 - W.size * W.lines.length * 0.48 - 6]; }
function wordState(W, t) {
  if (t < W.t0) return null;
  if (W.tR && t < W.tR) return { mode: 'held', c: wordHeld(W, t), ang: 0.05 * Math.sin(t * 9) };
  const keys = W.path.map(([k, p]) => [k, p || wordHeld(W, W.tR)]);
  if (t < W.tL) { const u = ramp(t, keys[0][0], W.tL), lin = kfp(keys, t), a = keys[0][1], b = keys[keys.length - 1][1]; // falls with gravity: eased toward the end
    const c = keys.length > 2 ? lin : [lerp(a[0], b[0], u), lerp(a[1], b[1], u * u) - (W.tR ? 220 * u * (1 - u) : 0)];
    return { mode: 'fall', c, ang: kfs(W.ang, t) }; }
  const end = keys[keys.length - 1][1];
  return { mode: t < W.tB ? 'rest' : 'broken', c: end, ang: kfs(W.ang, W.tL), b: t - W.tB };
}
const wordAt = (id, t) => { const s = wordState(WORD[id], t); return s ? s.c : WORD[id].path[WORD[id].path.length - 1][1]; };

// ------------------------------------------------------------------ characters
const CH_H = mkChar({ shW: 28, hipW: 16, Lt: 62, Lu: 33, Lf: 31, Lth: 55, Lsh: 53, stance: 30, grip: 50, R: 13, thighW: 7, armW: 6, foreW: 5, calfW: 5.5, fist: 4.6, lean0: 0, leanD: 0.44 });
const CH_V = mkChar({ shW: 28, hipW: 16, Lt: 64, Lu: 34, Lf: 32, Lth: 56, Lsh: 54, stance: 28, grip: 50, R: 13.5, thighW: 7.5, armW: 6.5, foreW: 5.5, calfW: 6, fist: 5, lean0: 0.04, leanD: 0.46 });
const HERO = { i: 0, C: CH_H, x: 0, color: ICE }, EGO = { i: 1, C: CH_V, x: 0, color: EGO_C }, ENVY = { i: 2, C: CH_V, x: 0, color: ENVY_C };
const HS = 1.0, pelH = (d) => lerp(CH_H.hipY0, CH_H.hipYpar, d) * HS;
const rotV = (d, a) => { const c = Math.cos(a), s = Math.sin(a); return [c * d[0] + s * d[1], -s * d[0] + c * d[1]]; };
function solveBody(L, P, key, at) {
  P.x = 0; P.yo = 0;
  const R1 = rig(L, L.C, P), a = R1[key], dx = at[0] - a[0], dy = at[1] - a[1];
  P.x += dx; P.yo += dy;
  return { P, rot: P.rot || 0, sh: R1.sh.map((p) => [p[0] + dx, p[1] + dy]), pv: [R1.pel[0] + dx, R1.pel[1] + dy] };
}
function setFeet(B, P, F, lat = 7) {
  const s = P.s, dir = Math.sin(P.yaw) >= 0 ? 1 : -1;
  P.feet = F.map((f, i) => { const d = rotV([f[0] - B.pv[0], f[1] - B.pv[1]], B.rot), p0 = [B.pv[0] + d[0], B.pv[1] + d[1]]; return [(i ? 1 : -1) * lat, (FLOOR + P.yo - p0[1]) / s, (p0[0] - P.x) / s * dir]; });
}
const clampArm = (v, lo = 37) => { const l = vlen(v); return l < lo ? vmul(v, lo / l) : v; };
function handVec(B, i, T) { const s = B.P.s, dir = Math.sin(B.P.yaw) >= 0 ? 1 : -1, d = rotV([T[0] - B.sh[i][0], T[1] - B.sh[i][1]], B.rot); return clampArm([(i ? 1 : -1) * 3, -d[1] / s, d[0] / s * dir]); }
const AV = { // arm vectors [lat, up, fwd] (lat sign per hand)
  back: [5, -46, -30], down: [5, -58, 10], upf: [5, 34, 42], fwd: [5, -8, 52], up: [6, 56, 8], low: [5, -40, 40],
};
const av = (k, i) => { const v = AV[k]; return [(i ? 1 : -1) * v[0], v[1], v[2]]; };
const hang = (i) => hangOff(CH_H, i ? 1 : -1);

// --- hero pose specs: {at: pelvis world, yaw, d, lean, hp, feet: world ankles [front, back], hands: [spec, spec]}
const AK = 4.3; // ankle height over the surface
function standSpec(x, g, yaw, o = {}) {
  const d = o.d === undefined ? 0.12 : o.d, sy = Math.sin(yaw), c = Math.abs(sy), fd = sy >= 0 ? 1 : -1;
  const fa = o.fa === undefined ? 13 : o.fa, fb = o.fb === undefined ? 9 : o.fb;
  return Object.assign({ yaw, d, at: [x - sy * 34 * d * HS * 0.5 + (o.px || 0), g - pelH(d) + (o.bob || 0)], feet: [[x + fd * fa * c, g - AK], [x - fd * fb * c, g - AK]], hands: ['hang', 'hang'] }, o, { d });
}
const SIDEF = (f) => f * SIDE;
// leap: crouch at A, takeoff, ballistic pelvis, tuck, reach, land and absorb at B
function leapSpec(t, L) {
  const { A, B, f } = L, yaw = SIDEF(f), dC = 0.55;
  if (t < L.tt) {
    const e = sine(ramp(t, L.tc, L.tt));
    const sp = standSpec(A[0], A[1], yaw, { d: lerp(L.d0 || 0.12, dC, e), lean: 0.2 * e, hp: lerp(L.hp0 || -0.2, -0.35, e), eyes: 'angry', mouth: 0.15 });
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(arcLerp(L.h0 ? L.h0(i) : hang(i), av('down', i), Math.min(1, e * 1.6)), av('back', i), sine(ramp(e, 0.35, 1))) }));
    return sp;
  }
  if (t < L.tl) {
    const u = (t - L.tt) / (L.tl - L.tt), p0 = [A[0] - f * 34 * dC * HS * 0.5, A[1] - pelH(dC)], p1 = [B[0] - f * 34 * dC * HS * 0.5, B[1] - pelH(dC)];
    const h = L.apex + Math.max(0, p0[1] - p1[1]) * 0.5;
    const at = [lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) - 4 * h * u * (1 - u)];
    const dy = kfs([[0, pelH(dC) - AK], [0.12, 86 * HS / 0.85], [0.5, 46 * HS / 0.85], [0.85, 74 * HS / 0.85], [1, pelH(dC) - AK]], u);
    const fo = kfs([[0, 13], [0.15, 4], [0.5, 16], [0.85, 16], [1, 13]], u), bo = kfs([[0, -9], [0.15, -24], [0.5, -2], [0.85, -8], [1, -9]], u);
    const ff = [at[0] + f * 34 * dC * HS * 0.5, at[1]];
    const sp = { yaw, d: kfs([[0, dC], [0.15, 0.1], [0.5, 0.45], [1, dC]], u), lean: kfs([[0, 0.2], [0.2, 0.0], [0.6, 0.15], [1, 0.2]], u), at, hp: -0.3, eyes: 'angry', mouth: 0.3,
      feet: [[ff[0] + f * fo, at[1] + dy], [ff[0] + f * bo, at[1] + dy]] };
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(arcLerp(av('back', i), av('down', i), sine(ramp(u, 0, 0.12))), arcLerp(av('upf', i), av('fwd', i), sine(ramp(u, 0.45, 1))), sine(ramp(u, 0.06, 0.3))) }));
    return sp;
  }
  const e = sine(ramp(t, L.tl, L.te)), k = Math.sin(Math.PI * Math.min(1, ramp(t, L.tl, L.te) * 1.4));
  const sp = standSpec(B[0], B[1], yaw, { d: lerp(dC, L.d1 || 0.15, e) + 0.12 * k, lean: lerp(0.2, 0.05, e) + 0.08 * k, hp: lerp(-0.3, L.hp1 === undefined ? -0.2 : L.hp1, e), eyes: 'angry', mouth: 0.2 });
  sp.hands = [0, 1].map((i) => ({ v: arcLerp(av('fwd', i), L.h1 ? L.h1(i) : hang(i), e) }));
  return sp;
}
function turnSpec(t, t0, t1, x, g, f0, f1, o = {}) {
  const e = sine(ramp(t, t0, t1)), yaw = lerp(SIDEF(f0), SIDEF(f1), e);
  return standSpec(x, g, yaw, Object.assign({ d: 0.18, hp: -0.25, eyes: 'angry' }, o));
}
function stepTrack(tr, t, lift = 9) {
  let p = tr[0][2];
  for (let k = 1; k < tr.length; k++) { const [a, b, q] = tr[k]; if (t <= a) break; const u = ramp(t, a, b), e = sine(u); if (u < 1) return [lerp(p[0], q[0], e), lerp(p[1], q[1], e) - lift * Math.sin(Math.PI * u)]; p = q; }
  return p.slice();
}
function walkSpec(t, t0, t1, x0, x1, g, f, o = {}) {
  const D = x1 - x0, m = Math.max(1, Math.ceil(Math.abs(D) / 70)), h = (t1 - t0) / (2 * m), u = ramp(t, t0, t1);
  const x = lerp(x0, x1, u * 0.85 + sine(u) * 0.15);
  const tr0 = [[0, 0, [x0 + f * 13, g - AK]]], tr1 = [[0, 0, [x0 - f * 9, g - AK]]];
  for (let k = 0; k < m; k++) { tr1.push([t0 + 2 * k * h, t0 + (2 * k + 1) * h, [x0 - f * 9 + D * (k + 1) / m, g - AK]]); tr0.push([t0 + (2 * k + 1) * h, t0 + (2 * k + 2) * h, [x0 + f * 13 + D * (k + 1) / m, g - AK]]); }
  const sp = standSpec(x, g, SIDEF(f), Object.assign({ d: 0.16, hp: -0.15, eyes: 'angry', mouth: 0.12 }, o));
  sp.feet = [stepTrack(tr0, t), stepTrack(tr1, t)];
  const sw = Math.sin(Math.PI * 2 * m * u);
  sp.hands = [0, 1].map((i) => ({ v: vadd(hang(i), [0, 2 * Math.abs(sw), (i ? 1 : -1) * 10 * sw]) }));
  sp.at[1] += 2 * Math.abs(Math.sin(Math.PI * 2 * m * u));
  return sp;
}
const breathK = (t, f = 0.9) => 0.5 + 0.5 * Math.sin(t * 2 * Math.PI * f);
const tremble = (t, a) => [a * noise(t * 23), a * noise(t * 21 + 40)];
const X0 = 290, C7 = COL[7], TOP7 = C7.top, TOPN = COL[COL.length - 1].top;
const GRIP = [[C7.cx + C7.w / 2 - 22, TOP7 + 1], [C7.cx + C7.w / 2 - 12, TOP7 + 1]];
const PIN_A = [COLX + 46, TOP7 - AK], PUSH = [[COLX + 50, TOP7 - 46], [COLX + 54, TOP7 - 60]];
const hopL = (S, prev) => ({ tc: S.tL - 0.16, tt: S.tL - 0.09, tl: S.tL + 0.04, te: S.tL + 0.2, A: [COLX, prev], B: [COLX, S.top], f: 1, apex: 26, d0: 0.15, hp1: -0.45 });
function columnSpec(t, o = {}) { // standing on the column top (rides it up as stones arrive)
  for (const k of [1, 2, 3, 4, 5, 6, 7]) { const S = COL[k]; if (t >= S.tL - 0.16 && t < S.tL + 0.2) return leapSpec(t, hopL(S, COL[k - 1].top)); }
  const g = colTop(t), fl = Math.max(...[4.1, 5.05, 8.2, 8.6].map((q) => win(t, q, q + 0.25, 0.06)));
  return standSpec(COLX, g, SIDEF(1), Object.assign({ d: 0.15 + 0.15 * fl, hp: -0.55 + 0.25 * Math.sin(t * 1.3), eyes: fl > 0.3 ? 'wide' : 'angry', sh: 1 + breathK(t) + 2 * fl, mouth: 0.12 }, o));
}
function heroSpec(t) {
  const br = breathK(t);
  if (t < 0.45) { const fl = win(t, 0.02, 0.4, 0.05); return standSpec(X0, PF, SIDEF(1), { d: 0.15 + 0.3 * fl, lean: -0.3 * fl, hp: 0.35 * fl - 0.2, roll: -0.1 * fl, eyes: 'wide', mouth: 0.5 * fl, sh: 3 * fl }); }
  if (t < 0.9) { const e = sine(ramp(t, 0.45, 0.62)); return standSpec(X0, PF, SIDEF(1), { d: lerp(0.3, 0.8, e), lean: lerp(-0.2, 0.5, e), hp: 0.3, eyes: 'angry', mouth: 0.4, sh: 2 + br, fa: lerp(13, 24, e), fb: lerp(9, 18, e) }); }
  if (t < 1.3) { const e = sine(ramp(t, 0.9, 1.3)); return standSpec(X0, PF, SIDEF(1), { d: lerp(0.8, 0.15, e), lean: lerp(0.5, 0.05, e), hp: lerp(0.3, -0.3, e), eyes: 'angry', mouth: 0.2, sh: 1 + br, fa: lerp(24, 13, e), fb: lerp(18, 9, e) }); }
  if (t < 2.75) { const fl = win(t, 2.45, 2.75, 0.06); return standSpec(X0, PF, SIDEF(1), { d: 0.15 + 0.25 * fl + 0.2 * ramp(t, 2.55, 2.75), lean: 0.3 * ramp(t, 2.55, 2.75), hp: kfs([[1.3, -0.3], [1.7, -0.8], [2.2, -0.7], [2.5, -0.2], [2.75, -0.1]], t), eyes: fl > 0.3 ? 'wide' : 'angry', sh: 1 + br + 3 * fl, mouth: 0.15 }); }
  if (t < 3.28) { const sp = walkSpec(t, 2.75, 3.28, X0, 520, PF, 1, { d: 0.3, lean: 0.5, hp: -0.1, mouth: 0.6 }); return sp; } // charge: through the word
  if (t < 3.6) return leapSpec(t, { tc: 3.28, tt: 3.32, tl: 3.46, te: 3.6, A: [520, PF], B: [COLX, COL[0].top], f: 1, apex: 30, d0: 0.3 });
  if (t < 6.82) return columnSpec(t);
  if (t < 7.6) return leapSpec(t, { tc: 6.82, tt: 6.93, tl: 7.42, te: 7.6, A: [COLX, COL[4].top], B: [COLX, COL[4].top], f: 1, apex: 125, d0: 0.15, hp0: -0.3 }); // over the word
  if (t < 9.06) return columnSpec(t);
  if (t < 11.5) { // the stone hits his hand: down low, clinging to the wet edge (the macro)
    const e = sine(ramp(t, 9.06, 9.35)), pull = t > 9.6 ? Math.max(0, Math.sin((t - 9.6) * 4.1)) * 0.6 : 0, tr = tremble(t, 0.5 * ramp(t, 9.5, 10.2));
    const sp = standSpec(COLX - 8, TOP7, SIDEF(1), { d: lerp(0.15, 0.82, e) - 0.06 * pull, lean: lerp(0, 0.75, e), hp: lerp(-0.2, -0.35, e), eyes: 'angry', mouth: 0.3 + 0.3 * pull, sh: 1 + 2 * pull + br, fa: lerp(13, 20, e), fb: lerp(9, 14, e) });
    sp.hands = [0, 1].map((i) => (e < 1 ? { v: arcLerp(hang(i), handVec(solveBodyQuick(sp), i, GRIP[i]), e) } : { w: [GRIP[i][0] + tr[0] * 0.2, GRIP[i][1]] }));
    sp.at[0] += tr[0]; sp.at[1] += tr[1]; return sp;
  }
  if (t < 12.0) { const e = sine(ramp(t, 11.5, 12.0)); const sp = standSpec(COLX - 8, TOP7, SIDEF(1), { d: lerp(0.82, 0.15, e), lean: lerp(0.75, 0.05, e), hp: -0.3, eyes: 'angry', mouth: 0.3, sh: 2, fa: lerp(20, 13, e), fb: lerp(14, 9, e) });
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(handVec(solveBodyQuick(sp), i, GRIP[i]), hang(i), e) })); return sp; }
  if (t < 14.0) { const fl = win(t, 13.6, 14.1, 0.06); return standSpec(COLX, TOP7, SIDEF(1), { d: 0.15 + 0.2 * fl, hp: kfs([[12.0, -0.4], [12.6, -0.8], [13.5, -0.7], [14.0, -0.6]], t), eyes: fl > 0.3 ? 'wide' : 'angry', mouth: 0.1 + 0.3 * fl, sh: 1 + br + 3 * fl }); }
  const sit0 = [COLX - 24, TOP7 - 12];
  if (t < 18.45) { // pinned: the word crushes his shin; hands on its letters, straining to lift it
    const c = sine(ramp(t, 14.0, 14.25)), tr = tremble(t, 0.9 * ramp(t, 14.6, 15.0)), eff = Math.max(0, Math.sin((t - 14.6) * 3.3)) * ramp(t, 14.6, 15.0);
    const at = [lerp(COLX - 34 * 0.15 * HS * 0.5, sit0[0], c) - 3 * eff, lerp(TOP7 - pelH(0.15), sit0[1], c) + tr[1] * 0.3];
    const sp = { yaw: SIDE, at, d: lerp(0.15, 0.5, c), lean: -0.35 * Math.sin(Math.PI * Math.min(1, c * 1.2)) + 0.5 * sine(ramp(t, 14.2, 14.6)) - 0.1 * eff,
      hp: kfs([[14.0, -0.4], [14.2, 0.3], [14.6, 0.2], [15.4, -0.2], [16.0, 0.25], [17.0, 0.1], [17.8, 0.25], [18.45, 0.1]], t), eyes: t < 14.6 ? 'scream' : 'angry', mouth: t < 14.6 ? 0.9 : 0.35 + 0.4 * eff, sh: 2 + 2 * eff + 1.4 * br };
    sp.feet = [kfp([[14.0, [COLX + 13, TOP7 - AK]], [14.1, PIN_A]], t), kfp([[14.0, [COLX - 9, TOP7 - AK]], [14.25, [COLX + 2, TOP7 - AK]]], t)];
    sp.hands = [0, 1].map((i) => (t < 14.6 ? { v: arcLerp(hang(i), av('fwd', i), c) } : { w: [PUSH[i][0] + tr[0], PUSH[i][1] + tr[1] - 1.5 * eff] }));
    return sp;
  }
  if (t < 19.12) { // THE BREAK: up in one move, turns on the falling STAY DOWN and smashes it with a fist
    const e = sine(ramp(t, 18.45, 18.7)), y = lerp(SIDE, SIDEF(-1), sine(ramp(t, 18.62, 18.78))), wind = sine(ramp(t, 18.78, 18.92)), hit = sine(ramp(t, 18.92, 19.0)) * (1 - sine(ramp(t, 19.02, 19.12)));
    const sp = standSpec(lerp(sit0[0] + 10, COLX, e), TOP7, y, { d: lerp(0.5, 0.25, e), lean: lerp(0.3, 0.2, e) + 0.3 * hit, hp: lerp(0.1, -0.5, e), eyes: 'angry', mouth: 0.8, sh: 4 });
    const B = solveBodyQuick(sp), tgt = vadd(wordAt('W4', 19.0), [34, 56]);
    sp.hands = [handVec(B, 0, tgt), av('back', 1)].map((v, i) => ({ v: i === 0 ? arcLerp(arcLerp(av('fwd', 0), av('back', 0), wind), v, hit) : arcLerp(hang(1), v, e) }));
    return sp;
  }
  if (t < 20.25) { // up the column as the stones slam in under him, swatting the last one away
    const g = colTopS(t), gb = colTopS(t - 0.1), y = lerp(SIDEF(-1), SIDE, sine(ramp(t, 19.12, 19.3))), sw = Math.sin(Math.PI * ramp(t, 19.95, 20.15));
    const sp = standSpec(COLX, g, y, { d: 0.3 + 0.15 * Math.abs(Math.sin(t * 16)), lean: 0.35, hp: -0.4, eyes: 'angry', mouth: 0.6, sh: 3 });
    sp.feet = [[COLX + 13, g - AK], [COLX - 9, gb - AK - 6 * Math.abs(Math.sin(t * 16))]];
    sp.hands = [0, 1].map((i) => ({ v: i === 0 ? arcLerp(av('low', 0), av('upf', 0), sw) : av('low', 1) }));
    return sp;
  }
  if (t < 20.5) { const e = sine(ramp(t, 20.25, 20.5)); const sp = { yaw: SIDE, at: [COLX + 8 * e, TOPN - lerp(pelH(0.3), 44, e)], d: lerp(0.3, 0.6, e), lean: lerp(0.35, 0.15, e), hp: -0.5, eyes: 'angry', mouth: 0.5, sh: 3 };
    sp.feet = [[COLX + lerp(13, 30, e), TOPN - AK], [COLX - lerp(9, 30, e), TOPN - AK]]; sp.hands = [0, 1].map((i) => ({ v: av('low', i) })); return sp; }
  if (t < 21.0) { // on one knee on top, breathing, staring at the rim
    const b2 = breathK(t, 1.3), tr = tremble(t, 0.6), g = sine(ramp(t, 20.9, 21.0));
    const sp = { yaw: SIDE, at: [COLX + 8 + tr[0] * 0.4 + 3 * g, TOPN - 44 + 6 * g], d: 0.6 + 0.05 * g, lean: 0.15 + 0.06 * b2 + 0.35 * g, hp: -0.4, eyes: 'angry', mouth: 0.4 + 0.25 * b2, sh: 2 + 4 * b2, roll: 0.02 * noise(t * 15) };
    sp.feet = [[COLX + 30, TOPN - AK], [COLX - 30, TOPN - AK]];
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(i ? [9, -42, 30] : [-9, -48, 18], av('back', i), g) }));
    return sp;
  }
  const K = HS / 0.85, pL = [960, RIM - pelH(0.85)];
  if (t < T_LAND) { // the vault out of the pit
    const u = (t - 21.0) / (T_LAND - 21.0), p0 = [COLX + 11, TOPN - 38];
    const at = [lerp(p0[0], pL[0], u), lerp(p0[1], pL[1], u) - 4 * 170 * u * (1 - u)];
    const dy = kfs([[0, 44 * K], [0.1, 86 * K], [0.45, 42 * K], [0.85, 70 * K], [1, pelH(0.85) - AK]], u);
    const sp = { yaw: SIDE, at, d: kfs([[0, 0.65], [0.12, 0.08], [0.5, 0.5], [1, 0.85]], u), lean: kfs([[0, 0.5], [0.2, -0.05], [0.6, 0.2], [1, 0.45]], u), hp: kfs([[0, -0.45], [0.4, -0.25], [1, 0.1]], u), eyes: 'angry', mouth: 0.45, sh: 2 };
    sp.feet = [[at[0] + kfs([[0, -32], [0.15, -14], [0.5, 18], [1, 20]], u) * K, at[1] + dy], [at[0] + kfs([[0, 40], [0.15, -30], [0.5, -6], [1, -18]], u) * K, at[1] + dy]];
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(arcLerp(av('back', i), av('upf', i), sine(ramp(u, 0, 0.25))), i ? [8, -30, -34] : av('low', i), sine(ramp(u, 0.6, 1))) }));
    return sp;
  }
  if (t < 22.5) { const k = Math.exp(-(t - T_LAND) * 10); const sp = { yaw: SIDE, at: [pL[0], pL[1] + 6 * k], d: 0.85, lean: 0.45 + 0.1 * k, hp: 0.05, eyes: 'angry', mouth: 0.2, sh: 3 * k };
    sp.feet = [[982, RIM - AK], [942, RIM - AK]]; sp.hands = [{ w: [994, RIM - 3] }, { v: [8, -30, -34] }]; return sp; }
  if (t < 22.95) { const sp = turnSpec(t, 22.5, 22.95, 960, RIM, 1, -1, { d: lerp(0.75, 0.5, ramp(t, 22.5, 22.95)), hp: 0.1 }); sp.feet = [[960 + 20 * Math.sin(sp.yaw) * 0.9, RIM - AK], [960 - 14 * Math.sin(sp.yaw), RIM - AK]]; return sp; }
  if (t < 24.4) return standSpec(960, RIM, SIDEF(-1), { d: 0.5, lean: 0.12, hp: kfs([[22.95, 0.1], [23.3, 0.55], [24.4, 0.45]], t), eyes: 'angry', mouth: 0.1, sh: 1 + br, fa: 20, fb: 14 });
  { const e = sine(ramp(t, 24.4, 24.95)), y = lerp(SIDEF(-1), -0.95, sine(ramp(t, 24.5, 25.1)));
    return standSpec(960, RIM, y, { d: lerp(0.5, 0.04, e), lean: lerp(0.12, -0.06, e), hp: lerp(0.45, -0.12, e), eyes: 'angry', mouth: 0.06, sh: 1.2 * breathK(t, 0.55), fa: lerp(20, 12, e), fb: lerp(14, 11, e), bob: 0.6 * breathK(t, 0.55) }); }
}
function solveBodyQuick(sp) { // shoulders of a spec (for aiming hands), without the hands
  const P = basePose(HERO); P.bar = 'none'; P.s = HS; P.pivot = 'pel'; P.yaw = sp.yaw; P.d = sp.d || 0; P.lean = sp.lean || 0; P.rot = sp.rot || 0; P.shrug = sp.sh || 0;
  return solveBody(HERO, P, 'pel', sp.at);
}
const HC = new Map();
function heroPose(t) {
  const key = Math.round(t * 600); if (HC.has(key)) return HC.get(key); if (HC.size > 6000) HC.clear();
  const sp = heroSpec(t), P = basePose(HERO);
  P.bar = 'none'; P.handW = [1, 1]; P.kneeOut = 0.3; P.pivot = 'pel'; P.s = HS; P.yaw = sp.yaw;
  P.d = sp.d || 0; P.lean = sp.lean || 0; P.headPitch = sp.hp || 0; P.headYaw = sp.hy || 0; P.shrug = sp.sh || 0; P.roll = sp.roll || 0; P.rot = sp.rot || 0;
  P.eyes = sp.eyes || 'angry'; P.mouth = sp.mouth || 0.08; P.blink = blinkAt(t, 3.3, 0.4);
  const B = solveBody(HERO, P, 'pel', sp.at);
  setFeet(B, P, sp.feet, 7);
  P.handAlt = [0, 1].map((i) => { const h = sp.hands[i]; return h === 'hang' ? hang(i) : h.w ? handVec(B, i, h.w) : clampArm(h.v); });
  const R = rig(HERO, HERO.C, P);
  const grip = sp.hands.map((h) => !!(h && h.w));
  const out = { P, R, sp, grip };
  HC.set(key, out); return out;
}

// ------------------------------------------------------------------ EGO and ENVY on the rim
const RIMX = { 1: 195, 2: 880 }, RIMF = { 1: 1, 2: -1 }, RIMS = { 1: 1.12, 2: 1.05 }, XLAND = { 1: 300, 2: 790 }, TLAND = { 1: 23.85, 2: 23.95 };
const THROWS = { 1: [5.05, 8.6, 13.0, 18.0, 19.8], 2: [4.1, 8.2, 19.72] };
function laughMod(P, t, k, ph) {
  if (k <= 0) return;
  const sh = Math.abs(Math.sin(2 * Math.PI * 4.2 * t + ph));
  P.bob += 2.2 * sh * k; P.lean -= 0.22 * k * (0.55 + 0.45 * sh); P.headPitch -= 0.5 * k;
  P.mouth = Math.max(P.mouth, k * (0.45 + 0.55 * sh)); if (k > 0.5) P.eyes = 'laugh';
}
const vh = (i, v) => [(i ? 1 : -1) * v[0], v[1], v[2]];
const RC = new Map();
function rimPose(L, t) {
  const key = L.i * 1e7 + Math.round(t * 600); if (RC.has(key)) return RC.get(key); if (RC.size > 8000) RC.clear();
  const C = L.C, P = basePose(L), envy = L === ENVY, f = RIMF[L.i], x0 = RIMX[L.i];
  P.bar = 'none'; P.handW = [1, 1]; P.kneeOut = 0.35; P.pivot = 'feet'; P.yaw = SIDEF(f); P.s = RIMS[L.i];
  P.x = x0 + (envy ? 0.8 * Math.sin(t * 7) : 0); P.yo = RIM - FLOOR; P.feet = [[-8, 5, 9], [8, 5, -7]];
  P.handAlt = [hangOff(C, -1), hangOff(C, 1)];
  P.eyes = 'slit'; P.mouth = 0.08; P.headPitch = 0.5; P.lean = 0.24; P.blink = blinkAt(t, 3.1, envy ? 1.3 : 0.2);
  if (envy) { P.headRoll = 0.1; P.shrug = 1.2; }
  laughMod(P, t, win(t, 1.45, 2.1, 0.12) * (envy ? 0.85 : 1), envy ? 1.7 : 0.3);
  let held = null;
  for (const tR of THROWS[L.i]) { // reach back to a boulder, heave it overhead, hurl it down
    const tt = t - tR; if (tt < -0.78 || tt > 0.5) continue;
    const S = WORDS.find((W) => W.tR === tR && W.by === L.i) || STN.find((q) => q.by_ === L.i && Math.abs(q.tR - tR) < 0.08);
    const dn = sine(ramp(tt, -0.75, -0.5)) * (1 - sine(ramp(tt, -0.5, -0.32)));
    P.d = 0.55 * dn; P.lean = lerp(0.24, 0.45, dn);
    let v = [0, 1].map((i) => arcLerp(hangOff(C, i ? 1 : -1), vh(i, [6, -50, -28]), sine(ramp(tt, -0.75, -0.52))));
    v = v.map((q, i) => arcLerp(q, vh(i, [7, 18, -46]), sine(ramp(tt, -0.5, -0.4))));
    v = v.map((q, i) => arcLerp(q, vh(i, [7, 60, -6]), sine(ramp(tt, -0.4, -0.28))));
    v = v.map((q, i) => arcLerp(q, vh(i, [7, 54, -20]), sine(ramp(tt, -0.28, -0.1))));
    v = v.map((q, i) => arcLerp(q, vh(i, [7, 18, 52]), sine(ramp(tt, -0.1, 0))));
    v = v.map((q, i) => arcLerp(q, vh(i, [7, -34, 42]), sine(ramp(tt, 0, 0.2))));
    v = v.map((q, i) => arcLerp(q, hangOff(C, i ? 1 : -1), sine(ramp(tt, 0.2, 0.5))));
    P.handAlt = v;
    P.lean += -0.42 * sine(ramp(tt, -0.4, -0.12)) * (1 - sine(ramp(tt, -0.1, 0))) + 0.32 * sine(ramp(tt, -0.1, 0)) * (1 - sine(ramp(tt, 0.1, 0.5)));
    P.headPitch = lerp(P.headPitch, -0.1, sine(ramp(tt, -0.45, -0.25)) * (1 - sine(ramp(tt, -0.1, 0.05))));
    P.eyes = 'angry'; P.mouth = Math.max(P.mouth, 0.35 * win(tt, -0.4, 0.15, 0.1));
    if (tt < 0 && tt > -0.45) held = S;
  }
  if (!envy && t > 16.0 && t < 17.3) { P.mouth = 0.18; P.eyes = 'slit'; P.headPitch = 0.6; }
  if (t > 19.1 && t < T_SHAT) { P.eyes = t > 20.95 ? 'wide' : 'angry'; P.mouth = t > 20.95 ? 0.3 : 0.06; }
  if (envy && t > 21.05 && t < T_FALL) { const r = sine(ramp(t, 21.1, 21.7)); P.lean = lerp(P.lean, -0.35, r); P.headPitch = lerp(P.headPitch, -0.3, r); P.handAlt = [0, 1].map((i) => arcLerp(P.handAlt[i], vh(i, [16, 40, 28]), r)); P.d = 0.25 * r; }
  if (!envy && t > 22.1 && t < T_FALL) { P.eyes = 'wide'; P.mouth = 0.4; }
  let rot = 0, zf = 0;
  if (t > T_FALL) { // the ledge breaks: free fall face-first into the pit, rotating flat, slams onto the floor in front of the pile
    const a = t - T_FALL, dur = TLAND[L.i] - T_FALL, u = sat(a / dur), b = a - dur, yl = PF - 10, g = 2 * (yl - RIM) / (dur * dur);
    const pre = P.handAlt.slice(); fallPose(P, C, a, dur, false, 1.45, 1); P.handAlt = [0, 1].map((i) => arcLerp(pre[i], P.handAlt[i], sine(ramp(a, 0, 0.2))));
    rot = f * Math.PI / 2 * Math.pow(u, 1.6);
    P.x = lerp(x0, XLAND[L.i], eout(u)); P.yo = Math.min(yl, RIM + 0.5 * g * Math.min(a, dur) ** 2) - FLOOR;
    if (b > 0) P.yo -= 6 * Math.exp(-b * 9) * Math.abs(Math.sin(b * 20));
    P.eyes = b > 0.25 ? 'dull' : 'scream'; P.mouth = b > 0.25 ? 0.25 : 0.85; P.feet = [[-6, 5, 0], [6, 5, 0]];
    zf = -110 * sine(ramp(a, 0, 0.8));
  }
  P.rot = rot;
  const out = { P, R: rig(L, C, P), held, zf };
  RC.set(key, out); return out;
}
const egoPose = (t) => rimPose(EGO, t), envyPose = (t) => rimPose(ENVY, t);

// ------------------------------------------------------------------ stone states: thrown / shaken loose -> flight -> rest
const holdH = () => 0;
const SCACHE = new Map();
function stoneSrc(S) {
  if (S.hail) return [S.cx + (hash(S.seed) - 0.5) * 200, RIM - 520];
  if (typeof S.by_ === 'string') { const W = WORD[S.by_], c = wordAt(S.by_, W.tB), j = S.k % 3; return [c[0] + (j - 1) * 70, c[1] - 10 - 20 * (j % 2)]; }
  const R = (S.by_ === 1 ? egoPose : envyPose)(S.tR).R; return [(R.hand[0][0] + R.hand[1][0]) / 2, (R.hand[0][1] + R.hand[1][1]) / 2 - 12];
}
function stoneState(S, t) {
  if (t < S.tR) { if ((S.by_ === 1 || S.by_ === 2) && !S.deflect && t >= S.tR - 0.45) { const R = (S.by_ === 1 ? egoPose : envyPose)(t).R; return { mode: 'held', c: [(R.hand[0][0] + R.hand[1][0]) / 2, (R.hand[0][1] + R.hand[1][1]) / 2 - S.h / 2 - 2], ang: 0, z: 0 }; } return null; }
  if (S.deflect && t >= S.tL) { const a = t - S.tL; if (a > 1.2) return null; return { mode: 'fly', c: [S.c[0] + 900 * a, S.c[1] - 700 * a + 0.5 * GV * a * a], ang: 9 * a, z: 0 }; }
  if (t >= S.tL) return { mode: 'rest', c: S.c, ang: 0, z: S.zr || 0 };
  let r = SCACHE.get(S.id); if (!r) { r = { c: stoneSrc(S) }; SCACHE.set(S.id, r); }
  const T = S.tL - S.tR, tt = t - S.tR, u = tt / T, vx = (S.c[0] - r.c[0]) / T, vy = (S.c[1] - r.c[1] - 0.5 * GV * T * T) / T;
  return { mode: 'fly', c: [r.c[0] + vx * tt, r.c[1] + vy * tt + 0.5 * GV * tt * tt], ang: S.spin * (1 - sine(u)), z: (S.zr || 0) * u };
}
function groundAt(x, t) { let g = PF; for (const S of STN) { if (t < S.tL || S.deflect || S.zr) continue; if (x > S.cx - S.w / 2 + 8 && x < S.cx + S.w / 2 - 8) g = Math.min(g, S.top); } return g; }
// ------------------------------------------------------------------ drawing: rock, stones
const FOGC = [13, 16, 22];
function rockFill(T, lf, wet = 0) {
  const a = T.amb * (1 - 0.3 * Math.min(1, lf)), li = lf * Math.pow(T.lit, 1.4);
  let r = 7 + 62 * a + 100 * li, g = 9 + 70 * a + 118 * li, b = 13 + 82 * a + 140 * li;
  if (T.up) { const w = 0.3 + 0.6 * lf; r += 16 * w; g += 21 * w; b += 28 * w; }
  const f = T.fog; r = lerp(r, FOGC[0] + 30 * lf, f); g = lerp(g, FOGC[1] + 36 * lf, f); b = lerp(b, FOGC[2] + 44 * lf, f);
  return `rgb(${clamp(r, 0, 255) | 0},${clamp(g, 0, 255) | 0},${clamp(b, 0, 255) | 0})`;
}
const stoneFill = (T, lf) => { const a = T.amb, li = lf * Math.pow(T.lit, 1.3); let r = 24 + 88 * a + 150 * li, g = 23 + 85 * a + 162 * li, b = 24 + 88 * a + 182 * li; if (T.up) { r += 20; g += 24; b += 30; }
  return `rgb(${clamp(r, 0, 255) | 0},${clamp(g, 0, 255) | 0},${clamp(b, 0, 255) | 0})`; };
function floorFill(T, lf) {
  const a = T.amb;
  let r = 17 + 58 * a + 26 * lf, g = 14 + 50 * a + 28 * lf, b = 13 + 44 * a + 32 * lf;
  const f = clamp((T.c[2] - 100) / 900, 0, 1) * 0.7; r = lerp(r, FOGC[0] + 50 * lf, f); g = lerp(g, FOGC[1] + 60 * lf, f); b = lerp(b, FOGC[2] + 70 * lf, f);
  return `rgb(${clamp(r, 0, 255) | 0},${clamp(g, 0, 255) | 0},${clamp(b, 0, 255) | 0})`;
}
// collect visible triangles (optionally moved: rotate about pv by ang, then shift by dx, dy, dz)
function visTris(list, fill, lf, xf, out) {
  const E = [V3.ex, V3.ey, -V3.D];
  for (const T of list) {
    let v = T.v, n = T.n;
    if (xf) { const c = Math.cos(xf.ang), s = Math.sin(xf.ang), m = (p) => { const x = p[0] - xf.pv[0], y = p[1] - xf.pv[1]; return [xf.pv[0] + x * c - y * s + xf.dx, xf.pv[1] + x * s + y * c + xf.dy, p[2] + xf.dz]; };
      v = v.map(m); n = [n[0] * c - n[1] * s, n[0] * s + n[1] * c, n[2]]; }
    const p = v[0]; if ((E[0] - p[0]) * n[0] + (E[1] - p[1]) * n[1] + (E[2] - p[2]) * n[2] <= 0) continue;
    const cc = [(v[0][0] + v[1][0] + v[2][0]) / 3, (v[0][1] + v[1][1] + v[2][1]) / 3, (v[0][2] + v[1][2] + v[2][2]) / 3];
    const T2 = xf ? { amb: T.amb, lit: Math.max(0, vdot(n, LL)), fog: T.fog, up: n[1] < -0.7, c: cc } : T;
    out.push({ v, T: T2, fill, dd: (cc[0] - E[0]) ** 2 + (cc[1] - E[1]) ** 2 + (cc[2] - E[2]) ** 2 });
  }
}
function paintTris(arr, lf) {
  arr.sort((a, b) => b.dd - a.dd);
  for (const q of arr) {
    const a = P3(q.v[0]), b = P3(q.v[1]), c = P3(q.v[2]), cx = (a[0] + b[0] + c[0]) / 3, cy = (a[1] + b[1] + c[1]) / 3, k = 1.035;
    ctx.fillStyle = q.fill(q.T, lf); ctx.beginPath();
    ctx.moveTo(cx + (a[0] - cx) * k, cy + (a[1] - cy) * k); ctx.lineTo(cx + (b[0] - cx) * k, cy + (b[1] - cy) * k); ctx.lineTo(cx + (c[0] - cx) * k, cy + (c[1] - cy) * k); ctx.closePath(); ctx.fill();
  }
}
function drawCap(S, lf, opt = {}) { // the front face (z0) of an extruded solid; opt: {xf, extra, base, rimA}
  ctx.save(); planeAt(S.z0 + (opt.xf ? opt.xf.dz : 0));
  if (opt.xf) { ctx.translate(opt.xf.pv[0] + opt.xf.dx, opt.xf.pv[1] + opt.xf.dy); ctx.rotate(opt.xf.ang); ctx.translate(-opt.xf.pv[0], -opt.xf.pv[1]); }
  ctx.save(); ctx.clip(S.cap.clip);
  const bs = opt.base || [20, 23, 29];
  ctx.fillStyle = `rgb(${bs[0]},${bs[1]},${bs[2]})`; ctx.fill(S.cap.clip);
  const st = opt.stone ? 1.25 : 1;
  for (let am = 0; am < NBK; am++) for (let li = 0; li < NBK; li++) {
    const A = (0.07 + 0.045 * am) * (1 - 0.3 * Math.min(1, lf)) * st, L = lf * (0.04 + 0.16 * li / (NBK - 1));
    ctx.fillStyle = `rgb(${clamp(bs[0] - 6 + 110 * A + 200 * L, 0, 255) | 0},${clamp(bs[1] - 6 + 116 * A + 222 * L, 0, 255) | 0},${clamp(bs[2] - 7 + 128 * A + 250 * L, 0, 255) | 0})`; ctx.fill(S.cap.bk[am * NBK + li]);
  }
  if (opt.shade) opt.shade();
  if (opt.extra) opt.extra();
  ctx.restore();
  ctx.lineJoin = 'round'; ctx.strokeStyle = `rgba(205,228,255,${(opt.rimA || 0.14) + 0.75 * Math.min(1, lf)})`; ctx.lineWidth = 1.4 / ZOOM + 0.4; if (lf > 0.3) glow('#CFE8FF', 10, 0.8 * Math.min(1, lf));
  ctx.beginPath(); S.poly.forEach((p, i) => { const nx = S.poly[(i + 1) % S.poly.length]; if (p[1] < PF - 2 || nx[1] < PF - 2) { if (opt.skipEdge && opt.skipEdge(p, nx)) return; ctx.moveTo(p[0], p[1]); ctx.lineTo(nx[0], nx[1]); } }); ctx.stroke(); noGlow();
  ctx.restore();
}
// rock-face extras: strata, wet runs (rain streaming down), a depth gradient
function wallExtra(poly, t, lf, seed, x0, x1) {
  return () => {
    const g = ctx.createLinearGradient(0, RIM, 0, PF); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.38)'); ctx.fillStyle = g; ctx.fillRect(x0, RIM - 10, x1 - x0, PF - RIM + 20);
    ctx.strokeStyle = 'rgba(0,0,0,0.42)'; ctx.lineWidth = 2; ctx.beginPath();
    for (let k = 0; k < 16; k++) { const y = RIM + 60 + k * 74 + 20 * hash(k + seed); ctx.moveTo(x0, y); for (let x = x0; x <= x1; x += 40) ctx.lineTo(x, y + 9 * noise(x * 0.02 + k * 3 + seed)); }
    ctx.stroke();
    ctx.strokeStyle = `rgba(160,185,215,${0.1 + 0.35 * Math.min(1, lf)})`; ctx.lineWidth = 1; ctx.beginPath();
    for (let k = 0; k < 16; k++) { const y = RIM + 58 + k * 74 + 20 * hash(k + seed); ctx.moveTo(x0, y); for (let x = x0; x <= x1; x += 40) ctx.lineTo(x, y + 9 * noise(x * 0.02 + k * 3 + seed)); }
    ctx.stroke();
    ctx.lineCap = 'round';
    for (let k = 0; k < 26; k++) { // wet runs: thin glossy rivulets with drops sliding down
      const x = x0 + (x1 - x0) * hash(k * 3.7 + seed), ya = RIM + 10 + 300 * hash(k * 1.3 + seed), yb = ya + 300 + 700 * hash(k * 2.9 + seed);
      ctx.strokeStyle = `rgba(150,180,215,${0.1 + 0.3 * Math.min(1, lf)})`; ctx.lineWidth = 1.1; ctx.beginPath(); ctx.moveTo(x, ya);
      for (let y = ya; y < Math.min(yb, PF); y += 30) ctx.lineTo(x + 3 * noise(y * 0.03 + k), y); ctx.stroke();
      for (let d = 0; d < 3; d++) { const u = ((t * (0.35 + 0.2 * hash(k + d)) + hash(k * 7 + d)) % 1), y = lerp(ya, Math.min(yb, PF), u);
        ctx.fillStyle = `rgba(200,225,255,${(0.35 + 0.5 * Math.min(1, lf)) * (1 - u * 0.5)})`; ctx.beginPath(); ctx.ellipse(x + 3 * noise(y * 0.03 + k), y, 1.2, 3.2, 0, 0, Math.PI * 2); ctx.fill(); }
    }
  };
}
function innerStreaks(t, lf) { // rain running down the inner shaft walls (in depth)
  ctx.save(); ctx.lineCap = 'round';
  for (const [x, sg, seed] of [[SL, 1, 3], [SR, -1, 7]]) for (let k = 0; k < 12; k++) {
    const z = 30 + 460 * hash(k * 4.1 + seed), ya = RIM + 20 + 200 * hash(k * 2.2 + seed), yb = Math.min(PF, ya + 500 + 600 * hash(k * 5.3 + seed));
    ctx.strokeStyle = `rgba(150,180,215,${(0.08 + 0.3 * Math.min(1, lf)) * (1 - z / 700)})`; ctx.lineWidth = 0.9; ctx.beginPath();
    for (let y = ya; y <= yb; y += 40) { const p = P3([x + sg * 2, y, z + 6 * noise(y * 0.02 + k)]); y === ya ? ctx.moveTo(p[0], p[1]) : ctx.lineTo(p[0], p[1]); } ctx.stroke();
    for (let d = 0; d < 2; d++) { const u = ((t * 0.5 + hash(k * 3 + d + seed)) % 1), p = P3([x + sg * 2, lerp(ya, yb, u), z]); ctx.fillStyle = `rgba(200,225,255,${0.3 + 0.5 * Math.min(1, lf)})`; ctx.beginPath(); ctx.ellipse(p[0], p[1], 1, 2.6, 0, 0, Math.PI * 2); ctx.fill(); }
  }
  ctx.restore();
}
function stoneXf(S, st) { return { pv: S.c, ang: st.ang, dx: st.c[0] - S.c[0], dy: st.c[1] - S.c[1], dz: st.z || 0 }; }
function capStone(S, st, lf) {
  const xf = st.mode === 'rest' ? null : stoneXf(S, st);
  drawCap(S.M3, lf, { xf, base: [30, 30, 32], stone: true, rimA: 0.3, extra: () => { // wet top edge gleam + a few cracks
    ctx.strokeStyle = 'rgba(0,0,0,0.5)'; ctx.lineWidth = 1.3; ctx.beginPath(); const r = rng(S.seed + 5);
    for (let k = 0; k < 3; k++) { let x = S.cx - S.w * 0.35 + S.w * 0.7 * r(), y = S.top + 10 + (S.h - 20) * r(); ctx.moveTo(x, y); for (let q = 0; q < 4; q++) { x += (r() - 0.5) * 22; y += 6 + 8 * r(); ctx.lineTo(x, y); } }
    ctx.stroke();
    const g = ctx.createLinearGradient(0, S.top, 0, S.top + 18); g.addColorStop(0, `rgba(190,215,245,${0.18 + 0.4 * Math.min(1, lf)})`); g.addColorStop(1, 'rgba(190,215,245,0)'); ctx.fillStyle = g; ctx.fillRect(S.cx - S.w, S.top - 4, S.w * 2, 24);
    const sh = ctx.createLinearGradient(0, S.top, 0, S.by); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.35)'); ctx.fillStyle = sh; ctx.fillRect(S.cx - S.w, S.top, S.w * 2, S.h + 4);
  } });
}

// ------------------------------------------------------------------ sky, far ridges, fog, puddles
const OFF = {};
function offCanvas(w, h, fn) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); fn(g, w, h); return c; }
function sprites() {
  if (OFF.cloudD) return;
  const blob = (col) => offCanvas(256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 8, 128, 128, 128); gr.addColorStop(0, col(1)); gr.addColorStop(0.55, col(0.55)); gr.addColorStop(1, col(0)); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
  OFF.cloudD = blob((a) => `rgba(14,18,26,${a})`); OFF.cloudL = blob((a) => `rgba(150,176,214,${a})`); OFF.fog = blob((a) => `rgba(120,138,160,${a})`);
}
const CLOUDS = Array.from({ length: 24 }, (_, c) => ({ x: hash(c * 3.1), y: hash(c * 5.7), w: 0.5 + 0.7 * hash(c * 2.3), h: 0.16 + 0.16 * hash(c * 7.1), sp: 8 + 12 * hash(c * 9.3) }));
function drawSky(v, t, cam, lf) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createLinearGradient(0, v.y, 0, v.y + v.h), b = Math.min(1, lf);
  g.addColorStop(0, `rgb(${8 + 40 * b | 0},${10 + 48 * b | 0},${16 + 60 * b | 0})`); g.addColorStop(0.6, `rgb(${18 + 50 * b | 0},${23 + 58 * b | 0},${33 + 70 * b | 0})`); g.addColorStop(1, `rgb(${24 + 40 * b | 0},${30 + 46 * b | 0},${40 + 56 * b | 0})`);
  ctx.fillStyle = g; ctx.fillRect(v.x, v.y, v.w, v.h);
  const ox = (V3.ex - cam.fx) * cam.z * 0.6, Wd = v.w + 700;
  for (const [n, C] of CLOUDS.entries()) {
    const x = v.x - 350 + ((C.x * Wd + t * C.sp - ox) % Wd + Wd) % Wd, y = v.y + v.h * (0.0 + 0.5 * C.y), w = v.w * C.w, h = v.h * C.h;
    ctx.globalAlpha = 0.85; ctx.drawImage(OFF.cloudD, x - w / 2, y - h / 2, w, h);
    const lit = lf * (0.35 + 0.65 * hash(n * 1.9 + Math.floor(t * 3)));
    if (lit > 0.02) { ctx.globalAlpha = Math.min(0.9, lit * 0.75); ctx.drawImage(OFF.cloudL, x - w * 0.4, y - h * 0.45, w * 0.8, h * 0.7); }
  }
  ctx.globalAlpha = 1;
  for (const B of BOLTS) { const a = t - B; if (a < 0 || a > 0.16) continue;
    const big = B === T_FINAL, x0 = v.x + v.w * (big ? 0.22 : 0.15 + 0.7 * hash(B * 3.3)) - ox * 0.3, al = (1 - a / 0.16) * (a < 0.05 || a > 0.08 ? 1 : 0.3);
    ctx.save(); ctx.strokeStyle = `rgba(238,248,255,${al})`; ctx.lineWidth = big ? 5 : 2.6; glow('#CFEFFF', big ? 40 : 22, 1); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); let x = x0, y = v.y; ctx.moveTo(x, y); const segs = big ? 14 : 10;
    for (let k = 0; k < segs; k++) { x += (hash(B * 7 + k) - 0.5) * (big ? 90 : 60); y += v.h * 0.03; ctx.lineTo(x, y); if (k === 3 || k === 8) { ctx.moveTo(x, y); ctx.lineTo(x + 70 * (hash(B + k) - 0.3), y + 70); ctx.lineTo(x + 110 * (hash(B + k) - 0.3), y + 120); ctx.moveTo(x, y); } }
    ctx.stroke(); noGlow(); ctx.restore(); }
  ctx.restore();
}
const RIDGES = [2200, 3200, 4600].map((Z, L) => { const pts = []; for (let x = -4000; x <= 5000; x += 80) { const h = (180 + 160 * L) * (0.5 + 0.5 * noise(x * 0.002 + L * 9)) + 90 * noise(x * 0.011 + L * 3); pts.push([x, RIM - Math.max(20, h)]); } return { Z, pts }; });
function drawFar(lf) {
  for (let L = 2; L >= 0; L--) { const R = RIDGES[L], c = [[22, 27, 35], [27, 33, 43], [33, 40, 52]][L], k = lf * (0.18 + 0.14 * L);
    ctx.fillStyle = `rgb(${c[0] + 150 * k | 0},${c[1] + 165 * k | 0},${c[2] + 185 * k | 0})`; ctx.beginPath();
    R.pts.forEach((p, i) => { const s = P3([p[0], p[1], R.Z]); i ? ctx.lineTo(s[0], s[1]) : ctx.moveTo(s[0], s[1]); });
    const e1 = P3([5000, RIM + 60, R.Z]), e0 = P3([-4000, RIM + 60, R.Z]); ctx.lineTo(e1[0], e1[1]); ctx.lineTo(e0[0], e0[1]); ctx.closePath(); ctx.fill(); }
}
function drawFog(list, t) { for (const [x, y, z, w, h, a, dr] of list) { const xx = x + ((t * dr) % 900 + 900) % 900 - 450, p = P3([xx, y, z]), k = kz(z); ctx.globalAlpha = a; ctx.drawImage(OFF.fog, p[0] - w * k / 2, p[1] - h * k / 2, w * k, h * k); } ctx.globalAlpha = 1; }
const FOG_BACK = [[540, PF - 40, 420, 900, 170, 0.16, 8], [380, PF - 300, 480, 800, 260, 0.08, -6], [700, PF - 700, 500, 900, 300, 0.07, 5], [540, RIM + 200, 500, 900, 260, 0.06, -4]];
const FOG_FRONT = [[300, PF - 80, -200, 760, 150, 0.1, 14], [800, PF - 40, -260, 700, 140, 0.09, -11], [540, 700, -120, 800, 220, 0.04, 9]];
const PUDDLES = [[300, -90, 60, 22], [800, -60, 70, 24], [560, -200, 90, 30], [140, -320, 110, 36], [960, -380, 120, 38], [400, 260, 60, 20], [700, 330, 50, 16]];
function drawPuddles3D(t, lf) {
  for (const [n, [x, z, rx, rz]] of PUDDLES.entries()) {
    ctx.beginPath(); for (let q = 0; q < 28; q++) { const a = q / 28 * 2 * Math.PI, j = 1 + 0.12 * noise(q * 0.9 + n * 7), p = P3([x + Math.cos(a) * rx * j, PF - 0.5, z + Math.sin(a) * rz * j]); q ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); } ctx.closePath();
    ctx.fillStyle = `rgba(${40 + 150 * lf | 0},${50 + 168 * lf | 0},${64 + 185 * lf | 0},0.72)`; ctx.fill();
    ctx.strokeStyle = `rgba(150,175,205,${0.18 + 0.4 * lf})`; ctx.lineWidth = 0.8; ctx.beginPath();
    for (let k = 0; k < 4; k++) { const u = ((t * 1.6 + hash(k * 3.3 + n)) % 1), cx = x + (hash(k * 5.1 + n + Math.floor(t * 1.6 + hash(k * 3.3 + n))) - 0.5) * rx, cz = z + (hash(k * 2.7 + n) - 0.5) * rz, r = 2 + 12 * u;
      for (let q = 0; q <= 16; q++) { const a = q / 16 * 2 * Math.PI, p = P3([cx + Math.cos(a) * r, PF - 0.6, cz + Math.sin(a) * r * 0.9]); q ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); } }
    ctx.stroke();
  }
}
function drawSplashes(t) { // rain hitting the floor and the stone tops
  const fr = Math.round(t * 60); ctx.save(); ctx.strokeStyle = 'rgba(190,210,235,0.4)'; ctx.lineWidth = 0.8; ctx.beginPath();
  for (let k = 0; k < 60; k++) {
    let x, y, z; if (k < 34) { x = SL + (SR - SL) * hash(k * 3.3 + fr * 0.71); z = -300 + 700 * hash(k * 5.9 + fr * 0.37); y = PF - 1; }
    else { const S = STN[(k + fr) % 6]; if (t < S.tL) continue; x = S.cx - S.w / 2 + 10 + (S.w - 20) * hash(k * 2.1 + fr * 0.53); z = 10 + 150 * hash(k * 1.7 + fr * 0.29); y = groundAt(x, t) - 1; if (Math.abs(y - S.top) > 2) continue; }
    const p = P3([x, y, z]), s = 3 * kz(z); ctx.moveTo(p[0] - s, p[1]); ctx.lineTo(p[0] - s * 0.3, p[1] - s * 1.2); ctx.moveTo(p[0] + s, p[1]); ctx.lineTo(p[0] + s * 0.3, p[1] - s * 1.2); }
  ctx.stroke(); ctx.restore();
}
function drawGodRay3D(t) { // a diffuse, scattered beam: broad blurred haze + a fan of soft uneven shafts, no hard edge
  const k = sine(ramp(t, T_FINAL + 0.05, T_FINAL + 0.9)); if (k <= 0.01) return;
  const H = heroPose(t).R, T = [H.head[0] + 4, RIM + 2, 20], S = [H.head[0] - 640, RIM - 1500, 700];
  const d = vsub(T, S), pp = vnorm(vcross(d, [0, 0, 1]));
  const quad = (off, wS, wT, a) => { const S2 = vadd(S, vmul(pp, off)), T2 = vadd(T, vmul(pp, off * 0.25));
    const q = [vadd(S2, vmul(pp, -wS)), vadd(S2, vmul(pp, wS)), vadd(T2, vmul(pp, wT)), vadd(T2, vmul(pp, -wT))].map(P3);
    const g = ctx.createLinearGradient(q[0][0], q[0][1], (q[2][0] + q[3][0]) / 2, (q[2][1] + q[3][1]) / 2);
    g.addColorStop(0, 'rgba(210,245,255,0)'); g.addColorStop(0.5, `rgba(190,235,255,${0.1 * k * a})`); g.addColorStop(1, `rgba(220,250,255,${0.22 * k * a})`);
    ctx.fillStyle = g; ctx.beginPath(); q.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); ctx.fill(); };
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  ctx.filter = `blur(${Math.round(46 / Math.max(0.8, ZOOM))}px)`; quad(0, 420, 190, 0.9); // the wide glow the shaft scatters into the rain
  ctx.filter = `blur(${Math.round(16 / Math.max(0.8, ZOOM))}px)`;
  for (let r = 0; r < 9; r++) { // uneven shafts through the gaps in the cloud, each breathing on its own
    const off = (hash(r * 3.7) - 0.5) * 460, w = 30 + 70 * hash(r * 1.9), fl = 0.55 + 0.45 * (0.5 + 0.5 * noise(t * 0.9 + r * 4.1));
    quad(off, w, w * 0.45, 0.7 * fl);
  }
  ctx.filter = 'none';
  for (let e = 0; e < 40; e++) { const u = (t * 0.05 + hash(e * 3.3)) % 1, p = P3(vadd(vadd(S, vmul(d, 0.35 + 0.6 * u)), vmul(pp, (hash(e * 5.1) - 0.5) * 380 * (1 - u * 0.6)))); ctx.fillStyle = `rgba(220,250,255,${0.45 * k * Math.sin(Math.PI * u)})`; ctx.beginPath(); ctx.arc(p[0], p[1], 1 + 1.2 * hash(e), 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}

// ------------------------------------------------------------------ the dark figures: charcoal fill, 2.5 px neon rim, glowing angled eyes
function drawDark(Q, col, opt = {}) {
  const P = Q.P, R = Q.R, C = R.C, s = R.s, rw = 2.5 / ZOOM, gl = opt.glow === undefined ? 1 : opt.glow;
  const far = R.hp[0][2] < R.hp[1][2] ? 0 : 1, near = 1 - far, farC = mixc(col, '#000000', 0.42);
  const legS = (i) => [[R.hp[i], R.kn[i], C.thighW * s], [R.kn[i], R.an[i], C.calfW * s], [R.an[i], R.toe[i], 4.2 * s]];
  const armS = (i) => [[R.sh[i], R.el[i], C.armW * s], [R.el[i], R.hand[i], C.foreW * s]];
  const grip = opt.grip || [false, false], fr = C.fist * s * 0.9;
  const group = (segs, c, fists) => {
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    glow(c, 9 * gl, 0.75); ctx.strokeStyle = rgba(c, 1); ctx.fillStyle = rgba(c, 1);
    for (const [p, q, w] of segs) { ctx.lineWidth = w + 2 * rw; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke(); }
    for (const h of fists) { ctx.beginPath(); ctx.arc(h[0], h[1], fr + rw, 0, Math.PI * 2); ctx.fill(); }
    noGlow(); ctx.strokeStyle = '#0B0B0E'; ctx.fillStyle = '#0B0B0E';
    for (const [p, q, w] of segs) { ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke(); }
    for (const h of fists) { ctx.beginPath(); ctx.arc(h[0], h[1], fr, 0, Math.PI * 2); ctx.fill(); }
  };
  if (opt.shadowY !== undefined) contactShadow((R.an[0][0] + R.an[1][0]) / 2, 50 * s, opt.shadowY, 0.9);
  group([...legS(far), ...armS(far)], farC, [R.hand[far]]);
  if (opt.leg0 && far === 0) opt.leg0(R);
  // neck + tapered torso
  group([[R.sc, R.neck, 7 * s]], col, []);
  torsoPoly(R, 3.4 * s, 1.6 * s, '#0B0B0E', '#0B0B0E');
  glow(col, 9 * gl, 0.75); ctx.lineWidth = 2 * rw; ctx.strokeStyle = rgba(col, 1); ctx.stroke(); noGlow(); ctx.fillStyle = '#0B0B0E'; ctx.fill();
  ctx.lineCap = 'round'; ctx.strokeStyle = '#0B0B0E'; ctx.lineWidth = 7 * s; ctx.beginPath(); ctx.moveTo(R.sc[0], R.sc[1]); ctx.lineTo(R.neck[0], R.neck[1]); ctx.stroke();
  group(legS(near), col, []);
  if (opt.leg0 && near === 0) opt.leg0(R);
  group(armS(near), col, grip[near] ? [] : [R.hand[near]]);
  if (grip[near]) { ctx.fillStyle = '#0B0B0E'; ctx.beginPath(); ctx.arc(R.hand[near][0], R.hand[near][1], fr, 0, Math.PI * 2); ctx.fill(); }
  if (opt.held) opt.held();
  for (const i of [far, near]) if (grip[i]) { // fingers hooked over the edge in front of the held stone
    const h = R.hand[i], c = i === near ? col : farC;
    ctx.save(); ctx.translate(h[0], h[1]); ctx.lineCap = 'round';
    glow(c, 6 * gl, 0.7); ctx.strokeStyle = rgba(c, 1); ctx.lineWidth = 3.2 * s + 2 * rw;
    ctx.beginPath(); ctx.moveTo(-fr * 0.9, -fr * 0.2); ctx.quadraticCurveTo(0, fr * 1.4, fr * 0.9, -fr * 0.2); ctx.stroke(); noGlow();
    ctx.strokeStyle = '#0B0B0E'; ctx.lineWidth = 3.2 * s; ctx.beginPath(); ctx.moveTo(-fr * 0.9, -fr * 0.2); ctx.quadraticCurveTo(0, fr * 1.4, fr * 0.9, -fr * 0.2); ctx.stroke();
    ctx.restore();
  }
  // head
  const r = C.R * s, h = R.head;
  glow(col, 14 * gl, 0.85); ctx.fillStyle = rgba(col, 1); ctx.beginPath(); ctx.arc(h[0], h[1], r + rw, 0, Math.PI * 2); ctx.fill(); noGlow();
  ctx.fillStyle = '#0B0B0E'; ctx.beginPath(); ctx.arc(h[0], h[1], r, 0, Math.PI * 2); ctx.fill();
  const ec = rgba(mixc(col, '#FFFFFF', P.eyes === 'dull' ? 0.05 : 0.5), P.eyes === 'dull' ? 0.7 : 1);
  glow(col, 8 * gl, 0.95); for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, ec, P.blink); noGlow();
  drawMouth(R, P.mouth, rgba(col, 0.9));
}
function drawCrown3D(R) {
  const r = R.C.R * R.s, h = R.head, u2 = R.S(vadd(R.headL, R.hu)); let ux = u2[0] - h[0], uy = u2[1] - h[1]; const L = Math.hypot(ux, uy) || 1; ux /= L; uy /= L;
  ctx.save(); ctx.translate(h[0] + ux * r * 0.78, h[1] + uy * r * 0.78); ctx.rotate(Math.atan2(ux, -uy));
  const w = r * 0.92, hh = r * 0.98, pts = [[-w, 0], [-w * 1.1, -hh], [-w * 0.46, -hh * 0.4], [0, -hh * 1.22], [w * 0.46, -hh * 0.4], [w * 1.1, -hh], [w, 0]];
  const path = () => { ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); };
  const g = ctx.createLinearGradient(-w, -hh, w * 0.8, 0); g.addColorStop(0, '#FFF7C8'); g.addColorStop(0.4, '#FFD430'); g.addColorStop(1, '#8E6200');
  glow(EGO_C, 18, 1); ctx.fillStyle = g; path(); ctx.fill(); noGlow();
  ctx.fillStyle = 'rgba(80,48,0,0.45)';
  for (const [a, b, c] of [[1, 2, 0], [3, 4, 2], [5, 6, 4]]) { ctx.beginPath(); ctx.moveTo(pts[a][0], pts[a][1]); ctx.lineTo(pts[b][0], pts[b][1]); ctx.lineTo((pts[a][0] + pts[c][0]) / 2 + w * 0.1, -hh * 0.18); ctx.closePath(); ctx.fill(); }
  ctx.strokeStyle = '#3E2A00'; ctx.lineWidth = 0.9; ctx.lineJoin = 'miter'; path(); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,246,190,0.95)'; ctx.lineWidth = 0.6; ctx.beginPath(); ctx.moveTo(pts[1][0] + 0.6, pts[1][1] + 0.8); ctx.lineTo(pts[2][0], pts[2][1] + 0.5); ctx.lineTo(pts[3][0] - 0.3, pts[3][1] + 0.9); ctx.stroke();
  ctx.fillStyle = '#FFF4B0'; for (const p of [pts[1], pts[3], pts[5]]) { ctx.beginPath(); ctx.arc(p[0], p[1], r * 0.08, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}
// ------------------------------------------------------------------ blood: only on his hands, his injured leg and the rock he touches
const BL_DK = '#7E0A12', BL = '#B3121B';
function handBlood(R, k) {
  if (k <= 0.01) return;
  for (let i = 0; i < 2; i++) { const h = R.hand[i], f = R.C.fist * R.s;
    ctx.fillStyle = rgba(BL_DK, 0.9 * k); ctx.beginPath(); ctx.ellipse(h[0] + f * 0.15, h[1] - f * 0.2, f * 0.66, f * 0.46, 0.4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rgba(BL, 0.8 * k); ctx.beginPath(); ctx.ellipse(h[0] - f * 0.2, h[1] + f * 0.15, f * 0.32, f * 0.22, 0, 0, Math.PI * 2); ctx.fill();
    const e = R.el[i]; ctx.strokeStyle = rgba(BL_DK, 0.75 * k); ctx.lineWidth = 1.4 * R.s; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(h[0], h[1]); ctx.lineTo(lerp(h[0], e[0], 0.3), lerp(h[1], e[1], 0.3)); ctx.stroke(); }
}
function legBlood(R, i, k) { // the crushed shin: torn trouser line, blood soaking down to the ankle
  if (k <= 0.01) return;
  const kn = R.kn[i], an = R.an[i], s = R.s;
  ctx.save(); ctx.lineCap = 'round';
  ctx.strokeStyle = rgba(BL_DK, 0.95 * k); ctx.lineWidth = R.C.calfW * s * 0.75; ctx.beginPath(); ctx.moveTo(lerp(kn[0], an[0], 0.35), lerp(kn[1], an[1], 0.35)); ctx.lineTo(an[0], an[1]); ctx.stroke();
  ctx.strokeStyle = rgba(BL, 0.85 * k); ctx.lineWidth = R.C.calfW * s * 0.32; ctx.beginPath(); ctx.moveTo(lerp(kn[0], an[0], 0.55), lerp(kn[1], an[1], 0.55)); ctx.lineTo(lerp(kn[0], an[0], 0.9), lerp(kn[1], an[1], 0.9)); ctx.stroke();
  ctx.fillStyle = rgba(BL, 0.9 * k); const m = [lerp(kn[0], an[0], 0.62), lerp(kn[1], an[1], 0.62)]; ctx.beginPath(); ctx.ellipse(m[0], m[1], 2.2 * s, 1.5 * s, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}
function rockBlood(S, x, y, k, run, t0, t) { // a smear on the stone edge he held, and runs down its face (clipped to the stone)
  if (k <= 0.01) return;
  ctx.save(); planeAt(0); ctx.clip(S.M3.cap.clip);
  ctx.fillStyle = rgba(BL_DK, 0.85 * k); ctx.beginPath(); ctx.ellipse(x, y + 3, 9 * k + 3, 4, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = rgba(BL, 0.7 * k); ctx.beginPath(); ctx.ellipse(x - 2, y + 2, 5 * k + 1.5, 2.2, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = rgba(BL_DK, 0.85 * k); ctx.lineCap = 'round';
  for (let q = 0; q < 3; q++) { const xx = x - 6 + q * 6 + 2 * hash(q + x), l = run * (0.4 + 0.6 * hash(q * 3 + x)) * sat((t - t0) / 1.4); ctx.lineWidth = 1.4 - 0.3 * q; ctx.beginPath(); ctx.moveTo(xx, y + 4); ctx.quadraticCurveTo(xx + 1.5, y + 4 + l * 0.6, xx - 0.5, y + 4 + l); ctx.stroke(); }
  ctx.restore();
}
function poolBlood(x, y, z, k) { // pooled on a stone top (a flat ellipse in depth)
  if (k <= 0.01) return;
  ctx.beginPath(); for (let q = 0; q < 24; q++) { const a = q / 24 * 2 * Math.PI, j = 1 + 0.18 * noise(q * 1.1), p = P3([x + Math.cos(a) * 22 * k * j, y - 0.5, z + Math.sin(a) * 14 * k * j]); q ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); } ctx.closePath();
  ctx.fillStyle = rgba(BL_DK, 0.92); ctx.fill(); ctx.strokeStyle = rgba('#D23040', 0.35); ctx.lineWidth = 0.6; ctx.stroke();
}

// ------------------------------------------------------------------ the macro hand on the S4 edge (palm on top, fingers over the front edge)
function drawMacroHand(R, i, t, lf) { // a climber's hand hooked over the lip: back of the hand on the front face, fingers curled over the edge
  const h = R.hand[i], col = mixc(ICE, '#0A1418', 0.45), e = R.el[i];
  let ux = e[0] - h[0], uy = e[1] - h[1]; const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
  const slip = 0.8 * Math.max(0, Math.sin((t - 10.4) * 2.3)) * ramp(t, 10.4, 10.8) * (1 - ramp(t, 11.2, 11.45));
  ctx.save(); ctx.translate(h[0], h[1]); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const line = (pts) => { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let q = 1; q < pts.length; q++) ctx.lineTo(pts[q][0], pts[q][1]); };
  const limb = (pts, w) => { line(pts); glow(ICE, 6, 0.8); ctx.strokeStyle = rgba(ICE, 1); ctx.lineWidth = w + 0.6; ctx.stroke(); noGlow(); line(pts); ctx.strokeStyle = '#0B0B0E'; ctx.lineWidth = w; ctx.stroke(); };
  const W = [ux * 10, Math.max(5, uy * 10 + 3)], px = -uy * 3.6, py = ux * 3.6;
  const wa = [W[0] + px, W[1] + py], wb = [W[0] - px, W[1] - py], wR = wa[0] > wb[0] ? wa : wb, wL = wa[0] > wb[0] ? wb : wa;
  const KX = [-4.5, -1.5, 1.5, 4.5], LEN = [2.2, 2.8, 2.7, 2.0];
  const fp = KX.map((x0, n) => { const l = Math.max(0.6, LEN[n] - slip * (n === 3 ? 1.5 : 1)), sp = x0 * 0.1; return [[x0, 2.4], [x0 + sp, -0.2], [x0 + sp * 1.6, -0.2 - l]]; });
  limb([[-4.6, 4.2], [-7.4, 3.4], [-8.6, 1.4]], 2.0); // thumb pressed on the face, from the side of the palm
  for (const pts of fp) limb(pts, 1.75);
  for (const pts of fp) { const k = pts[1]; ctx.strokeStyle = rgba(col, 0.75); ctx.lineWidth = 0.35; ctx.beginPath(); ctx.arc(k[0], k[1] + 0.2, 0.7, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); } // the bend over the lip
  ctx.beginPath(); ctx.moveTo(wL[0], wL[1]); ctx.lineTo(-5.9, 3.2); // the back of the hand: tapers to the wrist, knuckles bulge at each finger
  KX.forEach((x0, n) => { ctx.quadraticCurveTo(x0 - 1.0, 1.2, x0, 1.0); ctx.quadraticCurveTo(x0 + 1.0, 1.2, n < 3 ? x0 + 1.5 : 5.9, n < 3 ? 2.0 : 3.0); });
  ctx.lineTo(wR[0], wR[1]); ctx.closePath();
  ctx.fillStyle = '#0B0B0E'; glow(ICE, 7, 0.8); ctx.strokeStyle = rgba(ICE, 0.95); ctx.lineWidth = 0.45; ctx.fill(); ctx.stroke(); noGlow();
  ctx.strokeStyle = rgba(col, 0.55); ctx.lineWidth = 0.3; for (const x0 of KX) { ctx.beginPath(); ctx.moveTo(x0 * 0.9, 2.6); ctx.lineTo(lerp(x0 * 0.9, W[0], 0.6), lerp(2.6, W[1], 0.6)); ctx.stroke(); } // tendons
  ctx.strokeStyle = rgba(MUD, 0.85); ctx.lineWidth = 1.0; ctx.beginPath(); ctx.moveTo(-5.2, 2.3); ctx.quadraticCurveTo(0, 3.4, 5.0, 2.2); ctx.stroke(); // mud across the knuckles
  for (const [n, pts] of fp.entries()) { // torn fingertips on the lip; blood on knuckles and down the face under the hand
    const tp = pts[2];
    ctx.fillStyle = rgba('#8C0B12', 0.95); ctx.beginPath(); ctx.ellipse(tp[0], tp[1] + 0.4, 0.8, 0.55, 0, 0, Math.PI * 2); ctx.fill();
    if (n % 2 === 0) { ctx.fillStyle = rgba(BL, 0.9); ctx.beginPath(); ctx.ellipse(KX[n], 1.6, 0.85, 0.55, 0, 0, Math.PI * 2); ctx.fill(); }
  }
  ctx.strokeStyle = rgba(BL_DK, 0.9); ctx.lineWidth = 0.55;
  for (const [x, y, l] of [[5.4, 3.2, 3.2], [2.2, 3.6, 2.0]]) { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 0.15, y + l * (0.4 + 0.6 * sat((t - 10.2) / 1.2))); ctx.stroke(); }
  for (let k = 0; k < 7; k++) { const u = ((t * 1.7 + hash(k * 3.1)) % 1); ctx.fillStyle = `rgba(210,235,255,${0.55 * (1 - u)})`; ctx.beginPath(); ctx.ellipse(-6 + 12 * hash(k * 5.3), -6 + 16 * u, 0.32, 0.9, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore(); void lf;
}

// ------------------------------------------------------------------ world rings, bursts, chunk boulders
function mkStone(seed, r) {
  const v = [];
  for (let k = 0; k < 6; k++) { const a = k / 6 * 6.283 + (hash(seed + k) - 0.5) * 0.6, rr = r * (0.78 + 0.34 * hash(seed * 3.1 + k * 1.7)); v.push([Math.cos(a) * rr, (hash(seed * 2 + k) - 0.5) * 0.5 * r, Math.sin(a) * rr]); }
  v.push([(hash(seed + 20) - 0.5) * 0.35 * r, -r * (0.75 + 0.3 * hash(seed + 21)), (hash(seed + 22) - 0.5) * 0.3 * r]);
  v.push([(hash(seed + 23) - 0.5) * 0.35 * r, r * (0.65 + 0.25 * hash(seed + 24)), (hash(seed + 25) - 0.5) * 0.3 * r]);
  const f = []; for (let k = 0; k < 6; k++) { f.push([6, k, (k + 1) % 6]); f.push([7, (k + 1) % 6, k]); }
  return { v, f, r, seed, tone: 0.85 + 0.3 * hash(seed * 7.7) };
}
function rotM(ax, ay, az) {
  const ca = Math.cos(ax), sa = Math.sin(ax), cb = Math.cos(ay), sb = Math.sin(ay), cc = Math.cos(az), sc = Math.sin(az);
  return [[cb * cc, -cb * sc, sb], [sa * sb * cc + ca * sc, -sa * sb * sc + ca * cc, -sa * cb], [-ca * sb * cc + sa * sc, ca * sb * sc + sa * cc, ca * cb]];
}
const mulM = (M, p) => [M[0][0] * p[0] + M[0][1] * p[1] + M[0][2] * p[2], M[1][0] * p[0] + M[1][1] * p[1] + M[1][2] * p[2], M[2][0] * p[0] + M[2][1] * p[1] + M[2][2] * p[2]];
function drawStone3D(S, c, M, lf) {
  const Wv = S.v.map((p) => vadd(c, mulM(M, p))), E = [V3.ex, V3.ey, -V3.D], out = [];
  for (const fc of S.f) {
    const a = Wv[fc[0]], b = Wv[fc[1]], d = Wv[fc[2]], cen = vmul(vadd(vadd(a, b), d), 1 / 3);
    let n = vnorm(vcross(vsub(b, a), vsub(d, a))); if (vdot(n, vsub(cen, c)) < 0) n = vmul(n, -1);
    if (vdot(n, vsub(E, cen)) <= 0) continue;
    out.push({ p: [P3(a), P3(b), P3(d)], n, dd: vdot(vsub(cen, E), vsub(cen, E)) });
  }
  out.sort((p, q) => q.dd - p.dd);
  ctx.lineJoin = 'round';
  for (const F of out) {
    const am = 0.3 + 0.55 * Math.max(0, vdot(F.n, LM)), li = lf * Math.pow(Math.max(0, vdot(F.n, LL)), 1.3);
    const r = (40 + 52 * am) * S.tone + 215 * li, g = (36 + 46 * am) * S.tone + 232 * li, b = (34 + 42 * am) * S.tone + 255 * li;
    ctx.fillStyle = `rgb(${clamp(r, 0, 255) | 0},${clamp(g, 0, 255) | 0},${clamp(b, 0, 255) | 0})`; ctx.strokeStyle = 'rgba(10,10,12,0.55)'; ctx.lineWidth = Math.max(0.35, 0.9 / ZOOM);
    ctx.beginPath(); ctx.moveTo(F.p[0][0], F.p[0][1]); ctx.lineTo(F.p[1][0], F.p[1][1]); ctx.lineTo(F.p[2][0], F.p[2][1]); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
}
const CHUNKS = (() => { // the two lips under EGO and ENVY break into tumbling blocks
  const B = [];
  for (const [side, x0, x1] of [[1, 112, 228], [2, 852, 936]]) for (let q = 0; q < 9; q++) {
    const x = x0 + (x1 - x0) * hash(q * 3.7 + side), y = RIM + 12 + 100 * hash(q * 5.1 + side) * (side === 1 ? Math.min(1, (x - 100) / 130) : Math.min(1, (950 - x) / 100)), z = 6 + 220 * Math.pow(hash(q * 7.9 + side), 1.3), r = 13 + 15 * hash(q * 2.2 + side);
    B.push({ p0: [x, y, z], v0: [(side === 1 ? 1 : -1) * (40 + 90 * hash(q * 1.3)), -30 + 50 * hash(q * 2.9), -30 + 60 * hash(q * 4.4)], w: [(hash(q) - 0.5) * 8, (hash(q + 1) - 0.5) * 8, (hash(q + 2) - 0.5) * 8], r, S: mkStone(300 + q + side * 20, r), t0: T_SHAT + 0.02 + 0.12 * hash(q * 6.6 + side) });
  }
  return B;
})();
function chunkAt(Bd, t) {
  const a = t - Bd.t0, g = 2000; if (a < 0) return null;
  const xg = Bd.p0[0] + Bd.v0[0] * 0.9, yf = (Bd.p0[2] < 175 ? groundAt(xg, t) : PF) - Bd.r * 0.6;
  const vy = Bd.v0[1], tHit = (-vy + Math.sqrt(vy * vy + 2 * g * Math.max(0, yf - Bd.p0[1]))) / g;
  let x, y, z, ang;
  if (a < tHit) { x = Bd.p0[0] + Bd.v0[0] * a; y = Bd.p0[1] + vy * a + 0.5 * g * a * a; z = Bd.p0[2] + Bd.v0[2] * a; ang = a; }
  else { const b = a - tHit, vi = vy + g * tHit, hop = Math.max(0, 0.15 * vi * b - 0.5 * g * b * b), sl = (1 - Math.exp(-b * 3)) / 3;
    x = Bd.p0[0] + Bd.v0[0] * (tHit + 0.3 * sl); y = yf - hop; z = Bd.p0[2] + Bd.v0[2] * (tHit + 0.2 * sl); ang = tHit + 0.3 * sl; }
  return { c: [x, y, z], M: rotM(Bd.w[0] * ang + 0.5, Bd.w[1] * ang + 1.1, Bd.w[2] * ang), tHit: Bd.t0 + tHit };
}
// impacts: [t, intensity, type, world point, ring radius, opts]
const HOPS = [1, 2, 3, 4, 5, 6, 7].map((k) => COL[k].tL + 0.04);
const HIT = [
  [0.0, 1.0, 'rock', [330, PF], 300, { shake: 22, hit: 3 }],
  [0.5, 0.6, 'step', [290, PF], 160, { shake: 12, hit: 2 }],
  [2.5, 1.0, 'crush', [610, PF], 480, { shake: 24, hit: 3 }],
  [3.0, 1.0, 'slam', [420, PF], 380, { shake: 22, hit: 4 }],
  [3.46, 0.45, 'step', [COLX, COL[0].top], 0, { shake: 6, hit: 0 }],
  ...COL.slice(1, 8).map((S) => [S.tL, 0.55, 'rock', [S.cx, S.by], 0, { shake: 9, hit: 0 }]),
  ...HOPS.map((t) => [t, 0.3, 'step', [COLX, PF], 0, { shake: 4, hit: 0 }]),
  [6.93, 0.9, 'slam', [COLX, COL[4].top], 0, { shake: 14, hit: 2 }],
  [7.45, 1.0, 'crush', [SR, COL[4].top - 84], 0, { shake: 24, hit: 4 }],
  [7.42, 0.5, 'step', [COLX, COL[4].top], 0, { shake: 8, hit: 0 }],
  [9.02, 0.85, 'rock', GRIP[0], 0, { shake: 16, hit: 3 }],
  [14.0, 1.0, 'crush', [COLX + 48, TOP7], 0, { shake: 24, hit: 4 }],
  [18.5, 1.0, 'spark', [COLX + 70, TOP7 - 40], 0, { shake: 20, hit: 4 }],
  [19.0, 1.0, 'crush', [COLX - 60, TOP7 - 100], 0, { shake: 24, hit: 4 }],
  ...COL.slice(8).map((S) => [S.tL, 0.5, 'rock', [S.cx, S.by], 0, { shake: 7, hit: 0 }]),
  [20.05, 0.8, 'slam', STONE.Z.c, 0, { shake: 14, hit: 2 }],
  [21.0, 1.0, 'slam', [COLX, TOPN], 0, { shake: 20, hit: 0 }],
  [T_LAND, 1.0, 'crush', [960, RIM], 640, { shake: 24, hit: 4 }],
  [T_SHAT, 0.85, 'crush', [540, RIM], 0, { shake: 20, hit: 2 }],
  [TLAND[1], 0.85, 'slam', [300, PF], 260, { shake: 16, hit: 3 }],
  [TLAND[2], 0.8, 'slam', [790, PF], 240, { shake: 14, hit: 2 }],
  [T_END + 0.1, 0.9, 'slam', [960, RIM], 0, { shake: 12, hit: 0 }],
];
const IMPACTS = [
  ...HIT.map(([t, int, type, , , o]) => [t, int, type === 'step' ? '#9FF6FF' : '#FFFFFF', type, null, { shake: o.shake, hit: o.hit, ring: false }]),
  ...BOLTS.map((b) => [b, b === T_FINAL ? 0.45 : 0.12, '#DFF4FF', 'thunder', null, { shake: b === T_FINAL ? 8 : 3, hit: 0, ring: false, silent: true }]),
];
function drawRings(t, pass) { // shockwaves lying on the surface that took the hit (pass 0: stone landings, under the stone faces)
  ctx.save(); ctx.lineCap = 'round';
  for (const [ti, int, type, p, R] of HIT) {
    if (!R || p[1] < PF - 5 || (type === 'rock') !== (pass === 0)) continue; // only on the floor: up on the stones an edge-on ring reads as a laser line
    const a = t - ti, life = type === 'step' ? 0.35 : 0.6; if (a < 0 || a > life) continue;
    const u = a / life, r = 14 + R * eout(u), al = (1 - u) * (type === 'step' ? 0.55 : 0.9);
    const col = type === 'step' ? '#9FF6FF' : type === 'crush' || type === 'slam' ? '#FFFFFF' : '#DDF6FF';
    for (const [k, w] of [[1, 1], [0.72, 0.55]]) {
      ctx.beginPath(); for (let q = 0; q <= 48; q++) { const ang = q / 48 * 2 * Math.PI, pp = P3([p[0] + Math.cos(ang) * r * k, p[1] - 1, 85 + Math.sin(ang) * r * k * 0.42]); q ? ctx.lineTo(pp[0], pp[1]) : ctx.moveTo(pp[0], pp[1]); }
      ctx.strokeStyle = rgba(col, al * w); ctx.lineWidth = (1.2 + 5 * (1 - u) * int) / Math.max(0.6, ZOOM) * w; glow(col, 14, 0.8 * al); ctx.stroke(); noGlow();
    }
  }
  ctx.restore();
}
const BURSTS = (() => {
  const B = [], mud = (t0, x, y, n, seed, sp = 380) => { B.push({ t0, x, y: y - 6, n, kind: 'chip', sp, life: 1.0, size: 3.6, seed, g: 1000, c: MUD }); B.push({ t0, x, y: y - 4, n: 12, kind: 'dust', sp: 160, life: 0.9, size: 12, seed: seed + 1, g: 0, up: 30 }); };
  const rock = (t0, x, y, seed, k = 1) => { B.push({ t0, x, y, n: Math.round(22 * k), kind: 'chip', sp: 380, life: 0.8, size: 3.2 * Math.min(1, k + 0.3), seed, g: 900, c: '#55504B' }); B.push({ t0, x, y, n: Math.round(18 * k), kind: 'spark', sp: 500, life: 0.32, size: 1.8, seed: seed + 2, c: '#FFE8C0' }); B.push({ t0, x, y, n: 10, kind: 'dust', sp: 140, life: 0.9, size: 12, seed: seed + 5, g: 0, up: 20 }); };
  const red = (t0, x, y, seed, k = 1) => { // a giant word breaking: red shards, white sparks, dust
    B.push({ t0, x, y, n: Math.round(46 * k), kind: 'chip', sp: 620, life: 1.1, size: 4.2, seed, g: 1300, c: '#C3141E' });
    B.push({ t0, x, y, n: Math.round(26 * k), kind: 'chip', sp: 460, life: 1.0, size: 2.6, seed: seed + 1, g: 1300, c: '#5E070C' });
    B.push({ t0, x, y, n: Math.round(30 * k), kind: 'spark', sp: 720, life: 0.35, size: 2.2, seed: seed + 2, c: '#FFFFFF' });
    B.push({ t0, x, y, n: 14, kind: 'dust', sp: 240, life: 1.2, size: 22, seed: seed + 3, g: -20, up: 40 }); };
  for (const S of STN) if (!S.deflect && !S.zr) rock(S.tL, S.cx, S.by, 20 + S.seed, S.k === undefined ? 0.6 : 0.5);
  mud(0.0, 330, PF, 30, 1, 420); mud(0.5, 290, PF, 16, 5, 240);
  rock(0.0, 300, PF - 150, 7, 0.8); // the one that glances off his shoulder
  mud(2.5, 420, PF, 40, 9, 520); mud(2.5, 800, PF, 40, 11, 520);
  red(3.0, 430, PF - 60, 31, 1.2); B.push({ t0: 3.0, x: 430, y: PF - 70, n: 30, kind: 'spark', sp: 600, life: 0.4, size: 2.2, seed: 37, c: '#00F0FF' });
  B.push({ t0: 6.93, x: COLX, y: COL[4].top, n: 16, kind: 'dust', sp: 200, life: 0.8, size: 14, seed: 41, g: 0, up: 20 });
  red(7.45, SR - 20, COL[4].top - 84, 51, 1.4); rock(7.45, SR - 10, COL[4].top - 60, 55, 1.2);
  rock(9.02, GRIP[0][0], GRIP[0][1], 61, 0.9);
  rock(14.0, COLX + 48, TOP7 - 10, 71, 1.3); red(14.0, COLX + 90, TOP7 - 40, 73, 0.6);
  red(18.5, COLX + 120, TOP7 - 80, 81, 1.5); B.push({ t0: 18.5, x: COLX + 60, y: TOP7 - 40, n: 40, kind: 'spark', sp: 700, life: 0.45, size: 2.4, seed: 85, c: '#00F0FF' });
  red(19.0, COLX - 60, TOP7 - 100, 91, 1.4); B.push({ t0: 19.0, x: COLX - 50, y: TOP7 - 100, n: 30, kind: 'spark', sp: 640, life: 0.4, size: 2.2, seed: 95, c: '#00F0FF' });
  rock(20.05, STONE.Z.c[0], STONE.Z.c[1], 101, 1.0); B.push({ t0: 20.05, x: STONE.Z.c[0], y: STONE.Z.c[1], n: 24, kind: 'spark', sp: 520, life: 0.35, size: 2, seed: 103, c: '#00F0FF' });
  rock(21.0, COLX, TOPN, 130, 1.0);
  rock(T_LAND, 960, RIM, 140, 1.5); for (let k = 0; k < 6; k++) B.push({ t0: T_LAND + 0.03 * k, x: 860 + 60 * k, y: RIM - 2, n: 12, kind: 'dust', sp: 260, life: 1.3, size: 22, seed: 150 + k * 3, g: -30, up: 40 });
  for (const [x0, x1] of [[110, 230], [850, 938]]) for (let k = 0; k < 5; k++) { B.push({ t0: T_SHAT + 0.03 * k, x: lerp(x0, x1, k / 4), y: RIM + 20 + 12 * k, n: 14, kind: 'dust', sp: 240, life: 1.6, size: 26, seed: 170 + k * 3 + x0, g: -40, up: 50 }); B.push({ t0: T_SHAT + 0.02 * k, x: lerp(x0, x1, k / 4), y: RIM + 26, n: 14, kind: 'chip', sp: 380, life: 1.3, size: 3.2, seed: 190 + k + x0, g: 1000, c: '#45403B' }); }
  for (const L of [1, 2]) mud(TLAND[L], XLAND[L] + (L === 1 ? 110 : -110), PF, 40, 210 + L, 500);
  for (const Bd of CHUNKS) { const s = chunkAt(Bd, 40); B.push({ t0: s.tHit, x: s.c[0], y: s.c[1] + Bd.r * 0.5, n: 8, kind: 'dust', sp: 180, life: 1.1, size: 16, seed: 230 + Bd.r, g: -20, up: 30 }); }
  return B;
})();

// ------------------------------------------------------------------ world-space phrases riding the boulders
function antonLines(lines, hi, hiCol, size, track = 0.03) { // centred block of tall condensed capitals, one word in colour
  ctx.font = `${size}px Anton`; ctx.letterSpacing = `${Math.round(size * track)}px`; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.lineJoin = 'round';
  const lh = size * 1.08, y0 = -lh * (lines.length - 1) / 2, sp = ctx.measureText(' ').width;
  lines.forEach((ln, j) => {
    const words = ln.split(' '), ws = words.map((w) => ctx.measureText(w).width), tot = ws.reduce((s, w) => s + w, 0) + sp * (words.length - 1);
    let x = -tot / 2; const y = y0 + j * lh;
    words.forEach((w, k) => {
      ctx.strokeStyle = 'rgba(0,0,0,0.92)'; ctx.lineWidth = size * (track < 0.025 ? 0.1 : 0.16); ctx.strokeText(w, x, y);
      if (w === hi) { glow(hiCol, size * 0.45, 1); ctx.fillStyle = hiCol; } else ctx.fillStyle = '#F4F1EA';
      ctx.fillText(w, x, y); noGlow(); x += ws[k] + sp;
    });
  });
  ctx.letterSpacing = '0px';
}
function drawPhrase(S, st, a) { // the insult carved on the boulder, riding it
  if (!S.ph || a <= 0.01) return;
  ctx.save(); planeAt(0); ctx.translate(st.c[0], st.c[1] + S.fs * 0.06); ctx.rotate(clamp(st.ang, -0.6, 0.6) * 0.5); ctx.globalAlpha = a;
  antonLines(S.ph[0], S.ph[1], '#EF4444', S.fs);
  ctx.restore();
}

// ------------------------------------------------------------------ labels (screen space)
function drawLabel(cam, v, R, txt, col, a, z = 0, lift = 0, boxes = null) {
  if (a <= 0.01) return;
  const r = R.C.R * R.s, p = project3D(R.head[0], R.head[1] - r - 8 - lift, z), q = camXY(cam, p[0], p[1]);
  ctx.save(); ctx.font = '700 20px Outfit'; ctx.letterSpacing = '4px';
  const w = ctx.measureText(txt).width + 12; let sx = q[0], sy = q[1] - 14;
  if (boxes) for (let it = 0; it < 6; it++) { const hit = boxes.find((b) => Math.abs(b[0] - sx) < (b[2] + w) / 2 && Math.abs(b[1] - sy) < 28); if (!hit) break; sy = hit[1] - 30; } // never stack on another label
  if (sx < v.x + 60 || sx > v.x + v.w - 60 || sy < v.y + 290 || sy > v.y + v.h - 20) { ctx.restore(); return; } // never inside the title band
  if (boxes) boxes.push([sx, sy, w]);
  ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.88)'; ctx.lineWidth = 5; ctx.strokeText(txt, sx + 2, sy);
  glow(col, 14, 1); ctx.fillStyle = col; ctx.fillText(txt, sx + 2, sy); noGlow(); ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.35), 1); ctx.fillText(txt, sx + 2, sy);
  ctx.letterSpacing = '0px'; ctx.restore();
}

// ------------------------------------------------------------------ foreground: out-of-focus crags in the bottom corners, close rain
function fgCanvases(v) {
  if (OFF.crag) return;
  const M = 90, w = v.w + 2 * M, h = v.h + 2 * M, X = (u) => M + u * v.w, Y = (u) => M + u * v.h;
  const shapes = [
    [[-0.1, 1.1], [-0.1, 0.83], [0.04, 0.82], [0.08, 0.86], [0.15, 0.845], [0.21, 0.89], [0.27, 0.92], [0.33, 1.1]],
    [[1.1, 1.1], [1.1, 0.85], [0.96, 0.84], [0.9, 0.875], [0.83, 0.87], [0.77, 0.93], [0.7, 1.1]],
  ];
  const poly = (g, s) => { g.beginPath(); s.forEach((p, i) => (i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])))); g.closePath(); };
  OFF.crag = offCanvas(w, h, (g) => { g.filter = 'blur(9px)'; g.fillStyle = '#030405'; for (const s of shapes) { poly(g, s); g.fill(); } g.filter = 'none'; });
  OFF.cragRim = offCanvas(w, h, (g) => { g.filter = 'blur(5px)'; g.strokeStyle = 'rgba(190,215,245,0.9)'; g.lineWidth = 5; for (const s of shapes) { poly(g, s); g.stroke(); } g.filter = 'none';
    g.globalCompositeOperation = 'destination-out'; g.filter = 'blur(9px)'; for (const s of shapes) { g.save(); g.translate(0, 6); poly(g, s); g.fill(); g.restore(); } g.filter = 'none'; });
  OFF.M = M;
}
function drawForeground(t, cam, v, lf, a) {
  fgCanvases(v);
  const ox = clamp(1.4 * cam.ox, -60, 60), oy = clamp(1.4 * cam.oy, -60, 60);
  if (a > 0.01) { ctx.globalAlpha = a; ctx.drawImage(OFF.crag, v.x - OFF.M + ox, v.y - OFF.M + oy);
    if (lf > 0.05) { ctx.globalAlpha = a * Math.min(1, lf * 0.8); ctx.drawImage(OFF.cragRim, v.x - OFF.M + ox, v.y - OFF.M + oy); } ctx.globalAlpha = 1; }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (let k = 0; k < 30; k++) { const sp = 2.4 + 1.2 * hash(k * 2.3), y = v.y + (((hash(k * 1.7) + t * sp) % 1) * (v.h + 300)) - 150, x = v.x + ((hash(k * 4.1) * (v.w + 200) - (y - v.y) * 0.2 + ox * 1.4) % (v.w + 200) + v.w + 200) % (v.w + 200) - 100;
    ctx.strokeStyle = `rgba(185,205,235,${0.08 + 0.1 * hash(k * 9.1) + 0.22 * lf})`; ctx.lineWidth = 2 + 2.5 * hash(k * 5.5); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 22, y + 110); ctx.stroke(); }
  ctx.restore();
}

// ------------------------------------------------------------------ the giant words: extruded red letters, drips, cracks, shatter
const WSP = {}, WSC = 2.6;
function wordLayout(W) {
  if (WSP[W.id]) return WSP[W.id];
  const c0 = document.createElement('canvas').getContext('2d'); c0.font = `${W.size}px Anton`;
  const sz = W.size, lh = sz * 1.02, L = []; let wmax = 0;
  W.lines.forEach((ln, j) => { const ws = [...ln].map((ch) => c0.measureText(ch).width + sz * 0.035), tot = ws.reduce((a, b) => a + b, 0); wmax = Math.max(wmax, tot);
    let x = -tot / 2; [...ln].forEach((ch, k) => { if (ch !== ' ') L.push({ ch, x: x + ws[k] / 2, y: (j - (W.lines.length - 1) / 2) * lh, w: ws[k], n: L.length }); x += ws[k]; }); });
  const pad = sz * 0.3, cw = wmax + 2 * pad, chh = lh * W.lines.length + 2 * pad;
  const mk = (fn) => { const c = document.createElement('canvas'); c.width = Math.ceil(cw * WSC); c.height = Math.ceil(chh * WSC); const g = c.getContext('2d'); g.scale(WSC, WSC); g.translate(cw / 2, chh / 2); g.font = `${sz}px Anton`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; fn(g); return c; };
  const glyphs = (g, dx, dy, fill) => { g.fillStyle = fill; for (const q of L) g.fillText(q.ch, q.x + dx, q.y + dy); };
  const body = mk((g) => {
    for (let k = 9; k >= 1; k--) glyphs(g, k * 0.9, k * 1.25, k > 7 ? '#140204' : `rgb(${70 - 4 * k},${8},${12})`); // the extruded side, falling into shade
    g.strokeStyle = '#050102'; g.lineWidth = sz * 0.07; for (const q of L) g.strokeText(q.ch, q.x, q.y);
    const gr = g.createLinearGradient(0, -lh * W.lines.length / 2, 0, lh * W.lines.length / 2); gr.addColorStop(0, W.neon ? '#FF6A6A' : '#F2463F'); gr.addColorStop(0.45, W.neon ? '#FF2838' : '#D41E26'); gr.addColorStop(1, '#7C0A12');
    glyphs(g, 0, 0, gr);
    g.globalCompositeOperation = 'source-atop'; // wet sheen on the top of each letter, grime toward the bottom
    for (const q of L) { const s = g.createLinearGradient(0, q.y - sz * 0.4, 0, q.y + sz * 0.4); s.addColorStop(0, 'rgba(255,220,210,0.35)'); s.addColorStop(0.2, 'rgba(255,220,210,0)'); s.addColorStop(0.8, 'rgba(0,0,0,0)'); s.addColorStop(1, 'rgba(0,0,0,0.35)'); g.fillStyle = s; g.fillRect(q.x - q.w, q.y - sz * 0.5, q.w * 2, sz); }
  });
  const crack = mk((g) => { // dark fissures with a lit edge, kept inside the letters
    const r = rng(W.size * 7 + W.lines.length); g.lineCap = 'round';
    for (let k = 0; k < 7 + 2 * W.lines.length; k++) { let x = (r() - 0.5) * wmax, y = (r() - 0.5) * lh * W.lines.length; const pts = [[x, y]]; for (let q = 0; q < 6; q++) { x += (r() - 0.5) * sz * 0.5; y += (r() - 0.5) * sz * 0.5; pts.push([x, y]); }
      for (const [w, col] of [[sz * 0.05, 'rgba(25,0,2,0.95)'], [sz * 0.014, 'rgba(255,170,150,0.7)']]) { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); } }
    g.globalCompositeOperation = 'destination-in'; glyphs(g, 0, 0, '#000');
  });
  return (WSP[W.id] = { L, body, crack, cw, chh, sz, lh });
}
const CRACK = { W1: [2.55, 2.98], W2: [7.3, 7.45], W3: [17.4, 18.45], W4: [18.9, 19.0] };
function drawWord(W, t) {
  const s = wordState(W, t); if (!s) return;
  const Y = wordLayout(W), sz = Y.sz, red = W.neon ? '#FF2D3A' : '#E0242C';
  ctx.save(); planeAt(0);
  if (s.mode === 'broken') { // every letter flies on its own: thrown out from the hit, spinning, falling, fading
    const b = s.b; if (b < 1.3) {
      ctx.font = `${sz}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
      const ca = Math.cos(s.ang), sa = Math.sin(s.ang), push = W.push || [0, -300];
      for (const q of Y.L) { const r = rng(q.n * 13 + sz), px = s.c[0] + q.x * ca - q.y * sa, py = s.c[1] + q.x * sa + q.y * ca;
        const vx = push[0] * (0.5 + 0.8 * r()) + q.x * 2.2 + (r() - 0.5) * 300, vy = push[1] * (0.6 + 0.8 * r()) - 200 * r();
        const x = px + vx * b, y = py + vy * b + 0.5 * 2600 * b * b, a = 1 - ramp(b, 0.55, 1.3), sc = 1 - 0.35 * ramp(b, 0, 1.2);
        ctx.save(); ctx.translate(x, y); ctx.rotate(s.ang + (r() - 0.5) * 16 * b); ctx.scale(sc, sc); ctx.globalAlpha = a;
        ctx.fillStyle = '#3A0508'; ctx.fillText(q.ch, 2, 3); ctx.strokeStyle = '#050102'; ctx.lineWidth = sz * 0.07; ctx.strokeText(q.ch, 0, 0); ctx.fillStyle = red; ctx.fillText(q.ch, 0, 0);
        // the letter splits: a dark fracture across it
        ctx.strokeStyle = 'rgba(20,0,2,0.9)'; ctx.lineWidth = sz * 0.05; ctx.beginPath(); ctx.moveTo(-q.w * 0.4, (r() - 0.5) * sz * 0.5); ctx.lineTo(0, (r() - 0.5) * sz * 0.3); ctx.lineTo(q.w * 0.4, (r() - 0.5) * sz * 0.5); ctx.stroke();
        ctx.restore(); }
    }
    ctx.restore(); return;
  }
  const appear = W.tR ? 1 : sine(ramp(t, W.t0, W.t0 + 0.12)), sc = W.tR ? 1 : 1 + 0.25 * (1 - appear);
  ctx.translate(s.c[0], s.c[1]); ctx.rotate(s.ang); ctx.scale(sc, sc);
  if (s.mode === 'fall' && !W.tR) { // motion smear behind a flying word
    const p = wordState(W, t - 0.05); if (p) { const dx = (p.c[0] - s.c[0]) / sc, dy = (p.c[1] - s.c[1]) / sc; for (let k = 3; k >= 1; k--) { ctx.globalAlpha = 0.16 * (4 - k) / 3; ctx.drawImage(Y.body, -Y.cw / 2 + dx * k / 3, -Y.chh / 2 + dy * k / 3, Y.cw, Y.chh); } ctx.globalAlpha = 1; } }
  if (W.neon) glow('#FF2D3A', sz * 0.45, 1); else glow('#B3121B', sz * 0.18, 0.7);
  ctx.drawImage(Y.body, -Y.cw / 2, -Y.chh / 2, Y.cw, Y.chh); noGlow();
  const cr = CRACK[W.id] ? sine(ramp(t, CRACK[W.id][0], CRACK[W.id][1])) : 0;
  if (cr > 0.01) { ctx.globalAlpha = cr; ctx.drawImage(Y.crack, -Y.cw / 2, -Y.chh / 2, Y.cw, Y.chh); ctx.globalAlpha = 1; }
  // drips: thick paint hanging from the letters, drops breaking off and falling
  const age = t - W.t0;
  for (const q of Y.L) { const r = rng(q.n * 31 + sz * 3); if (r() < 0.35) continue;
    const x = q.x + (r() - 0.5) * q.w * 0.5, y0 = q.y + sz * 0.36, len = sz * (0.06 + 0.22 * r()) * sat(age / (0.6 + r())) , w = sz * (0.025 + 0.02 * r());
    ctx.fillStyle = '#A3101A'; ctx.beginPath(); ctx.moveTo(x - w, y0 - 2); ctx.quadraticCurveTo(x - w * 0.6, y0 + len * 0.6, x - w * 0.35, y0 + len); ctx.arc(x, y0 + len, w * 1.1, Math.PI, 0, true); ctx.quadraticCurveTo(x + w * 0.6, y0 + len * 0.6, x + w, y0 - 2); ctx.closePath(); ctx.fill();
    ctx.fillStyle = 'rgba(255,190,180,0.5)'; ctx.beginPath(); ctx.arc(x - w * 0.35, y0 + len - w * 0.3, w * 0.35, 0, Math.PI * 2); ctx.fill();
    const per = 0.5 + 0.5 * r(), ph = r();
    for (let m = 0; m < 2; m++) { const a = ((age / per + ph + m * 0.5) % 1) * per * 0.9; if (age < a + 0.3) continue;
      const yy = y0 + len + 6 + 0.5 * 2600 * a * a; if (yy > y0 + 900) continue;
      ctx.fillStyle = `rgba(180,16,26,${1 - a / per})`; ctx.beginPath(); ctx.ellipse(x, yy, w * 0.8, w * 1.4 + 6 * a, 0, 0, Math.PI * 2); ctx.fill(); } }
  ctx.restore();
}
// ------------------------------------------------------------------ camera: hard cuts
const HP = (t) => heroPose(clamp(t, 0, 26.99)).R;
function follow(t, lag = 0.2) { let x = 0, y = 0; for (let k = 0; k < 5; k++) { const R = HP(t - lag * k / 4); x += R.pel[0]; y += R.pel[1]; } return [x / 5, y / 5]; }
const fo = (t, z, dx = 0, dy = -30, ex = 0, ey = -40) => { const p = follow(t); return { z, fx: p[0] + dx, fy: p[1] + dy, ex, ey }; };
const T4 = COL[4].top;
const SH = [ // [t0, t1, fn(t) -> {z, fx, fy, ex, ey}]
  [0, 1.5, (t) => fo(t, 2.0 + 0.1 * ramp(t, 0, 1.5), 90, -40, 60, -60)],
  [1.5, 2.0, (t) => ({ z: 1.2 + 0.2 * sine(ramp(t, 1.5, 2.0)), fx: 540, fy: RIM - 120, ex: 0, ey: 440 })],
  [2.0, 2.5, (t) => ({ z: 1.12, fx: 545, fy: lerp(1080, 1180, ramp(t, 2, 2.5)), ex: 0, ey: 200 })],
  [2.5, 2.75, () => ({ z: 1.3, fx: 550, fy: PF - 170, ex: -40, ey: -40 })],
  [2.75, 3.3, (t) => ({ z: 1.3, fx: lerp(560, 580, ramp(t, 2.75, 3.3)), fy: PF - 170, ex: -40, ey: -40 })],
  [3.3, 4.0, (t) => fo(t, 2.1, 30, -40, -60, -60)],
  [4.0, 4.5, () => ({ z: 2.0, fx: 840, fy: RIM - 130, ex: -80, ey: 360 })],
  [4.5, 5.0, (t) => fo(t, 2.0, 40, -50, 60, -60)],
  [5.0, 5.5, () => ({ z: 2.0, fx: 260, fy: RIM - 130, ex: 80, ey: 360 })],
  [5.5, 6.0, (t) => fo(t, 2.1, 30, -50, -60, -60)],
  [6.0, 6.9, (t) => ({ z: 1.15, fx: 545, fy: lerp(950, T4 - 80, sine(ramp(t, 6, 6.9))), ex: 0, ey: 200 })],
  [6.9, 7.45, (t) => ({ z: 1.4, fx: 570, fy: T4 - 120, ex: -40, ey: -40 })],
  [7.45, 8.0, () => ({ z: 1.6, fx: 640, fy: T4 - 70, ex: -60, ey: -40 })],
  [8.0, 8.45, () => ({ z: 2.0, fx: 840, fy: RIM - 130, ex: -80, ey: 360 })],
  [8.45, 10.0, (t) => fo(t, 2.2, 30, -50, -60, -60)],
  [10.0, 11.5, (t) => ({ z: 7.0 + 1.0 * ramp(t, 10, 11.5), fx: GRIP[0][0] - 26, fy: GRIP[0][1] + 8, ex: -30, ey: -40 })],
  [11.5, 12.5, (t) => fo(t, 2.1, 30, -60, -60, -50)],
  [12.5, 13.0, () => ({ z: 1.6, fx: 330, fy: RIM - 190, ex: 80, ey: 300 })],
  [13.0, 14.0, (t) => ({ z: 1.3, fx: lerp(460, 650, ramp(t, 13, 14)), fy: lerp(820, TOP7 - 120, ramp(t, 13, 14)), ex: -40, ey: 200 })],
  [14.0, 14.4, () => ({ z: 2.0, fx: 650, fy: TOP7 - 80, ex: -60, ey: -40 })],
  [14.4, 15.4, (t) => { const R = HP(t); return { z: 2.2, fx: R.head[0] + 120, fy: R.head[1] + 30, ex: -40, ey: -30 }; }],
  [15.4, 16.0, () => ({ z: 1.3, fx: 540, fy: RIM - 120, ex: 0, ey: 440 })],
  [16.0, 17.0, (t) => { const R = HP(t); return { z: 2.2 + 0.4 * ramp(t, 16, 17), fx: R.head[0] + 120, fy: R.head[1] + 20, ex: -40, ey: -20 }; }],
  [17.0, 17.5, () => ({ z: 2.2, fx: COLX + 150, fy: TOP7 - 40, ex: -40, ey: -30 })],
  [17.5, 18.0, () => ({ z: 1.8, fx: 290, fy: RIM - 200, ex: 80, ey: 360 })],
  [18.0, 18.45, (t) => ({ z: 1.8 + 0.5 * ramp(t, 18, 18.45), fx: COLX + 60, fy: TOP7 - 80, ex: -40, ey: 120 })],
  [18.45, 19.15, (t) => { const k = sine(ramp(t, 18.5, 18.8)), p = follow(t, 0.1); return { z: lerp(2.6, 1.6, k), fx: p[0] - 10, fy: p[1] - 50, ex: -60, ey: -40 }; }],
  [19.15, 20.3, (t) => fo(t, 1.9, 40, -60, -70, -40)],
  [20.3, 21.0, () => ({ z: 2.2, fx: COLX + 120, fy: TOPN - 70, ex: -40, ey: 260 })],
  [21.0, 22.0, (t) => { const p = follow(t, 0.08); return { z: 1.6, fx: lerp(p[0], 860, 0.3), fy: p[1] - 20, ex: -80, ey: 200 }; }],
  [22.0, 22.45, () => ({ z: 2.3, fx: 945, fy: RIM - 80, ex: -60, ey: 160 })],
  [22.45, 23.0, () => ({ z: 1.15, fx: 560, fy: 1080, ex: 40, ey: -40 })],
  [23.0, 23.5, (t) => { const R = egoPose(t).R; return { z: 2.0, fx: R.pel[0] + 40, fy: R.pel[1], ex: 60, ey: 0 }; }],
  [23.5, 24.0, (t) => { const R = envyPose(t).R; return { z: 2.0, fx: R.pel[0] - 40, fy: R.pel[1], ex: -60, ey: 0 }; }],
  [24.0, 24.5, () => ({ z: 1.5, fx: 540, fy: 1420, ex: 0, ey: -80 })],
  [24.5, 99, (t) => ({ z: 2.2 + 0.15 * sine(ramp(t, 24.5, 26)), fx: 935, fy: RIM - 110, ex: -120, ey: 320 })],
];
function shot(t) { for (const [a, b, fn] of SH) if (t >= a && t < b) { const o = fn(t); o.D = o.D || 1700; return o; } return SH[SH.length - 1][2](t); }

// ------------------------------------------------------------------ scene
const RECT0 = { x: 24, y: 220, w: 1032, h: 1500, r: 12, a: 1, ah: 1500 }, RECTX = { x: 24, y: 900, w: 1032, h: 0, r: 12, a: 0, ah: 0 };
function twarp(tr) { // 0.35x slow motion through the push-off, then a snap back to real time
  if (tr < 21.0 || tr >= 21.9) return tr;
  if (tr < 21.6) return 21.0 + 0.35 * (tr - 21.0);
  return 21.21 + (tr - 21.6) * (21.9 - 21.21) / 0.3;
}
const MACRO1 = (t) => t >= 10.0 && t < 11.5, MACRO2 = (t) => (t >= 14.4 && t < 15.4) || (t >= 16.0 && t < 17.5);
const HCOL = (t) => (t < T_BREAK ? '#2393A3' : ICE), HGL = (t) => (t < T_BREAK ? 0.3 : 1.35 + 1.2 * Math.exp(-Math.max(0, t - T_BREAK) * 4));
const SMEAR = [[2.75, 3.15], [6.9, 7.45], [18.95, 20.25], [21.0, 22.0]];
function drawVillain(Q, L, t, lf) {
  ctx.save(); if (Q.zf) planeAt(Q.zf);
  const S = Q.held && !Q.held.lines ? Q.held : null, st = S ? stoneState(S, t) : null;
  drawDark(Q, L.color, { grip: [!!Q.held, !!Q.held], held: st ? () => { ctx.restore(); drawStoneSolid(S, st, lf); drawPhrase(S, st, 1); ctx.save(); if (Q.zf) planeAt(Q.zf); } : null });
  if (L === EGO) drawCrown3D(Q.R);
  if (t < T_FALL) drawBreath(Q.R, t, 0.8, 0.3, L.i + 5);
  ctx.restore();
}
const restXf = (S, st) => (st.mode === 'rest' && !st.z ? null : stoneXf(S, st));
function drawStoneSolid(S, st, lf) { const arr = []; visTris(S.M3.tris, stoneFill, lf, restXf(S, st), arr); paintTris(arr, lf); capStone(S, st, lf); }
function phraseA(t, st, cam, v) { // keep the stone words out of the title band and the Shorts UI at the bottom
  const p = P3([st.c[0], st.c[1], st.z || 0]), q = camXY(cam, p[0], p[1]);
  return (1 - 0.92 * (1 - ramp(q[1], v.y + 250, v.y + 330))) * (1 - ramp(q[1], v.y + v.h - 230, v.y + v.h - 160));
}
const climbAt = (t) => (t >= T_LAND ? 5.4 : clamp((PF - colTop(t)) / 137, 0, 5.0));
function screenText(lines, hi, hiCol, cx, cy, size, a, sc = 1) { if (a <= 0.01) return; ctx.save(); ctx.globalAlpha = a; ctx.translate(cx, cy); ctx.scale(sc, sc); antonLines(lines, hi, hiCol, size, 0.02); ctx.restore(); }
function lightCone(t, lf) { // soft scattered light falling in from the opening above: blurred, no hard edge
  const a = P3([380, RIM - 260, 260]), b = P3([700, RIM - 260, 260]), c = P3([900, PF, 260]), d = P3([200, PF, 260]);
  const g = ctx.createLinearGradient(0, a[1], 0, c[1]); g.addColorStop(0, `rgba(170,205,235,${0.05 + 0.05 * lf})`); g.addColorStop(1, 'rgba(170,205,235,0)');
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.filter = `blur(${Math.round(40 / Math.max(0.8, ZOOM))}px)`; ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.lineTo(d[0], d[1]); ctx.closePath(); ctx.fill(); ctx.filter = 'none'; ctx.restore();
}
const SC = {
  NAME: 'video_pit_climb_v3', DUR: 27.0, GRAIN: true, END_T: 9999, END: [], END_DIM: 0, noStrike: true, NORING: true, SAFE: [200, 1740],
  ZPUNCH: (age) => (age < 2 / 60 ? 0.1 * age * 30 : 0.1 * Math.max(0, 1 - (age - 2 / 60) / (14 / 60))),
  IMPACTS, CAPTIONS: [],
  LAYOUT: { x: 24, y: 220, w: 1032, h: 1500, gap: 0, r: 12, hud: true, outer: true },
  RECTS: (i) => (i === 0 ? RECT0 : RECTX),
  LANES: [{ name: '', color: ICE }, { name: '', color: GOLD }, { name: '', color: GOLD }],
  FS_WIN: [], hudAlpha: () => 0,
  STILLS: {},
  progress() { return { label: '', frac: 0 }; },
  TWARP: (i, tr) => twarp(tr),
  cam(i, t) { const s = shot(t); return [s.z, s.fx, s.fy, 0.5]; },
  fcam(i, t) { const s = shot(t); return [s.z, s.fx, s.fy, 0.5]; },
  shake(i, t) { return MACRO1(t) || MACRO2(t) ? 0.3 : 0.9; },
  flash(i, t) {
    let a = 0; const fr = Math.floor(t * 60 + 1e-6);
    if (fr === 6 || fr === Math.round(T_END * 60) + 6 || fr === Math.round(6.95 * 60) || fr === Math.round(21.0 * 60) || fr === Math.round(3.0 * 60)) a = 1;
    for (const [ti, int] of HIT) { const age = t - ti; if (int >= 0.8 && age >= 0 && age < 7 / 60) a = Math.max(a, 0.3 * int * (1 - age * 60 / 7)); }
    const b = t - T_FINAL; if (b >= 0 && b < 1.2) a = Math.max(a, 0.3 * Math.exp(-b * 3));
    return ['#FFFFFF', a];
  },
  border() { return null; },
  dim() { return 0; },
  drawWorld(i, t, cam, v) {
    if (i !== 0) return;
    sprites();
    const sh = shot(t), lf = LF(t);
    V3.ex = cam.fx + sh.ex + 30 * Math.sin(t * 0.31); V3.ey = cam.fy + sh.ey + 18 * Math.sin(t * 0.23 + 1); V3.D = sh.D * (1 + 0.02 * Math.sin(t * 0.4)); ZOOM = cam.z;
    drawSky(v, t, cam, lf); drawFar(lf);
    { const a = P3([-800, PF, ZAP]), b = P3([1900, PF, ZAP]); ctx.fillStyle = 'rgb(16,14,14)'; ctx.fillRect(Math.min(a[0], b[0]) - 4000, Math.max(a[1], b[1]) - 2, 10000, 8000); }
    { const arr = []; visTris(FLOOR_T, floorFill, lf, null, arr); paintTris(arr, lf); }
    drawPuddles3D(t, lf);
    const LS = t < T_SHAT ? LEFT_A : LEFT_B, RS = t < T_SHAT ? RIGHT_A : RIGHT_B;
    { const arr = []; for (const M of [LS, RS, BACK]) visTris(M.tris, rockFill, lf, null, arr); paintTris(arr, lf); }
    drawCap(BACK, lf, { base: [10, 12, 16], extra: wallExtra(BACK.poly, t, lf, 9, SL - 30, SR + 30), shade: () => { const g = ctx.createLinearGradient(0, RIM, 0, PF); g.addColorStop(0, 'rgba(0,0,0,0.3)'); g.addColorStop(0.6, 'rgba(0,0,0,0.55)'); g.addColorStop(1, 'rgba(0,0,0,0.68)'); ctx.fillStyle = g; ctx.fillRect(SL - 40, RIM - 20, SR - SL + 80, PF - RIM + 40); } });
    innerStreaks(t, lf); drawFog(FOG_BACK, t); lightCone(t, lf);
    const E = egoPose(t), N = envyPose(t), H = heroPose(t), m1 = MACRO1(t);
    const states = STN.map((S) => ({ S, st: stoneState(S, t) })).filter((q) => q.st && q.st.mode !== 'held');
    states.sort((p, q) => (q.st.z || 0) - (p.st.z || 0));
    { const arr = []; for (const { S, st } of states) visTris(S.M3.tris, stoneFill, lf, restXf(S, st), arr); paintTris(arr, lf); }
    drawRings(t, 0);
    for (const { S, st } of states) if (st.mode === 'rest') { capStone(S, st, lf); drawPhrase(S, st, phraseA(t, st, cam, v)); }
    for (const Bd of CHUNKS) { const s = chunkAt(Bd, t); if (s && s.c[2] > 40) drawStone3D(Bd.S, s.c, s.M, lf); }
    if (t >= 9.2) rockBlood(COL[7], GRIP[0][0] - 4, GRIP[0][1] + 1, sat((t - 9.2) / 0.8), 14, 9.3, t);
    if (t >= 14.3 && t < 19.0) poolBlood(COLX + 40, TOP7, 40, sat((t - 14.3) / 2.2));
    if (t >= T_LAND + 0.05) { ctx.save(); planeAt(0); ctx.fillStyle = rgba(BL_DK, 0.85); ctx.beginPath(); ctx.ellipse(994, RIM + 2, 5, 2, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
    drawCap(LS, lf, { base: [12, 13, 17], extra: wallExtra(LS.poly, t, lf, 3, -800, SL + 10), skipEdge: (a, b) => a[0] <= -799 && b[0] <= -799 });
    drawCap(RS, lf, { base: [12, 13, 17], extra: wallExtra(RS.poly, t, lf, 5, SR - 10, 1900), skipEdge: (a, b) => a[0] >= 1899 && b[0] >= 1899 });
    if (t < T_FALL) { drawVillain(E, EGO, t, lf); drawVillain(N, ENVY, t, lf); }
    for (const W of WORDS) if (W.tR && t >= W.t0 && t < W.tR) drawWord(W, t); // held overhead by EGO
    ctx.save(); planeAt(0);
    for (const [a, b] of SMEAR) if (t > a && t < b) for (let k = 3; k >= 1; k--) { const Q = heroPose(t - k * 0.028); ctx.globalAlpha = 0.22 * (4 - k) / 3; drawDark(Q, HCOL(t), { glow: HGL(t) * 0.6, grip: Q.grip }); ctx.globalAlpha = 1; }
    const HR = H.R;
    drawDark(H, HCOL(t), { glow: HGL(t), grip: H.grip, leg0: t >= 14.05 ? (R) => legBlood(R, 0, sat((t - 14.1) / 0.6)) : null });
    handBlood(HR, t > 9.05 ? 0.3 + 0.6 * ramp(t, 9.05, 14) : 0);
    drawBreath(HR, t, t > 18.8 && t < 21.0 ? 1.5 : 1.0, m1 ? 0 : 0.55, 5);
    ctx.restore();
    if (m1) { ctx.save(); planeAt(0); drawMacroHand(HR, 0, t, lf); ctx.restore(); }
    for (const { S, st } of states) if (st.mode === 'fly') { capStone(S, st, lf); drawPhrase(S, st, phraseA(t, st, cam, v)); }
    for (const W of WORDS) if (!W.tR || t >= W.tR) drawWord(W, t);
    if (t >= T_FALL) { drawVillain(E, EGO, t, lf); drawVillain(N, ENVY, t, lf); }
    for (const Bd of CHUNKS) { const s = chunkAt(Bd, t); if (s && s.c[2] <= 40) drawStone3D(Bd.S, s.c, s.M, lf); }
    ctx.save(); planeAt(0); drawBursts(BURSTS, t); ctx.restore();
    drawRings(t, 1);
    drawSplashes(t); drawFog(FOG_FRONT, t); drawGodRay3D(t);
  },
  drawScreen(i, t, cam, v) {
    if (i !== 0) return;
    const lf = LF(t), m = MACRO1(t) || MACRO2(t), cx = v.x + v.w / 2;
    drawRain(v, t, 1.0); drawRain(v, t * 1.3 + 2, 0.8);
    drawForeground(t, cam, v, lf, m ? 0 : 1);
    const E = egoPose(t), N = envyPose(t), H = heroPose(t);
    const endA = 1 - ramp(t, T_END - 0.15, T_END), boxes = [];
    const wl = (Q) => (Q.held && Q.held.lines ? Q.held.size * Q.held.lines.length * 1.05 + 10 : Q.held ? Q.held.h + 8 : 0);
    if (!m && endA > 0) { drawLabel(cam, v, H.R, 'DISCIPLINE', HCOL(t), endA, 0, 0, boxes); drawLabel(cam, v, E.R, 'EGO', EGO_C, endA, E.zf, E.R.C.R * E.R.s * 1.3 + wl(E), boxes); drawLabel(cam, v, N.R, 'ENVY', ENVY_C, endA, N.zf, wl(N), boxes); }
    drawTunnel(v, t, win(t, 15.95, 18.5, 0.25) * 0.85, 1.35);
    // title + climb counter on a solid dark band
    { const g = ctx.createLinearGradient(0, v.y, 0, v.y + 270); g.addColorStop(0, 'rgba(0,0,0,0.88)'); g.addColorStop(0.7, 'rgba(0,0,0,0.6)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(v.x, v.y, v.w, 270); }
    const sc = 1 + 0.5 * (1 - eout(clamp(t / 0.1, 0, 1)));
    screenText(['WHO CLIMBS OUT OF THE PIT?'], 'PIT?', '#EF4444', cx, v.y + 72, 62, endA, sc);
    { const mm = climbAt(t); ctx.save(); ctx.globalAlpha = endA * clamp(t / 0.15, 0, 1); ctx.translate(cx, v.y + 142);
      ctx.font = '700 22px Outfit'; ctx.letterSpacing = '5px'; ctx.textAlign = 'right'; ctx.textBaseline = 'middle'; ctx.fillStyle = 'rgba(235,240,245,0.85)'; ctx.fillText('CLIMBED', -14, 2); ctx.letterSpacing = '0px';
      ctx.font = '48px Anton'; ctx.textAlign = 'left'; ctx.lineJoin = 'round'; const s = `${mm.toFixed(1)} M`; ctx.strokeStyle = 'rgba(0,0,0,0.9)'; ctx.lineWidth = 7; ctx.strokeText(s, 0, 0); glow(ICE, 16, 0.9); ctx.fillStyle = ICE; ctx.fillText(s, 0, 0); noGlow(); ctx.restore(); }
    // small captions (one red word), above the subtitle zone
    screenText(['KEEP CLIMBING.'], 'CLIMBING.', '#EF4444', cx, v.y + 320, 56, win(t, 3.5, 4.6, 0.1), 1 + 0.4 * (1 - eout(sat((t - 3.5) / 0.1))));
    screenText(['THEY THREW STONES', 'TO BURY HIM.'], 'BURY', '#EF4444', cx, v.y + 340, 60, win(t, 10.4, 11.5, 0.12));
    // the end card: only the question
    const e = t - T_END;
    if (e >= 0) { ctx.fillStyle = `rgba(0,0,0,${0.78 * sat(e / 0.1)})`; ctx.fillRect(v.x, v.y, v.w, v.h);
      screenText(['WHICH ONE', 'ARE YOU?'], 'YOU?', ICE, cx, v.y + v.h * 0.47, 132, sat(e / 0.04), 1 + 2 * (1 - eout(sat(e / 0.1)))); }
  },
  audio() { return pitAudio(); },
};
function pitAudio() {
  const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
  const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
  impactAudio(add, smp);
  const VAC = [16.0, 18.45]; // the bass drops out before the break: storm muffled, heartbeat and breath up front
  for (let s = 0; s < VAC[0]; s += 5.5) smp(s, 'rain', 0, 0.85, { dur: Math.min(5.9, VAC[0] + 0.15 - s) });
  smp(VAC[0] - 0.05, 'rain', 0, 0.5, { dur: VAC[1] - VAC[0] + 0.2, lp: 420 });
  for (let s = VAC[1]; s < 27; s += 5.5) smp(s, 'rain', 0, 0.85, { dur: Math.min(5.9, 27 - s) });
  for (const [a, b] of [[0, 6], [6, 12], [12, VAC[0]], [VAC[1], 24.5], [24.5, 27]]) add(a, 'rumble', 0, 0.2, { dur: b - a + 0.1 });
  for (const b of BOLTS) { const big = b === T_FINAL, vac = b > VAC[0] && b < VAC[1]; smp(b + 0.03, 'crack', (hash(b) - 0.5) * 0.6, big ? 0.9 : vac ? 0.3 : 0.65, { dur: 1.4, lp: vac ? 500 : undefined }); if (!vac) smp(b + 0.15, 'rock_rumble', 0, big ? 0.8 : 0.4, { dur: 2.4 }); }
  for (const S of STN) { if (S.hail) { add(S.tL - 0.12, 'puff', 0, 0.35); continue; } const pan = S.by_ === 1 ? -0.35 : S.by_ === 2 ? 0.35 : 0; add(S.tR, 'puff', pan, 0.7); add(S.tR + 0.02, 'riser', 0, 0.18, { dur: Math.max(0.1, S.tL - S.tR - 0.02) }); }
  for (const W of WORDS) { add(W.tR || W.t0, 'riser', 0, 0.45, { dur: W.tL - (W.tR || W.t0) }); add(W.tR || W.t0, 'puff', 0, 0.9); smp(W.tB, 'rock_crash', 0, 0.8, { dur: 1.2 }); }
  add(0.0, 'whoomp', 0, 0.9);
  smp(1.5, 'laugh_group', 0, 0.5, { dur: 1.7, wet: 0.5 }); // the only laugh
  smp(0.45, 'strain', 0, 0.8, { dur: 0.7 }); smp(14.45, 'strain', 0, 1.0, { dur: 0.9 }); smp(18.5, 'strain', 0, 1.0, { dur: 1.0 }); // the only three grunts
  for (let s = 2.8; s < 3.28; s += 0.12) add(s, 'step', 0, 0.55);
  add(3.3, 'step', 0, 0.5); for (const tk of HOPS) { add(tk - 0.13, 'step', 0, 0.35); add(tk, 'step', 0, 0.5); }
  add(6.93, 'whoomp', 0, 0.7); add(7.42, 'step', 0, 0.6);
  add(9.02, 'tick', 0, 0.9); for (const tk of [10.2, 10.75, 11.2]) add(tk, 'tick', 0, 0.55);
  smp(18.47, 'rock_rumble', 0, 0.8, { dur: 0.55 }); for (let k = 0; k < 5; k++) add(18.48 + 0.04 * k, 'tick', 0, 0.8);
  add(19.0, 'whoomp', 0, 1.0);
  for (let s = 19.15; s < 20.25; s += 0.11) add(s, 'step', 0, 0.45);
  add(20.05, 'tick', 0, 0.9);
  add(21.0, 'whoomp', 0, 0.9); add(21.02, 'riser', 0, 0.3, { dur: 0.95 });
  add(T_LAND, 'whoomp', 0, 1.0); smp(T_SHAT, 'rock_rumble', 0, 1.0, { dur: 2.4 }); smp(T_SHAT + 0.02, 'rock_crash', 0, 0.7, { dur: 1.4 });
  for (let k = 0; k < 6; k++) add(T_SHAT + 0.05 + 0.08 * k, 'tick', (k % 2 ? 0.3 : -0.3), 0.7);
  for (const Bd of CHUNKS) { const s = chunkAt(Bd, 40); add(s.tHit, 'thud', Bd.p0[0] < 540 ? -0.3 : 0.3, 0.3); }
  add(T_END + 0.1, 'whoomp', 0, 0.9);
  for (let s = VAC[0] + 0.08; s < VAC[1] - 0.05; s += 0.74) add(s, 'heart', 0, 1.1);
  { const br = (a, b, per, g, f1, f2) => { for (let s = a; s < b; s += per) { if ([0.45, 14.45, 18.5].some((q) => Math.abs(s - q) < 0.45)) continue; add(s, 'breath', 0, g, { dur: 0.36, f: f1 }); add(s + per * 0.45, 'breath', 0, g * 0.85, { dur: 0.48, f: f2 }); } };
    br(1.0, 2.4, 0.7, 0.55, 1300, 760); br(15.0, 18.3, 0.62, 1.15, 1250, 700); br(19.2, 20.9, 0.55, 1.0, 1350, 780); br(24.6, 25.9, 1.3, 0.55, 1150, 700); }
  return ev;
}

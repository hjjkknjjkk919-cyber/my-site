/* MUD 3D — "EVERY STONE THROWN AT YOU IS A STEP" (30 s, one 9:16 frame).
   True perspective on Canvas 2D: project3D(x, y, z) about a moving eye (dolly + micro-orbit); extruded faceted cliffs lit by lightning,
   rotating polyhedral stones, four depth planes (sky + far canyon / cliffs + characters / mist + sparks / foreground crags + close rain).
   EGO (gold, crown) and ENVY (silver) throw stones from the undercut left cliff; every stone sticks in the 72-degree right wall and becomes
   a hold; DISCIPLINE climbs them, walks to the summit edge; the overhang under EGO and ENVY shears off and drops them into the pit. */
'use strict';
const ICE = '#00F0FF', HERO_C = '#8EEBFF', EGO_C = '#FFD700', ENVY_C = '#9EA7B3';
const kfs = (keys, t) => { // keyframed scalar, sine easing
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], sine((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])));
  return keys[keys.length - 1][1];
};
const kfp = (keys, t) => { // keyframed 2D point, sine easing
  if (t <= keys[0][0]) return keys[0][1].slice();
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) { const u = sine((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])), a = keys[i - 1][1], b = keys[i][1]; return [lerp(a[0], b[0], u), lerp(a[1], b[1], u)]; }
  return keys[keys.length - 1][1].slice();
};

// ------------------------------------------------------------------ 3D: perspective about the eye E (plane coords), eye at z = -D
const V3 = { ex: 400, ey: 1100, D: 1700 };
let ZOOM = 1;
const kz = (z) => V3.D / (V3.D + z);
function project3D(x, y, z) { const k = V3.D / (V3.D + z); return [V3.ex + (x - V3.ex) * k, V3.ey + (y - V3.ey) * k]; }
const P3 = (p) => project3D(p[0], p[1], p[2]);
function planeAt(z) { const k = kz(z); ctx.translate(V3.ex * (1 - k), V3.ey * (1 - k)); ctx.scale(k, k); }
const LL = vnorm([-0.45, -0.8, -0.42]), LM = vnorm([0.4, -0.55, -0.7]); // lightning (from the sky), moon

// ------------------------------------------------------------------ the gorge: undercut left cliff (EGO, ENVY), 72-degree right wall up to a mesa summit
const FL = FLOOR, HL = 560, TOPL = FL - HL, XW = 420, HT = 666, TOPR = FL - HT;
const A72 = 72 * Math.PI / 180, UW = [Math.cos(A72), -Math.sin(A72)], NW = [-Math.sin(A72), -Math.cos(A72)];
const XR = XW + HT / Math.tan(A72), SLEN = HT / Math.sin(A72), XE = XR + 236; // XE: far edge of the summit
const WP = (s, n = 0) => [XW + UW[0] * s + NW[0] * n, FL + UW[1] * s + NW[1] * n];
const ZF = -60, ZB = 1100, ZC = -30, ZS = [ZF, -12, 50, 140, 260, 420, 620, 850, ZB];
const T_MEGA = 26.2, T_CRACK = 25.5, T_FLASH = 27.5, T_SLIP = 18.8, T_CATCH = 19.0;

const POLY_R = (() => {
  const p = [[XW, FL]];
  for (let s = 28; s < SLEN - 12; s += 28) p.push(WP(s, (hash(s * 0.37) - 0.5) * 3));
  p.push([XR - 3, TOPR + 4], [XR + 3, TOPR]);
  for (let x = XR + 40; x < XE - 10; x += 40) p.push([x, TOPR + (hash(x) - 0.5) * 1.2]);
  p.push([XE, TOPR + 2], [XE + 26, TOPR + 70], [XE + 14, TOPR + 160], [XE + 64, TOPR + 290], [XE + 94, TOPR + 430], [XE + 164, FL - 90], [XE + 204, FL]);
  return p;
})();
const SHEAR = [[-170, TOPL], [-150, TOPL + 40], [-163, TOPL + 85], [-128, TOPL + 130], [-141, TOPL + 175], [-108, TOPL + 210], [-95, TOPL + 240]];
const LTOP = []; for (let x = -900; x < -170; x += 60) LTOP.push([x, TOPL + (hash(x * 0.3) - 0.5) * 1.5]);
const OVER = [[-120, TOPL], [-60, TOPL], [0, TOPL], [75, TOPL], [86, TOPL + 22], [72, TOPL + 50], [30, TOPL + 72], [-20, TOPL + 110], [-62, TOPL + 165], [-88, TOPL + 210]];
const UNDER = [[-95, TOPL + 240], [-80, TOPL + 340], [-62, TOPL + 430], [-48, TOPL + 510], [-40, FL]];
const POLY_LA = [[-900, FL], ...LTOP, [-170, TOPL], ...OVER, ...UNDER];
const POLY_LB = [[-900, FL], ...LTOP, ...SHEAR, ...UNDER.slice(1)];
const CHUNK = [[-170, TOPL], ...OVER, ...SHEAR.slice().reverse().slice(0, -1)];

// ------------------------------------------------------------------ meshes: faceted side walls (per triangle), jittered cap facets, the floor
function triOf(v, n, seed) {
  const c = [(v[0][0] + v[1][0] + v[2][0]) / 3, (v[0][1] + v[1][1] + v[2][1]) / 3, (v[0][2] + v[1][2] + v[2][2]) / 3];
  const h = hash(seed * 1.37 + c[0] * 0.013 + c[1] * 0.007 + c[2] * 0.011);
  return { v, n, c, amb: 0.1 + 0.13 * h + 0.22 * Math.max(0, vdot(n, LM)), lit: Math.max(0, vdot(n, LL)), fog: clamp((c[2] - 60) / (ZB - 60), 0, 1) * 0.78, wet: 0 };
}
function buildSolid(poly, seed, J) {
  const n = poly.length; let A = 0;
  for (let i = 0; i < n; i++) { const a = poly[i], b = poly[(i + 1) % n]; A += a[0] * b[1] - b[0] * a[1]; }
  const sg = A > 0 ? 1 : -1;
  const en = poly.map((a, i) => { const b = poly[(i + 1) % n], d = [b[0] - a[0], b[1] - a[1]], L = Math.hypot(d[0], d[1]) || 1; return [sg * d[1] / L, -sg * d[0] / L]; });
  const vn = poly.map((_, i) => { const a = en[(i - 1 + n) % n], b = en[i], m = [a[0] + b[0], a[1] + b[1]], L = Math.hypot(m[0], m[1]) || 1; return [m[0] / L, m[1] / L]; });
  const G = poly.map((p, i) => ZS.map((z, s) => {
    const fl = p[1] >= FL - 0.5, j = s === 0 || fl ? 0 : (hash(i * 13.1 + s * 7.7 + seed) - 0.5) * J * Math.min(1, s / 2);
    const zj = s === 0 || s === ZS.length - 1 ? 0 : (hash(i * 3.3 + s * 5.1 + seed) - 0.5) * 34;
    return [p[0] + vn[i][0] * j, fl ? p[1] : p[1] + vn[i][1] * j, z + zj];
  }));
  const tris = [];
  for (let i = 0; i < n; i++) {
    const i1 = (i + 1) % n;
    if (poly[i][1] >= FL - 0.5 && poly[i1][1] >= FL - 0.5) continue; // the base sits on the floor
    if (Math.abs(poly[i][0] + 900) < 1 && Math.abs(poly[i1][0] + 900) < 1) continue;
    for (let s = 0; s < ZS.length - 1; s++) {
      const A0 = G[i][s], B0 = G[i1][s], C0 = G[i1][s + 1], D0 = G[i][s + 1];
      for (const v of [[A0, B0, C0], [A0, C0, D0]]) {
        let nr = vnorm(vcross(vsub(v[1], v[0]), vsub(v[2], v[0])));
        if (nr[0] * en[i][0] + nr[1] * en[i][1] < 0) nr = vmul(nr, -1);
        tris.push(triOf(v, nr, seed + i * 31 + s * 7));
      }
    }
  }
  return { poly, tris, cap: buildCap(poly, seed) };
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
function buildFloor() {
  const tris = [];
  const add = (x0, x1, nx, zs, seed) => {
    for (let i = 0; i < nx; i++) for (let s = 0; s < zs.length - 1; s++) {
      const xa = lerp(x0, x1, i / nx), xb = lerp(x0, x1, (i + 1) / nx), za = zs[s], zb = zs[s + 1];
      const j = (x, z) => [x, FL + (hash(x * 0.071 + z * 0.033 + seed) - 0.5) * 3, z];
      const A = j(xa, za), B = j(xb, za), C = j(xb, zb), D = j(xa, zb);
      for (const v of [[A, B, C], [A, C, D]]) {
        let nr = vnorm(vcross(vsub(v[1], v[0]), vsub(v[2], v[0]))); if (nr[1] > 0) nr = vmul(nr, -1);
        const T = triOf(v, nr, seed + i * 7 + s * 3); T.amb = 0.26 + 0.1 * noise(T.c[0] * 0.011 + seed) + 0.08 * noise(T.c[2] * 0.009 + 7) + 0.04 * hash(T.c[0] * 0.3 + T.c[2]); tris.push(T);
      }
    }
  };
  add(-900, 1600, 34, [-780, -560, -400, -280, -180, -110, ZF], 1); // the mud apron in front of the gorge
  add(-60, XW + 24, 14, ZS, 5); // the pit floor between the cliffs
  return tris;
}
const RIGHT = buildSolid(POLY_R, 11, 9), LEFT_A = buildSolid(POLY_LA, 23, 10), LEFT_B = buildSolid(POLY_LB, 23, 10), FLOOR_T = buildFloor();
const STRATA = (() => { // etched concentric geological rings on the right cliff face
  const p = new Path2D(), c = [XR + 140, FL + 250];
  for (let k = 0; k < 17; k++) { const rx = 150 + 44 * k, ry = rx * 0.58; for (let q = 0; q <= 90; q++) { const a = Math.PI + q / 90 * Math.PI, j = 1 + 0.025 * noise(q * 0.7 + k * 5); const x = c[0] + Math.cos(a) * rx * j, y = c[1] + Math.sin(a) * ry * j; q ? p.lineTo(x, y) : p.moveTo(x, y); } }
  return p;
})();
const CRACKS = (() => { // the fracture web across the undercut left cliff: [polyline, start delay]
  const L = [[SHEAR, 0]];
  SHEAR.forEach((p, n) => { for (let b = 0; b < 3; b++) { let q = p.slice(), ang = (hash(n * 5 + b) - 0.5) * 2.6 + (b === 1 ? Math.PI : 0); const pts = [q.slice()];
    for (let k = 0; k < 6; k++) { ang += (hash(n * 9 + b * 3 + k) - 0.5) * 0.9; const l = 12 + 16 * hash(n + b * 7 + k * 3); q = [q[0] + Math.cos(ang) * l, q[1] + Math.sin(ang) * l]; pts.push(q.slice()); }
    L.push([pts, 0.08 + 0.05 * n + 0.08 * b]); } });
  for (let k = 0; k < 3; k++) { const r = 40 + 34 * k, pts = []; for (let q = 0; q <= 14; q++) { const a = -1.2 + q / 14 * 2.6; pts.push([-120 + Math.cos(a) * r + (hash(q + k * 20) - 0.5) * 8, TOPL + 120 + Math.sin(a) * r * 0.9]); } L.push([pts, 0.32 + 0.1 * k]); }
  return L;
})();

// ------------------------------------------------------------------ lightning
const BOLTS = [0.12, 2.5, 5.55, 11.7, 14.3, 18.25, 21.3, 24.4, T_FLASH];
function LF(t) {
  let s = 0.04 + 0.03 * Math.max(0, noise(t * 3.1));
  for (const b of BOLTS) { const a = t - b, big = b === T_FLASH ? 1.7 : 1; if (a < 0 || a > 0.7) continue; s += big * Math.exp(-a * 7) * (0.6 + 0.4 * Math.cos(a * 70)) + (a > 0.09 && a < 0.15 ? 0.45 * big : 0); }
  return Math.min(1.5, s);
}

// ------------------------------------------------------------------ stones: hexagonal bipyramids (8 vertices, 12 shaded faces), rotating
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
// draws the stone in plane coords (the caller's transform is the world plane); returns the projected visible faces (for clipping)
function drawStone3D(S, c, M, lf, opt = {}) {
  const Wv = S.v.map((p) => vadd(c, mulM(M, p))), E = [V3.ex, V3.ey, -V3.D], out = [];
  for (const fc of S.f) {
    const a = Wv[fc[0]], b = Wv[fc[1]], d = Wv[fc[2]], cen = vmul(vadd(vadd(a, b), d), 1 / 3);
    let n = vnorm(vcross(vsub(b, a), vsub(d, a))); if (vdot(n, vsub(cen, c)) < 0) n = vmul(n, -1);
    if (vdot(n, vsub(E, cen)) <= 0) continue;
    out.push({ p: [P3(a), P3(b), P3(d)], n, dd: vdot(vsub(cen, E), vsub(cen, E)) });
  }
  out.sort((p, q) => q.dd - p.dd);
  const tone = S.tone * (opt.tone || 1), cy = opt.cyan || 0;
  ctx.lineJoin = 'round';
  for (const F of out) {
    const am = 0.3 + 0.55 * Math.max(0, vdot(F.n, LM)), li = lf * Math.pow(Math.max(0, vdot(F.n, LL)), 1.3);
    let r = (40 + 52 * am) * tone, g = (36 + 46 * am) * tone, b = (34 + 42 * am) * tone;
    r += 215 * li; g += 232 * li; b += 255 * li; r = lerp(r, 0, cy * 0.4); g = lerp(g, 240, cy * 0.5); b = lerp(b, 255, cy * 0.5);
    ctx.fillStyle = `rgb(${clamp(r, 0, 255) | 0},${clamp(g, 0, 255) | 0},${clamp(b, 0, 255) | 0})`;
    ctx.strokeStyle = `rgba(10,10,12,0.55)`; ctx.lineWidth = Math.max(0.35, 0.9 / ZOOM);
    ctx.beginPath(); ctx.moveTo(F.p[0][0], F.p[0][1]); ctx.lineTo(F.p[1][0], F.p[1][1]); ctx.lineTo(F.p[2][0], F.p[2][1]); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
  if (opt.blood > 0.01 && out.length) { // his blood on the stone: a smear where the fingers held it, two runs down its face (clipped to the stone)
    ctx.save(); ctx.beginPath(); for (const F of out) { ctx.moveTo(F.p[0][0], F.p[0][1]); ctx.lineTo(F.p[1][0], F.p[1][1]); ctx.lineTo(F.p[2][0], F.p[2][1]); ctx.closePath(); } ctx.clip();
    const g0 = opt.gp || P3(c), k = opt.blood, rr = S.r;
    ctx.fillStyle = rgba('#7E0A12', 0.85 * k); ctx.beginPath(); ctx.ellipse(g0[0], g0[1] + rr * 0.12, rr * 0.55, rr * 0.3, -0.35, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rgba('#B3121B', 0.7 * k); ctx.beginPath(); ctx.ellipse(g0[0] - rr * 0.1, g0[1] + rr * 0.05, rr * 0.3, rr * 0.15, -0.35, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = rgba('#8C0B12', 0.8 * k); ctx.lineCap = 'round';
    for (let q = 0; q < 2; q++) { const x = g0[0] - rr * 0.25 + q * rr * 0.4, l = rr * (0.5 + 0.5 * q) * sat(k * 1.4); ctx.lineWidth = rr * 0.09; ctx.beginPath(); ctx.moveTo(x, g0[1] + rr * 0.15); ctx.quadraticCurveTo(x + rr * 0.05, g0[1] + rr * 0.15 + l * 0.6, x - rr * 0.02, g0[1] + rr * 0.15 + l); ctx.stroke(); }
    ctx.restore();
  }
  return out;
}

// ------------------------------------------------------------------ throws: EGO and ENVY alternate; each stone sticks in the wall at arc length s
const THR = [{ t: 3.5, by: 1, s: 200 }, { t: 4.8, by: 2, s: 285 }, { t: 6.0, by: 1, s: 370 }, { t: 8.2, by: 2, s: 455 }, { t: 9.4, by: 1, s: 540 }, { t: 10.6, by: 2, s: 625 }];
THR.forEach((S, j) => { S.rel = S.t - 0.65; S.shape = mkStone(40 + j * 7, 12.5 + 2.5 * hash(j * 3.3)); S.c = [...WP(S.s, 6.5), ZC]; S.spin = [5 + 6 * hash(j), 7 + 5 * hash(j + 4), 4 + 6 * hash(j + 8)]; S.M = null; });
const MUDSTONE = { t: 0.45, t0: -0.35, shape: mkStone(9, 15), from: [-420, 260, -220], c: [352, FL - 6, ZC - 42], spin: [6, 9, 4] };
const REL = { 1: THR.filter((S) => S.by === 1).map((S) => S.rel), 2: THR.filter((S) => S.by === 2).map((S) => S.rel) };
const restM = (S) => rotM(S.spin[0] * 0.65, S.spin[1] * 0.65, S.spin[2] * 0.65);

// ------------------------------------------------------------------ the hero: prone in the mud, push-up, climb hold to hold, pull-over, three strides, turns
const HERO = { i: 0, C: CH_PAT, x: 0, color: HERO_C }, EGO = { i: 1, C: CH_EGO, x: 0, color: EGO_C }, ENVY = { i: 2, C: CH_EGO, x: 0, color: ENVY_C };
const G = [9.0, 10.9, 12.8, 14.7, 17.3, 20.1, 21.9], HS = [200, 285, 370, 455, 540, 625, 700], G8 = 22.5;
const gripW = (k) => (k === 'palm' ? WP(105, 12) : k <= 6 ? WP(HS[k - 1] + 7, 16) : k === 7 ? [XR + 5, TOPR - 4] : [XR + 34, TOPR - 4]);
const footW = (j) => WP(HS[j - 1] + 13, 12);
const rotV = (d, a) => { const c = Math.cos(a), s = Math.sin(a); return [c * d[0] + s * d[1], -s * d[0] + c * d[1]]; }; // world delta -> figure frame
function solveBody(L, P, key, at) { // places the figure so that its pelvis / shoulder centre lands on a world point
  P.x = 0; P.yo = 0;
  const R1 = rig(L, L.C, P), a = R1[key], dx = at[0] - a[0], dy = at[1] - a[1];
  P.x += dx; P.yo += dy;
  return { P, rot: P.rot || 0, sh: R1.sh.map((p) => [p[0] + dx, p[1] + dy]), pv: [R1.pel[0] + dx, R1.pel[1] + dy] };
}
function setFeet(B, P, F, lat = 7) { // world ankle targets -> figure frame (yaw = +-SIDE)
  const s = P.s, dir = Math.sin(P.yaw) >= 0 ? 1 : -1;
  P.feet = F.map((f, i) => { const d = rotV([f[0] - B.pv[0], f[1] - B.pv[1]], B.rot), p0 = [B.pv[0] + d[0], B.pv[1] + d[1]]; return [(i ? 1 : -1) * lat, (FL + P.yo - p0[1]) / s, (p0[0] - P.x) / s * dir]; });
}
const clampArm = (v, lo = 37) => { const l = vlen(v); return l < lo ? vmul(v, lo / l) : v; };
function handVec(B, i, T) { const s = B.P.s, dir = Math.sin(B.P.yaw) >= 0 ? 1 : -1, d = rotV([T[0] - B.sh[i][0], T[1] - B.sh[i][1]], B.rot); return clampArm([(i ? 1 : -1) * 3, -d[1] / s, d[0] / s * dir]); }
const breathK = (t) => 0.5 + 0.5 * Math.sin(t * 2 * Math.PI * (t < 7.2 ? 0.62 : t < 23.5 ? 0.95 : 0.7));
const pullK = (t) => { let k = 0; for (const g of G) k = Math.max(k, Math.sin(Math.PI * ramp(t, g + 0.1, g + 0.9))); return k; };
function climbS(t) {
  let s = 145;
  for (let k = 1; k <= 7; k++) { const g = G[k - 1]; s = lerp(s, k < 7 ? HS[k - 1] + 30 : 722, sine(ramp(t, g + 0.1, g + 0.9))); }
  return s - 40 * eout(ramp(t, T_SLIP, T_CATCH)) * (1 - sine(ramp(t, T_CATCH + 0.25, T_CATCH + 0.9)));
}
const BC = new Map();
function heroBody(t) {
  const key = Math.round(t * 600); if (BC.has(key)) return BC.get(key); if (BC.size > 8000) BC.clear();
  const P = basePose(HERO), br = breathK(t);
  P.bar = 'none'; P.handW = [1, 1]; P.kneeOut = 0.4; P.pivot = 'pel'; P.yaw = SIDE; P.eyes = 'slit'; P.mouth = 0.2;
  P.blink = blinkAt(t, 3.4, 0.7);
  let akey = 'pel', at, rot = 0, ph;
  if (t < 7.2) { // face-down in the mud, breathing; lifts his head toward the wall
    ph = 'prone'; const lift = sine(ramp(t, 6.2, 6.9));
    rot = Math.PI / 2 - 0.08 - 0.07 * lift; at = [292, FL - 10];
    P.d = 0.04; P.lean = -0.05; P.headPitch = 0.05 - 0.6 * lift; P.shrug = 1.2 + 1.8 * br;
    P.eyes = t < 1.6 ? 'dull' : t < 6.2 ? 'slit' : 'angry'; P.mouth = 0.22 + 0.18 * br;
  } else if (t < 8.6) { // push-up: palms press, chest rises, one knee forward, stands
    ph = 'push';
    at = kfp([[7.2, [292, FL - 10]], [7.45, [293, FL - 22]], [7.75, [292, FL - 30]], [8.02, [318, FL - 58]], [8.2, [332, FL - 64]], [8.6, [344, FL - 104]]], t);
    rot = kfs([[7.2, Math.PI / 2 - 0.15], [7.45, 1.3], [7.75, 1.08], [8.02, 0.55], [8.2, 0.24], [8.6, 0.04]], t);
    P.d = kfs([[7.2, 0.04], [7.75, 0.05], [8.02, 0.55], [8.2, 0.7], [8.6, 0.06]], t); P.lean = -0.44 * P.d + 0.04;
    P.headPitch = kfs([[7.2, -0.55], [7.75, -0.5], [8.2, -0.15], [8.6, -0.05]], t); P.shrug = 1.4 + 2.2 * win(t, 7.3, 8.2, 0.2) + 1.2 * br;
    P.eyes = 'angry'; P.mouth = 0.2 + 0.45 * win(t, 7.7, 8.15, 0.1);
  } else if (t < 9.05) { // two steps to the wall, leaning into it
    ph = 'walkin'; const e = heroBody(9.05);
    at = kfp([[8.6, [344, FL - 104]], [9.05, e.pv]], t); rot = kfs([[8.6, 0.04], [9.05, 0.3]], t);
    P.d = kfs([[8.6, 0.06], [9.05, 0.22]], t); P.lean = -0.44 * P.d + 0.04; P.headPitch = kfs([[8.6, -0.05], [9.05, -0.45]], t); P.eyes = 'angry'; P.mouth = 0.2; P.shrug = 1.4 + 1.2 * br;
  } else if (t < 22.8) { // climbing: shoulders 34 units off the wall at arc length climbS(t)
    ph = 'climb'; const pk = pullK(t), sl = eout(ramp(t, T_SLIP, T_CATCH)) * (1 - sine(ramp(t, T_CATCH + 0.25, T_CATCH + 0.9)));
    akey = 'sc'; at = WP(climbS(t), 34); rot = 0.3 + 0.1 * sl;
    P.d = 0.22 + 0.2 * pk; P.lean = -0.44 * P.d + 0.04; P.headPitch = -0.45 + 0.22 * pk + 0.3 * sl; P.shrug = 1.5 + 2.4 * pk + 1.0 * br;
    P.eyes = sl > 0.05 ? (t < T_CATCH ? 'wide' : 'scream') : 'angry'; P.mouth = 0.16 + 0.34 * pk + 0.4 * sl; P.roll = 0.014 * Math.sin(t * 41) * ramp(t, 13, 22);
  } else if (t < 23.9) { // pull-over: hips over the lip, a knee onto the summit, stands
    ph = 'mantle'; const e = heroBody(22.79);
    at = kfp([[22.8, e.pv], [23.1, [XR + 2, TOPR - 8]], [23.45, [XR + 30, TOPR - 62]], [23.9, [XR + 45, TOPR - 104]]], t);
    rot = kfs([[22.8, 0.3], [23.1, 0.65], [23.45, 0.22], [23.9, 0.02]], t);
    P.d = kfs([[22.8, 0.22], [23.1, 0.5], [23.45, 0.75], [23.9, 0.06]], t); P.lean = -0.44 * P.d + 0.04;
    P.headPitch = kfs([[22.8, -0.3], [23.3, 0.05], [23.9, -0.08]], t); P.shrug = 1.5 + 2.6 * win(t, 22.85, 23.6, 0.15) + br;
    P.eyes = t > 23.25 && t < 23.7 ? 'scream' : 'angry'; P.mouth = 0.2 + 0.45 * win(t, 23.3, 23.7, 0.1);
  } else if (t < 25.1) { // three strides along the summit to its far edge
    ph = 'walk'; const u = ramp(t, 23.95, 25.0), stp = Math.abs(Math.sin(u * 3 * Math.PI));
    at = [lerp(XR + 45, XR + 178, sine(u) * 0.15 + u * 0.85), TOPR - 103 + 3.5 * stp]; rot = 0.02;
    P.d = 0.05 + 0.05 * stp; P.lean = -0.02; P.headPitch = -0.06; P.eyes = 'slit'; P.mouth = 0.08; P.shrug = 1.2 + 0.8 * br;
  } else { // at the edge: turns, watches the cliff go, stands in the light
    ph = 'stand'; at = [XR + 178, TOPR - 104 + 0.8 * br]; rot = 0;
    P.yaw = lerp(SIDE, -0.85, sine(ramp(t, 25.15, 25.6))); P.d = 0.05; P.lean = 0.0;
    P.headPitch = 0.28 * win(t, 25.6, 27.6, 0.4) - 0.1 * sine(ramp(t, 27.7, 28.6)); P.eyes = 'slit'; P.mouth = 0.05; P.shrug = 1.0 + 1.6 * br;
  }
  P.rot = rot;
  const B = solveBody(HERO, P, akey, at); B.ph = ph;
  BC.set(key, B); return B;
}
// feet: world tracks (prone / push-up / mantle / walk) or the climbing plan (stone, smear on the wall, floor)
function stepTrack(tr, t, lift = 10) {
  let p = tr[0][2];
  for (let k = 1; k < tr.length; k++) { const [a, b, q] = tr[k]; if (t <= a) break; const u = ramp(t, a, b), e = sine(u); if (u < 1) return [lerp(p[0], q[0], e), lerp(p[1], q[1], e) - lift * Math.sin(Math.PI * u)]; p = q; }
  return p.slice();
}
const FT_PUSH = [
  [[0, 0, [196, FL - 6]], [7.9, 8.18, [262, FL - 9]], [8.25, 8.5, [336, FL - 5]], [8.62, 8.82, [XW - 24, FL - 5]]],
  [[0, 0, [202, FL - 6]], [7.7, 8.1, [352, FL - 5]], [8.82, 8.98, [XW - 9, FL - 5]]],
];
const FT_CLIMB = [
  [[0, 'floor'], [9.8, 'smear', 0.3], [11.8, 1], [13.3, 'smear', 0.25], [15.6, 3], [17.8, 'smear', 0.25], [21.0, 5], [22.35, 'smear', 0.25]],
  [[0, 'floor'], [9.5, 'smear', 0.3], [13.7, 2], [15.2, 'smear', 0.25], [18.2, 4], [T_SLIP, 'smear', 0.16], [19.45, 4, 0.3], [20.6, 'smear', 0.25], [22.5, 6, 0.28]],
];
const FT_TOP = [
  [[0, 0, [0, 0]], [22.95, 23.3, [XR + 20, TOPR - 5]], [23.95, 24.3, [XR + 100, TOPR - 5]], [24.65, 25.0, [XR + 186, TOPR - 5]]],
  [[0, 0, [0, 0]], [23.05, 23.4, [XR - 18, TOPR + 16]], [23.55, 23.85, [XR + 52, TOPR - 5]], [24.3, 24.65, [XR + 170, TOPR - 5]]],
];
function smearPt(f, B) {
  const r = B.rot, q = [B.pv[0] - 100 * Math.sin(r), B.pv[1] + 100 * Math.cos(r)], s = (q[0] - XW) * UW[0] + (q[1] - FL) * UW[1] + (f ? 6 : -8);
  return s < 10 ? [XW - 15 + (f ? 6 : -9), FL - 5] : WP(s, 10);
}
function resolveFoot(sp, f, B) { return sp === 'floor' ? [f ? XW - 9 : XW - 24, FL - 5] : sp === 'smear' ? smearPt(f, B) : footW(sp); }
function heroFeet(t, B) {
  if (t < 9.05) return [0, 1].map((f) => stepTrack(FT_PUSH[f], t, 9));
  if (t < 22.8) return [0, 1].map((f) => {
    const K = FT_CLIMB[f]; let cur = 0; for (let k = 1; k < K.length; k++) if (t >= K[k][0]) cur = k;
    const tg = resolveFoot(K[cur][1], f, B); if (cur === 0) return tg;
    const u = ramp(t, K[cur][0], K[cur][0] + (K[cur][2] || 0.28)); if (u >= 1) return tg;
    const fr = resolveFoot(K[cur - 1][1], f, B), e = sine(u), l = 12 * Math.sin(Math.PI * u);
    return [lerp(fr[0], tg[0], e) + NW[0] * l, lerp(fr[1], tg[1], e) + NW[1] * l];
  });
  if (t < 25.1) return [0, 1].map((f) => { const tr = FT_TOP[f].slice(); tr[0] = [0, 0, f ? footW(6) : smearPt(0, heroBody(22.79))]; return stepTrack(tr, t, 12); });
  return null;
}
// hands: grip a hold, or travel between holds in the figure frame (swinging out to the side, never folding the elbow past 115)
const HPLAN = [
  [['hang', -1, 8.6], ['move', 8.6, 8.95, 'hang', 'palm'], ['grip', 8.95, 9.35, 'palm'], ['move', 9.35, 10.9, 'palm', 2], ['grip', 10.9, 13.15, 2], ['move', 13.15, 14.7, 2, 4], ['grip', 14.7, 17.65, 4], ['move', 17.65, 20.1, 4, 6], ['grip', 20.1, 22.25, 6], ['move', 22.25, G8, 6, 8], ['grip', G8, 99, 8]],
  [['hang', -1, 8.6], ['move', 8.6, 9.0, 'hang', 1], ['grip', 9.0, 11.25, 1], ['move', 11.25, 12.8, 1, 3], ['grip', 12.8, 15.05, 3], ['move', 15.05, 17.3, 3, 5], ['grip', 17.3, 20.45, 5], ['move', 20.45, 21.9, 5, 7], ['grip', 21.9, 99, 7]],
];
const vecAt = (i, spec, tt) => (spec === 'hang' ? hangOff(HERO.C, i ? 1 : -1) : handVec(heroBody(tt), i, gripW(spec)));
function planHand(i, t, B) {
  const sg = i ? 1 : -1;
  for (const [type, a, b, x, y] of HPLAN[i]) {
    if (t < a || t >= b) continue;
    if (type === 'hang') return { v: hangOff(HERO.C, sg), k: 0 };
    if (type === 'grip') return { v: handVec(B, i, gripW(x)), k: x };
    const u = ramp(t, a, b), e = sine(u), s = Math.sin(Math.PI * u), v0 = vecAt(i, x, a), v1 = vecAt(i, y, b);
    return { v: clampArm(vadd(vlerp(v0, v1, e), [sg * 30 * s, 6 * s, -4 * s])), k: 0 };
  }
  return { v: hangOff(HERO.C, sg), k: 0 };
}
function heroHand(i, t, B) {
  const sg = i ? 1 : -1, C = HERO.C;
  if (t < 7.2) { const dig = 6 * sine(ramp(t, 5.3, 5.9)); return { v: handVec(B, i, [B.pv[0] + (i ? 100 : 92) - dig, FL - 4]), k: 0 }; }
  if (t < 8.6) {
    const slide = sine(ramp(t, 7.2, 7.45)), px = [lerp(B.pv[0] + 92, 352, slide), lerp(B.pv[0] + 100, 360, slide)][i];
    let v = handVec(B, i, [t < 7.45 ? px : [352, 360][i], FL - 4]);
    const off = sine(ramp(t, 7.78, 8.15)), knee = [lerp(hangOff(C, sg)[0], 0, 0), 0, 0];
    v = arcLerp(v, i ? [sg * 8, -30, 34] : hangOff(C, sg), off); v = arcLerp(v, hangOff(C, sg), sine(ramp(t, 8.2, 8.55))); void knee;
    return { v: clampArm(v), k: 0 };
  }
  if (t < 23.12) {
    const r = planHand(i, t, B);
    if (i === 0) { const w = sine(ramp(t, T_SLIP - 0.03, T_CATCH)) * (1 - sine(ramp(t, 19.4, 20.05))); if (w > 0) { r.v = arcLerp(r.v, handVec(B, 0, gripW(4)), w); if (w > 0.9) r.k = 4; } }
    return r;
  }
  if (t < 23.9) { const g = handVec(B, i, gripW(i ? 7 : 8)); return { v: clampArm(arcLerp(g, hangOff(C, sg), sine(ramp(t, 23.12, 23.7)))), k: 0 }; }
  return { v: 'hang', k: 0 };
}
const HC = new Map();
function heroPose(t) {
  const key = Math.round(t * 600); if (HC.has(key)) return HC.get(key); if (HC.size > 4000) HC.clear();
  const B = heroBody(t), P = Object.assign({}, B.P);
  const F = heroFeet(t, B);
  if (F) setFeet(B, P, F); else P.feet = [[-9, 5, 8], [9, 5, -8]];
  const H = [0, 1].map((i) => heroHand(i, t, B));
  P.handAlt = H.map((h) => h.v);
  if (B.ph === 'walk') { const u = ramp(t, 23.95, 25.0); P.swing = [12 * Math.sin(u * 3 * Math.PI), -12 * Math.sin(u * 3 * Math.PI)]; }
  const R = rig(HERO, HERO.C, P);
  const out = { P, R, grip: H.map((h) => h.k), B };
  HC.set(key, out); return out;
}

// ------------------------------------------------------------------ EGO and ENVY on the overhang
const X0 = { 1: 6, 2: -58 }, XLAND = { 1: 168, 2: 150 }, PILLAR_TOP = [-24, TOPL - 100];
function laughMod(P, t, k, ph) {
  if (k <= 0) return;
  const sh = Math.abs(Math.sin(2 * Math.PI * 4.2 * t + ph));
  P.bob += 2.2 * sh * k; P.lean -= 0.2 * k * (0.55 + 0.45 * sh); P.headPitch -= 0.34 * k;
  P.mouth = Math.max(P.mouth, k * (0.45 + 0.55 * sh)); if (k > 0.5) P.eyes = 'laugh';
}
const RC = new Map();
function rimPose(L, t) {
  const key = L.i * 1e7 + Math.round(t * 600); if (RC.has(key)) return RC.get(key); if (RC.size > 6000) RC.clear();
  const C = L.C, P = basePose(L), envy = L === ENVY;
  P.bar = 'none'; P.handW = [1, 1]; P.kneeOut = 0.35; P.pivot = 'feet'; P.yaw = SIDE; P.s = envy ? 0.94 : 1.02;
  const ck = sine(ramp(t, T_CRACK + 0.05, T_CRACK + 0.45));
  let x = X0[L.i] - 7 * ck + (envy ? 0.8 * Math.sin(t * 9) : 0);
  P.x = x; P.yo = -(FL - TOPL); walkLegs(P, C, 0, 0); P.feet = [[-8, 5, -7], [8, 5, 7]];
  P.handAlt = [hangOff(C, -1), hangOff(C, 1)];
  if (!envy) P.handAlt[0] = arcLerp([-10, 24, 30], hangOff(C, -1), sine(ramp(t, 23.4, 24.0))); // films him on a phone, lowers it when he reaches the top
  P.eyes = 'slit'; P.mouth = 0.08; P.headPitch = 0.3; P.lean = envy ? 0.14 : -0.06; P.blink = blinkAt(t, 3.1, envy ? 1.3 : 0.2);
  if (envy) { P.headRoll = 0.12; P.shrug = 1.2; }
  laughMod(P, t, envy ? win(t, 4.35, 5.25, 0.25) * 0.8 : win(t, 3.85, 5.3, 0.25), envy ? 1.7 : 0.3);
  if (t > 12.5 && t < T_CRACK) { P.eyes = t > 21 ? 'wide' : 'angry'; P.mouth = t > 21 ? 0.2 : 0.06; }
  let held = false;
  for (const r of REL[L.i]) { // reach back to the rock pile, stone at the hip, wind-up, release, follow-through
    const tt = t - r; if (tt < -1.05 || tt > 0.5) continue;
    let v = hangOff(C, 1);
    const pick = sine(ramp(tt, -1.05, -0.86)) * (1 - sine(ramp(tt, -0.8, -0.55)));
    if (pick > 0.001) { const R0 = rig(L, C, P), sh = R0.sh[1]; v = arcLerp(v, clampArm([3, (sh[1] - PILLAR_TOP[1]) / P.s, (PILLAR_TOP[0] - sh[0]) / P.s]), pick); }
    v = arcLerp(v, [4, -38, 10], sine(ramp(tt, -0.8, -0.5)));
    const raise = sine(ramp(tt, -0.25, -0.05)), rel = sine(ramp(tt, -0.05, 0.08));
    v = arcLerp(v, [6, -20, -34], sine(ramp(tt, -0.45, -0.25))); v = arcLerp(v, [8, 48, -16], sine(ramp(tt, -0.25, -0.05))); v = arcLerp(v, [12, 16, 50], rel); v = arcLerp(v, hangOff(C, 1), sine(ramp(tt, 0.12, 0.5)));
    P.handAlt[1] = v; P.lean += 0.18 * rel - 0.08 * raise + 0.25 * pick; P.d = 0.3 * pick; P.eyes = 'angry'; P.mouth = Math.max(P.mouth, 0.5 * raise + 0.4 * rel);
    held = tt > -0.82 && tt < 0.0;
  }
  if (ck > 0) { P.headPitch = lerp(P.headPitch, 0.8, ck); P.eyes = 'wide'; P.mouth = 0.35 * ck; P.handAlt = [0, 1].map((i) => arcLerp(P.handAlt[i], [(i ? 1 : -1) * 32, 10, 20], ck)); P.d = 0.25 * ck; }
  let rot = 0;
  if (t > T_MEGA + 0.02) { // carried down with the overhang: free fall, rotates flat, slams onto the pit floor
    const a = t - T_MEGA - 0.02, g = 1150, yl = FL - 11, dur = Math.sqrt(2 * (yl - TOPL) / g), u = sat(a / dur), b = a - dur;
    const pre = P.handAlt.slice(); fallPose(P, C, a, dur, envy, 1.4, 1); P.handAlt = [0, 1].map((i) => arcLerp(pre[i], P.handAlt[i], sine(ramp(a, 0, 0.18))));
    rot = (envy ? -1 : 1) * Math.PI / 2 * Math.pow(u, 1.7);
    P.x = lerp(x, XLAND[L.i], eout(u)); P.yo = Math.min(yl, TOPL + 0.5 * g * Math.min(a, dur) * Math.min(a, dur)) - FL;
    if (b > 0) P.yo -= 5 * Math.exp(-b * 9) * Math.abs(Math.sin(b * 20));
    P.eyes = b > 0.25 ? 'dull' : 'scream'; P.mouth = b > 0.25 ? 0.25 : 0.85; P.feet = [[-6, 5, 0], [6, 5, 0]];
  }
  P.rot = rot;
  const out = { P, R: rig(L, C, P), held };
  RC.set(key, out); return out;
}
const egoPose = (t) => rimPose(EGO, t), envyPose = (t) => rimPose(ENVY, t);

// ------------------------------------------------------------------ stones in flight / in the wall
function stoneAt(S, t) {
  if (t < S.rel) return null;
  if (t >= S.t) return { c: S.c, M: restM(S), fly: false };
  const R = (S.by === 1 ? egoPose : envyPose)(S.rel).R, h = R.hand[1], u = (t - S.rel) / (S.t - S.rel);
  const a = [h[0], h[1], ZC], b = S.c;
  return { c: [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 150 * 4 * u * (1 - u), ZC - 150 * 4 * u * (1 - u)], M: rotM(S.spin[0] * (u - 1) * 0.65 + S.spin[0] * 0.65, S.spin[1] * (u - 1) * 0.65 + S.spin[1] * 0.65, S.spin[2] * 0.65 * u), fly: true };
}
function mudStoneAt(t) {
  const S = MUDSTONE; if (t >= S.t) return { c: S.c, M: rotM(S.spin[0], S.spin[1], S.spin[2]), fly: false };
  const u = (t - S.t0) / (S.t - S.t0);
  return { c: [lerp(S.from[0], S.c[0], u), lerp(S.from[1], S.c[1], u * u), lerp(S.from[2], S.c[2], u)], M: rotM(S.spin[0] * u, S.spin[1] * u, S.spin[2] * u), fly: true };
}
const PILE = [[-26, TOPL - 26, ZC + 30, 28], [-23, TOPL - 66, ZC + 26, 21], [-34, TOPL - 90, ZC + 14, 10], [-14, TOPL - 92, ZC + 20, 11], [-24, TOPL - 101, ZC + 8, 9]].map((q, n) => ({ c: [q[0], q[1], q[2]], S: mkStone(200 + n * 5, q[3]), M: rotM(n * 1.3, n * 2.1, n * 0.7) }));
// the overhang shears into tumbling polyhedral boulders (most of them behind the plane of the bodies, a few in front, clear of them)
const BOULDERS = (() => {
  const B = [], inChunk = (x, y) => { let c = false; for (let i = 0, j = CHUNK.length - 1; i < CHUNK.length; j = i++) { const a = CHUNK[i], b = CHUNK[j]; if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
  let n = 0, q = 0;
  while (B.length < 17 && q < 4000) {
    q++; const x = -170 + 255 * hash(q * 3.7), y = TOPL + 240 * hash(q * 5.1); if (!inChunk(x, y)) continue;
    const front = n < 3, z = front ? ZF + 6 + 14 * hash(q) : ZC + 14 + 420 * Math.pow(hash(q * 7.9), 1.5), r = 13 + 22 * hash(q * 2.2) + z * 0.03;
    B.push({ p0: [x, y, z], v0: [front ? -40 + 30 * hash(q) : 50 + 170 * hash(q * 1.3), -40 + 70 * hash(q * 2.9), (hash(q * 4.4) - 0.5) * 50], w: [(hash(q) - 0.5) * 9, (hash(q + 1) - 0.5) * 9, (hash(q + 2) - 0.5) * 9], r, S: mkStone(300 + q, r), t0: T_MEGA + 0.01 + 0.1 * hash(q * 6.6) });
    n++;
  }
  for (const p of PILE) B.push({ p0: p.c.slice(), v0: [60, -20, 10], w: [3, 4, 2], r: p.S.r, S: p.S, t0: T_MEGA + 0.03, M0: p.M });
  return B;
})();
function boulderAt(Bd, t) {
  const a = t - Bd.t0, g = 1150, yf = FL - Bd.r * 0.62; if (a < 0) return null;
  const vy = Bd.v0[1], tHit = (-vy + Math.sqrt(vy * vy + 2 * g * (yf - Bd.p0[1]))) / g;
  let x, y, z, ang;
  if (a < tHit) { x = Bd.p0[0] + Bd.v0[0] * a; y = Bd.p0[1] + vy * a + 0.5 * g * a * a; z = Bd.p0[2] + Bd.v0[2] * a; ang = a; }
  else { const b = a - tHit, vi = vy + g * tHit, hop = Math.max(0, 0.18 * vi * b - 0.5 * g * b * b), sl = (1 - Math.exp(-b * 3)) / 3;
    x = Bd.p0[0] + Bd.v0[0] * (tHit + 0.35 * sl); y = yf - hop; z = Bd.p0[2] + Bd.v0[2] * (tHit + 0.2 * sl); ang = tHit + 0.3 * sl; }
  return { c: [x, y, z], M: rotM(Bd.w[0] * ang + 0.5, Bd.w[1] * ang + 1.1, Bd.w[2] * ang), tHit: Bd.t0 + tHit };
}

// ------------------------------------------------------------------ bursts (plane coords)
const BURSTS = (() => {
  const B = [], mud = (t0, x, y, n, seed, sp = 380) => { B.push({ t0, x, y: y - 6, n, kind: 'chip', sp, life: 1.0, size: 3.6, seed, g: 1000, c: MUD }); B.push({ t0, x, y: y - 4, n: 10, kind: 'dust', sp: 150, life: 0.9, size: 11, seed: seed + 1, g: 0, up: 30 }); };
  const rock = (t0, x, y, seed, k = 1) => { B.push({ t0, x, y, n: Math.round(18 * k), kind: 'chip', sp: 340, life: 0.8, size: 2.6, seed, g: 900, c: '#4A4440' }); B.push({ t0, x, y, n: Math.round(14 * k), kind: 'spark', sp: 460, life: 0.32, size: 1.5, seed: seed + 2, c: '#FFE8C0' }); B.push({ t0, x, y, n: 8, kind: 'spark', sp: 300, life: 0.4, size: 1.2, seed: seed + 4, c: '#9FF6FF' }); B.push({ t0, x, y, n: 8, kind: 'dust', sp: 120, life: 0.8, size: 9, seed: seed + 5, g: 0, up: 20 }); };
  mud(0.45, 352, FL, 44, 1, 460);
  THR.forEach((S, j) => rock(S.t, S.c[0], S.c[1], 20 + j * 9));
  mud(7.22, 352, FL, 14, 60, 240); mud(7.5, 360, FL, 10, 62, 200);
  rock(T_SLIP + 0.02, ...footW(4), 70, 0.7); rock(T_CATCH, ...gripW(4), 74, 1.2);
  mud(23.45, XR + 18, TOPR, 16, 80, 260);
  for (let k = 0; k < 7; k++) B.push({ t0: 25.6 + 0.08 * k, x: -100 + 30 * k, y: TOPL + 150 - 10 * k, n: 5, kind: 'chip', sp: 60, life: 1.2, size: 2.2, seed: 90 + k, g: 900, c: '#3E3833' });
  for (let k = 0; k < 7; k++) B.push({ t0: T_MEGA + 0.03 * k, x: -150 + 36 * k, y: TOPL + 40 + 20 * k, n: 14, kind: 'dust', sp: 260, life: 1.6, size: 26, seed: 100 + k * 3, g: -40, up: 60 });
  for (let k = 0; k < 5; k++) B.push({ t0: T_MEGA + 0.02 * k, x: -120 + 50 * k, y: TOPL + 60, n: 16, kind: 'chip', sp: 380, life: 1.3, size: 3.2, seed: 120 + k, g: 1000, c: '#45403B' });
  for (const Bd of BOULDERS) { const s = boulderAt(Bd, 40); if (Bd.p0[2] < 200) { B.push({ t0: s.tHit, x: s.c[0], y: FL - 6, n: 10, kind: 'dust', sp: 200, life: 1.3, size: 20, seed: 140 + Bd.r, g: -20, up: 40 }); B.push({ t0: s.tHit, x: s.c[0], y: FL - 6, n: 8, kind: 'chip', sp: 300, life: 0.9, size: 3, seed: 150 + Bd.r, g: 1000, c: MUD }); } }
  for (const L of [1, 2]) { const tl = T_MEGA + 0.02 + Math.sqrt(2 * (FL - 11 - TOPL) / 1150); mud(tl, XLAND[L] + (L === 1 ? 90 : -80), FL, 40, 170 + L, 520); }
  return B;
})();

// ------------------------------------------------------------------ camera: hard cuts, eye offsets (micro-orbit is added on top), dolly D
function shot(t) {
  const H = heroPose(t).R, E = egoPose(t).R, N = envyPose(t).R, mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const torso = mid(H.head, H.pel), duo = mid(E.head, N.head), S = (a, b) => t >= a && t < b;
  const o = (z, fx, fy, ex = -60, ey = -80, D = 1700) => ({ z, fx, fy, ex, ey, D });
  if (t < 2.3) return o(2.55 - 0.25 * ramp(t, 0, 2.3), 352, FL - 58, -50, -70);
  if (S(2.3, 3.3)) return o(0.9 + 0.05 * ramp(t, 2.3, 3.3), 300, 1110, 70, -130);
  if (S(3.3, 3.95)) return o(1.55, 440, 1265, -130, -60);
  if (S(3.95, 4.75)) return o(2.1, duo[0] + 30, duo[1] + 34, 110, -40);
  if (S(4.75, 5.45)) return o(1.2, 405, 1185, -90, -110);
  if (S(5.45, 6.45)) return o(1.42, 410, 1265, -150, -20);
  if (S(6.45, 7.2)) return o(2.9, H.head[0] - 8, H.head[1] - 8, -50, -40);
  if (S(7.2, 8.6)) return o(1.42, 365, 1325 - 25 * ramp(t, 7.2, 8.6), -110, -60, lerp(1700, 1150, sine(ramp(t, 7.2, 8.6))));
  if (S(8.6, 9.25)) return o(2.2, E.head[0] + 30, E.head[1] + 46, 120, -30);
  if (S(9.25, 9.85)) return o(1.18, 470, 1125, -130, -90);
  if (S(9.85, 10.45)) return o(2.2, N.head[0] + 35, N.head[1] + 46, 120, -30);
  if (S(10.45, 11.3)) return o(1.02, 430, 1085, -110, -130);
  if (S(13.0, 13.8)) return o(1.9, duo[0] + 25, duo[1] + 44, 130, -40);
  if (S(15.5, 17.0)) { const h = H.hand[0]; return o(11.5 + 1.0 * ramp(t, 15.5, 17), h[0] - 1, h[1] + 4, -40, -30); }
  if (S(18.65, 19.7)) return o(2.35, torso[0] + 14, torso[1] - 26, -100, -40);
  if (S(19.7, 21.3)) return o(0.98, 400, 1040, -150, -170, 1500);
  if (S(21.3, 22.4)) return o(2.7, H.head[0] - 6, H.head[1] + 4, -90, -30);
  if (S(22.4, 23.95)) return o(1.7, XR + 12, TOPR - 34, -70, -100);
  if (S(23.95, 25.15)) return o(1.35, H.pel[0] - 10, TOPR - 60, -50, -130);
  if (S(25.15, 25.55)) return o(2.3, H.head[0] - 4, H.head[1] + 12, 60, -30);
  if (S(25.55, T_MEGA)) return o(1.5, -10, 935, 90, -90);
  if (S(T_MEGA, T_FLASH)) return o(0.95, 190, 1160, 130, -170, lerp(1700, 1250, sine(ramp(t, T_MEGA, T_FLASH))));
  if (t >= T_FLASH) return o(1.0 + 0.04 * ramp(t, T_FLASH, 30), 585, 1080, -70, -70, lerp(1600, 1380, sine(ramp(t, T_FLASH, 30))));
  if (t < 13.0) return o(1.5, torso[0] - 30, torso[1] - 50, -120, -70);
  return o(1.4, torso[0] - 30, torso[1] - 60, -130, -150);
}

// ------------------------------------------------------------------ drawing: sky, far canyon, floor, cliffs, caps
const OFF = {};
function offCanvas(w, h, fn) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); fn(g, w, h); return c; }
function sprites() {
  if (OFF.cloudD) return;
  const blob = (col) => offCanvas(256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 8, 128, 128, 128); gr.addColorStop(0, col(1)); gr.addColorStop(0.55, col(0.55)); gr.addColorStop(1, col(0)); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
  OFF.cloudD = blob((a) => `rgba(14,18,26,${a})`); OFF.cloudL = blob((a) => `rgba(150,176,214,${a})`); OFF.fog = blob((a) => `rgba(120,138,160,${a})`);
}
const CLOUDS = Array.from({ length: 24 }, (_, c) => ({ x: hash(c * 3.1), y: hash(c * 5.7), w: 0.5 + 0.7 * hash(c * 2.3), h: 0.16 + 0.16 * hash(c * 7.1), sp: 6 + 10 * hash(c * 9.3) }));
function drawSky(v, t, cam, lf) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createLinearGradient(0, v.y, 0, v.y + v.h), b = Math.min(1, lf);
  g.addColorStop(0, `rgb(${6 + 40 * b | 0},${8 + 48 * b | 0},${13 + 60 * b | 0})`); g.addColorStop(0.6, `rgb(${16 + 50 * b | 0},${21 + 58 * b | 0},${30 + 70 * b | 0})`); g.addColorStop(1, `rgb(${22 + 40 * b | 0},${28 + 46 * b | 0},${38 + 56 * b | 0})`);
  ctx.fillStyle = g; ctx.fillRect(v.x, v.y, v.w, v.h);
  const ox = (V3.ex - cam.fx) * cam.z * 0.6, Wd = v.w + 700;
  for (const [n, C] of CLOUDS.entries()) {
    const x = v.x - 350 + ((C.x * Wd + t * C.sp - ox) % Wd + Wd) % Wd, y = v.y + v.h * (0.0 + 0.55 * C.y), w = v.w * C.w, h = v.h * C.h;
    ctx.globalAlpha = 0.85; ctx.drawImage(OFF.cloudD, x - w / 2, y - h / 2, w, h);
    const lit = lf * (0.35 + 0.65 * hash(n * 1.9 + Math.floor(t * 3)));
    if (lit > 0.02) { ctx.globalAlpha = Math.min(0.9, lit * 0.75); ctx.drawImage(OFF.cloudL, x - w * 0.4, y - h * 0.45, w * 0.8, h * 0.7); }
  }
  ctx.globalAlpha = 1;
  for (const B of BOLTS) { const a = t - B; if (a < 0 || a > 0.16) continue; // the bolt, behind the cliffs
    const big = B === T_FLASH, x0 = v.x + v.w * (big ? 0.34 : 0.15 + 0.7 * hash(B * 3.3)) - ox * 0.3, al = (1 - a / 0.16) * (a < 0.05 || a > 0.08 ? 1 : 0.3);
    ctx.save(); ctx.strokeStyle = `rgba(238,248,255,${al})`; ctx.lineWidth = big ? 5 : 2.6; glow('#CFEFFF', big ? 40 : 22, 1); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); let x = x0, y = v.y; ctx.moveTo(x, y); const segs = big ? 16 : 11;
    for (let k = 0; k < segs; k++) { x += (hash(B * 7 + k) - 0.5) * (big ? 90 : 60); y += v.h * (big ? 0.042 : 0.035); ctx.lineTo(x, y); if (k === 4 || k === 9) { ctx.moveTo(x, y); ctx.lineTo(x + 70 * (hash(B + k) - 0.3), y + 70); ctx.lineTo(x + 110 * (hash(B + k) - 0.3), y + 120); ctx.moveTo(x, y); } }
    ctx.stroke(); noGlow(); ctx.restore(); }
  ctx.restore();
}
const RIDGES = [1500, 2600, 4400].map((Z, L) => { const pts = []; for (let x = -3400; x <= 4000; x += 70) { const c = Math.abs(x - 300) / 1000; const h = (560 + 300 * L) * (0.42 + 0.58 * Math.min(1, c * c)) + 160 * noise(x * 0.004 + L * 9) + 70 * noise(x * 0.02 + L * 3); pts.push([x, FL - h]); } return { Z, pts }; });
function drawFar(lf) {
  const q = (x, y, z) => P3([x, y, z]);
  ctx.fillStyle = `rgb(${18 + 30 * lf | 0},${20 + 34 * lf | 0},${26 + 40 * lf | 0})`; ctx.beginPath();
  [[-4000, FL, ZB - 20], [5000, FL, ZB - 20], [5000, FL, 9000], [-4000, FL, 9000]].forEach((p, i) => { const s = q(...p); i ? ctx.lineTo(s[0], s[1]) : ctx.moveTo(s[0], s[1]); }); ctx.closePath(); ctx.fill();
  for (let L = 2; L >= 0; L--) { const R = RIDGES[L], c = [[22, 27, 35], [30, 37, 48], [42, 51, 65]][L], k = lf * (0.18 + 0.16 * L);
    ctx.fillStyle = `rgb(${c[0] + 150 * k | 0},${c[1] + 165 * k | 0},${c[2] + 185 * k | 0})`; ctx.beginPath();
    R.pts.forEach((p, i) => { const s = q(p[0], p[1], R.Z); i ? ctx.lineTo(s[0], s[1]) : ctx.moveTo(s[0], s[1]); });
    const e1 = q(4000, FL + 40, R.Z), e0 = q(-3400, FL + 40, R.Z); ctx.lineTo(e1[0], e1[1]); ctx.lineTo(e0[0], e0[1]); ctx.closePath(); ctx.fill(); }
}
const FOGC = [34, 42, 54];
function rockFill(T, lf) {
  const a = T.amb * (1 - 0.32 * Math.min(1, lf)), li = lf * Math.pow(T.lit, 1.4);
  let r = 16 + 120 * a + 205 * li, g = 19 + 126 * a + 228 * li, b = 25 + 138 * a + 255 * li;
  const f = T.fog; r = lerp(r, FOGC[0] + 60 * lf, f); g = lerp(g, FOGC[1] + 70 * lf, f); b = lerp(b, FOGC[2] + 84 * lf, f);
  return `rgb(${clamp(r, 0, 255) | 0},${clamp(g, 0, 255) | 0},${clamp(b, 0, 255) | 0})`;
}
function floorFill(T, lf) {
  const a = T.amb;
  let r = 16 + 60 * a + 26 * lf, g = 13 + 50 * a + 28 * lf, b = 12 + 44 * a + 32 * lf;
  const f = T.fog; r = lerp(r, FOGC[0] + 50 * lf, f); g = lerp(g, FOGC[1] + 60 * lf, f); b = lerp(b, FOGC[2] + 70 * lf, f);
  return `rgb(${clamp(r, 0, 255) | 0},${clamp(g, 0, 255) | 0},${clamp(b, 0, 255) | 0})`;
}
function drawTris(list, fill, lf) {
  const E = [V3.ex, V3.ey, -V3.D], vis = [];
  for (const T of list) { const p = T.v[0]; if ((E[0] - p[0]) * T.n[0] + (E[1] - p[1]) * T.n[1] + (E[2] - p[2]) * T.n[2] > 0) vis.push(T); }
  for (const T of vis) T.dd = (T.c[0] - E[0]) ** 2 + (T.c[1] - E[1]) ** 2 + (T.c[2] - E[2]) ** 2;
  vis.sort((a, b) => b.dd - a.dd);
  for (const T of vis) {
    const a = P3(T.v[0]), b = P3(T.v[1]), c = P3(T.v[2]), cx = (a[0] + b[0] + c[0]) / 3, cy = (a[1] + b[1] + c[1]) / 3, k = 1.035;
    ctx.fillStyle = fill(T, lf); ctx.beginPath();
    ctx.moveTo(cx + (a[0] - cx) * k, cy + (a[1] - cy) * k); ctx.lineTo(cx + (b[0] - cx) * k, cy + (b[1] - cy) * k); ctx.lineTo(cx + (c[0] - cx) * k, cy + (c[1] - cy) * k); ctx.closePath(); ctx.fill();
  }
}
function drawCap(S, lf, extra) {
  ctx.save(); planeAt(ZF); ctx.clip(S.cap.clip);
  ctx.fillStyle = 'rgb(20,23,29)'; ctx.fill(S.cap.clip);
  for (let am = 0; am < NBK; am++) for (let li = 0; li < NBK; li++) {
    const A = (0.08 + 0.05 * am) * (1 - 0.3 * Math.min(1, lf)), L = lf * (0.06 + 0.24 * li / (NBK - 1));
    ctx.fillStyle = `rgb(${clamp(14 + 110 * A + 200 * L, 0, 255) | 0},${clamp(17 + 116 * A + 222 * L, 0, 255) | 0},${clamp(22 + 128 * A + 250 * L, 0, 255) | 0})`; ctx.fill(S.cap.bk[am * NBK + li]);
  }
  if (extra) extra();
  ctx.restore();
  ctx.save(); planeAt(ZF); ctx.lineJoin = 'round'; ctx.strokeStyle = `rgba(205,228,255,${0.16 + 0.8 * Math.min(1, lf)})`; ctx.lineWidth = 1.5 / ZOOM + 0.6; if (lf > 0.3) glow('#CFE8FF', 10, 0.8 * Math.min(1, lf));
  ctx.beginPath(); S.poly.forEach((p, i) => { const nx = S.poly[(i + 1) % S.poly.length]; if (p[1] < FL - 2 || nx[1] < FL - 2) { if (p[0] === -900 && nx[0] === -900) return; ctx.moveTo(p[0], p[1]); ctx.lineTo(nx[0], nx[1]); } }); ctx.stroke(); noGlow(); ctx.restore();
}
function drawCracks(t) {
  const k = ramp(t, T_CRACK, T_CRACK + 0.55); if (k <= 0 || t >= T_MEGA) return;
  const fl = 0.7 + 0.3 * Math.sin(t * 61) * Math.sin(t * 23);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const [pts, d] of CRACKS) { const u = sat((k - d) / 0.45); if (u <= 0) continue; const n = Math.max(2, Math.ceil(pts.length * u));
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let q = 1; q < n; q++) ctx.lineTo(pts[q][0], pts[q][1]);
    ctx.strokeStyle = 'rgba(0,0,0,0.85)'; ctx.lineWidth = 4.2; ctx.stroke();
    glow(ICE, 14, 0.9 * fl); ctx.strokeStyle = `rgba(160,250,255,${0.85 * fl})`; ctx.lineWidth = 2.2; ctx.stroke(); noGlow();
    ctx.strokeStyle = `rgba(240,255,255,${fl})`; ctx.lineWidth = 0.9; ctx.stroke(); }
  ctx.restore();
}
function drawTopCrack(t) { // the fracture also runs back across the top of the overhang, into the depth
  const k = ramp(t, T_CRACK + 0.1, T_CRACK + 0.6); if (k <= 0 || t >= T_MEGA) return;
  ctx.save(); ctx.lineCap = 'round'; ctx.beginPath(); const n = Math.ceil(ZS.length * k);
  for (let s = 0; s < n; s++) { const p = P3([-170 + 14 * (hash(s * 3.1) - 0.5), TOPL, ZS[s]]); s ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); }
  glow(ICE, 12, 0.9); ctx.strokeStyle = 'rgba(170,250,255,0.9)'; ctx.lineWidth = 2; ctx.stroke(); noGlow(); ctx.restore();
}
function ringPath(C, r) { // a circle lying in the tilted wall plane (up-slope axis and depth axis), cut at the front face
  ctx.beginPath(); let pen = false;
  for (let q = 0; q <= 72; q++) {
    const th = q / 72 * 2 * Math.PI, sa = r * Math.cos(th), z = C[2] + r * Math.sin(th), s = C[3] + sa;
    if (z < ZF + 1 || s < 0 || s > SLEN) { pen = false; continue; }
    const w = WP(s, 0.5), p = P3([w[0], w[1], z]);
    if (pen) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); pen = true;
  }
}
function drawWallRings(t) {
  ctx.save(); ctx.lineCap = 'round'; ctx.globalCompositeOperation = 'lighter';
  for (const [j, S] of THR.entries()) {
    const age = t - S.t; if (age < 0) continue;
    const C = [...WP(S.s, 0), ZC, S.s];
    for (const [dl, R0, R1, w] of [[0, 6, 64, 3.2], [0.1, 10, 118, 2.4], [0.24, 14, 172, 1.7]]) {
      const u = (age - dl) / 1.15; if (u < 0 || u > 1) continue;
      ringPath(C, lerp(R0, R1, eout(u))); const a = Math.pow(1 - u, 1.4);
      glow(ICE, 12, 0.9 * a); ctx.strokeStyle = rgba(ICE, 0.95 * a); ctx.lineWidth = w * (1 - 0.5 * u); ctx.stroke(); noGlow();
    }
    const pa = sat((age - 0.2) / 0.6) * (0.26 + 0.12 * Math.sin(t * 2.2 + j)); // the etched ring stays: every stone becomes a step
    if (pa > 0.01) { ringPath(C, 24); ctx.strokeStyle = rgba(ICE, pa); ctx.lineWidth = 1.3; ctx.stroke(); ringPath(C, 33); ctx.strokeStyle = rgba(ICE, pa * 0.45); ctx.lineWidth = 0.8; ctx.stroke(); }
  }
  ctx.restore();
}
function drawFog(list, t) { // fog banks: [x, y, z, w, h, a, drift]
  for (const [x, y, z, w, h, a, dr] of list) { const xx = x + ((t * dr) % 900 + 900) % 900 - 450, p = P3([xx, y, z]), k = kz(z);
    ctx.globalAlpha = a; ctx.drawImage(OFF.fog, p[0] - w * k / 2, p[1] - h * k / 2, w * k, h * k); }
  ctx.globalAlpha = 1;
}
const PUDDLES = [[60, -200, 70, 26], [250, -120, 90, 30], [140, 40, 80, 22], [330, 150, 60, 18], [40, 320, 70, 20], [-300, -300, 120, 40], [700, -260, 110, 36], [990, -350, 140, 40]];
function drawPuddles3D(t, lf) { // flat on the floor plane, reflecting the storm, rain rings
  const fr = Math.round(t * 60);
  for (const [n, [x, z, rx, rz]] of PUDDLES.entries()) {
    ctx.beginPath(); for (let q = 0; q < 28; q++) { const a = q / 28 * 2 * Math.PI, j = 1 + 0.12 * noise(q * 0.9 + n * 7), p = P3([x + Math.cos(a) * rx * j, FL - 0.5, z + Math.sin(a) * rz * j]); q ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); } ctx.closePath();
    ctx.fillStyle = `rgba(${40 + 150 * lf | 0},${50 + 168 * lf | 0},${64 + 185 * lf | 0},0.75)`; ctx.fill();
    ctx.strokeStyle = `rgba(150,175,205,${0.18 + 0.4 * lf})`; ctx.lineWidth = 0.8; ctx.beginPath();
    for (let k = 0; k < 4; k++) { const u = ((t * 1.6 + hash(k * 3.3 + n)) % 1), cx = x + (hash(k * 5.1 + n + Math.floor(t * 1.6 + hash(k * 3.3 + n))) - 0.5) * rx, cz = z + (hash(k * 2.7 + n) - 0.5) * rz, r = 2 + 12 * u;
      for (let q = 0; q <= 16; q++) { const a = q / 16 * 2 * Math.PI, p = P3([cx + Math.cos(a) * r, FL - 0.6, cz + Math.sin(a) * r * 0.9]); q ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]); } }
    ctx.stroke(); void fr;
  }
}
const FOG_BACK = [[200, FL - 30, 300, 900, 150, 0.16, 9], [380, FL - 60, 600, 1100, 200, 0.14, -7], [-100, FL - 20, 450, 900, 160, 0.13, 6], [250, FL - 400, 900, 1400, 380, 0.08, 4]];
const FOG_FRONT = [[250, FL - 90, -150, 760, 150, 0.1, 14], [600, FL - 300, -170, 700, 200, 0.07, -11], [-100, FL - 500, -160, 800, 220, 0.06, 9], [500, FL - 700, -140, 700, 200, 0.05, 7]];
function drawSplashes(t) {
  const fr = Math.round(t * 60); ctx.save(); ctx.strokeStyle = 'rgba(190,210,235,0.38)'; ctx.lineWidth = 0.8; ctx.beginPath();
  for (let k = 0; k < 46; k++) { const x = -80 + 520 * hash(k * 3.3 + fr * 0.71), z = -260 + 700 * hash(k * 5.9 + fr * 0.37), p = P3([x, FL - 1, z]), s = 3 * kz(z);
    ctx.moveTo(p[0] - s, p[1]); ctx.lineTo(p[0] - s * 0.3, p[1] - s * 1.2); ctx.moveTo(p[0] + s, p[1]); ctx.lineTo(p[0] + s * 0.3, p[1] - s * 1.2); }
  ctx.stroke(); ctx.restore();
}
function drawGodRay(t) { // a 3D diagonal shaft from the storm hole down onto the summit (no disc)
  const k = sine(ramp(t, T_FLASH + 0.1, T_FLASH + 1.1)); if (k <= 0.01) return;
  const H = heroPose(t).R, T = [H.head[0] - 6, TOPR + 2, ZC], S = [XR - 560, TOPR - 1350, 520];
  const d = vsub(T, S), pp = vnorm(vcross(d, [0, 0, 1]));
  const quad = (wS, wT, a) => { const q = [vadd(S, vmul(pp, -wS)), vadd(S, vmul(pp, wS)), vadd(T, vmul(pp, wT)), vadd(T, vmul(pp, -wT))].map(P3);
    const g = ctx.createLinearGradient(q[0][0], q[0][1], (q[2][0] + q[3][0]) / 2, (q[2][1] + q[3][1]) / 2);
    g.addColorStop(0, `rgba(210,245,255,${0.02 * k * a})`); g.addColorStop(0.55, `rgba(190,240,255,${0.16 * k * a})`); g.addColorStop(1, `rgba(220,250,255,${0.34 * k * a})`);
    ctx.fillStyle = g; ctx.beginPath(); q.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); ctx.fill(); };
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const sw = 1 + 0.04 * Math.sin(t * 1.3);
  quad(170 * sw, 70, 1); quad(95, 42, 0.9); quad(40, 20, 0.8);
  for (let e = 0; e < 40; e++) { const u = (hash(e * 3.3) + t * (0.04 + 0.05 * hash(e))) % 1, side = (hash(e * 7.1) - 0.5) * 2, w = lerp(150, 60, u) * side;
    const p = P3(vadd(vadd(S, vmul(d, u)), vmul(pp, w))), fl = 0.5 + 0.5 * Math.sin(t * 6 + e * 2.3);
    ctx.fillStyle = `rgba(230,250,255,${0.6 * k * fl})`; ctx.fillRect(p[0], p[1], 1.6, 1.6); }
  ctx.restore();
}

// ------------------------------------------------------------------ characters' extras
function drawCrown3D(R) {
  const r = R.C.R * R.s, h = R.head, u2 = R.S(vadd(R.headL, R.hu)); let ux = u2[0] - h[0], uy = u2[1] - h[1]; const L = Math.hypot(ux, uy) || 1; ux /= L; uy /= L;
  ctx.save(); ctx.translate(h[0] + ux * r * 0.72, h[1] + uy * r * 0.72); ctx.rotate(Math.atan2(ux, -uy));
  const w = r * 0.92, hh = r * 0.95, pts = [[-w, 0], [-w * 1.1, -hh], [-w * 0.48, -hh * 0.42], [0, -hh * 1.18], [w * 0.48, -hh * 0.42], [w * 1.1, -hh], [w, 0]];
  const path = () => { ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); };
  const g = ctx.createLinearGradient(-w, -hh, w * 0.8, 0); g.addColorStop(0, '#FFF7C8'); g.addColorStop(0.4, '#FFD430'); g.addColorStop(1, '#8E6200');
  glow(EGO_C, 16, 0.95); ctx.fillStyle = g; path(); ctx.fill(); noGlow();
  ctx.fillStyle = 'rgba(80,48,0,0.45)'; // shadowed right facet of every spike
  for (const [a, b, c] of [[1, 2, 0], [3, 4, 2], [5, 6, 4]]) { ctx.beginPath(); ctx.moveTo(pts[a][0], pts[a][1]); ctx.lineTo(pts[b][0], pts[b][1]); ctx.lineTo((pts[a][0] + pts[c][0]) / 2 + w * 0.1, -hh * 0.18); ctx.closePath(); ctx.fill(); }
  const bg = ctx.createLinearGradient(0, -hh * 0.3, 0, 0); bg.addColorStop(0, '#FFE680'); bg.addColorStop(1, '#A87400'); ctx.fillStyle = bg; ctx.fillRect(-w, -hh * 0.3, 2 * w, hh * 0.3);
  ctx.strokeStyle = '#3E2A00'; ctx.lineWidth = 0.9; ctx.lineJoin = 'round'; path(); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,246,190,0.95)'; ctx.lineWidth = 0.55; ctx.beginPath(); ctx.moveTo(pts[1][0] + 0.6, pts[1][1] + 0.8); ctx.lineTo(pts[2][0], pts[2][1] + 0.5); ctx.lineTo(pts[3][0] - 0.3, pts[3][1] + 0.9); ctx.stroke();
  ctx.fillStyle = '#C8102E'; ctx.beginPath(); ctx.arc(0, -hh * 0.15, r * 0.13, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = 'rgba(255,200,200,0.9)'; ctx.beginPath(); ctx.arc(-r * 0.04, -hh * 0.19, r * 0.04, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#FFF4B0'; for (const p of [pts[1], pts[3], pts[5]]) { ctx.beginPath(); ctx.arc(p[0], p[1], r * 0.08, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}
function drawPhone(R) { // dark phone, dim screen, no halo
  const h = R.hand[0], e = R.el[0], ang = Math.atan2(h[1] - e[1], h[0] - e[0]);
  ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(ang + Math.PI / 2);
  ctx.fillStyle = '#0B0C10'; ctx.beginPath(); ctx.roundRect(-3.6, -9, 7.2, 13, 1.5); ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 0.6; ctx.stroke();
  ctx.fillStyle = 'rgba(120,150,185,0.35)'; ctx.fillRect(-2.8, -8, 5.6, 10.6); ctx.restore();
}
function drawHandBlood(R, k) { // only on the hands: raw knuckles, no drops in the air
  if (k <= 0.01) return;
  for (let i = 0; i < 2; i++) { const h = R.hand[i], f = R.C.fist * R.s;
    ctx.fillStyle = rgba('#7E0A12', 0.85 * k); ctx.beginPath(); ctx.ellipse(h[0] + f * 0.2, h[1] - f * 0.25, f * 0.62, f * 0.42, 0.4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rgba('#B3121B', 0.75 * k); ctx.beginPath(); ctx.ellipse(h[0] - f * 0.15, h[1] + f * 0.1, f * 0.3, f * 0.22, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rgba(MUD, 0.7); ctx.beginPath(); ctx.ellipse(h[0] - f * 0.4, h[1] - f * 0.5, f * 0.35, f * 0.2, -0.5, 0, Math.PI * 2); ctx.fill(); }
}
function drawMacroHand(R, i, S, sp, t, lf) { // the close-up grip: palm behind the stone, the stone, four fingers fanned over its face, thumb at the side
  const h = R.hand[i], C = S.c, d = [C[0] - h[0], C[1] - h[1]], ang = Math.atan2(d[1], d[0]) - Math.PI / 2, col = mixc(HERO_C, '#0A1418', 0.42), hi = mixc(HERO_C, '#FFFFFF', 0.25);
  ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(ang); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.fillStyle = rgba(mixc(col, '#000000', 0.25), 1); ctx.beginPath(); ctx.roundRect(-5.6, -6.5, 11.2, 8.2, 3); ctx.fill(); // palm
  ctx.restore();
  drawStone3D(S.shape, C, S.M, lf, { blood: 1, gp: [h[0], h[1] + 3] });
  ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(ang); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const F = [[-4.35, 0.6, -0.2, 7.2], [-1.45, 0, -0.07, 8.3], [1.45, 0, 0.07, 8.0], [4.35, 0.6, 0.2, 6.6]], fp = [];
  for (const [x0, y0, a0, l] of F) { let p = [x0, y0], a = a0; const pts = [p]; for (const [q, cu] of [[0.45, 0.12], [0.32, 0.16], [0.23, 0.2]]) { p = [p[0] + Math.sin(a) * l * q, p[1] + Math.cos(a) * l * q]; pts.push(p); a += cu * Math.sign(a0 || 1) * 0.3; } fp.push(pts); }
  const line = (pts) => { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let q = 1; q < pts.length; q++) ctx.lineTo(pts[q][0], pts[q][1]); };
  for (const pts of fp) { line(pts); ctx.strokeStyle = 'rgba(4,8,10,0.95)'; ctx.lineWidth = 2.75; ctx.stroke(); }
  for (const pts of fp) { line(pts); ctx.strokeStyle = rgba(col, 1); ctx.lineWidth = 2.2; ctx.stroke(); line(pts); ctx.strokeStyle = rgba(hi, 0.55); ctx.lineWidth = 0.5; ctx.stroke(); }
  for (const [n, pts] of fp.entries()) { // mud streaks and blood at the tips and knuckles
    const tp = pts[3], kn = pts[1];
    ctx.strokeStyle = rgba(MUD, 0.85); ctx.lineWidth = 0.9; ctx.beginPath(); ctx.moveTo(pts[0][0] + 0.3, pts[0][1] + 0.6); ctx.lineTo(kn[0] + 0.2, kn[1] + 1.5); ctx.stroke();
    ctx.fillStyle = rgba('#8C0B12', 0.95); ctx.beginPath(); ctx.ellipse(tp[0], tp[1] - 0.2, 1.05, 0.8, 0, 0, Math.PI * 2); ctx.fill();
    if (n % 2 === 0) { ctx.fillStyle = rgba('#B3121B', 0.85); ctx.beginPath(); ctx.ellipse(kn[0], kn[1], 0.9, 0.6, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.strokeStyle = rgba('#7E0A12', 0.9); ctx.lineWidth = 0.55; ctx.beginPath(); ctx.moveTo(tp[0], tp[1] + 0.6); ctx.lineTo(tp[0] + 0.1, tp[1] + 0.6 + 1.2 + 1.5 * sat((t - 15.6) / 1.2)); ctx.stroke(); // runs down onto the stone, not into the air
  }
  ctx.fillStyle = rgba(col, 1); ctx.strokeStyle = 'rgba(4,8,10,0.95)'; ctx.lineWidth = 0.55; ctx.beginPath(); ctx.roundRect(-6.2, -3.2, 12.4, 4.6, 2.2); ctx.fill(); ctx.stroke(); // knuckle band over the finger bases
  ctx.strokeStyle = rgba(MUD, 0.8); ctx.lineWidth = 1.1; ctx.beginPath(); ctx.moveTo(-5, -1.8); ctx.lineTo(4.5, -0.6); ctx.stroke();
  ctx.fillStyle = rgba('#8C0B12', 0.9); for (const x of [-3, 0.2, 3.2]) { ctx.beginPath(); ctx.ellipse(x, -0.6, 0.9, 0.55, 0, 0, Math.PI * 2); ctx.fill(); }
  const th = [[-6.0, -2.0], [-8.4, 1.2], [-9.2, 4.2]]; line(th); ctx.strokeStyle = 'rgba(4,8,10,0.95)'; ctx.lineWidth = 2.9; ctx.stroke(); line(th); ctx.strokeStyle = rgba(col, 1); ctx.lineWidth = 2.3; ctx.stroke(); // thumb at the side
  for (let k = 0; k < 6; k++) { const u = ((t * 1.7 + hash(k * 3.1)) % 1); ctx.fillStyle = `rgba(210,235,255,${0.5 * (1 - u)})`; ctx.beginPath(); ctx.ellipse(-6 + 12 * hash(k * 5.3), -2 + 14 * u, 0.35, 0.8, 0, 0, Math.PI * 2); ctx.fill(); } // rain running over the fingers
  ctx.restore();
}
function drawLabel(cam, v, R, txt, col, a, lift = 0) {
  if (a <= 0.01) return;
  const r = R.C.R * R.s, p = project3D(R.head[0], R.head[1] - r - 7 - lift, ZC), q = camXY(cam, p[0], p[1]);
  const sx = q[0], sy = q[1] - 12; if (sx < v.x + 50 || sx > v.x + v.w - 50 || sy < v.y + 18 || sy > v.y + v.h - 12) return;
  ctx.save(); ctx.globalAlpha = a; ctx.font = '700 16px Outfit'; ctx.letterSpacing = '3px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.85)'; ctx.lineWidth = 4; ctx.strokeText(txt, sx + 1.5, sy);
  glow(col, 12, 0.95); ctx.fillStyle = col; ctx.fillText(txt, sx + 1.5, sy); noGlow(); ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.35), 1); ctx.fillText(txt, sx + 1.5, sy);
  ctx.letterSpacing = '0px'; ctx.restore();
}

// ------------------------------------------------------------------ foreground (z < 0, 1.4x parallax): out-of-focus crags, overhanging ledges, close rain, mud drops
function fgCanvases(v) {
  if (OFF.crag) return;
  const M = 90, w = v.w + 2 * M, h = v.h + 2 * M, X = (u) => M + u * v.w, Y = (u) => M + u * v.h;
  const shapes = [
    [[-0.1, 1.1], [-0.1, 0.845], [0.05, 0.835], [0.09, 0.87], [0.15, 0.855], [0.22, 0.9], [0.27, 0.93], [0.33, 1.1]],
    [[1.1, 1.1], [1.1, 0.86], [0.95, 0.85], [0.9, 0.885], [0.83, 0.875], [0.77, 0.94], [0.71, 1.1]],
    [[-0.1, -0.1], [0.25, -0.1], [0.21, 0.012], [0.15, 0.03], [0.1, 0.05], [0.04, 0.045], [-0.1, 0.07]],
    [[1.1, -0.1], [0.79, -0.1], [0.83, 0.02], [0.9, 0.04], [0.96, 0.035], [1.1, 0.06]],
  ];
  const poly = (g, s) => { g.beginPath(); s.forEach((p, i) => (i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])))); g.closePath(); };
  OFF.crag = offCanvas(w, h, (g) => { g.filter = 'blur(9px)'; g.fillStyle = '#030405'; for (const s of shapes) { poly(g, s); g.fill(); } g.filter = 'none'; });
  OFF.cragRim = offCanvas(w, h, (g) => { g.filter = 'blur(5px)'; g.strokeStyle = 'rgba(190,215,245,0.9)'; g.lineWidth = 5; for (const s of shapes) { poly(g, s); g.stroke(); } g.filter = 'none';
    g.globalCompositeOperation = 'destination-out'; g.filter = 'blur(9px)'; for (const s of shapes) { g.save(); g.translate(0, 6); poly(g, s); g.fill(); g.restore(); } g.filter = 'none'; });
  OFF.drop = offCanvas(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 2, 32, 32, 30); gr.addColorStop(0, 'rgba(70,52,40,0.95)'); gr.addColorStop(0.6, 'rgba(50,38,30,0.7)'); gr.addColorStop(1, 'rgba(40,30,24,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
  OFF.M = M;
}
function drawForeground(t, cam, v, lf) {
  fgCanvases(v);
  const ox = clamp(1.4 * cam.ox - 0.37 * (V3.ex - cam.fx - shot(t).ex) * cam.z, -70, 70), oy = clamp(1.4 * cam.oy - 0.37 * (V3.ey - cam.fy - shot(t).ey) * cam.z, -70, 70);
  ctx.drawImage(OFF.crag, v.x - OFF.M + ox, v.y - OFF.M + oy);
  if (lf > 0.05) { ctx.globalAlpha = Math.min(1, lf * 0.8); ctx.drawImage(OFF.cragRim, v.x - OFF.M + ox, v.y - OFF.M + oy); ctx.globalAlpha = 1; }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; // close rain: long, thick, soft streaks
  for (let k = 0; k < 34; k++) { const sp = 2.4 + 1.2 * hash(k * 2.3), y = v.y + (((hash(k * 1.7) + t * sp) % 1) * (v.h + 300)) - 150, x = v.x + ((hash(k * 4.1) * (v.w + 200) - (y - v.y) * 0.2 + ox * 1.4) % (v.w + 200) + v.w + 200) % (v.w + 200) - 100;
    ctx.strokeStyle = `rgba(185,205,235,${0.1 + 0.1 * hash(k * 9.1) + 0.25 * lf})`; ctx.lineWidth = 2 + 2.5 * hash(k * 5.5); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 22, y + 110); ctx.stroke(); }
  ctx.restore();
  for (let k = 0; k < 6; k++) { // mud droplets flung near the lens
    const per = 2.3 + hash(k * 3.3) * 2, ph = (t + hash(k * 7.7) * per) % per, u = ph / 0.7; if (u > 1) continue;
    const x = v.x + v.w * (0.1 + 0.8 * hash(k * 5.5 + Math.floor((t + hash(k * 7.7) * per) / per))), y = v.y + v.h * (0.55 + 0.3 * hash(k * 2.1)) + 260 * u * u - 120 * u, s = 10 + 16 * hash(k * 4.4);
    ctx.globalAlpha = 0.75 * (1 - u); ctx.drawImage(OFF.drop, x - s, y - s, 2 * s, 2 * s);
  }
  ctx.globalAlpha = 1;
}

// ------------------------------------------------------------------ impacts and scene
const IMPACTS = [
  [MUDSTONE.t, 0.8, ICE, 'mud', null, { shake: 12, hit: 3, ring: false }],
  ...THR.map((S) => [S.t, 0.75, ICE, 'rock', null, { shake: 12, hit: 3, ring: false }]),
  [T_CATCH, 0.7, ICE, 'rock', null, { shake: 12, hit: 3, ring: false }],
  [T_MEGA, 1.0, '#FFFFFF', 'crush', null, { shake: 26, hit: 4, ring: false }],
  [T_MEGA + 0.02 + Math.sqrt(2 * (FL - 11 - TOPL) / 1150), 0.6, '#FFFFFF', 'slam', null, { shake: 14, hit: 0, ring: false, silent: true }],
  ...BOLTS.map((b) => [b, b === T_FLASH ? 0.9 : 0.45, '#DFF4FF', 'thunder', null, { shake: b === T_FLASH ? 10 : 4, hit: 0, ring: false, silent: true }]),
];
const RECT0 = { x: 32, y: 236, w: 1016, h: 1220, r: 12, a: 1, ah: 1220 }, RECTX = { x: 32, y: 846, w: 1016, h: 0, r: 12, a: 0, ah: 0 };
function drawChar(Q, L, t, lf) {
  const R = Q.R;
  if (L === EGO && t < 24.0) drawPhone(R);
  const held = Q.held ? THR.find((S) => S.by === L.i && t >= S.rel - 0.82 && t < S.rel) : null;
  drawFigure(Q.P, R, { grip: [false, !!held], gripAng: [0, -0.4], held: held ? () => drawStone3D(held.shape, [R.hand[1][0], R.hand[1][1] - 3, ZC], restM(held), lf) : null, shadowY: t < T_MEGA ? TOPL : undefined });
  drawStains(R, t > T_MEGA ? 0.8 : 0.05, 0, t, L.i);
  if (L === EGO) drawCrown3D(R);
  if (t < T_MEGA) drawBreath(R, t, 0.9, 0.3, L.i + 5);
}
const SC = {
  NAME: 'video_3_mud_epic', DUR: 30.0, GRAIN: true, END_T: 9999, END: [], END_DIM: 0, noStrike: true, NORING: true,
  IMPACTS,
  CAPTIONS: [[0.5, 3.1, "LIE THERE. YOU'RE NOBODY.", 312], [27.9, 31, 'EVERY STONE THROWN AT YOU\nIS A STEP.', 1010, 44]],
  LAYOUT: { x: 32, y: 236, w: 1016, h: 1220, gap: 0, r: 12, hud: true, outer: true },
  RECTS: (i) => (i === 0 ? RECT0 : RECTX),
  LANES: [{ name: '', color: ICE }, { name: '', color: GOLD }, { name: '', color: GOLD }],
  FS_WIN: [], hudAlpha: () => 0,
  STILLS: { 0: 'e_00_first.png', 30: 'e_01_stone.png', 160: 'e_03_gorge.png', 215: 'e_04_wall.png', 255: 'e_04_laugh.png', 300: 'e_05_wall2.png', 440: 'e_07_eyes.png', 480: 'e_08_push.png', 528: 'e_09_ego.png', 600: 'e_10_hold.png', 760: 'e_13_climb.png', 960: 'e_16_macro.png', 1142: 'e_19_slip.png', 1250: 'e_21_wall.png', 1395: 'e_23_over.png', 1470: 'e_24_walk.png', 1545: 'e_25_turn.png', 1565: 'e_26_cracks.png', 1625: 'e_27_fall.png', 1660: 'e_27_floor.png', 1740: 'e_29_ray.png', 1795: 'e_30_end.png' },
  progress() { return { label: '', frac: 0 }; },
  cam(i, t) { const s = shot(t); return [s.z, s.fx, s.fy, 0.5]; },
  fcam(i, t) { const s = shot(t); return [s.z, s.fx, s.fy, 0.5]; },
  shake(i, t) { return 1.0 + 0.9 * win(t, 9, 23, 0.5); },
  flash(i, t) { const a = t - T_FLASH; return ['#F4FAFF', a >= 0 && a < 1.6 ? 0.92 * Math.exp(-a * 2.6) : 0]; },
  border() { return null; },
  dim() { return 0; },
  drawWorld(i, t, cam, v) {
    if (i !== 0) return;
    sprites();
    const sh = shot(t), lf = LF(t);
    V3.ex = cam.fx + sh.ex + 40 * Math.sin(t * 0.31); V3.ey = cam.fy + sh.ey + 22 * Math.sin(t * 0.23 + 1); V3.D = sh.D * (1 + 0.025 * Math.sin(t * 0.4)); ZOOM = cam.z;
    // plane 1: storm sky, bolts, far canyon
    drawSky(v, t, cam, lf); drawFar(lf);
    // plane 2: floor, cliffs, stones, characters, front faces
    { const a = P3([-900, FL, -780]), b = P3([1600, FL, -780]); ctx.fillStyle = `rgb(${16 + 60 * 0.27 + 26 * lf | 0},${13 + 50 * 0.27 + 28 * lf | 0},${12 + 44 * 0.27 + 32 * lf | 0})`; ctx.fillRect(Math.min(a[0], b[0]) - 4000, Math.min(a[1], b[1]) - 2, 10000, 8000); }
    drawTris(FLOOR_T, floorFill, lf); drawPuddles3D(t, lf); drawFog(FOG_BACK, t);
    const LS = t < T_MEGA ? LEFT_A : LEFT_B;
    drawTris(LS.tris, rockFill, lf); drawTris(RIGHT.tris, rockFill, lf); drawTopCrack(t);
    if (t < T_MEGA) for (const p of PILE) drawStone3D(p.S, p.c, p.M, lf);
    drawWallRings(t);
    const H = heroPose(t), E = egoPose(t), N = envyPose(t), macro = t >= 15.5 && t < 17.0;
    const gripped = new Set(H.grip.filter((k) => k >= 1 && k <= 6));
    for (const [j, S] of THR.entries()) { const s = stoneAt(S, t); if (!s || s.fly) continue; const k = j + 1, bl = t > G[k - 1] ? sat((t - G[k - 1]) / 1.2) : 0, cy = Math.exp(-Math.max(0, t - S.t) * 3) * 0.8;
      if (!gripped.has(k) || macro) drawStone3D(S.shape, s.c, s.M, lf, { blood: bl, gp: P3([...gripW(k), ZC]), cyan: cy }); }
    const bould = BOULDERS.map((Bd) => ({ Bd, s: t >= T_MEGA ? boulderAt(Bd, t) : null })).filter((q) => q.s);
    for (const q of bould) if (q.s.c[2] > ZC) drawStone3D(q.Bd.S, q.s.c, q.Bd.M0 ? q.Bd.M0 : q.s.M, lf, { tone: 0.95 });
    ctx.save(); planeAt(ZC);
    for (const [Q, L] of [[E, EGO], [N, ENVY]]) drawChar(Q, L, t, lf);
    const HR = H.R, gr = H.grip.map((k) => k >= 1 && k <= 6 && !macro);
    const ang = H.grip.map((k, i) => { if (!gr[i]) return 0; const c = THR[k - 1].c, h = HR.hand[i], dx = h[0] - c[0], dy = h[1] - c[1]; return Math.atan2(dx, -dy); });
    drawFigure(H.P, HR, { grip: gr, gripAng: ang, held: () => { for (let i = 0; i < 2; i++) if (gr[i]) { const S = THR[H.grip[i] - 1], k = H.grip[i]; ctx.restore(); drawStone3D(S.shape, S.c, restM(S), lf, { blood: sat((t - G[k - 1]) / 1.2), gp: P3([...gripW(k), ZC]) }); ctx.save(); planeAt(ZC); } }, shadowY: t < 9.2 ? FL : t > 23.4 ? TOPR : undefined });
    if (!macro) drawStains(HR, t < 9 ? 0.9 : 0.7, 0, t, 0);
    drawHandBlood(HR, t > 9.2 ? 0.35 + 0.55 * ramp(t, 9.5, 18) : 0);
    if (macro) { const k = H.grip[0] || 4, S = THR[k - 1]; ctx.restore(); drawMacroHand(HR, 0, { shape: S.shape, c: S.c, M: restM(S) }, null, t, lf); ctx.save(); planeAt(ZC); }
    drawBreath(HR, t, t < 23.5 ? 1.05 : 0.7, t < 7.2 ? 0.35 : 0.55, 5);
    drawBursts(BURSTS, t);
    ctx.restore();
    for (const q of bould) if (q.s.c[2] <= ZC) drawStone3D(q.Bd.S, q.s.c, q.s.M, lf);
    drawCap(LS, lf, () => drawCracks(t)); drawCap(RIGHT, lf, () => { ctx.strokeStyle = 'rgba(0,0,0,0.4)'; ctx.lineWidth = 2.2; ctx.save(); ctx.translate(0, 1.6); ctx.stroke(STRATA); ctx.restore(); ctx.strokeStyle = `rgba(175,198,225,${0.12 + 0.45 * Math.min(1, lf)})`; ctx.lineWidth = 1.2; ctx.stroke(STRATA); });
    // plane 3: flying stones, the mud stone, mist, splashes, the light
    { const m = mudStoneAt(t); if (m.c[0] > -300) { ctx.save(); if (!m.fly) { const f = P3([0, FL - 1, m.c[2]]); ctx.beginPath(); ctx.rect(-5000, -5000, 10000, f[1] + 5000); ctx.clip(); } drawStone3D(MUDSTONE.shape, m.c, m.M, lf); ctx.restore(); } }
    for (const S of THR) { const s = stoneAt(S, t); if (s && s.fly) drawStone3D(S.shape, s.c, s.M, lf); }
    drawSplashes(t); drawFog(FOG_FRONT, t); drawGodRay(t);
  },
  drawScreen(i, t, cam, v) {
    if (i !== 0) return;
    const lf = LF(t);
    drawRain(v, t, 1.0); drawRain(v, t * 1.3 + 2, 0.8);
    drawForeground(t, cam, v, lf);
    const E = egoPose(t), N = envyPose(t), H = heroPose(t);
    drawLabel(cam, v, E.R, 'EGO', EGO_C, 1, E.R.C.R * E.R.s * 1.25);
    drawLabel(cam, v, N.R, 'ENVY', ENVY_C, 1);
    drawLabel(cam, v, H.R, 'DISCIPLINE', ICE, sine(ramp(t, 7.5, 8.0)) * (t >= 15.5 && t < 17.0 ? 0 : 1));
  },
  audio() {
    // clean foley, no music: rain, thunder, a sub-bass BAM on every stone and on the collapse, breathing; one laugh; three grunts
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    impactAudio(add, smp);
    for (let s = 0; s < SC.DUR; s += 5.6) smp(s, 'rain', 0, 0.8, { dur: Math.min(6, SC.DUR - s) });
    for (let s = 0; s < SC.DUR; s += 6) add(s, 'rumble', 0, 0.22, { dur: 6.2 });
    for (const b of BOLTS) { const big = b === T_FLASH; smp(b + 0.03, 'crack', (hash(b) - 0.5) * 0.6, big ? 1.0 : 0.75, { dur: 1.4 }); smp(b + 0.15, 'rock_rumble', 0, big ? 0.85 : 0.5, { dur: 2.4 }); if (big) add(b, 'whoomp', 0, 0.8); }
    for (const S of THR) { add(S.rel, 'puff', S.by === 1 ? -0.3 : -0.4, 0.9); add(S.rel + 0.02, 'riser', 0, 0.25, { dur: 0.55 }); }
    smp(4.2, 'laugh_group', -0.4, 0.42, { dur: 1.8, wet: 0.45 }); // once
    smp(7.8, 'strain', 0, 0.85, { dur: 0.9 }); smp(T_CATCH, 'strain', 0, 0.9, { dur: 0.8 }); smp(23.5, 'strain', 0, 0.9, { dur: 1.0 }); // the only three grunts
    add(7.22, 'thud', 0, 0.5); add(7.25, 'puff', 0, 0.8); add(7.5, 'puff', 0, 0.6); add(8.02, 'thud', 0, 0.55); for (const s of [8.42, 8.75, 8.93]) add(s, 'step', 0, 0.6);
    for (const g of [...G, G8]) { add(g, 'step', 0.05, 0.6); add(g + 0.01, 'tick', 0.05, 0.9); add(g + 0.02, 'puff', 0, 0.4); }
    for (const s of [11.8, 13.7, 15.6, 18.2, 19.45, 21.0, 22.5]) add(s + 0.25, 'step', 0, 0.35);
    smp(T_SLIP, 'rock_rumble', 0, 0.45, { dur: 0.45 }); add(T_SLIP, 'puff', 0, 0.9);
    add(23.45, 'thud', 0, 0.6); for (const s of [24.3, 24.65, 25.0]) { add(s, 'step', 0, 1.0); add(s + 0.01, 'puff', 0, 0.5); }
    smp(T_CRACK, 'rock_rumble', -0.3, 0.7, { dur: 1.0 }); smp(T_CRACK + 0.05, 'rock_crash', -0.3, 0.22, { dur: 0.6 }); for (let k = 0; k < 6; k++) add(T_CRACK + 0.1 + 0.1 * k, 'tick', -0.3, 0.7);
    smp(T_MEGA + 0.02, 'rock_rumble', -0.2, 1.0, { dur: 2.8 }); add(T_MEGA, 'whoomp', 0, 0.9);
    const tl = T_MEGA + 0.02 + Math.sqrt(2 * (FL - 11 - TOPL) / 1150);
    add(tl, 'thud', -0.2, 1.0); add(tl + 0.02, 'slam', -0.2, 0.6); add(tl + 0.03, 'puff', 0, 1.0);
    for (const s of [26.95, 27.08, 27.32, 27.45]) add(s, 'thud', -0.25, 0.6); smp(27.0, 'rock_crash', -0.2, 0.6, { dur: 1.5 });
    { let s = 1.2; while (s < 29) { // deep ragged breathing (synthesised air, no voice), never over a grunt
      const climb = s > 8.6 && s < 23.6, per = s < 7.2 ? 1.65 : climb ? 1.0 + 0.3 * hash(s * 7) : 1.6;
      const near = [7.8, T_CATCH, 23.5].some((g) => Math.abs(s - g) < 0.5);
      if (!near && !(s > 26.0 && s < 27.6)) { const g = climb ? 0.9 : 0.65; add(s, 'breath', 0, g, { dur: 0.42, f: 1350 }); add(s + per * 0.42, 'breath', 0, g * 0.85, { dur: 0.55, f: 780 }); }
      s += per; } }
    return ev;
  },
};

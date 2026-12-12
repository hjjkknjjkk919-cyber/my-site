/* PIT COLUMNS — "WHO CLIMBS OUT OF THE PIT?" (31 s). Four narrow vertical shafts side by side, stones with words rain from the rim.
   MOTIVATION sprints and quits on a ledge, EGO lets go to shout back and falls, OBSESSION burns out near the top,
   DISCIPLINE is pinned by the "NO ONE BELIEVES IN YOU." slab, kicks it under his feet and climbs out. Scene object SC is read by engine.js. */
'use strict';
const ICE = '#8EEBFF';
const COLW = 239, COLG = 12, COLX = 44, COLY = 372, COLH = 1150;
const PF = FLOOR, S = 0.85, PXM = 20, STEP = 32, REACH = 70, FOOTD = 86, HX = 27, FX = 22, H0 = FOOTD, PW = 104;
const TOPM = 100, RIM_G = PF - H0 - TOPM * PXM - 92;   // surface line (hands grab it at 100 m)
const LCOL = [GREEN, GOLD, RED, ICE];
const LL = [0, 1, 2, 3].map((i) => ({ i, C: [CH[2], CH[2], CH[0], CH[1]][i], x: 0, color: LCOL[i] }));
const PAN = [-0.3, -0.1, 0.1, 0.3];

// ------------------------------------------------------------------ beat sheet
const T0 = 0.8;                                 // everyone starts climbing
const M_HIT = 11.0, M_LAND = 11.67, M_LEDGE = 9, M_FAIL = 12.6;
const E_HIT = 9.5, E_LET = 15.25, E_LAND = 16.06, E_FAIL = 16.3;
const O_BURN = 20.2, O_SLIP = 22.6, O_LAND = 23.8, O_FAIL = 22.9;
const D_SLIP = 8.3, D_CATCH = 8.62, D_PIN = 15.0, D_KICK = 17.6, D_WEDGE = 17.95, D_TOP = 24.6, D_OUT = 25.4;
const T_END = 28.0;
// climbing height in metres (linear between keys so the limb cycle never stalls)
const lin = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let k = 1; k < K.length; k++) if (t < K[k][0]) { const a = K[k - 1], b = K[k]; return lerp(a[1], b[1], (t - a[0]) / (b[0] - a[0])); } return K[K.length - 1][1]; };
const MK = [
  [[T0, 0], [3.5, 16], [7, 30], [10.4, 37], [11.0, 38]],
  [[T0, 0], [4.5, 15], [9.4, 31], [9.5, 31], [10.4, 31], [13.2, 41], [99, 41]],
  [[T0, 0], [5, 26], [10, 52], [15, 76], [18.5, 90], [20.2, 93], [99, 93]],
  [[T0, 0], [D_SLIP, 30], [D_SLIP + 0.01, 30], [9.4, 27.5], [D_PIN, 52], [D_KICK, 52], [D_WEDGE, 53.6], [D_TOP, 100], [99, 100]],
];
const fallH = (h0, h1, t0, t) => { const g = 2600 * (1 / PXM), u = t - t0; return Math.max(h1, h0 - 0.5 * g * u * u); }; // metres
function metres(i, t) {
  if (i === 0) { if (t < M_HIT) return lin(MK[0], t); return fallH(38, M_LEDGE, M_HIT, t); }
  if (i === 1) { if (t < E_LET) return lin(MK[1], t); return fallH(41, 0, E_LET, t); }
  if (i === 2) { if (t < O_BURN) return lin(MK[2], t); if (t < O_SLIP) return 93 - 1.6 * sine(ramp(t, O_BURN + 0.8, O_SLIP)); return fallH(91.4, 0, O_SLIP, t); }
  if (t >= D_SLIP && t < D_CATCH) return 30 - 2.5 * ein(ramp(t, D_SLIP, D_CATCH));
  if (t >= D_CATCH && t < 9.4) return 27.5;
  return lin(MK[3], t);
}
const pelY = (i, t) => PF - H0 - metres(i, t) * PXM;

// stones thrown from the rim: [t hit, word, hits?, side]
const THROWS = [
  [[4.2, 'LOL', 0, 1], [7.6, 'TOO SLOW', 0, -1], [M_HIT, 'NOBODY CARES', 1, 1]],
  [[3.1, 'LOSER', 0, -1], [E_HIT, "YOU'RE NOTHING", 1, -1], [12.2, 'FAKE', 0, 1], [14.1, 'JOKE', 0, -1]],
  [[5.5, 'CRAZY', 0, 1], [9.0, 'SLOW DOWN', 0, -1], [14.0, 'OBSESSED', 1, 1], [19.0, 'REST?', 0, -1]],
  [[3.6, 'QUIT', 0, 1], [6.4, 'WEAK', 0, -1], [D_SLIP, "YOU CAN'T", 1, 1], [11.6, 'GIVE UP', 0, -1], [13.2, 'FAILURE', 0, 1], [20.5, 'STAY DOWN', 1, -1], [22.4, 'NEVER', 0, 1]],
];
const SAY = [
  [[1.4, 2.9, "LET'S GO!!"], [5.0, 6.6, 'EASY!'], [11.05, 11.9, 'OW!'], [12.5, 15.6, 'MAYBE\nTOMORROW...']],
  [[1.5, 3.0, 'WATCH ME.'], [9.6, 10.9, 'HEY!!'], [12.5, 14.4, "I'M BETTER\nTHAN YOU!"], [14.6, 15.5, 'COME DOWN\nHERE!'], [16.6, 18.2, '...']],
  [[1.5, 2.8, 'MORE.'], [6.5, 8.0, 'FASTER!'], [11.5, 13.0, 'MORE!!'], [16.0, 17.6, "DON'T\nSTOP!"], [20.6, 22.4, "CAN'T FEEL\nMY ARMS..."]],
  [[1.6, 3.4, 'ONE HOLD\nAT A TIME.'], [9.0, 10.6, 'STILL HERE.'], [18.1, 19.9, 'THANKS FOR\nTHE STEP.'], [25.7, 27.8, 'STEP\nBY STEP.']],
];
const FAIL = [M_FAIL, E_FAIL, O_FAIL, 999], TAG = ['QUIT', 'FELL', 'BURNOUT', null];

// ------------------------------------------------------------------ poses
const hangV = (C, j) => hangOff(C, j ? 1 : -1);
function buildPose(L, sp) {
  const C = L.C, P = basePose(L);
  P.bar = 'none'; P.s = S; P.handW = [1, 1]; P.kneeOut = sp.ko === undefined ? 0.75 : sp.ko; P.d = sp.d || 0; P.lean = sp.lean || 0; P.roll = sp.roll || 0;
  P.headPitch = sp.hp || 0; P.headYaw = sp.hy || 0; P.headRoll = sp.hr || 0; P.eyes = sp.eyes || 'angry'; P.mouth = sp.mouth || 0.08; P.blink = sp.blink || 0;
  P.kneeJit = sp.jit || 0; P.shrug = sp.sh || 0;
  P.x = sp.x || 0;
  const pl = lerp(C.hipY0, C.hipYpar, Math.max(0, P.d)) * S;
  P.yo = sp.ground !== undefined ? sp.ground - FLOOR : sp.py - FLOOR + pl;
  if (sp.feet) P.feet = sp.feet.map((f, j) => (f.loc ? f.loc : [(f[0] - P.x) / S, (FLOOR + P.yo - f[1]) / S, 7]));
  if (sp.rot) { P.rot = sp.rot; P.pivot = 'pel'; }
  const R1 = rig(L, C, P);
  P.handAlt = [0, 1].map((j) => {
    const h = sp.hands ? sp.hands[j] : 'hang';
    if (h === 'hang') return 'hang';
    const loc = (w) => [(w[0] - R1.sh[j][0]) / S, (R1.sh[j][1] - w[1]) / S, 9];
    if (h.w && h.v) return arcLerp(loc(h.w), h.v, h.k);
    if (h.w) return loc(h.w);
    return h.v;
  });
  const R = rig(L, C, P);
  return { P, R, grip: (sp.hands || []).map((h) => !!(h && h.w && !(h.k > 0.5))) };
}
// climbing limb cycle driven by height: diagonal pairs, each limb moves half the time from hold n to n+2
function limb(sx, par, base, dir, xo, lat) {
  const q = (sx - par) / 2, k = Math.floor(q), f = q - k, n0 = 2 * k + par, e = f < 0.5 ? sine(f * 2) : 1, lift = f < 0.5 ? Math.sin(Math.PI * f * 2) : 0;
  return [xo + lat * 6 * lift, PF - (H0 + lerp(n0, n0 + 2, e) * STEP + base)];
}
function climbSpec(H, t, o = {}) {
  const sx = H / STEP, sway = 5 * Math.sin(Math.PI * sx);
  const hands = [0, 1].map((j) => ({ w: limb(sx, j, REACH, 1, (j ? 1 : -1) * HX, j ? 1 : -1) }));
  const feet = [0, 1].map((j) => limb(sx, 1 - j, -FOOTD, 1, (j ? 1 : -1) * FX, j ? 1 : -1));
  return Object.assign({ x: sway, py: PF - H0 - H, hands, feet, hp: 0.18 + 0.05 * Math.sin(t * 2), eyes: 'angry', mouth: 0.1 }, o);
}
const holdPos = (n, hand) => (hand ? [(n % 2 ? 1 : -1) * HX, PF - (H0 + n * STEP + REACH)] : [(n % 2 ? -1 : 1) * FX, PF - (H0 + n * STEP - FOOTD)]);

function fallSpec(L, t, t0, H, o = {}) {
  const u = t - t0, fl = (j) => ({ v: [(j ? 1 : -1) * (26 + 6 * Math.sin(t * 23 + j)), 30 + 14 * Math.sin(t * 17 + 2 * j), 12] });
  return Object.assign({ x: 0, py: PF - H0 - H * PXM, hands: [fl(0), fl(1)], feet: [{ loc: [-26, 30 + 18 * Math.sin(t * 19), 14] }, { loc: [26, 30 + 18 * Math.cos(t * 21), 14] }],
    rot: 0.25 * Math.sin(u * 5), eyes: 'scream', mouth: 0.8, hp: -0.3 }, o);
}
const lieSpec = (x, k, o = {}) => Object.assign({ x, py: PF - 16, rot: lerp(0, Math.PI / 2, k), hands: [{ v: [-30, -40, 6] }, { v: [30, -46, 4] }], feet: [{ loc: [-14, 5, 4] }, { loc: [16, 5, 4] }], eyes: 'dull', mouth: 0.05, blink: 0.6, ko: 0.2 }, o);

const SC_CACHE = new Map();
function laneState(i, t) {
  const key = i * 1e6 + Math.round(t * 600); if (SC_CACHE.has(key)) return SC_CACHE.get(key); if (SC_CACHE.size > 8000) SC_CACHE.clear();
  const L = LL[i], m = metres(i, t), H = m * PXM;
  let sp, rage = 0;
  if (i === 0) {
    if (t < M_HIT) sp = climbSpec(H, t, { eyes: t > 9 ? 'sad' : 'angry', mouth: t < 7 ? 0.35 : 0.15 });
    else if (t < M_LAND) sp = fallSpec(L, t, M_HIT, m);
    else { // sits on the ledge, head drops
      const k = sine(ramp(t, M_LAND, M_LAND + 0.5)), g = PF - M_LEDGE * PXM;
      sp = { x: -46, d: lerp(0.5, 1, k), ground: g, feet: [{ loc: [-26, 5, 16] }, { loc: [24, 5, 16] }], hands: [{ v: [-6, -30, 26] }, { v: [6, -30, 26] }],
        hp: lerp(0, 0.55, sine(ramp(t, M_LAND + 0.6, M_LAND + 1.6))), lean: 0.25 * k, eyes: 'sad', mouth: 0.04, blink: blinkAt(t, 2.9, 0.4) };
    }
  } else if (i === 1) {
    if (t < E_HIT) sp = climbSpec(H, t, { eyes: 'angry', mouth: 0.2 });
    else if (t < 10.4) { sp = climbSpec(H, t, { eyes: 'scream', mouth: 0.7, hy: 0.0, hp: 0.45 }); }
    else if (t < 12.5) sp = climbSpec(H, t, { eyes: 'angry', mouth: 0.25, hp: 0.35 });
    else if (t < E_LET) { // one hand off the wall: shakes a fist up at the rim, then both
      sp = climbSpec(H, Math.min(t, 13.2), { eyes: 'scream', mouth: 0.6 + 0.3 * Math.abs(Math.sin(t * 9)), hp: 0.5 });
      const sh = Math.sin(t * 22) * 6, k1 = sine(ramp(t, 12.5, 12.8)), k2 = sine(ramp(t, 14.5, 14.8));
      sp.hands = [k2 > 0 ? { w: sp.hands[0].w, v: [-22 + sh, 58, 18], k: k2 } : sp.hands[0], { w: sp.hands[1].w, v: [24 - sh, 58, 18], k: k1 }];
      if (k2 > 0.5) sp.x = 4 * Math.sin(t * 30);
    } else if (t < E_LAND) sp = fallSpec(L, t, E_LET, m);
    else sp = lieSpec(0, sine(ramp(t, E_LAND, E_LAND + 0.25)));
  } else if (i === 2) {
    rage = sine(ramp(t, 9.5, 12)) * (1 - sine(ramp(t, O_BURN, O_BURN + 1.5)));
    if (t < O_BURN) sp = climbSpec(H, t, { eyes: t > 9.5 ? 'slit' : 'angry', mouth: 0.15 + 0.35 * rage, jit: 0.2 * rage * Math.sin(t * 40) });
    else if (t < O_SLIP) { // burnout: hangs, trembling, sliding down a little
      sp = climbSpec(lin(MK[2], O_BURN) * PXM, O_BURN, { eyes: 'sad', mouth: 0.3 });
      sp.py = PF - H0 - H; const tr = Math.sin(t * 47) * 2.5 * ramp(t, O_BURN, O_SLIP); sp.x += tr; sp.hp = lerp(0.2, 0.55, ramp(t, O_BURN, O_SLIP)); sp.hands = sp.hands.map((h) => ({ w: [h.w[0] + tr, h.w[1] + 0] }));
      sp.feet = sp.feet.map((f) => [f[0], f[1] + 1.6 * PXM * sine(ramp(t, O_BURN + 0.8, O_SLIP))]);
    } else if (t < O_LAND) sp = fallSpec(L, t, O_SLIP, m, { eyes: 'dull', mouth: 0.3 });
    else sp = lieSpec(10, sine(ramp(t, O_LAND, O_LAND + 0.25)), { hr: 0.3 });
  } else {
    if (t < D_SLIP) sp = climbSpec(H, t, { eyes: 'angry', mouth: 0.08 });
    else if (t < D_CATCH) { sp = climbSpec(30 * PXM, D_SLIP, { eyes: 'scream', mouth: 0.5 }); sp.py = PF - H0 - H; sp.hands = [{ v: [-16, 60, 14] }, { w: [HX, PF - H0 - H - 100] }]; sp.feet = [{ loc: [-24, 40, 14] }, { loc: [22, 20, 10] }]; }
    else if (t < 9.4) { sp = climbSpec(H, t, { eyes: 'angry', mouth: 0.25 }); }
    else if (t < D_PIN - 0.05) sp = climbSpec(H, t, { eyes: 'angry', mouth: 0.08 });
    else if (t < D_WEDGE) { // pinned by the slab: arms brace up under it, knees fold
      const sink = slabSink(t), base = climbSpec(52 * PXM, D_PIN, {});
      const sy = slabY(t) + 18, tr = Math.sin(t * 41) * 1.8;
      sp = Object.assign(base, { py: base.py + sink + tr * 0.3, x: base.x + tr, hands: [{ w: [-24, sy] }, { w: [24, sy] }], eyes: t < D_KICK ? 'slit' : 'scream', mouth: t < D_KICK ? 0.15 : 0.9, hp: -0.05 });
      if (t > D_KICK) { const k = sine(ramp(t, D_KICK, D_WEDGE)); sp.py -= 18 * k; sp.hands = [{ w: [-26, lerp(sy, base.py - 120, k)] }, { w: [26, lerp(sy, base.py - 120, k)] }]; }
    } else if (t < D_TOP) sp = climbSpec(H, t, { eyes: 'angry', mouth: t < 19 ? 0.3 : 0.1 });
    else if (t < D_OUT) { // mantle over the rim
      const u = sine(ramp(t, D_TOP, D_OUT)), c = climbSpec(TOPM * PXM, D_TOP, {}), st = RIM_G - lerp(CH[1].hipY0, CH[1].hipYpar, 0) * S;
      sp = Object.assign(c, { py: lerp(c.py, st, u), hands: [0, 1].map((j) => ({ w: [(j ? 1 : -1) * 32, RIM_G], v: hangV(L.C, j), k: sine(ramp(u, 0.6, 1)) })),
        feet: c.feet.map((f, j) => [lerp(f[0], (j ? 1 : -1) * 16, u), lerp(f[1], RIM_G - 5, u)]), mouth: 0.4 });
    } else { // standing in the light, glances back down the pit
      sp = { x: 0, ground: RIM_G, hands: ['hang', 'hang'], eyes: 'angry', mouth: 0.06, hp: 0.4 * win(t, 26.4, 27.6, 0.4), hy: 0, ko: 0.55, blink: blinkAt(t, 3.1, 0.2) };
    }
  }
  const out = Object.assign(buildPose(L, sp), { rage, m });
  SC_CACHE.set(key, out); return out;
}

// ------------------------------------------------------------------ the slab (DISCIPLINE)
const SLAB_W = 196, SLAB_H = 40;
const slabSink = (t) => 22 * eout(ramp(t, D_PIN, D_PIN + 0.25)) + 4 * Math.sin(t * 3);
function slabY(t) { // top of the slab while it rides on his arms
  const base = PF - H0 - 52 * PXM - 128;
  if (t < D_PIN) return base - 900 * Math.pow(D_PIN - t, 1.5) * 1.6;
  return base + slabSink(t);
}
function slabPose(t) { // [cx, cy, angle] or null
  if (t < D_PIN - 0.55) return null;
  if (t < D_KICK) return [0, slabY(t) + SLAB_H / 2, t < D_PIN ? 0.2 * (D_PIN - t) : 0.03 * Math.sin(t * 9)];
  const wedgeY = PF - H0 - 53.6 * PXM + FOOTD + 2 + SLAB_H / 2;
  if (t < D_WEDGE) { const k = ein(ramp(t, D_KICK + 0.08, D_WEDGE)), a = sine(ramp(t, D_KICK, D_KICK + 0.12)); return [lerp(0, -10, k), lerp(slabY(D_KICK) + SLAB_H / 2 - 14 * a, wedgeY, k), lerp(0.03, -0.06, k) + 0.35 * Math.sin(Math.PI * k)]; }
  return [-10, wedgeY, -0.06];
}

// ------------------------------------------------------------------ drawing: the shaft
function stonePoly(r, seed, n = 9) { ctx.beginPath(); for (let k = 0; k < n; k++) { const an = k / n * 6.283, rr = r * (0.78 + 0.34 * hash(seed + k * 1.7)); ctx.lineTo(Math.cos(an) * rr * 1.12, Math.sin(an) * rr * 0.86); } ctx.closePath(); }
function drawShaft(i, t, cam, v, vis) {
  const col = LCOL[i], y0 = vis.y0, y1 = vis.y1;
  // back wall: dark, a touch warmer toward the light
  const dk = (y) => sat((PF - y) / (TOPM * PXM));
  let g = ctx.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, rgba(mixc(mixc('#07090B', '#2A2622', 0.9 * dk(y0)), col, 0.05), 1)); g.addColorStop(1, rgba(mixc(mixc('#07090B', '#2A2622', 0.9 * dk(y1)), col, 0.05), 1));
  ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, y0 - 5, vis.x1 - vis.x0 + 10, y1 - y0 + 10);
  // masonry of rough stones
  const RH = 46, r0 = Math.floor((PF - y1) / RH) - 1, r1 = Math.ceil((PF - y0) / RH) + 1;
  for (let r = r0; r <= r1; r++) {
    const yb = PF - r * RH; if (yb - RH > PF || yb < RIM_G) continue;
    let x = -PW - 30 * hash(r * 3.3);
    for (let c = 0; x < PW; c++) {
      const w = 44 + 34 * hash(r * 7.1 + c * 3.7), h = RH - 4 - 6 * hash(r * 2.3 + c), sd = r * 13.7 + c * 5.1, sh = 0.75 + 0.5 * hash(sd), lit = dk(yb);
      ctx.fillStyle = rgba(mixc(mixc('#15181B', '#3A342D', 0.8 * lit), col, 0.04), 0.9 * sh);
      ctx.beginPath(); ctx.roundRect(x + 2, yb - h, w - 4, h - 2, 9); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.035)'; ctx.fillRect(x + 6, yb - h + 2, w - 14, 3);
      if (hash(sd * 1.3) > 0.82) { ctx.strokeStyle = 'rgba(0,0,0,0.45)'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x + w * 0.3, yb - h + 3); ctx.lineTo(x + w * 0.45, yb - h * 0.5); ctx.lineTo(x + w * 0.38, yb - 4); ctx.stroke(); }
      x += w;
    }
  }
  // moss and wet streaks
  for (let k = Math.floor((PF - y1) / 140); k <= (PF - y0) / 140; k++) {
    const y = PF - k * 140 - 60 * hash(k * 2.9), x = (hash(k * 4.1) - 0.5) * 2 * PW;
    if (y < RIM_G + 30 || y > PF) continue;
    g = ctx.createLinearGradient(0, y, 0, y + 90); g.addColorStop(0, 'rgba(60,90,50,0.22)'); g.addColorStop(1, 'rgba(60,90,50,0)');
    ctx.fillStyle = g; ctx.fillRect(x - 3, y, 6 + 6 * hash(k), 90);
  }
  // climbing holds (the same grid the limbs use)
  const n0 = Math.floor((PF - H0 - y1) / STEP) - 4, n1 = Math.ceil((PF - H0 - y0) / STEP) + 4;
  for (let n = n0; n <= n1; n++) for (const hand of [1, 0]) {
    const [x, y] = holdPos(n, hand); if (y < RIM_G + 10 || y > PF - 4 || n < -2) continue;
    ctx.save(); ctx.translate(x, y + 3); ctx.fillStyle = 'rgba(0,0,0,0.5)'; stonePoly(hand ? 8.5 : 9.5, n * 3.1 + hand, 7); ctx.fill(); ctx.translate(0, -4);
    ctx.fillStyle = rgba(mixc('#4A4842', '#8A7D6A', 0.6 * dk(y)), 1); stonePoly(hand ? 8 : 9, n * 3.1 + hand, 7); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(-4, -5, 7, 2); ctx.restore();
  }
  // side walls: jagged rock with a faint rim light in the lane colour
  for (const sg of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(sg * 400, y0 - 10);
    for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(sg * (PW + 10 * noise(y * 0.021 + sg * 5) + 6 * noise(y * 0.09 + sg)), y);
    ctx.lineTo(sg * 400, y1 + 10); ctx.closePath();
    ctx.fillStyle = '#040506'; ctx.fill();
    ctx.save(); ctx.clip(); ctx.strokeStyle = rgba(col, 0.32); ctx.lineWidth = 3; glow(col, 8, 0.5); ctx.beginPath();
    for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(sg * (PW + 10 * noise(y * 0.021 + sg * 5) + 6 * noise(y * 0.09 + sg)), y);
    ctx.stroke(); noGlow(); ctx.restore();
  }
  // pit floor with a heap of fallen stones
  if (y1 > PF - 40) {
    ctx.fillStyle = '#060708'; ctx.fillRect(vis.x0 - 5, PF, vis.x1 - vis.x0 + 10, 400);
    for (let k = 0; k < 22; k++) { const x = (hash(k * 3.7 + i) - 0.5) * 2 * PW, r = 7 + 10 * hash(k * 1.3 + i); ctx.save(); ctx.translate(x, PF + 2 - r * 0.4); ctx.fillStyle = rgba(mixc('#2B2A28', '#4D4A44', hash(k)), 1); stonePoly(r, k * 2.1 + i * 7); ctx.fill(); ctx.restore(); }
    ctx.strokeStyle = rgba(col, 0.25); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-PW, PF); ctx.lineTo(PW, PF); ctx.stroke();
  }
  // the surface and the sky above the rim
  if (y0 < RIM_G + 30) {
    g = ctx.createLinearGradient(0, RIM_G - 700, 0, RIM_G);
    g.addColorStop(0, '#1C2A44'); g.addColorStop(0.6, '#8A5A4A'); g.addColorStop(1, '#FFB070');
    ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, Math.min(y0, RIM_G - 700) - 5, vis.x1 - vis.x0 + 10, RIM_G - Math.min(y0, RIM_G - 700) + 5);
    const sg = ctx.createRadialGradient(30, RIM_G - 40, 5, 30, RIM_G - 40, 240); sg.addColorStop(0, 'rgba(255,236,190,0.95)'); sg.addColorStop(0.2, 'rgba(255,200,130,0.5)'); sg.addColorStop(1, 'rgba(255,170,100,0)');
    ctx.fillStyle = sg; ctx.fillRect(-300, RIM_G - 300, 600, 300);
    ctx.fillStyle = '#0B0A0A'; ctx.beginPath(); ctx.moveTo(vis.x0 - 10, RIM_G + 40);
    for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3)) - (Math.abs(x) > PW ? 0 : 0));
    ctx.lineTo(vis.x1 + 10, RIM_G + 40); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(255,190,120,0.55)'; ctx.lineWidth = 2; ctx.beginPath(); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3))); ctx.stroke();
    for (let k = 0; k < 18; k++) { const x = vis.x0 + (k + hash(k * 2.3)) / 18 * (vis.x1 - vis.x0), h = 6 + 9 * hash(k * 5.7); ctx.strokeStyle = '#141210'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(x, RIM_G - 4); ctx.lineTo(x + 3 * Math.sin(t * 2 + k), RIM_G - 4 - h); ctx.stroke(); }
  }
  // diffuse light falling in from the rim (soft, no hard beam)
  { const a = 0.5 * sat(1 - (Math.max(y0, RIM_G) - RIM_G) / 1100);
    if (a > 0.01) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; g = ctx.createLinearGradient(0, RIM_G, 0, RIM_G + 1100); g.addColorStop(0, `rgba(255,190,130,${0.28 * a / 0.5})`); g.addColorStop(1, 'rgba(255,190,130,0)'); ctx.fillStyle = g; ctx.fillRect(-PW, RIM_G, 2 * PW, 1100); ctx.restore(); } }
  // MOTIVATION's ledge
  if (i === 0) { const y = PF - M_LEDGE * PXM; ctx.fillStyle = '#2C2A27'; ctx.beginPath(); ctx.moveTo(-PW - 10, y - 6); ctx.lineTo(-8, y - 4); ctx.quadraticCurveTo(0, y + 6, -12, y + 18); ctx.lineTo(-PW - 10, y + 34); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = rgba(GREEN, 0.3); ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(-PW, y - 6); ctx.lineTo(-8, y - 4); ctx.stroke(); }
}
function drawStone(x, y, r, rot, word, seed, a = 1) {
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y);
  ctx.save(); ctx.rotate(rot); const g = ctx.createLinearGradient(-r, -r, r, r); g.addColorStop(0, '#77746E'); g.addColorStop(1, '#2B2A29');
  ctx.fillStyle = g; stonePoly(r, seed); ctx.fill(); ctx.strokeStyle = 'rgba(0,0,0,0.7)'; ctx.lineWidth = 1.5; ctx.stroke();
  ctx.strokeStyle = 'rgba(0,0,0,0.45)'; ctx.beginPath(); ctx.moveTo(-r * 0.3, -r * 0.5); ctx.lineTo(r * 0.1, 0); ctx.lineTo(-r * 0.05, r * 0.5); ctx.stroke(); ctx.restore();
  if (word) { ctx.font = '700 15px Outfit'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.95)'; ctx.lineWidth = 4; ctx.strokeText(word, 0, r + 12); glow(RED, 8, 0.8); ctx.fillStyle = '#FF4D4D'; ctx.fillText(word, 0, r + 12); noGlow(); }
  ctx.restore();
}
function drawThrows(i, t) {
  for (const [th, word, hit, side] of THROWS[i]) {
    const dt = th - t; if (dt > 1.6) continue;
    const S0 = laneState(i, Math.min(t, th)).R, hd = laneState(i, th).R.head, r = word.length > 8 ? 17 : 14, seed = th * 7.3;
    const tx = hit ? hd[0] + side * 4 : hd[0] + side * 58, ty = hit ? hd[1] - 16 : hd[1];
    if (dt > 0) { const y = ty - 820 * dt - 900 * dt * dt; drawStone(tx - side * 30 * dt, y, r, dt * 6 * side, word, seed); }
    else { const u = -dt; if (u > 2.2) continue;
      if (hit) drawStone(tx + side * 160 * u, ty - 260 * u + 1300 * u * u, r, -u * 9 * side, u < 0.6 ? word : null, seed, 1 - ramp(u, 1.4, 2.2));
      else drawStone(tx - side * 4 * u, ty + 820 * u + 1300 * u * u, r, -u * 6 * side, word, seed); }
    void S0;
  }
}
function drawSlab(t) {
  const sp = slabPose(t); if (!sp) return;
  const [cx, cy, an] = sp;
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(an);
  ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-SLAB_W / 2 + 4, -SLAB_H / 2 + 6, SLAB_W, SLAB_H);
  const g = ctx.createLinearGradient(0, -SLAB_H / 2, 0, SLAB_H / 2); g.addColorStop(0, '#6E6A63'); g.addColorStop(1, '#2E2C2A');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-SLAB_W / 2, -SLAB_H / 2 + 4); ctx.lineTo(-SLAB_W / 2 + 14, -SLAB_H / 2); ctx.lineTo(SLAB_W / 2 - 8, -SLAB_H / 2 + 2); ctx.lineTo(SLAB_W / 2, SLAB_H / 2 - 6); ctx.lineTo(SLAB_W / 2 - 18, SLAB_H / 2); ctx.lineTo(-SLAB_W / 2 + 6, SLAB_H / 2 - 2); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(0,0,0,0.75)'; ctx.lineWidth = 2; ctx.stroke();
  ctx.font = '700 15px Outfit'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.letterSpacing = '1px'; glow(RED, 8, 0.9); ctx.fillStyle = '#FF4D4D';
  ctx.fillText('NO ONE BELIEVES', 0, -7); ctx.fillText('IN YOU.', 0, 11); noGlow(); ctx.letterSpacing = '0px';
  ctx.restore();
  if (t > D_WEDGE) { // dust and cracks where it bit into the walls
    const u = t - D_WEDGE; if (u < 1.2) for (let k = 0; k < 14; k++) { const sg = k % 2 ? 1 : -1, x = sg * (SLAB_W / 2 - 4) + sg * 40 * u * hash(k), y = cy - 10 - 30 * u * hash(k * 3) + 40 * u * u; ctx.fillStyle = `rgba(150,140,125,${0.5 * (1 - u / 1.2)})`; ctx.beginPath(); ctx.arc(x - 10, y, 3 + 6 * u * hash(k * 2), 0, 6.283); ctx.fill(); }
  }
}

// ------------------------------------------------------------------ bubbles (screen space)
function bubble(cam, R, s, k, col) {
  const [hx, hy] = camXY(cam, R.head[0], R.head[1]), lines = s.split('\n'), fs = 24 * Math.min(1.6, Math.sqrt(cam.z));
  ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.6); ctx.font = `700 ${fs}px Outfit`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const x = clamp(hx, cam.v.x + 70, cam.v.x + cam.v.w - 70), y0 = hy - 34 * cam.z - (lines.length - 1) * fs * 1.05 - 8 * (1 - eout(k));
  lines.forEach((ln, j) => { const y = y0 + j * fs * 1.05; ctx.strokeStyle = 'rgba(0,0,0,0.95)'; ctx.lineWidth = 6; ctx.strokeText(ln, x, y); glow(col, 10, 0.7); ctx.fillStyle = j === lines.length - 1 && lines.length > 1 ? rgba(mixc('#FFFFFF', col, 0.55), 1) : '#FFFFFF'; ctx.fillText(ln, x, y); noGlow(); });
  ctx.restore();
}

// ------------------------------------------------------------------ impacts
const IMPACTS = [
  [D_SLIP, 0.5, ICE, 'rock', [3]], [E_HIT, 0.55, GOLD, 'rock', [1]], [M_HIT, 0.55, GREEN, 'rock', [0]], [M_LAND, 0.5, GREEN, 'slam', [0]],
  [14.0, 0.3, RED, 'rock', [2], { hit: 0 }], [D_PIN, 1.0, ICE, 'crush', [3]], [E_LAND, 0.8, GOLD, 'slam', [1]], [D_WEDGE, 0.85, ICE, 'slam', [3]],
  [20.5, 0.35, ICE, 'rock', [3], { hit: 0 }], [O_LAND, 0.8, RED, 'slam', [2]], [D_OUT, 0.6, ICE, 'step', [3]],
];
const failK = (i, t) => ramp(t, FAIL[i], FAIL[i] + 0.35);

// ------------------------------------------------------------------ scene
const SC = {
  NAME: 'video_pit_columns', DUR: 31.0, GRAIN: true, NLANES: 4, NORING: true,
  END_T: T_END, END_DIM: 0.62,
  END: [['WHICH ONE', '#FFFFFF', 770, 96], ['ARE YOU?', RED, 880, 116], ['EVERY STONE THROWN AT YOU', '#FFFFFF', 1210, 40], ['IS A STEP.', ICE, 1270, 50]],
  IMPACTS,
  TWARP: (i, t) => (i === 3 && t < 1.3 ? 15.4 + 0.25 * t : t),
  LAYOUT: { x: COLX, y: COLY, w: COLW, h: COLH, gap: COLG, r: 10, hud: true, col: true, outer: true },
  RECTS: (i, t) => ({ x: COLX + i * (COLW + COLG), y: COLY, w: COLW, h: COLH, r: 10, a: 1, ah: COLH }),
  LANES: [{ name: 'MOTIVATION', color: GREEN }, { name: 'EGO', color: GOLD }, { name: 'OBSESSION', color: RED }, { name: 'DISCIPLINE', color: ICE }],
  FS_WIN: [[3, -1, 1.3]],
  progress(i, t) {
    const m = Math.max(0, metres(i, t)), f = failK(i, t);
    return { label: Math.floor(m) + 'M', frac: m / 100, fail: f, tag: f > 0 ? TAG[i] : null, flash: i === 3 && t >= D_TOP ? Math.exp(-(t - D_TOP) * 2) : 0 };
  },
  cam(i, t) {
    const py = (pelY(i, t) + pelY(i, t - 0.06) + pelY(i, t - 0.12)) / 3;
    if (i === 3) {
      const pin = win(t, D_PIN - 0.1, D_WEDGE + 0.3, 0.3), top = sine(ramp(t, D_TOP - 0.3, D_OUT + 0.5));
      return [1.5 * (1 + 0.3 * pin) * (1 - 0.1 * top), 0, lerp(py - 20 - 40 * pin, RIM_G - 120, top), 0.56];
    }
    return [1.5 * (1 + 0.1 * (i === 2 ? win(t, 10, O_BURN, 1) : 0)), 0, py - 20, 0.56];
  },
  fcam(i, t) { const S1 = laneState(3, t).R; return [2.35, 0, S1.sc[1] - 20, 0.52]; },
  shake(i, t) { return i === 3 ? 2.4 * win(t, D_PIN, D_KICK, 0.2) : i === 2 ? 1.2 * win(t, 11, O_BURN, 1) : 0; },
  flash(i, t) {
    if (i === 3) return [t < 2 ? '#FFFFFF' : ICE, t < 2 ? 0.6 * (t >= 1.3 ? Math.exp(-(t - 1.3) * 9) : 0) : 0.18 * win(t, D_TOP, D_TOP + 0.5, 0.1) + 0.2 * win(t, D_PIN, D_PIN + 0.1, 0.02)];
    return ['#FFFFFF', 0.2 * win(t, [M_HIT, E_HIT, 14.0][i], [M_HIT, E_HIT, 14.0][i] + 0.1, 0.02)];
  },
  border(i, t) { if (i < 3 && t >= FAIL[i] && t < FAIL[i] + 1.4) return rgba(RED, 0.6 + 0.4 * Math.abs(Math.sin((t - FAIL[i]) * 14))); if (i === 3 && t > D_TOP) return rgba(ICE, 0.9); return null; },
  dim(i, t) { return i < 3 ? 0.5 * failK(i, t) : 0; },
  drawWorld(i, t, cam, v) {
    const vis = visRect(cam, v), St = laneState(i, t);
    drawShaft(i, t, cam, v, vis);
    if (i === 3 && !(t >= D_PIN - 0.6 && t < D_KICK + 0.1)) drawSlab(t);
    if (i === 2 && St.rage > 0.02) drawRage(St.R, t, St.rage, 0.3, 0.3);
    drawFigure(St.P, St.R, { grip: St.grip });
    if (i === 3 && t >= D_PIN - 0.6 && t < D_KICK + 0.1) drawSlab(t);
    drawThrows(i, t);
    drawMotes(vis, t, LCOL[i], 0.8, i * 5 + 1);
  },
  drawScreen(i, t, cam, v) {
    const R = laneState(i, t).R;
    for (const [a, b, s] of SAY[i]) { const k = win(t, a, b, 0.15); if (k > 0.01) bubble(cam, R, s, k, LCOL[i]); }
    if (i === 3) { drawTunnel(v, t, 0.85 * win(t, D_PIN + 0.1, D_KICK + 0.1, 0.3), 1.3); drawGodRay(v, t, 0.8 * ramp(t, D_TOP - 0.2, D_OUT + 0.6)); }
  },
  drawTop2(t) { // title: huge over the hook frame, then settles above the four shafts
    const f = fsAt(3, t), y1 = lerp(236, 520, f), y2 = lerp(304, 640, f), sz = lerp(60, 104, f), a = t >= T_END ? 1 - ramp(t, T_END, T_END + 0.3) : 1;
    if (a <= 0.01) return;
    ctx.save(); ctx.globalAlpha = a; ctx.font = `700 ${sz}px Outfit`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.letterSpacing = '1px';
    const line = (parts, y) => { const ws = parts.map((p) => ctx.measureText(p[0]).width), tot = ws.reduce((s, w) => s + w, 0); let x = W / 2 - tot / 2; ctx.textAlign = 'left';
      parts.forEach(([s, c], j) => { ctx.strokeStyle = 'rgba(0,0,0,0.92)'; ctx.lineWidth = sz * 0.17; ctx.strokeText(s, x, y); glow(c, 14, 0.7); ctx.fillStyle = c; ctx.fillText(s, x, y); noGlow(); x += ws[j]; }); };
    line([['WHO CLIMBS OUT', '#FFFFFF']], y1); line([['OF THE ', '#FFFFFF'], ['PIT?', RED]], y2);
    ctx.letterSpacing = '0px'; ctx.restore();
  },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    impactAudio(add, smp);
    add(0.02, 'subbam', 0, 0.9); add(0.05, 'heart', 0, 0.9); add(0.75, 'heart', 0, 0.7); add(1.3, 'whoomp', 0, 0.7);
    for (let s = 0; s < SC.DUR; s += 6) add(s, 'wind', 0, 0.45, { dur: Math.min(6.4, SC.DUR - s) });
    // hand grabs: a soft scrape each time a limb lands on a hold
    for (let i = 0; i < 4; i++) { let n0 = null; for (let s = T0; s < SC.DUR; s += 1 / 120) { const m = metres(i, s), n = Math.floor(m * PXM / STEP); if (n0 !== null && n > n0 && !(i === 3 && s > D_PIN - 0.1 && s < D_WEDGE)) add(s, 'step', PAN[i], i === 3 ? 0.3 : 0.2); n0 = n; } }
    // falling stones whistle in
    THROWS.forEach((L, i) => L.forEach(([th]) => smp(th - 0.75, 'whistle_fall', PAN[i], 0.22, { dur: 0.75 })));
    smp(D_PIN - 0.7, 'whistle_fall', 0.3, 0.5, { dur: 0.7 });
    // breath and voices of effort
    for (let s = 2; s < M_HIT; s += 2.4) smp(s, 'panting', PAN[0], 0.16, { dur: 1.6 });
    smp(E_LET + 0.05, 'scream_a', PAN[1], 0.45, { dur: 0.8 }); smp(E_LAND + 0.2, 'laugh_group', 0, 0.42, { dur: 3.0 }); // the only laugh
    for (let s = 12; s < O_BURN; s += 1.8) smp(s, 'strain', PAN[2], 0.2, { dur: 0.8 });
    smp(O_BURN + 0.4, 'wheeze', PAN[2], 0.4, { dur: 1.8 }); smp(O_SLIP + 0.05, 'scream_e', PAN[2], 0.35, { dur: 0.8 });
    for (let s = 3; s < D_TOP; s += 2.7) if (s < D_PIN - 0.3 || s > D_WEDGE + 0.4) smp(s, 'panting', PAN[3], 0.18 + 0.12 * ramp(s, 18, 24), { dur: 1.6 });
    for (let s = D_PIN + 0.2; s < D_KICK; s += 0.78) add(s, 'heart', 0, 1.0);
    smp(D_PIN + 0.3, 'strain', PAN[3], 0.6, { dur: 1.2 }); smp(D_KICK - 0.1, 'strain', PAN[3], 0.9, { dur: 1.0 }); add(D_KICK, 'riser', 0, 0.35, { dur: 0.4 });
    add(D_TOP - 0.2, 'hum', 0, 0.8, { dur: SC.DUR - D_TOP + 0.2 }); smp(D_OUT + 0.2, 'wheeze', PAN[3], 0.4, { dur: 1.6 });
    add(T_END, "subbam", 0, 1.0); add(T_END + 0.45, 'bam', 0, 0.6);
    return ev;
  },
};

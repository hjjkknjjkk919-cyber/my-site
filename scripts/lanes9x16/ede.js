/* EGO vs ENVY vs DISCIPLINE — "WHO ARE YOU?" (32 s). Cold open full-screen on DISCIPLINE in a storm-soaked shaft, then three vertical
   climbing columns. EGO sprints, shows off, slips, smashes the rock and buries himself. ENVY stares sideways at the others, lunges,
   tries to kick rocks onto DISCIPLINE and falls. DISCIPLINE climbs, eyes up, through blood and stone to the 100 M summit. */
'use strict';
const ICE = '#00F0FF', ENV = '#39FF14', EGOC = '#FFD700', YRED = '#FF2424';
const COLW = 308, COLG = 18, COLX = (1080 - 3 * 308 - 2 * 18) / 2, COLY = 410, COLH = 1090;
const PF = FLOOR, S = 0.85, PXM = 12, STEP = 32, REACH = 80, FOOTD = 86, HX = 34, FX = 22, H0 = FOOTD, PW = 104;
const TOPM = 100, RIM_G = PF - H0 - TOPM * PXM - 92;
const LCOL = [EGOC, ENV, ICE];
const LL = [0, 1, 2].map((i) => ({ i, C: [CH[0], CH[2], CH[1]][i], x: 0, color: LCOL[i] }));
const PAN = [-0.28, 0, 0.28];
const mY = (m) => PF - H0 - m * PXM;               // pelvis world y at a height in metres

// ------------------------------------------------------------------ beat sheet
const T_SLICE = 0.5, T_SPLIT = 1.75;
const G_STOP = 7.4, G_CROWN = 7.5, G_SNAP = 8.6, G_CATCH = 9.0, G_SMASH = 16.8, G_SLIDE = 17.2, G_BURY = 18.0;
const N_LAUGH = 9.2, N_LUNGE = 10.2, N_MISS = 10.55, N_STOP = 11.0, N_KICK = 14.5, N_SLIP = 15.0, N_CATCH = 15.6;
const D_HIT = 19.0, D_GO = 22.0, D_TOP = 27.0, D_OUT = 27.5, T_HEAD = 30.2, VAC = [19.5, 21.0];
const lin = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let k = 1; k < K.length; k++) if (t < K[k][0]) { const a = K[k - 1], b = K[k]; return lerp(a[1], b[1], (t - a[0]) / (b[0] - a[0])); } return K[K.length - 1][1]; };
const fallM = (h0, h1, t0, t) => { const u = t - t0; return Math.max(h1, h0 - 0.5 * (2400 / PXM) * u * u); };
const GK = [[2.0, 0], [6.5, 32], [G_STOP, 44], [99, 44]], GK2 = [[9.8, 28], [15.5, 44], [16.6, 55], [99, 55]], GK3 = [[18.6, 34], [21.5, 36], [99, 36]];
const NK = [[2.0, 0], [6.5, 24], [N_LAUGH, 31], [99, 31]], NK2 = [[11.4, 21], [14.3, 52], [99, 52]], NK3 = [[16.4, 19], [22.0, 23], [99, 23]];
const DK = [[0.3, 0], [6.5, 22], [11.5, 48], [14.5, 62], [D_HIT, 74], [99, 74]], DK2 = [[D_GO, 73.4], [23, 78], [25.5, 92], [D_TOP, 100], [99, 100]];
function metres(i, t) {
  if (i === 0) {
    if (t < G_SNAP) return lin(GK, t);
    if (t < 9.8) return fallM(44, 28, G_SNAP, t);
    if (t < G_SLIDE) return lin(GK2, t);
    if (t < 18.6) return lerp(55, 34, sine(ramp(t, G_SLIDE, G_BURY)));
    return lin(GK3, t);
  }
  if (i === 1) {
    if (t < N_LUNGE) return lin(NK, t);
    if (t < N_MISS) return 31 + 3.5 * eout(ramp(t, N_LUNGE, N_LUNGE + 0.25)) - 3.5 * ein(ramp(t, N_LUNGE + 0.25, N_MISS));
    if (t < 11.4) return lerp(31, 21, sine(ramp(t, N_MISS, N_STOP)));
    if (t < N_SLIP) return lin(NK2, t);
    if (t < 16.4) return fallM(52, 19, N_SLIP, t);
    return lin(NK3, t);
  }
  if (t < D_GO) return t > D_HIT ? 74 - 0.6 * eout(ramp(t, D_HIT, D_HIT + 0.2)) : lin(DK, t);
  return lin(DK2, t);
}

// stones: [t (hit or pass), word|null, hits?, side, size]
const THROWS = [
  [[3.4, null, 0, 1, 10], [5.9, null, 0, -1, 8], [12.6, null, 0, 1, 9], [14.2, null, 0, -1, 8]],
  [[4.4, null, 0, -1, 9], [7.2, null, 0, 1, 8], [12.0, null, 0, 1, 10], [20.4, null, 0, -1, 8]],
  [[0.25, null, 0, 1, 12], [T_SLICE, null, 1, 1, 11], [3.0, null, 0, -1, 9], [8.0, null, 0, 1, 10], [11.0, null, 0, -1, 9], [14.75, null, 0, -1, 10], [14.9, null, 0, -1, 8], [16.4, null, 0, 1, 9], [D_HIT, null, 1, -1, 18], [24.3, null, 0, 1, 9]],
];
// callouts: [a, b, text, side]
const SAY = [
  [[2.3, 3.9, 'TOO EASY.', -1], [4.6, 6.3, 'WATCH AND\nLEARN.', -1], [G_CROWN + 0.1, G_SNAP - 0.05, 'CATCH UP,\nSLOWPOKES.', 1], [9.1, 10.5, 'RIGGED!', 1], [G_SMASH - 0.1, 18.2, "I'M BETTER\nTHAN THIS!", 1], [22.8, 25.0, 'WHATEVER.', 1]],
  [[2.6, 4.2, 'WHY HIM?!', 1], [4.8, 6.4, "I'M FASTER!", 1], [N_LAUGH, N_LUNGE, 'HAHA!\nMY TURN!', -1], [10.9, 12.4, 'NOT FAIR!', -1], [13.9, N_SLIP, 'STOP\nWINNING!', -1], [N_SLIP + 0.05, 16.6, 'NOOO!', 1], [23.4, 25.6, 'HE JUST GOT\nLUCKY.', -1]],
  [[2.3, 4.6, 'EYES UP.', -1], [10.6, 12.6, 'ONE STEP.', -1], [19.6, 21.6, 'PAIN IS\nFUEL.', -1], [28.0, 30.1, 'SILENCE\nTHE NOISE.', -1]],
];

// ------------------------------------------------------------------ poses
const hangV = (C, j) => hangOff(C, j ? 1 : -1);
function buildPose(L, sp) {
  const C = L.C, P = basePose(L), reach = (C.Lu + C.Lf) * 0.97;
  P.bar = 'none'; P.s = S; P.handW = [1, 1]; P.kneeOut = sp.ko === undefined ? 0.75 : sp.ko; P.d = sp.d || 0; P.lean = sp.lean || 0; P.roll = sp.roll || 0;
  P.headPitch = sp.hp || 0; P.headYaw = sp.hy || 0; P.headRoll = sp.hr || 0; P.eyes = sp.eyes || 'angry'; P.mouth = sp.mouth || 0.08; P.blink = sp.blink || 0;
  P.kneeJit = sp.jit || 0; P.shrug = sp.sh || 0; P.x = sp.x || 0;
  const pl = lerp(C.hipY0, C.hipYpar, Math.max(0, P.d)) * S;
  P.yo = sp.ground !== undefined ? sp.ground - FLOOR : sp.py - FLOOR + pl;
  if (sp.feet) P.feet = sp.feet.map((f) => (f.loc ? f.loc : [(f[0] - P.x) / S, (FLOOR + P.yo - f[1]) / S, 7]));
  if (sp.rot) { P.rot = sp.rot; P.pivot = 'pel'; }
  const R1 = rig(L, C, P);
  const cl = (v) => { const l = vlen(v); return l > reach ? vmul(v, reach / l) : v; };
  P.handAlt = [0, 1].map((j) => {
    const h = sp.hands ? sp.hands[j] : 'hang';
    if (h === 'hang') return 'hang';
    const loc = (w) => cl([(w[0] - R1.sh[j][0]) / S, (R1.sh[j][1] - w[1]) / S, 9]);
    if (h.w && h.v) return cl(arcLerp(loc(h.w), h.v, h.k));
    if (h.w) return loc(h.w);
    return cl(h.v);
  });
  const R = rig(L, C, P);
  return { P, R, grip: (sp.hands || []).map((h) => !!(h && h.w && !(h.k > 0.5))) };
}
function limb(sx, par, base, xo, lat) {
  const q = (sx - par) / 2, k = Math.floor(q), f = q - k, n0 = 2 * k + par, e = f < 0.5 ? sine(f * 2) : 1, lift = f < 0.5 ? Math.sin(Math.PI * f * 2) : 0;
  return [xo + lat * 6 * lift, PF - (H0 + lerp(n0, n0 + 2, e) * STEP + base)];
}
function climbSpec(H, t, o = {}) {
  const sx = H / STEP, sway = 5 * Math.sin(Math.PI * sx);
  const hands = [0, 1].map((j) => ({ w: limb(sx, j, REACH, (j ? 1 : -1) * HX, j ? 1 : -1) }));
  const feet = [0, 1].map((j) => limb(sx, 1 - j, -FOOTD, (j ? 1 : -1) * FX, j ? 1 : -1));
  return Object.assign({ x: sway, py: PF - H0 - H, hands, feet, hp: 0.1, eyes: 'angry', mouth: 0.1 }, o);
}
const holdPos = (n, hand) => (hand ? [(n % 2 ? 1 : -1) * HX, PF - (H0 + n * STEP + REACH)] : [(n % 2 ? -1 : 1) * FX, PF - (H0 + n * STEP - FOOTD)]);
function fallSpec(t, t0, m, o = {}) {
  const u = t - t0, fl = (j) => ({ v: [(j ? 1 : -1) * (38 + 6 * Math.sin(t * 23 + j)), 42 + 12 * Math.sin(t * 17 + 2 * j), 10] });
  return Object.assign({ x: 0, py: mY(m), hands: [fl(0), fl(1)], feet: [{ loc: [-26, 30 + 18 * Math.sin(t * 19), 14] }, { loc: [26, 30 + 18 * Math.cos(t * 21), 14] }],
    rot: 0.22 * Math.sin(u * 6), eyes: 'scream', mouth: 0.85, hp: -0.25 }, o);
}
const SCACHE = new Map();
function laneState(i, t) {
  const key = i * 1e6 + Math.round(t * 600); if (SCACHE.has(key)) return SCACHE.get(key); if (SCACHE.size > 8000) SCACHE.clear();
  const L = LL[i], m = metres(i, t), H = m * PXM;
  let sp, mud = 0.15 + 0.5 * ramp(t, 2, 25), blood = 0;
  if (i === 0) { // EGO: looks down on everyone
    if (t < G_STOP) sp = climbSpec(H, t, { hp: 0.3, mouth: 0.12 });
    else if (t < G_SNAP) { // stops, adjusts the crown, taunts downward
      sp = climbSpec(44 * PXM, G_STOP, { hp: 0.5 + 0.1 * Math.sin(t * 3), eyes: 'flat', mouth: 0.4 + 0.2 * Math.abs(Math.sin(t * 8)), hy: 0.35 * Math.sin(t * 1.6) });
      const k = win(t, G_CROWN, G_CROWN + 0.8, 0.2); sp.hands[1] = { w: sp.hands[1].w, v: [6, 74, 8], k };
    } else if (t < G_CATCH) sp = fallSpec(t, G_SNAP, m);
    else if (t < 9.8) { sp = climbSpec(28 * PXM, 9.8, { eyes: 'scream', mouth: 0.5, hp: -0.2 }); sp.py = mY(m); }
    else if (t < G_SMASH - 0.25) sp = climbSpec(H, t, { hp: 0.2, eyes: t > 15.5 ? 'scream' : 'angry', mouth: t > 15.5 ? 0.5 : 0.15, jit: t > 15.5 ? 0.15 * Math.sin(t * 40) : 0 });
    else if (t < G_SLIDE) { // punches the rock face
      sp = climbSpec(55 * PXM, 16.6, { eyes: 'scream', mouth: 0.8, hp: 0.0 });
      const u = ramp(t, G_SMASH - 0.25, G_SMASH), back = sine(ramp(u, 0, 0.6)), hit = ein(ramp(u, 0.6, 1)), [hx, hy] = sp.hands[1].w;
      sp.hands[1] = { v: arcLerp(arcLerp([18, 40, 30], [30, 20, -10], back), [24, 52, -4], hit) };
      if (t > G_SMASH) sp.hands[1] = { v: [24, 52, -4] };
      void hx; void hy;
    } else if (t < 18.6) sp = fallSpec(t, G_SLIDE, m, { rot: 0.15 * Math.sin(t * 9), eyes: 'scream' });
    else sp = climbSpec(H, Math.max(t, 18.6), { hp: 0.45, eyes: 'flat', mouth: 0.05, blink: blinkAt(t, 3, 0.2) });
    if (t > G_SMASH) blood = 0.6;
  } else if (i === 1) { // ENVY: head always turned toward the others
    const look = t < 9 ? -0.95 : t < 13 ? -0.8 : t < N_SLIP ? 0.95 : t < 22.5 ? 0.6 : -0.1;
    if (t < N_LAUGH) sp = climbSpec(H, t, { hy: look, hp: -0.05, mouth: 0.15 });
    else if (t < N_LUNGE) { sp = climbSpec(31 * PXM, N_LAUGH, { hy: look, eyes: 'scream', mouth: 0.5 + 0.4 * Math.abs(Math.sin(t * 14)), hp: -0.2 }); sp.py += 2 * Math.sin(t * 28); }
    else if (t < N_MISS) { // wide skip-grab, eyes still sideways: the hand closes on nothing
      sp = climbSpec(31 * PXM, N_LAUGH, { hy: look, eyes: 'scream', mouth: 0.6 }); sp.py = mY(m);
      const k = sine(ramp(t, N_LUNGE, N_LUNGE + 0.25)); sp.hands = [{ w: sp.hands[0].w, v: [-40, 50, 10], k }, { w: sp.hands[1].w, v: [10, 64, 10], k }];
      sp.feet = [{ loc: [-26, 40 * k, 14] }, { loc: [26, 10 + 30 * k, 14] }];
    } else if (t < 11.4) { sp = fallSpec(t, N_MISS, m, { rot: 0.1 * Math.sin(t * 8), hp: -0.3 }); }
    else if (t < N_KICK) sp = climbSpec(H, t, { hy: t < 13 ? -0.8 : 0.9, eyes: 'angry', mouth: 0.3, jit: 0.1 * Math.sin(t * 33) });
    else if (t < N_SLIP) { // reaches across the divider to kick rocks onto DISCIPLINE
      sp = climbSpec(52 * PXM, 14.3, { hy: 1.0, eyes: 'scream', mouth: 0.7 });
      const k = sine(ramp(t, N_KICK, N_KICK + 0.25)), kick = Math.sin(Math.PI * clamp((t - N_KICK) / 0.25, 0, 1) * 2);
      sp.feet[1] = { loc: [lerp(26, 70, k) + 8 * kick, lerp(24, 60, k), 10] }; sp.hands[1] = { w: sp.hands[1].w, v: [44, 30, 14], k };
      sp.x += 8 * k;
    } else if (t < 16.4) sp = fallSpec(t, N_SLIP, m);
    else sp = climbSpec(H, Math.max(t, 16.4), { hy: t < 22.5 ? 0.6 : -0.1, hp: -0.45, eyes: 'angry', mouth: 0.1, blink: blinkAt(t, 3.4, 0.7) });
  } else { // DISCIPLINE: eyes up, metronome
    blood = 0.4 * ramp(t, T_SLICE, T_SLICE + 0.3) + 0.6 * ramp(t, D_HIT, D_HIT + 1.5);
    if (t < D_HIT) sp = climbSpec(H, t, { hp: -0.4, mouth: t > 0.8 && t < 1.8 ? 0.02 : 0.08 });
    else if (t < D_GO) { // slammed: hangs on, shaking, then breathes
      sp = climbSpec(74 * PXM, D_HIT, { hp: lerp(0.35, -0.2, sine(ramp(t, 20.2, 21.6))), eyes: t < 20.4 ? 'slit' : 'angry', mouth: 0.1 + 0.2 * win(t, 19.6, 21.2, 0.3) });
      const tr = 2.5 * Math.sin(t * 37) * (1 - ramp(t, 20, 21.5)); sp.py = mY(m) + tr; sp.x += tr;
    } else if (t < D_TOP) sp = climbSpec(H, t, { hp: -0.4, mouth: 0.12 });
    else if (t < D_OUT) { // hauls himself over the summit ledge
      const u = sine(ramp(t, D_TOP, D_OUT)), c = climbSpec(TOPM * PXM, D_TOP, {}), st = RIM_G - CH[1].hipY0 * S;
      sp = Object.assign(c, { py: lerp(c.py, st, u), hands: [0, 1].map((j) => ({ w: [(j ? 1 : -1) * 46, RIM_G], v: [(j ? 1 : -1) * 16, -54, 12], k: sine(ramp(u, 0.25, 0.8)) })),
        feet: c.feet.map((f, j) => [lerp(f[0], (j ? 1 : -1) * 16, u), lerp(f[1], RIM_G - 5, u)]), mouth: 0.4, hp: -0.3 });
    } else sp = { x: 0, ground: RIM_G, hands: ['hang', 'hang'], eyes: 'angry', mouth: 0.06, hp: -0.15, ko: 0.55, blink: blinkAt(t, 3.1, 0.2), sh: 2 * Math.sin(t * 2.2) };
  }
  const out = Object.assign(buildPose(L, sp), { m, mud, blood });
  SCACHE.set(key, out); return out;
}

// ------------------------------------------------------------------ drawing
function stonePoly(r, seed, n = 9) { ctx.beginPath(); for (let k = 0; k < n; k++) { const an = k / n * 6.283, rr = r * (0.78 + 0.34 * hash(seed + k * 1.7)); ctx.lineTo(Math.cos(an) * rr * 1.12, Math.sin(an) * rr * 0.86); } ctx.closePath(); }
const sunK = (y) => sat((mY(85) - y) / ((85 - 100) * -PXM + 1)) ; // 0 below 85 M .. 1 at 100 M
function drawShaft(i, t, cam, v, vis) {
  const col = LCOL[i], y0 = vis.y0, y1 = vis.y1;
  const tone = (y) => mixc(mixc('#06080A', '#5A4020', 0.9 * sunK(y)), col, 0.04);
  let g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, rgba(tone(y0), 1)); g.addColorStop(1, rgba(tone(y1), 1));
  ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, y0 - 5, vis.x1 - vis.x0 + 10, y1 - y0 + 10);
  // wet rock: irregular blocks with a sheen
  const RH = 40, r0 = Math.floor((PF - y1) / RH) - 1, r1 = Math.ceil((PF - y0) / RH) + 1;
  for (let r = r0; r <= r1; r++) {
    const yb = PF - r * RH; if (yb - RH > PF || yb < RIM_G) continue;
    let x = Math.floor((vis.x0 + PW) / 60) * 60 - PW - 30 * hash(r * 3.3);
    for (let c = 0; x < vis.x1; c++) {
      const w = 30 + 46 * hash(r * 7.1 + c * 3.7), h = RH - 3 - 10 * hash(r * 2.3 + c), sd = r * 13.7 + c * 5.1, sh = 0.7 + 0.6 * hash(sd), lit = sunK(yb);
      ctx.fillStyle = rgba(mixc(mixc('#101316', '#6A4F2E', 0.85 * lit), col, 0.03), 0.92 * sh);
      ctx.beginPath(); ctx.moveTo(x + 3, yb - 2); ctx.lineTo(x + 1 + 4 * hash(sd), yb - h * 0.6); ctx.lineTo(x + 6, yb - h); ctx.lineTo(x + w - 5, yb - h + 3 * hash(sd * 2)); ctx.lineTo(x + w - 2, yb - h * 0.4); ctx.lineTo(x + w - 4, yb - 2); ctx.closePath(); ctx.fill();
      ctx.fillStyle = rgba(lit > 0.2 ? '#FFD9A0' : '#9FC7D6', 0.05 + 0.06 * hash(sd * 3)); ctx.fillRect(x + 7, yb - h + 2, w - 16, 2);
      if (hash(sd * 1.3) > 0.8) { ctx.strokeStyle = 'rgba(0,0,0,0.5)'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x + w * 0.3, yb - h + 3); ctx.lineTo(x + w * 0.45, yb - h * 0.5); ctx.lineTo(x + w * 0.38, yb - 4); ctx.stroke(); }
      x += w;
    }
  }
  // water running down the wall
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 7; k++) { const x = (hash(k * 4.1 + i) - 0.5) * 2 * (PW - 10), ph = (t * (40 + 30 * hash(k)) + hash(k * 9) * 300) % 300;
    g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(150,200,220,0)'); g.addColorStop(0.5, 'rgba(150,200,220,0.07)'); g.addColorStop(1, 'rgba(150,200,220,0)');
    ctx.fillStyle = g; ctx.fillRect(x, y0, 1.6, y1 - y0);
    for (let y = Math.floor(y0 / 300) * 300 + ph; y < y1; y += 300) { ctx.fillStyle = 'rgba(190,230,245,0.35)'; ctx.beginPath(); ctx.ellipse(x + 0.8, y, 1.6, 3.2, 0, 0, 6.283); ctx.fill(); } }
  ctx.restore();
  // handholds (same grid the limbs use)
  const n0 = Math.floor((PF - H0 - y1) / STEP) - 4, n1 = Math.ceil((PF - H0 - y0) / STEP) + 4;
  for (let n = Math.max(-2, n0); n <= n1; n++) for (const hand of [1, 0]) {
    const [x, y] = holdPos(n, hand); if (y < RIM_G + 10 || y > PF - 4) continue;
    if (i === 0 && hand && n === Math.round((44 * PXM + STEP) / STEP) && t > G_SNAP) continue; // the hold that snapped
    ctx.save(); ctx.translate(x, y + 3); ctx.fillStyle = 'rgba(0,0,0,0.55)'; stonePoly(hand ? 8.5 : 9.5, n * 3.1 + hand, 7); ctx.fill(); ctx.translate(0, -4);
    ctx.fillStyle = rgba(mixc('#3E3D3A', '#A08560', 0.7 * sunK(y)), 1); stonePoly(hand ? 8 : 9, n * 3.1 + hand, 7); ctx.fill();
    ctx.fillStyle = 'rgba(220,240,255,0.22)'; ctx.fillRect(-4, -5, 6, 1.6); ctx.restore();
  }
  // blood smears left on the rock
  if (i === 2) for (const [ts, m, x] of [[T_SLICE, 1.2, 18], [D_HIT, 74.5, -20], [D_HIT + 0.6, 76, 24]]) if (t > ts) { const y = mY(m) - 60, a = ramp(t, ts, ts + 0.2);
    ctx.fillStyle = rgba(BLOOD, 0.75 * a); ctx.beginPath(); ctx.ellipse(x, y, 7, 4, 0.3, 0, 6.283); ctx.fill(); ctx.fillRect(x - 1.5, y, 3, 10 + 24 * ramp(t, ts, ts + 3)); }
  // depth ticks 10M..100M on the left wall
  ctx.font = '700 11px Outfit'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  for (let m = 10; m <= 100; m += 10) { const y = mY(m); if (y < y0 - 20 || y > y1 + 20) continue; ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(-PW + 2, y); ctx.lineTo(-PW + 14, y); ctx.stroke(); ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillText(m + 'M', -PW + 17, y); }
  // side walls
  for (const sg of [-1, 1]) {
    const ex = (y) => sg * (PW + 10 * noise(y * 0.021 + sg * 5 + i) + 6 * noise(y * 0.09 + sg));
    ctx.beginPath(); ctx.moveTo(sg * 500, y0 - 10); for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(ex(y), y); ctx.lineTo(sg * 500, y1 + 10); ctx.closePath();
    ctx.fillStyle = 'rgba(2,3,4,0.78)'; ctx.fill();
    ctx.save(); ctx.clip(); ctx.strokeStyle = rgba(col, 0.3); ctx.lineWidth = 3; glow(col, 8, 0.5); ctx.beginPath(); for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(ex(y), y); ctx.stroke(); noGlow(); ctx.restore();
  }
  if (y1 > PF - 40) { ctx.fillStyle = '#050607'; ctx.fillRect(vis.x0 - 5, PF, vis.x1 - vis.x0 + 10, 500);
    for (let k = 0; k < 22; k++) { const x = (hash(k * 3.7 + i) - 0.5) * 2 * PW, r = 7 + 10 * hash(k * 1.3 + i); ctx.save(); ctx.translate(x, PF + 2 - r * 0.4); ctx.fillStyle = rgba(mixc('#22211F', '#3E3B36', hash(k)), 1); stonePoly(r, k * 2.1 + i * 7); ctx.fill(); ctx.restore(); } }
  // summit and golden daylight
  if (y0 < RIM_G + 30) {
    g = ctx.createLinearGradient(0, RIM_G - 600, 0, RIM_G); g.addColorStop(0, '#24304A'); g.addColorStop(0.55, '#B0704A'); g.addColorStop(1, '#FFC878');
    ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, Math.min(y0, RIM_G - 600) - 5, vis.x1 - vis.x0 + 10, RIM_G - Math.min(y0, RIM_G - 600) + 5);
    const sg = ctx.createRadialGradient(20, RIM_G - 30, 5, 20, RIM_G - 30, 260); sg.addColorStop(0, 'rgba(255,240,200,0.95)'); sg.addColorStop(0.25, 'rgba(255,205,130,0.5)'); sg.addColorStop(1, 'rgba(255,170,90,0)');
    ctx.fillStyle = sg; ctx.fillRect(-300, RIM_G - 300, 600, 300);
    ctx.fillStyle = '#0B0A09'; ctx.beginPath(); ctx.moveTo(vis.x0 - 10, RIM_G + 40); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3))); ctx.lineTo(vis.x1 + 10, RIM_G + 40); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(255,200,120,0.6)'; ctx.lineWidth = 2; ctx.beginPath(); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3))); ctx.stroke();
  }
  { const top = Math.max(y0, RIM_G), a = sat((mY(80) - top) / (15 * PXM)); // warm wash from 85 M up
    if (a > 0.01) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; g = ctx.createLinearGradient(0, RIM_G, 0, mY(82)); g.addColorStop(0, `rgba(255,190,110,${0.34 * a})`); g.addColorStop(1, 'rgba(255,190,110,0)'); ctx.fillStyle = g; ctx.fillRect(-PW, RIM_G, 2 * PW, mY(82) - RIM_G); ctx.restore(); } }
}
function drawStone(x, y, r, rot, seed, a = 1) {
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot);
  const g = ctx.createLinearGradient(-r, -r, r, r); g.addColorStop(0, '#6E6B66'); g.addColorStop(1, '#232221');
  ctx.fillStyle = g; stonePoly(r, seed); ctx.fill(); ctx.strokeStyle = 'rgba(0,0,0,0.7)'; ctx.lineWidth = 1.4; ctx.stroke();
  ctx.fillStyle = 'rgba(200,230,255,0.25)'; ctx.fillRect(-r * 0.4, -r * 0.55, r * 0.5, 1.5); ctx.restore();
}
function sparks(x, y, t0, t, col, n = 12, seed = 0) {
  const u = t - t0; if (u < 0 || u > 0.45) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (let k = 0; k < n; k++) { const an = hash(k * 3.3 + seed) * 6.283, sp = 120 + 220 * hash(k * 1.9 + seed), px = x + Math.cos(an) * sp * u, py = y + Math.sin(an) * sp * u + 300 * u * u;
    ctx.strokeStyle = rgba(hash(k + seed) > 0.5 ? '#FFE08A' : col, 1 - u / 0.45); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - Math.cos(an) * 8, py - Math.sin(an) * 8 - 6 * u); ctx.stroke(); }
  ctx.restore();
}
function drawThrows(i, t) {
  for (const [th, , hit, side, r] of THROWS[i]) {
    const dt = th - t; if (dt > 1.4 || dt < -1.6) continue;
    const hd = laneState(i, th).R, tgt = hit ? (r > 14 ? hd.sc : hd.el[side > 0 ? 1 : 0]) : hd.sh[side > 0 ? 1 : 0], seed = th * 7.3;
    const tx = hit ? tgt[0] : tgt[0] + side * 34, ty = tgt[1] - (hit ? r * 0.6 : 0);
    if (dt > 0) drawStone(tx - side * 20 * dt, ty - 700 * dt - 700 * dt * dt, r, dt * 6 * side, seed);
    else { const u = -dt; if (hit) drawStone(tx + side * 150 * u, ty - 200 * u + 1300 * u * u, r, -u * 9 * side, seed, 1 - ramp(u, 1.0, 1.6)); else drawStone(tx - side * 6 * u, ty + 700 * u + 1300 * u * u, r, -u * 6 * side, seed); sparks(tx, ty, th, t, LCOL[i], hit ? 16 : 8, th); }
  }
  // generic storm debris trickling down
  for (let k = 0; k < 6; k++) { const per = 2.6 + hash(k * 3 + i) * 2, ph = ((t + hash(k * 7 + i) * per) % per) / per, x = (hash(k * 5.1 + i * 2) - 0.5) * 150, Sx = laneState(i, t).R.pel[1];
    drawStone(x, Sx - 520 + ph * 1100, 3 + 3 * hash(k), t * 4 + k, k * 9.1, 0.8); }
  // EGO's rockslide
  if (i === 0 && t > G_SMASH && t < 19.2) for (let k = 0; k < 16; k++) { const u = t - G_SMASH - 0.1 * hash(k * 2.2), y0 = mY(55) - 240; if (u < 0) continue;
    const x = (hash(k * 4.4) - 0.5) * 170, y = Math.min(y0 + 200 * u + 900 * u * u * (0.6 + 0.4 * hash(k)), mY(34) + 60 - 10 * hash(k)); drawStone(x, y, 6 + 9 * hash(k * 1.7), u * 5 * (hash(k) - 0.5), k * 3.3); }
}
function drawCrown(R, t) {
  const h = R.head, r = R.C.R * R.s, crook = sine(ramp(t, G_BURY - 0.4, G_BURY)), wob = win(t, G_CROWN, G_CROWN + 0.8, 0.2) * 0.25 * Math.sin(t * 9);
  ctx.save(); ctx.translate(h[0] + 5 * crook, h[1] - r * 0.95 + 2 * crook); ctx.rotate(0.55 * crook + wob + (R.P.rot || 0));
  const w = r * 1.2, hh = r * 0.9; ctx.beginPath(); ctx.moveTo(-w, 0); ctx.lineTo(-w, -hh * 0.55); ctx.lineTo(-w * 0.55, -hh * 0.2); ctx.lineTo(0, -hh); ctx.lineTo(w * 0.55, -hh * 0.2); ctx.lineTo(w, -hh * 0.55); ctx.lineTo(w, 0); ctx.closePath();
  glow(EGOC, 10, 0.8); ctx.fillStyle = '#FFD700'; ctx.fill(); noGlow(); ctx.strokeStyle = '#7A5A00'; ctx.lineWidth = 1.2; ctx.stroke();
  ctx.fillStyle = '#FF2424'; for (const x of [-w, 0, w]) { ctx.beginPath(); ctx.arc(x, x === 0 ? -hh : -hh * 0.55, 1.8, 0, 6.283); ctx.fill(); }
  ctx.restore();
}
function callout(cam, R, s, k, col, side) { // crisp comic callout with a leader line
  const [hx, hy] = camXY(cam, R.head[0], R.head[1]), lines = s.split('\n'), fs = Math.round(28 * Math.min(1.5, Math.sqrt(cam.z / 1.5)));
  ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.6); ctx.font = `700 ${fs}px Outfit`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const tw = Math.max(...lines.map((l) => ctx.measureText(l).width)), lh = fs * 1.08, bh = lines.length * lh;
  const bx = clamp(hx + side * 40 - (side < 0 ? tw : 0), cam.v.x + 10, cam.v.x + cam.v.w - 10 - tw), by = clamp(hy - 70 * Math.min(2, cam.z / 1.5) - bh - 6 * (1 - eout(k)), cam.v.y + 100, cam.v.y + cam.v.h - bh - 10);
  const ax = clamp(hx, bx, bx + tw), ay = by + bh + 4;
  ctx.strokeStyle = rgba(col, 0.9); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(hx + (ax - hx) * 0.15, hy - 16 * cam.z / 1.5); ctx.lineTo(ax, ay); ctx.lineTo(ax + (side > 0 ? 1 : -1) * Math.min(tw * 0.5, 40), ay); ctx.stroke();
  ctx.textAlign = 'left';
  lines.forEach((ln, j) => { const y = by + lh * (j + 0.5); ctx.strokeStyle = 'rgba(0,0,0,0.95)'; ctx.lineWidth = 6; ctx.strokeText(ln, bx, y); ctx.fillStyle = '#FFFFFF'; ctx.fillText(ln, bx, y); });
  ctx.restore();
}

// ------------------------------------------------------------------ impacts (EGO 0, ENVY 1, DISCIPLINE 2)
const IMPACTS = [
  [0.25, 0.3, ICE, 'spark', [2], { hit: 0, shake: 14 }], [T_SLICE, 0.5, YRED, 'punch', [2]],
  [G_SNAP, 0.55, EGOC, 'spark', [0]], [N_MISS, 0.4, ENV, 'spark', [1], { hit: 0 }], [N_SLIP, 1.0, ENV, 'crush', [1]], [N_CATCH + 0.2, 0.5, ENV, 'slam', [1]],
  [G_SMASH, 0.7, EGOC, 'punch', [0]], [G_BURY - 0.1, 0.8, EGOC, 'crush', [0]], [D_HIT, 0.55, ICE, 'crush', [2]], [D_OUT, 1.0, '#FFC34A', 'finish', [2]],
];
const THUNDER = [3.8, 12.3, 24.2];
const RAINK = (t) => (t > VAC[0] - 0.2 && t < VAC[1] + 0.3 ? 0.35 : 1) * (1 - 0.6 * ramp(t, 25, 28));

// ------------------------------------------------------------------ scene
const SC = {
  NAME: 'video_ego_envy_discipline', DUR: 32.0, GRAIN: true, NLANES: 3, FS_TR: 0.25,
  END_T: 9999, END: [], END_DIM: 0, noStrike: true, SAFE: [180, 1740],
  IMPACTS, NORING: true, hudAlpha: (i, t) => 1 - fsAt(i, t),
  LAYOUT: { x: COLX, y: COLY, w: COLW, h: COLH, gap: COLG, r: 12, hud: true, col: true, outer: true },
  RECTS: (i) => ({ x: COLX + i * (COLW + COLG), y: COLY, w: COLW, h: COLH, r: 12, a: 1, ah: COLH }),
  LANES: [{ name: 'EGO', color: EGOC }, { name: 'ENVY', color: ENV }, { name: 'DISCIPLINE', color: ICE }],
  FS_WIN: [[2, -1, T_SPLIT]],
  progress(i, t) {
    const m = Math.max(0, metres(i, t));
    return { label: Math.floor(m + 1e-6) + 'M', frac: m / 100, flash: i === 2 && t >= D_OUT ? Math.exp(-(t - D_OUT) * 2) : 0 };
  },
  cam(i, t) {
    const py = (mY(metres(i, t)) + mY(metres(i, t - 0.07)) + mY(metres(i, t - 0.14))) / 3;
    const z0 = 1.5;
    if (i === 2) { const pain = win(t, D_HIT - 0.1, D_GO, 0.4), top = sine(ramp(t, D_TOP - 0.3, D_OUT + 0.6)); return [z0 * (1 + 0.35 * pain) * (1 - 0.12 * top), 0, lerp(py - 20, RIM_G - 110, top), 0.58]; }
    const cu = i === 0 ? win(t, G_CROWN - 0.1, G_SNAP + 0.3, 0.3) + win(t, G_SMASH - 0.4, G_BURY, 0.3) : win(t, N_KICK - 0.4, N_SLIP + 0.3, 0.3);
    return [z0 * (1 + 0.22 * Math.min(1, cu)), 0, py - 20, 0.58];
  },
  fcam(i, t) { const R = laneState(2, t).R, pz = 1 + 0.06 * win(t, T_SLICE, T_SLICE + 0.4, 0.05); return [2.7 * pz, 0, R.sc[1] + 6, 0.68]; },
  ZPUNCH: (age) => 0.06 * Math.sin(Math.PI * clamp(age / 0.22, 0, 1)),
  shake(i, t) { return 1.2 + (i === 2 ? 2.5 * win(t, D_HIT, 20.4, 0.2) : 0); },
  flash(i, t) { let a = 0; for (const th of THUNDER) a = Math.max(a, 0.16 * win(t, th, th + 0.12, 0.02) + 0.08 * win(t, th + 0.2, th + 0.28, 0.02)); if (i === 2) a = Math.max(a, 0.22 * win(t, D_OUT, D_OUT + 0.4, 0.05)); return [i === 2 && t > D_TOP ? '#FFD27A' : '#DDEEFF', a]; },
  border(i, t) { if (i === 2 && t > D_OUT) return rgba('#FFC34A', 0.95); return null; },
  dim(i, t) { return i < 2 ? 0.25 * ramp(t, 27.5, 28.5) : 0; },
  drawWorld(i, t, cam, v) {
    const vis = visRect(cam, v), St = laneState(i, t);
    drawShaft(i, t, cam, v, vis);
    drawFigure(St.P, St.R, { grip: St.grip });
    drawStains(St.R, St.mud, St.blood, t, i);
    if (i === 0) drawCrown(St.R, t);
    drawThrows(i, t);
    if (i === 0) sparks(holdPos(Math.round((44 * PXM + STEP) / STEP), 1)[0], holdPos(Math.round((44 * PXM + STEP) / STEP), 1)[1], G_SNAP, t, EGOC, 18, 3);
    if (i === 0) sparks(St.R.hand[1][0] + 8, St.R.hand[1][1] - 6, G_SMASH, t, EGOC, 16, 5);
    if (i === 2 && t > D_OUT && t < D_OUT + 0.9) { const u = (t - D_OUT) / 0.9; ctx.save(); ctx.strokeStyle = rgba('#FFC34A', 1 - u); ctx.lineWidth = 6 * (1 - u) + 1; glow('#FFC34A', 20, 0.9); ctx.beginPath(); ctx.ellipse(0, RIM_G, 30 + 260 * eout(u), (30 + 260 * eout(u)) * 0.35, 0, 0, 6.283); ctx.stroke(); noGlow(); ctx.restore(); }
    drawMotes(vis, t, LCOL[i], 0.7, i * 5 + 1);
  },
  drawScreen(i, t, cam, v) {
    drawRain(v, t, 0.9 * RAINK(t)); drawRain(v, t * 1.3 + 3, 0.5 * RAINK(t));
    const R = laneState(i, t).R;
    for (const [a, b, s, side] of SAY[i]) { const k = win(t, a, b, 0.12); if (k > 0.01) callout(cam, R, s, k, LCOL[i], side); }
    if (i === 2) { drawTunnel(v, t, 0.8 * win(t, VAC[0], VAC[1], 0.3), 1.2); drawGodRay(v, t, 0.9 * ramp(t, D_OUT - 0.1, D_OUT + 0.7)); }
  },
  drawTop2(t) { // persistent header, morphs into WHO ARE YOU? at 30.2 s
    const f = fsAt(2, t), mo = sine(ramp(t, T_HEAD, T_HEAD + 0.45)), y = 235, sz = 58;
    ctx.save(); ctx.font = `700 ${sz}px Outfit`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.letterSpacing = '1px';
    const line = (parts, a, sc) => { if (a <= 0.01) return; ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2, y); ctx.scale(sc, sc);
      const ws = parts.map((p) => ctx.measureText(p[0]).width), tot = ws.reduce((s2, w) => s2 + w, 0); let x = -tot / 2; ctx.textAlign = 'left';
      parts.forEach(([s2, c], j) => { ctx.strokeStyle = 'rgba(0,0,0,0.92)'; ctx.lineWidth = 10; ctx.strokeText(s2, x, 0); glow(c, 14, 0.7); ctx.fillStyle = c; ctx.fillText(s2, x, 0); noGlow(); x += ws[j]; }); ctx.restore(); };
    const a0 = (1 - 0.15 * f) * (1 - mo);
    line([['EGO', EGOC], [' vs ', '#FFFFFF'], ['ENVY', ENV], [' vs ', '#FFFFFF'], ['DISCIPLINE', ICE]], a0, lerp(0.9, 0.82, mo) * (1 - 0.0 * f));
    line([['WHO ARE ', '#FFFFFF'], ['YOU?', YRED]], mo, lerp(1.3, 1.25, eout(ramp(t, T_HEAD, T_HEAD + 0.4))) * 1.0);
    ctx.letterSpacing = '0px'; ctx.restore();
  },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    const inVac = (s) => s >= VAC[0] && s < VAC[1];
    impactAudio(add, smp);
    // 132 BPM dark-synth: kick on every beat, 16th arpeggio, pulsing bass. Am - F - Dm - E, 2 bars each. Drops out in the vacuum.
    const B = 60 / 132, CH4 = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], hz = (n) => 440 * Math.pow(2, (n - 69) / 12);
    const PAT = [0, 1, 2, 3, 2, 1, 4, 2];
    for (let b = 0; b * B < SC.DUR - 0.6; b++) {
      const s = b * B, ch = CH4[Math.floor(b / 8) % 4], build = 0.55 + 0.45 * ramp(s, 1, 6) + 0.2 * ramp(s, 22, 27);
      if (inVac(s) || inVac(s + B * 0.9)) continue;
      if (s >= 0.45) add(s, 'kick', 0, 0.75 * build);
      add(s, 'bass', 0, 0.55 * build, { f: hz(ch[0] - 24), dur: B * 0.45 }); add(s + B / 2, 'bass', 0, 0.4 * build, { f: hz(ch[0] - 24), dur: B * 0.35 });
      for (let q = 0; q < 4; q++) { const n = PAT[(b * 4 + q) % 8], note = n === 3 ? ch[0] + 12 : n === 4 ? ch[1] + 12 : ch[n]; add(s + q * B / 4, 'arp', (q % 2 ? 0.25 : -0.25), (q ? 0.7 : 0.95) * build, { f: hz(note) }); }
    }
    // storm bed: rain + thunder, dips in the vacuum
    for (let s = 0; s < SC.DUR; s += 5.7) { const d = Math.min(6, SC.DUR - s); if (s + d > VAC[0] && s < VAC[1]) { smp(s, 'rain', 0, 0.5, { dur: Math.max(0.3, VAC[0] - s) }); continue; } smp(s, 'rain', 0, 0.5, { dur: d }); }
    smp(VAC[1], 'rain', 0, 0.5, { dur: 4.5 });
    for (const th of THUNDER) { smp(th, 'crack', 0, 0.55, { dur: 1.3 }); smp(th + 0.15, 'rock_rumble', 0, 0.5, { dur: 2.2 }); }
    add(0.02, 'subbam', 0, 0.8); smp(0.1, 'whistle_fall', 0.3, 0.5, { dur: 0.6 }); smp(T_SLICE, 'strain', 0.2, 0.7, { dur: 0.8 });
    for (let s = VAC[0]; s < VAC[1]; s += 0.8) add(s, 'heart', 0, 1.0);
    smp(D_HIT + 0.1, 'wheeze', PAN[2], 0.5, { dur: 1.6 });
    // grabs on holds
    for (let i = 0; i < 3; i++) { let n0 = null; for (let s = 0.3; s < SC.DUR; s += 1 / 120) { const n = Math.floor(metres(i, s) * PXM / STEP); if (n0 !== null && n > n0 && !inVac(s)) add(s, 'step', PAN[i], i === 2 ? 0.28 : 0.2); n0 = n; } }
    // whistling stones
    THROWS.forEach((L, i) => L.forEach(([th, , hit, , r]) => { if (th > 0.6 && !inVac(th)) smp(th - 0.6, 'whistle_fall', PAN[i], r > 12 ? 0.4 : 0.15, { dur: 0.6 }); }));
    // voices of effort
    smp(G_SNAP + 0.05, 'scream_a', PAN[0], 0.35, { dur: 0.7 }); smp(G_SMASH + 0.4, 'rock_rumble', PAN[0], 0.9, { dur: 2 }); smp(G_SLIDE, 'rock_crash', PAN[0], 0.6, { dur: 1.4 });
    smp(N_LAUGH, 'laugh_bros', PAN[1], 0.4, { dur: 1.0 }); smp(N_SLIP + 0.05, 'scream_e', PAN[1], 0.45, { dur: 0.9 });
    for (let s = 2.5; s < D_TOP; s += 3.1) if (!inVac(s) && !(s > D_HIT - 0.2 && s < D_GO)) smp(s, 'panting', PAN[2], 0.16 + 0.1 * ramp(s, 20, 26), { dur: 1.6 });
    smp(D_OUT, 'victory_hit', 0, 0.55, { dur: 2 }); add(D_OUT, 'subbam', 0, 1.0); add(D_OUT + 0.1, 'hum', 0, 0.6, { dur: SC.DUR - D_OUT - 0.1 });
    add(T_HEAD, 'subbam', 0, 0.9); add(T_HEAD, 'bam', 0, 0.6);
    return ev;
  },
};

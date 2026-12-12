/* 4 LANES — SUNRISE EPIC: "WHO CLIMBS OUT OF THE PIT?" (38 s, 0..120 M). Storm 0-20 s, clearing 20-25 s, sunrise 25-38 s.
   EGO shows off and punches himself back down; ENVY laughs, leaps, sabotages and falls to a ledge; DISCIPLINE takes four
   phrase-stones to the head, falls into the abyss (full-screen slow-motion camera fall), survives underwater and rises at sunrise;
   OBSESSION survives two slips, awakens POSSESSED and takes the summit first. A global spring camera zooms the whole 4-lane layout
   onto each character's epic moments. Scene object SC is read by engine.js. */
'use strict';
const ICE = '#00F0FF', ENV = '#39FF14', EGOC = '#FFD700', OBSC = '#FF2424', BL1 = '#E60026', BL2 = '#8A0303';
const COLW = 232, COLG = 14, COLX = (1080 - 4 * 232 - 3 * 14) / 2, COLY = 410, COLH = 1110;
const PF = FLOOR, S = 0.85, PXM = 8, FOOTD = 86, H0 = FOOTD, PW = 104, HX = 34, FX = 22;
const STEPL = [34, 30, 32, 27], REACHL = [78, 80, 80, 80];
const TOPM = 120, RIM_G = PF - H0 - TOPM * PXM - 92, WATER_M = 60, EL = 62; // EGO's rubble ledge sits just above the final water line
function WL(t) { return t < 25 ? 60 * (1 - Math.pow(1 - Math.max(0, t) / 25, 1.4)) : 60 + 4 * sine(ramp(t, 25, 36)); } // the water chases them
const LCOL = [EGOC, ENV, ICE, OBSC], LL_NAMES = ['EGO', 'ENVY', 'DISCIPLINE', 'OBSESSION'];
const LL = [0, 1, 2, 3].map((i) => ({ i, C: [CH[2], CH[2], CH[1], CH[0]][i], x: 0, color: LCOL[i] }));
const PAN = [-0.3, -0.1, 0.1, 0.3];
const mY = (m) => PF - H0 - m * PXM;
const WY = mY(WATER_M) + 30; // final water surface (world y)
const WYt = (t) => mY(WL(t)) + 30; // the pit fills like a glass

// ------------------------------------------------------------------ beat sheet
const HITS = [0.8, 10.5, 15.8, 24.5, 31.6], DROP = 0.42, PHRASE = ['NOT ENOUGH', 'NOBODY CARES', 'TOO WEAK', 'TOO LATE', 'GIVE UP'];
const HL = HITS[HITS.length - 1], D_TOPM = 100; // the last stone kills DISCIPLINE 20 M below the rim
const G_CROWN = 8.6, G_SLIP = 9.4, G_PUNCH = 20.6, G_SLIDE = 21.1, G_LAND = 21.8;
const N_LAUGH = 9.4, N_LEAP = 13.75, N_CATCH = 14.35, N_KICK = 19.3, N_FALL = 20.85, N_LAND = 22.2;
const D_FALL = HL + 0.15, D_SPLASH = HL + 1.35, D_WAKE = 999, D_SURF = 999, D_TOP = 999, D_OUT = 999, D_DEAD = HL + 0.05, D_GONE = HL + 2.1;
const G_DEAD = 22.05, N_DEAD = 23.6; // EGO crushed by the boulder, ENVY drowned // he never comes back up
const O_SNAP = 11.4, O_SLAM = 16.7, O_POSS = 24.5, O_RUSH = 29.2, O_TOP = 33.85, O_OUT = 34.3;
const T_HEAD = 34.0, MUTE = [HL + 0.05, D_GONE];
const WD = WL(HL + 1.35), WN = WL(22.2); // water level when DISCIPLINE / ENVY hit it
const SLOW = 0.35, GF = 2 * ((D_TOPM - WD) * PXM + 30) / Math.pow((D_SPLASH - D_FALL) * SLOW, 2); // gravity so the slow fall lands at 25.5 s
const S2 = (t) => (t < D_FALL ? t : t < D_SPLASH ? D_FALL + SLOW * (t - D_FALL) : t - (1 - SLOW) * (D_SPLASH - D_FALL)); // DISCIPLINE's slow-motion clock
const lin = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let k = 1; k < K.length; k++) if (t < K[k][0]) { const a = K[k - 1], b = K[k]; return lerp(a[1], b[1], (t - a[0]) / (b[0] - a[0])); } return K[K.length - 1][1]; };
const fallM = (h0, h1, t0, t, g = 2400) => { const u = t - t0; return Math.max(h1, h0 - 0.5 * (g / PXM) * u * u); };
const GK = [[0, 0], [3, 34], [G_CROWN, 48], [99, 48]], GK2 = [[10.1, 41], [G_PUNCH - 0.3, 79], [99, 79]];
const NK = [[0, 0], [3, 28], [N_LAUGH, 44], [99, 44]], NK2 = [[10.2, 44], [N_LEAP, 56], [99, 56]], NK3 = [[N_CATCH + 0.5, 66], [N_KICK, 76], [99, 76]];
const DK = [[0, 0], [HITS[0], 5], [3, 24], [6, 32], [HITS[1], 46], [HITS[2], 64], [19.2, 70], [HITS[3], 80], [28.6, 93], [HL, D_TOPM], [99, D_TOPM]], DK2 = [[D_SURF + 0.3, WATER_M + 1], [D_TOP, 120], [99, 120]];
const OK_ = [[0, 0], [3, 26], [O_SNAP, 45], [O_SNAP + 0.25, 42], [O_SNAP + 1.2, 42], [O_SLAM, 62], [O_SLAM + 0.2, 60], [O_SLAM + 0.9, 60], [O_RUSH, 74], [O_TOP, 120], [99, 120]];
const BEAT = 60 / 132, PER = [BEAT, BEAT / 2, BEAT, BEAT / 2];
const bw = (t, i) => { const P = PER[i], q = t / P, k = Math.floor(q), f = q - k; return (k + (f < 0.4 ? 0.12 * sine(f / 0.4) : 0.12 + 0.88 * sine((f - 0.4) / 0.6))) * P; };
function metres(i, t0, raw) {
  const t = t0, tb = raw ? t0 : bw(t0, i);
  if (i === 0) {
    if (t < G_SLIP) return lin(GK, tb);
    if (t < 10.1) return lerp(48, 41, ein(ramp(t, G_SLIP, G_SLIP + 0.35)));
    if (t < G_SLIDE) return lin(GK2, tb);
    if (t < G_LAND) return lerp(79, EL, ein(ramp(t, G_SLIDE, G_LAND)));
    return EL;
  }
  if (i === 1) {
    if (t < N_LAUGH) return lin(NK, tb);
    if (t < N_LEAP) return lin(NK2, tb);
    if (t < N_CATCH) { const u = ramp(t, N_LEAP, N_CATCH); return lerp(56, 66, u) + 9 * Math.sin(Math.PI * u); }
    if (t < N_CATCH + 0.5) return 66 - 0.6 * Math.sin(Math.PI * ramp(t, N_CATCH, N_CATCH + 0.5));
    if (t < N_FALL) return lin(NK3, tb);
    if (t < N_LAND) return lerp(76, WN - 1, ein(ramp(t, N_FALL, N_LAND)));
    return WN - 1 - 9 * eout(ramp(t, N_LAND, N_LAND + 0.9)) - 7 * sine(ramp(t, N_DEAD, N_DEAD + 3)) + 0.6 * Math.sin(t * 1.6) * (1 - ramp(t, N_DEAD, N_DEAD + 1.5));
  }
  if (i === 2) {
    if (t < D_FALL) return lin(DK, tb);
    if (t < D_SPLASH) return Math.max(WD - 4, D_TOPM - 0.5 * (GF / PXM) * Math.pow(S2(t) - D_FALL, 2));
    if (t < D_WAKE) return WD - 4 - 11 * eout(ramp(t, D_SPLASH, D_SPLASH + 1.6)) - 4 * sine(ramp(t, D_SPLASH + 0.6, D_SPLASH + 4));
    if (t < D_SURF + 0.3) return lerp(WATER_M - 11, WATER_M + 1, eout(ramp(t, D_WAKE, D_SURF + 0.3)));
    return lin(DK2, t);
  }
  return lin(OK_, tb);
}

// rocks without words (storm debris) and ENVY's sabotage boulders
const DEBRIS = [[[5.5, 1, 9], [12.0, -1, 8], [15.0, 1, 10]], [[4.4, -1, 8], [11.2, 1, 9], [17.4, -1, 8]], [[2.4, 1, 8], [7.2, -1, 9], [13.0, 1, 8], [27.4, -1, 7]], [[6.2, -1, 9], [9.8, 1, 8], [14.2, -1, 9], [19.0, 1, 8]]];
const SAY = [
  [[2.1, 3.6, 'TOO EASY!', 1], [G_CROWN + 0.05, 9.35, 'STILL ON\nTOP.', 1], [G_SLIP + 0.05, 10.2, 'WHOA!', 1], [G_PUNCH - 0.35, G_DEAD + 0.75, 'I REFUSE\nTO LOSE!', 1, G_DEAD - 0.1]],
  [[2.1, 3.6, 'WAIT UP!', -1], [N_LAUGH + 0.05, 10.25, 'HAHAHA!\nLOOK AT HIM!', -1], [13.6, 14.6, 'MY TURN\nNOW!', -1], [N_KICK - 0.1, 20.15, 'GET OUT OF\nMY WAY!', 1], [N_FALL + 0.05, N_DEAD + 0.5, 'NOOO!\nNOT FAIR!', -1, N_LAND]],
  [[2.1, 3.6, 'ONE STEP.', -1], [7.0, 8.4, 'EYES UP.', -1], [30.1, HL + 0.75, 'ALMOST\nTHERE.', -1, HL]],
  [[2.1, 3.6, 'KEEP GOING.', -1], [O_SNAP + 0.1, 12.5, 'NOT DONE\nYET!', -1], [O_SLAM + 0.05, 17.6, 'PAIN MEANS\nNOTHING!', -1], [O_RUSH, 30.5, 'NO LIMITS.', -1], [33.95, 34.9, 'EARNED.', -1]],
];
// global camera close-ups: [lane, start, end, zoom]
const CUS = [[2, 0.5, 1.7, 1.8], [3, 11.4, 12.8, 1.8, -0.05], [0, 20.2, 22.2, 1.8], [2, 30.9, HL + 0.25, 1.8, 0.04], [3, 32.2, 33.95, 1.8, -0.04]];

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
  const R1 = rig(L, C, P), cl = (v) => { const l = vlen(v); return l > reach ? vmul(v, reach / l) : v; };
  P.handAlt = [0, 1].map((j) => {
    const h = sp.hands ? sp.hands[j] : 'hang';
    if (h === 'hang') return 'hang';
    const loc = (w) => cl([(w[0] - R1.sh[j][0]) / S, (R1.sh[j][1] - w[1]) / S, 9]);
    if (h.w && h.v) return cl(arcLerp(loc(h.w), h.v, h.k));
    if (h.w) return loc(h.w);
    return cl(h.v);
  });
  return { P, R: rig(L, C, P), grip: (sp.hands || []).map((h) => !!(h && h.w && !(h.k > 0.5))) };
}
function limb(sx, par, base, xo, lat, st) {
  const q = (sx - par) / 2, k = Math.floor(q), f = q - k, n0 = 2 * k + par, e = f < 0.5 ? sine(f * 2) : 1, lift = f < 0.5 ? Math.sin(Math.PI * f * 2) : 0;
  return [xo + lat * 6 * lift, PF - (H0 + lerp(n0, n0 + 2, e) * st + base)];
}
function climbSpec(i, H, t, o = {}) {
  const st = STEPL[i], sx = H / st, sway = (i === 3 ? 7 : 5) * Math.sin(Math.PI * sx);
  const hands = [0, 1].map((j) => ({ w: limb(sx, j, REACHL[i], (j ? 1 : -1) * HX, j ? 1 : -1, st) }));
  const feet = [0, 1].map((j) => limb(sx, 1 - j, -FOOTD, (j ? 1 : -1) * FX, j ? 1 : -1, st));
  return Object.assign({ x: sway, py: PF - H0 - H, hands, feet, hp: 0.1, eyes: 'angry', mouth: 0.1 }, o);
}
const holdPos = (i, n, hand) => { const st = STEPL[i]; return hand ? [(n % 2 ? 1 : -1) * HX, PF - (H0 + n * st + REACHL[i])] : [(n % 2 ? -1 : 1) * FX, PF - (H0 + n * st - FOOTD)]; };
const flail = (t, j, k = 1) => ({ v: [(j ? 1 : -1) * (36 + 6 * Math.sin(t * 23 + j)), (44 + 12 * Math.sin(t * 17 + 2 * j)) * k, 10] });
function fallSpec(t, m, o = {}) {
  return Object.assign({ x: 0, py: mY(m), hands: [flail(t, 0), flail(t, 1)], feet: [{ loc: [-26, 30 + 18 * Math.sin(t * 19), 14] }, { loc: [26, 30 + 18 * Math.cos(t * 21), 14] }], eyes: 'scream', mouth: 0.85, hp: -0.25 }, o);
}
const ledgeY = (m) => PF - m * PXM; // the surface a sitting climber rests on
function drownSpec(t, m, tS, tD) { // under water: fights for the surface, weakens, goes limp and sinks
  const fight = 1 - sine(ramp(t, tS + 0.3, tD)), sp1 = 1 + 5 * fight;
  const f = (j) => ({ v: [(j ? 1 : -1) * (40 + 4 * Math.sin(t * 1.3 * sp1 + j)), lerp(20 + 14 * Math.sin(t * 1.1 + j * 2), 36 + 18 * Math.sin(t * 7 + j * 2), fight), 10] });
  return { x: 6 * Math.sin(t * 0.9), py: mY(m), rot: lerp(-0.25 + 0.15 * Math.sin(t * 0.8), -0.5, ramp(t, Math.max(tD, tS), Math.max(tD, tS) + 2.5)), hands: [f(0), f(1)],
    feet: [{ loc: [-20, 14 + 8 * Math.sin(t * 1.2 * sp1), 10] }, { loc: [22, 8 + 8 * Math.cos(t * 1.1 * sp1), 10] }],
    eyes: t < tD ? 'scream' : 'dull', blink: t < tD ? 0 : sine(ramp(t, tD, tD + 0.8)), mouth: t < tD ? 0.5 + 0.3 * fight : 0.2, hp: lerp(-0.5, 0.35, ramp(t, Math.max(tD, tS), Math.max(tD, tS) + 1.5)), ko: 0.4 };
}
function sitSpec(L, m, t, o = {}) {
  return Object.assign({ x: -40, d: 1, ground: ledgeY(m), feet: [{ loc: [-26, 5, 16] }, { loc: [24, 5, 16] }], hands: [{ v: [-6, -30, 26] }, { v: [6, -30, 26] }], hp: 0.5, lean: 0.25, eyes: 'sad', mouth: 0.04, blink: blinkAt(t, 3, 0.4) }, o);
}
const ROCKS = [[0, 6.4, 'OVERRATED'], [0, 15.0, 'NOBODY CLAPS'], [1, 5.6, 'NOT YOU'], [1, 12.0, "THEY'RE BETTER"], [1, 17.6, 'ALWAYS LAST'], [3, 7.8, 'IMPOSSIBLE'], [3, 14.0, 'JUST STOP'], [3, 27.0, "YOU'LL BREAK"], ...HITS.map((th, h) => [2, th, PHRASE[h]])];
const recoil = (t, i = 2) => ROCKS.reduce((m, [l, th]) => l !== i ? m : Math.max(m, t >= th && t < th + 0.18 ? Math.sin(Math.PI * (t - th) / 0.18) : 0), 0);
const bloodStage = (t) => HITS.filter((th) => t >= th).length;
const SCACHE = new Map();
function laneState(i, t) {
  const key = i * 1e6 + Math.round(t * 600); if (SCACHE.has(key)) return SCACHE.get(key); if (SCACHE.size > 9000) SCACHE.clear();
  const L = LL[i], m = metres(i, t), H = m * PXM;
  let sp, blood = 0, tears = 0, sweat = 0.4, rage = 0, wet = 0;
  if (i === 0) { // EGO
    sweat = 0.3 + 0.5 * ramp(t, 12, 20);
    if (t < G_CROWN) sp = climbSpec(0, H, t, { hp: 0.3, mouth: 0.12 });
    else if (t < G_SLIP) { sp = climbSpec(0, 48 * PXM, G_CROWN, { hp: 0.45, eyes: 'flat', mouth: 0.35, hy: 0.3 * Math.sin(t * 2) }); sp.hands[1] = { w: sp.hands[1].w, v: [6, 74, 8], k: win(t, G_CROWN, G_SLIP, 0.15) }; }
    else if (t < 10.1) { sp = fallSpec(t, m, { rot: 0.15 * Math.sin(t * 9) }); if (t > G_SLIP + 0.35) { sp = climbSpec(0, 41 * PXM, 10.1, { eyes: 'scream', mouth: 0.5 }); } }
    else if (t < G_PUNCH - 0.3) sp = climbSpec(0, H, t, { hp: 0.15, eyes: t > 18 ? 'scream' : 'angry', mouth: t > 18 ? 0.4 : 0.15, jit: t > 18 ? 0.15 * Math.sin(t * 40) : 0 });
    else if (t < G_SLIDE) {
      sp = climbSpec(0, 79 * PXM, G_PUNCH - 0.3, { eyes: 'scream', mouth: 0.8, hp: -0.1 });
      const u = ramp(t, G_PUNCH - 0.3, G_PUNCH), hit = [24, 52, -4];
      sp.hands[1] = { v: t >= G_PUNCH ? hit : arcLerp(arcLerp([18, 40, 30], [30, 20, -10], sine(ramp(u, 0, 0.6))), hit, ein(ramp(u, 0.6, 1))) };
    } else if (t < G_LAND) sp = fallSpec(t, m, { rot: 0.4 * Math.sin(t * 7) });
    else { const d = sine(ramp(t, G_DEAD - 0.05, G_DEAD + 0.25)); sp = sitSpec(L, EL, t, { hp: lerp(0.5, 0.9, d), lean: lerp(0.25, 0.5, d), eyes: t < G_DEAD ? 'scream' : 'dull', blink: t < G_DEAD ? 0 : 1, mouth: t < G_DEAD ? 0.6 : 0.15 }); }
    if (t > G_PUNCH) blood = 0.6;
    tears = 0;
  } else if (i === 1) { // ENVY: head turned toward the others
    const look = t < 8.5 ? -0.95 : t < 12 ? -0.9 : t < 18.5 ? -0.4 : 0.95; sweat = 0.5;
    if (t < N_LAUGH) sp = climbSpec(1, H, t, { hy: look, hp: -0.05, mouth: 0.15 });
    else if (t < 10.25) { // points at EGO and laughs hysterically
      sp = climbSpec(1, 44 * PXM, N_LAUGH, { hy: -0.95, eyes: 'scream', mouth: 0.55 + 0.4 * Math.abs(Math.sin(t * 15)), hp: -0.25 + 0.06 * Math.sin(t * 30) });
      sp.hands[0] = { w: sp.hands[0].w, v: [-46, 14, 22], k: sine(ramp(t, N_LAUGH, N_LAUGH + 0.2)) * (1 - sine(ramp(t, 10.05, 10.25))) }; sp.py += 2 * Math.sin(t * 30);
    } else if (t < N_LEAP) sp = climbSpec(1, H, t, { hy: look, eyes: 'angry', mouth: 0.2, jit: 0.1 * Math.sin(t * 33) });
    else if (t < N_CATCH) { // wild leap across the gap
      const u = ramp(t, N_LEAP, N_CATCH);
      sp = { x: 6 * Math.sin(u * 3), py: mY(m), hands: [{ v: [-26, 60, 12] }, { v: [24, 62, 12] }], feet: [{ loc: [-20, 40 * Math.sin(Math.PI * u) + 4, 20] }, { loc: [22, 14 + 30 * Math.sin(Math.PI * u), -6] }], eyes: 'scream', mouth: 0.8, hp: -0.4, hy: 0 };
    } else if (t < N_CATCH + 0.5) { // dangling by two fingers
      const hold = holdPos(1, Math.round((66 * PXM + STEPL[1]) / STEPL[1]) + 1, 1);
      sp = { x: 8 * Math.sin(t * 6), py: mY(m), hands: [flail(t, 0, 0.8), { w: hold }], feet: [{ loc: [-16, 8 + 6 * Math.sin(t * 8), 8] }, { loc: [18, 12, 6] }], eyes: 'scream', mouth: 0.6, hp: -0.4 };
    } else if (t < N_KICK) sp = climbSpec(1, H, t, { hy: look, eyes: 'angry', mouth: 0.25 });
    else if (t < N_FALL) { // kicks boulders across the divider into DISCIPLINE's lane
      sp = climbSpec(1, 76 * PXM, N_KICK, { hy: 1.0, eyes: 'scream', mouth: 0.7 });
      const k = sine(ramp(t, N_KICK + 0.1, N_KICK + 0.35)), kick = Math.sin(Math.PI * clamp((t - N_KICK - 0.2) / 0.3, 0, 1) * 2);
      sp.feet[1] = { loc: [lerp(26, 70, k) + 10 * kick, lerp(24, 60, k), 10] }; sp.hands[1] = { w: sp.hands[1].w, v: [44, 30, 14], k }; sp.x += 8 * k;
      if (t > 20.5) { const w = ramp(t, 20.5, N_FALL); sp.hands[0] = { w: sp.hands[0].w, v: flail(t, 0).v, k: w }; }
    } else if (t < N_LAND) sp = fallSpec(t, m, { rot: 0.5 * Math.sin((t - N_FALL) * 8) });
    else sp = drownSpec(t, m, N_LAND, N_DEAD);
    tears = win(t, 10.4, 12.5, 0.4);
  } else if (i === 2) { // DISCIPLINE
    blood = 0.25 * bloodStage(t); sweat = 0.5 + 0.15 * bloodStage(t);
    const ts = S2(t);
    if (t < HL) sp = climbSpec(2, H, t, { hp: -0.4 + 0.5 * recoil(t), eyes: recoil(t) > 0.2 ? 'slit' : 'angry', mouth: 0.08 + 0.3 * recoil(t) });
    else if (t < D_FALL) { sp = climbSpec(2, D_TOPM * PXM, HL, { hp: -0.4 + 0.7 * recoil(t) + 0.4 * ramp(t, HL + 0.18, D_FALL), eyes: t > HL + 0.08 ? 'dull' : 'slit', blink: sine(ramp(t, HL + 0.08, D_FALL)), mouth: 0.3 }); const k = ramp(t, HL + 0.1, D_FALL); sp.feet[1] = { loc: [24, 30 * k + 10, 12] }; }
    else if (t < D_SPLASH) sp = fallSpec(ts, m, { rot: -2.4 * (ts - D_FALL), x: 4 * Math.sin(ts * 3), hands: [0, 1].map((j) => ({ v: [(j ? 1 : -1) * 34, 58 + 6 * Math.sin(ts * 5 + j), 10] })), eyes: 'dull', blink: 1, mouth: 0.25 }); // a lifeless body
    else if (t < D_WAKE) { sp = drownSpec(t, m, D_SPLASH, D_DEAD);
    } else if (t < D_SURF + 0.3) { // eyes blaze, explosive kick upward
      const u = ramp(t, D_WAKE, D_SURF + 0.3);
      sp = { x: 0, py: mY(m), hands: [0, 1].map((j) => ({ v: arcLerp([(j ? 1 : -1) * 40, 20, 10], [(j ? 1 : -1) * 12, 62, 8], sine(ramp(u, 0, 0.5))) })), feet: [{ loc: [-14, 24 * (1 - u) + 4, 6] }, { loc: [14, 30 * Math.sin(Math.PI * u) + 4, 6] }], eyes: 'angry', mouth: 0.3, hp: -0.5 };
    } else if (t < D_TOP) sp = climbSpec(2, H, t, { hp: -0.4, eyes: 'angry', mouth: 0.12 });
    else if (t < D_OUT) {
      const u = sine(ramp(t, D_TOP, D_OUT)), c = climbSpec(2, TOPM * PXM, D_TOP, {}), st = RIM_G - CH[1].hipY0 * S;
      sp = Object.assign(c, { py: lerp(c.py, st, u), hands: [0, 1].map((j) => ({ w: [(j ? 1 : -1) * 46, RIM_G], v: [(j ? 1 : -1) * 16, -54, 12], k: sine(ramp(u, 0.25, 0.8)) })), feet: c.feet.map((f, j) => [lerp(f[0], (j ? 1 : -1) * 18, u), lerp(f[1], RIM_G - 5, u)]), mouth: 0.4, hp: -0.3 });
    } else sp = { x: 0, ground: RIM_G, hands: ['hang', 'hang'], eyes: 'angry', mouth: 0.06, hp: -0.2, ko: 0.55, blink: blinkAt(t, 3.1, 0.2), sh: 2 * Math.sin(t * 2.2) };
    wet = ramp(t, D_SURF, D_SURF + 0.1) * (1 - ramp(t, 31, 34));
  } else { // OBSESSION -> POSSESSED
    rage = Math.max(0.35 * sine(ramp(t, 6, 9)), sine(ramp(t, O_POSS, O_POSS + 0.6)));
    blood = 0.3 + 0.9 * ramp(t, 5, 18) + 0.4 * ramp(t, O_POSS, 30); sweat = 1;
    const poss = t > O_POSS;
    if (t >= O_SNAP && t < O_SNAP + 1.1) { // hold snaps: catches a jagged ledge with one bleeding hand
      const hold = [-HX - 6, mY(42) - REACHL[3] - 30];
      sp = { x: -6 + 6 * Math.sin(t * 7), py: mY(m), hands: [{ w: hold }, flail(t, 1, 0.9)], feet: [{ loc: [-16, 10 + 8 * Math.sin(t * 9), 10] }, { loc: [20, 22 + 10 * Math.cos(t * 8), 12] }], eyes: 'scream', mouth: 0.7, hp: -0.35 };
    } else if (t >= O_SLAM && t < O_SLAM + 0.9) { // slips again, slams his chest into the rock
      const c = climbSpec(3, 60 * PXM, O_SLAM, {}), k = sine(ramp(t, O_SLAM, O_SLAM + 0.15));
      sp = Object.assign(c, { py: mY(m), hands: [{ w: c.hands[0].w, v: [-46, 18, -6], k }, { w: c.hands[1].w, v: [46, 22, -6], k }], hp: 0.35 * k, eyes: 'scream', mouth: 0.75, lean: -0.2 * k });
    } else if (t < O_TOP) sp = climbSpec(3, H, t, { eyes: poss ? 'slit' : t > 20 ? 'sad' : 'angry', mouth: poss ? 0.5 + 0.3 * Math.abs(Math.sin(t * 9)) : 0.25, hp: poss ? -0.45 : -0.25, jit: 0.25 * rage * Math.sin(t * 40) });
    else if (t < O_OUT) {
      const u = sine(ramp(t, O_TOP, O_OUT)), c = climbSpec(3, TOPM * PXM, O_TOP, {}), st = RIM_G - CH[0].hipY0 * S;
      sp = Object.assign(c, { py: lerp(c.py, st, u), hands: [0, 1].map((j) => ({ w: [(j ? 1 : -1) * 50, RIM_G], v: [(j ? 1 : -1) * 18, -64, 14], k: sine(ramp(u, 0.25, 0.8)) })), feet: c.feet.map((f, j) => [lerp(f[0], (j ? 1 : -1) * 18, u), lerp(f[1], RIM_G - 5, u)]), mouth: 0.7, eyes: 'scream', hp: -0.3 });
    } else { const up = sine(ramp(t, 33.9, 34.3));
      sp = { x: 0, ground: RIM_G, hands: [0, 1].map((j) => ({ v: arcLerp(hangV(L.C, j), [(j ? 1 : -1) * 30, 56, 10], up) })), eyes: 'slit', mouth: 0.15 + 0.6 * up * (0.7 + 0.3 * Math.sin(t * 9)), hp: -0.3 * up, ko: 0.55, sh: 2 * Math.sin(t * 5) }; }
  }
  const out = Object.assign(buildPose(L, sp), { m, blood, tears, sweat, rage, wet, mud: 0.15 + 0.45 * ramp(t, 2, 22) });
  { const k = recoil(t, i); if (k > 0) out.R.head = [out.R.head[0], out.R.head[1] + 12 / 1.5 * k]; }
  SCACHE.set(key, out); return out;
}

// ------------------------------------------------------------------ weather
const RAINK = (t) => (0.35 + 0.65 * sine(ramp(t, 0, 7))) * (1 - sine(ramp(t, 20, 25))); // the downpour builds, then dies at dawn
// the water level is the accumulated rain: it climbs fastest in the heaviest downpour and stops when the rain stops


const wallX = (i, sg, y) => sg * (PW + 10 * noise(y * 0.021 + sg * 5 + i) + 6 * noise(y * 0.09 + sg)); // jagged stone tunnel walls
const DAWN = (t) => sine(ramp(t, 24, 31));
const THUNDER = [0, 3.0, 7.4, 12.3, 17.6];
const SUNC = [[60, '#2A2350'], [80, '#C84B31'], [100, '#FFB347'], [124, '#FFF1D0']];
function sunAt(m) { if (m <= SUNC[0][0]) return toRgb(SUNC[0][1]); for (let k = 1; k < SUNC.length; k++) if (m <= SUNC[k][0]) return mixc(SUNC[k - 1][1], SUNC[k][1], (m - SUNC[k - 1][0]) / (SUNC[k][0] - SUNC[k - 1][0])); return toRgb('#FFF1D0'); }
const mOf = (y) => (PF - H0 - y) / PXM;
const ROWB = [], ROWH = []; { let y = PF; for (let r = 0; y > RIM_G - 60; r++) { const h = 28 + 30 * hash(r * 4.37 + 1.3); ROWB.push(y); ROWH.push(h); y -= h; } } // uneven rock courses
function wallTone(y, t, col) { // storm-dark wet rock that warms into the sunrise from 60 M up
  const m = mOf(y), dw = DAWN(t), up = sat((m - 55) / 30);
  return mixc(mixc(mixc('#070A10', '#101820', 0.4), mixc('#0E0E14', sunAt(m), 0.55), dw * up), col, 0.04);
}

// ------------------------------------------------------------------ drawing
function drawSplat(x, y, r, seed, a, drip = 0) { // irregular 9-13 point splat, satellite droplets, tapered drips
  const n = 9 + Math.floor(5 * hash(seed)); ctx.fillStyle = rgba(BL2, 0.9 * a); ctx.beginPath();
  for (let k = 0; k < n * 2; k++) { const an = k / (n * 2) * 6.283 + hash(seed + k) * 0.2, rr = r * (k % 2 ? 0.45 + 0.25 * hash(seed * 3 + k) : 0.85 + 0.6 * hash(seed * 7 + k)); ctx.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr * 0.85); }
  ctx.closePath(); ctx.fill(); ctx.fillStyle = rgba(BL1, 0.55 * a); ctx.beginPath(); ctx.ellipse(x - r * 0.15, y - r * 0.1, r * 0.45, r * 0.35, 0.3, 0, 6.283); ctx.fill();
  for (let k = 0; k < 6; k++) { const an = hash(seed * 5 + k) * 6.283, d = r * (1.3 + 1.1 * hash(seed + k * 2.3)); ctx.fillStyle = rgba(k % 2 ? BL1 : BL2, 0.85 * a); ctx.beginPath(); ctx.arc(x + Math.cos(an) * d, y + Math.sin(an) * d * 0.8, r * (0.07 + 0.15 * hash(seed + k * 4.1)), 0, 6.283); ctx.fill(); }
  for (let k = 0; k < 2; k++) { const L = drip * r * (2 + 4 * hash(seed + k * 9)); if (L < 1) continue; const dx = x + (hash(seed + k * 6.6) - 0.5) * r, w = r * (0.22 - 0.06 * k);
    ctx.fillStyle = rgba(BL2, 0.85 * a); ctx.beginPath(); ctx.moveTo(dx - w, y); ctx.quadraticCurveTo(dx - w * 0.4, y + L * 0.6, dx - w * 0.35, y + L); ctx.arc(dx, y + L, w * 0.55, Math.PI, 0, true); ctx.quadraticCurveTo(dx + w * 0.4, y + L * 0.6, dx + w, y); ctx.closePath(); ctx.fill(); }
}
function stonePoly(r, seed, n = 9) { ctx.beginPath(); for (let k = 0; k < n; k++) { const an = k / n * 6.283, rr = r * (0.72 + 0.4 * hash(seed + k * 1.7)); ctx.lineTo(Math.cos(an) * rr * 1.12, Math.sin(an) * rr * 0.86); } ctx.closePath(); }
const splats = []; HITS.forEach((th, h) => { for (let k = 0; k < 9; k++) splats.push({ t: th + 0.08 + 0.04 * hash(k + h * 9), m: lin(DK, th) + (hash(k * 3.1 + h) - 0.3) * 4, x: (hash(k * 7.7 + h * 2) - 0.5) * 2 * (PW - 6), r: 2 + 4 * hash(k * 5.3 + h) }); });
function drawShaft(i, t, cam, v, vis) {
  const col = LCOL[i], y0 = vis.y0, y1 = vis.y1;
  let g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, rgba(wallTone(y0, t, col), 1)); g.addColorStop(1, rgba(wallTone(y1, t, col), 1));
  ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, y0 - 5, vis.x1 - vis.x0 + 10, y1 - y0 + 10);
  const dw = DAWN(t);
  for (let r = 0; r < ROWB.length; r++) {
    const yb = ROWB[r], RH = ROWH[r]; if (yb - RH > y1 + 5 || yb < y0 - 5 || yb < RIM_G) continue;
    const base = mixc(wallTone(yb, t, col), '#FFFFFF', 0.05), lit = dw * sat((mOf(yb) - 70) / 40);
    let x = Math.floor((vis.x0 + PW) / 60) * 60 - PW - 30 * hash(r * 3.3);
    for (let c = 0; x < vis.x1; c++) {
      const w = 30 + 46 * hash(r * 7.1 + c * 3.7 + x * 0.01), h = RH - 3 - 10 * hash(r * 2.3 + c), sd = r * 13.7 + c * 5.1, sh = 0.75 + 0.5 * hash(sd);
      ctx.fillStyle = rgba(mixc(base, '#000000', 0.25 * (1 - sh)), 0.95);
      ctx.beginPath(); ctx.moveTo(x + 3, yb - 2); ctx.lineTo(x + 1 + 4 * hash(sd), yb - h * 0.6); ctx.lineTo(x + 6, yb - h); ctx.lineTo(x + w - 5, yb - h + 3 * hash(sd * 2)); ctx.lineTo(x + w - 2, yb - h * 0.4); ctx.lineTo(x + w - 4, yb - 2); ctx.closePath(); ctx.fill();
      ctx.fillStyle = rgba(lit > 0.15 ? '#FFE3B0' : '#A8D4E6', (0.06 + 0.08 * hash(sd * 3)) * (1 + 0.6 * RAINK(t))); ctx.fillRect(x + 7, yb - h + 2, w - 16, 2);
      if (lit > 0.1) { ctx.fillStyle = rgba('#FFC870', 0.45 * lit); ctx.fillRect(x + 5, yb - h, w - 10, 2.5); } // golden rim on the ledge tops
      ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(x + 4, yb - 5, w - 8, 3); // occlusion under each block
      x += w;
    }
  }
  for (let k = 0; k < 7; k++) { // dark vertical crevices running through several courses
    const cx = (hash(k * 5.3 + i * 1.7) - 0.5) * 2 * (PW - 14), cy = PF - 60 - hash(k * 2.9 + i) * (PF - RIM_G - 200), L = 160 + 260 * hash(k * 7.7 + i);
    if (cy < y0 - 20 || cy - L > y1 + 20) continue;
    ctx.strokeStyle = 'rgba(0,0,0,0.7)'; ctx.lineWidth = 3; ctx.beginPath(); for (let y = 0; y <= L; y += 14) ctx.lineTo(cx + 7 * noise(y * 0.05 + k * 3), cy - y); ctx.stroke();
    ctx.strokeStyle = rgba(mixc('#6A7A88', '#FFC870', dw * sat((mOf(cy - L / 2) - 55) / 30)), 0.25); ctx.lineWidth = 1; ctx.beginPath(); for (let y = 0; y <= L; y += 14) ctx.lineTo(cx + 2 + 7 * noise(y * 0.05 + k * 3), cy - y); ctx.stroke();
  }
  if (RAINK(t) > 0.05) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const a = RAINK(t);
    for (let k = 0; k < 8; k++) { const x = (hash(k * 4.1 + i) - 0.5) * 2 * (PW - 10), ph = (t * (50 + 30 * hash(k)) + hash(k * 9) * 300) % 300;
      ctx.fillStyle = `rgba(150,200,220,${0.07 * a})`; ctx.fillRect(x, y0, 1.6, y1 - y0);
      for (let y = Math.floor(y0 / 300) * 300 + ph; y < y1; y += 300) { ctx.fillStyle = `rgba(190,230,245,${0.4 * a})`; ctx.beginPath(); ctx.ellipse(x + 0.8, y, 1.6, 3.2, 0, 0, 6.283); ctx.fill(); } }
    ctx.restore(); }
  const st = STEPL[i], n0 = Math.floor((PF - H0 - y1) / st) - 4, n1 = Math.ceil((PF - H0 - y0) / st) + 4;
  for (let n = Math.max(-2, n0); n <= n1; n++) for (const hand of [1, 0]) {
    const [x, y] = holdPos(i, n, hand); if (y < RIM_G + 10 || y > PF - 4) continue;
    ctx.save(); ctx.translate(x, y + 3); ctx.fillStyle = 'rgba(0,0,0,0.55)'; stonePoly(hand ? 8.5 : 9.5, n * 3.1 + hand, 7); ctx.fill(); ctx.translate(0, -4);
    ctx.fillStyle = rgba(mixc(mixc('#3E3D3A', sunAt(mOf(y)), 0.5 * dw * sat((mOf(y) - 60) / 30)), '#FFFFFF', 0.04), 1); stonePoly(hand ? 8 : 9, n * 3.1 + hand, 7); ctx.fill();
    ctx.fillStyle = 'rgba(220,240,255,0.25)'; ctx.fillRect(-4, -5, 6, 1.6); ctx.restore();
  }
  if (i === 2) for (const s of splats) if (t > s.t) drawSplat(s.x, mY(s.m) - 70, s.r * 1.7, s.x * 3.1 + s.t, ramp(t, s.t, s.t + 0.08), ramp(t, s.t, s.t + 4) * (0.4 + hash(s.x)));
  if (i === 3) for (let k = 0; k < 26; k++) { const m = 6 + k * 4.4; if (metres(3, t, 1) < m + 2) continue; drawSplat((k % 2 ? 1 : -1) * HX + 3 * hash(k), mY(m) - 80, 5 + 2 * hash(k * 3), k * 7.7, 1, 1); }
  // ledges: ENVY's at 24 M, EGO's rubble at 34 M, the overhang that blocks EGO at 79 M, OBSESSION's jagged ledge at 42 M
  const shelf = (m, x0, x1, c) => { const y = ledgeY(m); ctx.fillStyle = c; ctx.beginPath(); ctx.moveTo(x0, y - 4); ctx.lineTo(x1, y - 2); ctx.quadraticCurveTo(x1 + 8, y + 6, x1 - 6, y + 16); ctx.lineTo(x0, y + 34); ctx.closePath(); ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(x0, y - 4); ctx.lineTo(x1, y - 2); ctx.stroke(); };
  if (i === 0) { shelf(EL, -PW - 10, 12, '#24221F'); if (t > G_LAND - 0.1) for (let k = 0; k < 9; k++) { ctx.save(); ctx.translate(-PW + 10 + k * 12, ledgeY(EL) - 6 - 5 * hash(k)); ctx.fillStyle = '#3A3733'; stonePoly(6 + 5 * hash(k * 2), k * 3.3); ctx.fill(); ctx.restore(); }
    if (t < G_SLIDE + 0.2) { const y = mY(79) - 150; ctx.fillStyle = '#16171A'; ctx.beginPath(); ctx.moveTo(-PW - 10, y - 30); ctx.lineTo(PW + 10, y - 40); ctx.lineTo(PW + 10, y + 6); ctx.quadraticCurveTo(10, y + 26, -PW - 10, y + 4); ctx.closePath(); ctx.fill(); } }
  if (i === 3) { const y = mY(42) - REACHL[3] - 26; ctx.fillStyle = '#2A2724'; ctx.beginPath(); ctx.moveTo(-PW - 10, y - 6); ctx.lineTo(-HX + 2, y - 3); ctx.lineTo(-HX - 4, y + 8); ctx.lineTo(-PW - 10, y + 16); ctx.closePath(); ctx.fill(); }
  // depth ticks
  ctx.font = '700 11px Outfit'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  for (let m = 10; m <= TOPM; m += 10) { const y = mY(m); if (y < y0 - 20 || y > y1 + 20) continue; ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(-PW + 2, y); ctx.lineTo(-PW + 14, y); ctx.stroke(); ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillText(m + 'M', -PW + 17, y); }
  for (const sg of [-1, 1]) {
    const ex = (y) => wallX(i, sg, y);
    ctx.beginPath(); ctx.moveTo(sg * 700, y0 - 10); for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(ex(y), y); ctx.lineTo(sg * 700, y1 + 10); ctx.closePath();
    ctx.fillStyle = 'rgba(2,3,4,0.72)'; ctx.fill();
    ctx.save(); ctx.clip(); ctx.strokeStyle = rgba(col, 0.3); ctx.lineWidth = 3; glow(col, 8, 0.5); ctx.beginPath(); for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(ex(y), y); ctx.stroke(); noGlow(); ctx.restore();
  }
  // sky and the summit
  if (y0 < RIM_G + 30) {
    const sy0 = Math.min(y0, RIM_G - 700) - 5;
    g = ctx.createLinearGradient(0, RIM_G - 700, 0, RIM_G);
    g.addColorStop(0, rgba(mixc('#070A10', '#2A2350', dw), 1)); g.addColorStop(0.45, rgba(mixc('#0C1018', '#C84B31', dw), 1)); g.addColorStop(0.8, rgba(mixc('#11151D', '#FFB347', dw), 1)); g.addColorStop(1, rgba(mixc('#151920', '#FFF1D0', dw), 1));
    ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, sy0, vis.x1 - vis.x0 + 10, RIM_G - sy0 + 5);
    if (dw > 0.01) { const sg = ctx.createRadialGradient(30, RIM_G - 20, 5, 30, RIM_G - 20, 300); sg.addColorStop(0, `rgba(255,248,220,${dw})`); sg.addColorStop(0.2, `rgba(255,205,130,${0.6 * dw})`); sg.addColorStop(1, 'rgba(255,170,90,0)'); ctx.fillStyle = sg; ctx.fillRect(-350, RIM_G - 350, 700, 350); }
    const clear = sine(ramp(t, 20, 25)); // storm clouds part upward
    for (let k = 0; k < 7; k++) { const cx = (hash(k * 3.1) - 0.5) * 360 + (k % 2 ? 1 : -1) * 160 * clear, cy = RIM_G - 160 - 300 * hash(k * 1.7) - 260 * clear, r = 90 + 60 * hash(k * 5.5);
      ctx.fillStyle = rgba(mixc('#05070B', '#3A2A3A', dw), 0.85 * (1 - clear)); ctx.beginPath(); ctx.ellipse(cx + 10 * Math.sin(t * 0.3 + k), cy, r * 1.6, r * 0.6, 0, 0, 6.283); ctx.fill(); }
    ctx.fillStyle = '#0B0A09'; ctx.beginPath(); ctx.moveTo(vis.x0 - 10, RIM_G + 40); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3))); ctx.lineTo(vis.x1 + 10, RIM_G + 40); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = rgba(mixc('#6A7A88', '#FFC878', dw), 0.6); ctx.lineWidth = 2; ctx.beginPath(); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3))); ctx.stroke();
  }
}
function drawWater(i, t, vis, St) {
  const WY = WYt(t), IW = PW + 14;
  if (WY > vis.y1 + 30) return;
  ctx.save(); ctx.beginPath(); const yb = vis.y1 + 200; // water fills only between the stone walls
  for (let y = WY - 60; y <= yb; y += 8) ctx.lineTo(wallX(i, -1, y) + 2, y); for (let y = yb; y >= WY - 60; y -= 8) ctx.lineTo(wallX(i, 1, y) - 2, y); ctx.closePath(); ctx.clip();
  const sy = (x) => WY - 7 * Math.pow(Math.abs(x) / IW, 6) + 3 * Math.sin(x * 0.08 + t * 3 + i) + 2 * Math.sin(x * 0.21 - t * 5);
  const dw = DAWN(t);
  ctx.save();
  ctx.beginPath(); ctx.moveTo(vis.x0 - 10, vis.y1 + 60); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 6) ctx.lineTo(x, sy(x)); ctx.lineTo(vis.x1 + 10, vis.y1 + 60); ctx.closePath();
  const g = ctx.createLinearGradient(0, WY, 0, WY + 600); g.addColorStop(0, rgba(mixc('#10303A', '#3A5A60', 0.5 * dw), 0.5)); g.addColorStop(0.25, 'rgba(6,40,52,0.62)'); g.addColorStop(1, 'rgba(3,18,26,0.78)');
  ctx.fillStyle = g; ctx.fill(); ctx.clip();
  ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 5; k++) { const x = -80 + k * 40 + 20 * Math.sin(t * 0.5 + k); const lg = ctx.createLinearGradient(0, WY, 0, WY + 420); lg.addColorStop(0, rgba(mixc('#4FA8C0', '#FFD08A', dw), 0.16)); lg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = lg; ctx.beginPath(); ctx.moveTo(x, WY); ctx.lineTo(x + 18, WY); ctx.lineTo(x + 60, WY + 420); ctx.lineTo(x + 20, WY + 420); ctx.closePath(); ctx.fill(); }
  const DR = i === 2 ? [D_SPLASH, D_DEAD] : i === 1 ? [N_LAND, N_DEAD] : null, fa = DR ? Math.max(DR[0] + 0.5, DR[1] - 1.0) : 0;
  if (DR && t > DR[0] - 0.05 && t < fa + 1.8) { const nb = Math.round(220 * (1 - sine(ramp(t, fa, fa + 1.2))) + (t > DR[1] && t < DR[1] + 0.5 && DR[1] > DR[0] ? 25 : 0)); // hundreds of air bubbles from his mouth and body
    const R = St.R, src = [R.head, R.sc, R.pel, R.hand[0], R.hand[1]];
    for (let k = 0; k < nb; k++) { const per = 1.2 + 1.4 * hash(k * 1.3), ph = ((t - DR[0] + hash(k * 2.7) * per) % per) / per, s0 = src[k % 5], sx = s0[0] + (hash(k * 5.7) - 0.5) * (k % 5 ? 30 : 10) + 8 * Math.sin(t * 2 + k), y = s0[1] - ph * 520;
      if (y < WY) continue; ctx.strokeStyle = `rgba(220,240,255,${0.7 * (1 - ph)})`; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(sx, y, 1 + 3 * hash(k * 9.1) * (0.5 + ph), 0, 6.283); ctx.stroke(); }
  }
  ctx.restore();
  const xl = wallX(i, -1, WY) + 2, xr = wallX(i, 1, WY) - 2;
  ctx.strokeStyle = 'rgba(190,230,240,0.75)'; ctx.lineWidth = 2.2; ctx.beginPath(); for (let x = xl; x <= xr; x += 4) ctx.lineTo(x, sy(x)); ctx.stroke();
  ctx.strokeStyle = 'rgba(170,225,240,0.3)'; ctx.lineWidth = 2.5; for (const sg of [-1, 1]) { ctx.beginPath(); for (let y = WY - 4; y <= vis.y1 + 60; y += 8) ctx.lineTo(wallX(i, sg, y) - sg * 3, y); ctx.stroke(); } // wet waterline along the stone walls
  const rk = RAINK(t);
  for (let k = 0; k < 9 * rk; k++) { const per = 0.5 + 0.4 * hash(k), u = ((t + hash(k * 3.1) * per) % per) / per, x = vis.x0 + (vis.x1 - vis.x0) * hash(k * 7.3 + Math.floor((t + hash(k * 3.1) * per) / per) * 1.7);
    ctx.strokeStyle = `rgba(210,240,250,${0.5 * (1 - u)})`; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.ellipse(x, sy(x), 2 + 12 * u, (2 + 12 * u) * 0.3, 0, 0, 6.283); ctx.stroke(); }
  ctx.restore();
}
const PIC = [{ tw: 16, aw: 5.0, lw: 6.2 }, { tw: 15, aw: 4.8, lw: 6.0 }, { tw: 17, aw: 5.2, lw: 6.4 }, { tw: 19, aw: 5.6, lw: 6.8 }];
function drawPicto(i, St, t) {
  const R = St.R, P = St.P, s = R.s, c = LCOL[i], pc = PIC[i], r = R.C.R * s;
  const top = [R.sc[0] + (R.pel[0] - R.sc[0]) * 0.08, R.sc[1] + (R.pel[1] - R.sc[1]) * 0.08];
  const body = (o, col) => { ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (let j = 0; j < 2; j++) { seg(R.hp[j], R.kn[j], pc.lw * s + o, col); seg(R.kn[j], R.an[j], (pc.lw - 0.6) * s + o, col); seg(R.an[j], R.toe[j], 4.6 * s + o, col); }
    seg(top, R.pel, pc.tw * s + o, col);
    for (let j = 0; j < 2; j++) { seg(R.sh[j], R.el[j], pc.aw * s + o, col); seg(R.el[j], R.hand[j], (pc.aw - 0.4) * s + o, col); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(R.hand[j][0], R.hand[j][1], 3.6 * s + o / 2, 0, 6.283); ctx.fill(); } };

  const cc = i === 3 && t > O_POSS ? mixc(c, '#1A0003', 0.25 + 0.15 * Math.sin(t * 10)) : c;
  glow(c, 10, 0.7); body(5, rgba(cc, 1)); ctx.fillStyle = rgba(cc, 1); ctx.beginPath(); ctx.arc(R.head[0], R.head[1], r + 2.5, 0, 6.283); ctx.fill(); noGlow(); body(0, '#0A0D12'); // matte charcoal body inside a 2.5 px rim
  const redEye = i === 3 ? sine(ramp(t, T_HEAD - 0.6, T_HEAD - 0.1)) : 0; // the survivor's eyes turn red
  drawHead(R, redEye > 0.5 && i !== 2 ? '#FF1A1A' : c, 1, P);
  if ((i === 2 && (t > D_WAKE && t < D_WAKE + 1.2)) || (i === 3 && t > O_POSS) || (redEye > 0.01 && i !== 2)) { // blazing eyes
    const k = redEye > 0.01 ? Math.max(redEye * (0.75 + 0.25 * Math.sin(t * 9 + i)), i === 3 ? 1 : 0) : i === 2 ? win(t, D_WAKE, D_WAKE + 1.2, 0.1) : 0.6 + 0.4 * Math.sin(t * 12); ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createRadialGradient(R.head[0], R.head[1], 0, R.head[0], R.head[1], r * 3); g.addColorStop(0, rgba(i === 2 && redEye < 0.01 ? '#BFFBFF' : '#FF4040', 0.8 * k)); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(R.head[0], R.head[1], r * 3, 0, 6.283); ctx.fill(); ctx.restore(); }
}
function drawSweat(R, t, k, seed) {
  if (k <= 0.02) return;
  const per = 0.55 / k, n1 = Math.floor(t / per);
  for (let n = n1 - 3; n <= n1; n++) { const u = t - n * per; if (u < 0 || u > 0.9) continue; const sg = hash(n * 3.1 + seed) > 0.5 ? 1 : -1;
    ctx.fillStyle = `rgba(200,235,255,${0.85 * (1 - u / 0.9)})`; ctx.beginPath(); ctx.ellipse(R.head[0] + sg * (8 + 46 * u), R.head[1] - 6 - 40 * u + 200 * u * u, 1.4, 2.4, sg * 0.5, 0, 6.283); ctx.fill(); }
}
function drawTears(R, t, k, seed) {
  if (k <= 0.02) return;
  const r = R.C.R * R.s, a = Math.min(1, k);
  for (const sg of [-1, 1]) { const ex = R.head[0] + sg * r * 0.38, ey = R.head[1] - r * 0.05;
    ctx.strokeStyle = `rgba(150,215,255,${0.85 * a})`; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(ex, ey); ctx.quadraticCurveTo(ex + sg * 1.5, ey + r * 0.5, ex + sg * 0.5, ey + r * 0.95); ctx.stroke();
    const ph = ((t * 1.7 + hash(seed + sg)) % 1); ctx.fillStyle = `rgba(170,225,255,${a * (1 - ph)})`; ctx.beginPath(); ctx.ellipse(ex + sg * 0.5, ey + r * 0.95 + 60 * ph * ph, 1.3, 2.2, 0, 0, 6.283); ctx.fill(); }
}
function drawDrips(R, t, k, col) { // water dripping off him after he surfaces
  if (k <= 0.02) return;
  for (const p of [R.head, R.hand[0], R.hand[1], R.pel]) for (let n = 0; n < 2; n++) { const ph = (t * (1.1 + 0.3 * n) + hash(p[0] + n)) % 1; ctx.fillStyle = rgba(col, k * (1 - ph)); ctx.beginPath(); ctx.ellipse(p[0] + 3 * n, p[1] + 6 + 110 * ph * ph, 1.3, 2.4, 0, 0, 6.283); ctx.fill(); }
}
function drawHeadBlood(R, t, stage, HT = HITS) {
  if (stage <= 0) return;
  const r = R.C.R * R.s, h = R.head, n = 2 * stage + 1;
  ctx.save(); ctx.lineCap = 'round';
  for (let k = 0; k < n; k++) { const ox = (hash(k * 3.7) - 0.5) * r * 1.4, len = r * (0.8 + 0.35 * stage) * (0.6 + 0.6 * hash(k * 1.3)), hk = HT[Math.min(stage - 1, k % stage)], grow = ramp(t, hk, hk + 1.2);
    ctx.strokeStyle = rgba(k % 3 ? BL2 : BL1, 0.92); ctx.lineWidth = 1.6 + 0.5 * stage * hash(k);
    ctx.beginPath(); ctx.moveTo(h[0] + ox * 0.6, h[1] - r * 0.92); ctx.quadraticCurveTo(h[0] + ox, h[1], h[0] + ox * 0.9, h[1] - r * 0.92 + len * (0.4 + 0.6 * grow)); ctx.stroke(); }
  ctx.fillStyle = rgba(BL2, 0.9); ctx.beginPath(); ctx.ellipse(h[0], h[1] - r * 0.85, r * (0.35 + 0.12 * stage), r * 0.22, 0, 0, 6.283); ctx.fill();
  if (stage >= 2) for (let j = 0; j < 2; j++) { ctx.strokeStyle = rgba(BL2, 0.8); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(lerp(R.sc[0], R.sh[j][0], 0.6), R.sc[1]); ctx.lineTo(lerp(R.sc[0], R.sh[j][0], 0.6) + (j ? 1 : -1), R.sc[1] + 6 + 5 * stage); ctx.stroke(); }
  for (let k = 0; k < stage; k++) { const ph = (t * 1.2 + hash(k * 4.4)) % 1; ctx.fillStyle = rgba(BL1, 1 - ph); ctx.beginPath(); ctx.arc(h[0] + (hash(k) - 0.5) * r, h[1] + r + 90 * ph * ph, 1.6, 0, 6.283); ctx.fill(); }
  ctx.restore();
}
function drawHandBlood(R, t, k) {
  if (k <= 0.05) return;
  for (let j = 0; j < 2; j++) for (let n = 0; n < 2; n++) { const ph = (t * (0.9 + 0.3 * n) + hash(j * 3 + n)) % 1; ctx.fillStyle = rgba(BL1, k * (1 - ph)); ctx.beginPath(); ctx.arc(R.hand[j][0] + 2 * n, R.hand[j][1] + 4 + 120 * ph * ph, 1.5, 0, 6.283); ctx.fill(); }
}
function drawStone(x, y, r, rot, seed, a = 1) {
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot);
  const g = ctx.createLinearGradient(-r, -r, r, r); g.addColorStop(0, '#5E5B57'); g.addColorStop(1, '#1A1918');
  ctx.fillStyle = g; stonePoly(r, seed); ctx.fill(); ctx.strokeStyle = 'rgba(0,0,0,0.75)'; ctx.lineWidth = 1.4; ctx.stroke();
  ctx.fillStyle = 'rgba(200,230,255,0.22)'; ctx.fillRect(-r * 0.4, -r * 0.55, r * 0.5, 1.5); ctx.restore();
}
function crimsonText(s, x, y, size, a = 1) {
  ctx.save(); ctx.globalAlpha = a; ctx.font = `${Math.round(size * 1.18)}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.strokeStyle = 'rgba(0,0,0,0.95)'; ctx.lineWidth = size * 0.28; ctx.strokeText(s, x, y); glow('#FF1030', size * 0.6, 1); ctx.fillStyle = '#FF2A3D'; ctx.fillText(s, x, y); noGlow();
  ctx.fillStyle = 'rgba(255,220,220,0.5)'; ctx.fillText(s, x, y - size * 0.04); ctx.restore();
}
function sparks(x, y, t0, t, col, n = 12, seed = 0) {
  const u = t - t0; if (u < 0 || u > 0.45) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (let k = 0; k < n; k++) { const an = hash(k * 3.3 + seed) * 6.283, sp = 120 + 220 * hash(k * 1.9 + seed), px = x + Math.cos(an) * sp * u, py = y + Math.sin(an) * sp * u + 300 * u * u;
    ctx.strokeStyle = rgba(hash(k + seed) > 0.5 ? '#FFE08A' : col, 1 - u / 0.45); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - Math.cos(an) * 8, py - Math.sin(an) * 8 - 6 * u); ctx.stroke(); }
  ctx.restore();
}
function splash(x, y, t0, t, n = 22, big = 1) {
  const u = t - t0; if (u < 0 || u > 1.1) return;
  for (let k = 0; k < n; k++) { const an = -Math.PI / 2 + (hash(k * 2.7) - 0.5) * 2.2, sp = (160 + 300 * hash(k * 5.1)) * big, px = x + Math.cos(an) * sp * u, py = y + Math.sin(an) * sp * u + 700 * u * u;
    ctx.fillStyle = `rgba(${k % 3 ? '210,240,255' : '120,230,255'},${0.85 * (1 - u / 1.1)})`; ctx.beginPath(); ctx.arc(px, py, (1.5 + 2.5 * hash(k)) * Math.sqrt(big), 0, 6.283); ctx.fill(); }
  ctx.strokeStyle = `rgba(220,245,255,${0.7 * (1 - u / 1.1)})`; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(x, y, (20 + 90 * u) * big, (20 + 90 * u) * big * 0.25, 0, 0, 6.283); ctx.stroke();
  if (big > 1) { const h = 220 * big * Math.sin(Math.PI * Math.min(1, u / 0.8)); const g = ctx.createLinearGradient(0, y - h, 0, y); g.addColorStop(0, 'rgba(230,250,255,0)'); g.addColorStop(1, `rgba(200,240,255,${0.7 * (1 - u / 1.1)})`); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - 30 * big, y); ctx.quadraticCurveTo(x, y - h * 1.2, x + 30 * big, y); ctx.closePath(); ctx.fill(); }
}
function drawDebris(i, t) {
  if (i === 0 && t > G_DEAD - 0.45) { const R0 = laneState(0, G_DEAD + 0.3).R, tx = R0.sc[0] + 6, ty = R0.sc[1] + 4, u = t - (G_DEAD - 0.45), y = Math.min(ty, ty - 560 + 0.5 * 5600 * u * u);
    if (t > G_DEAD + 0.1) { const a = ramp(t, G_DEAD + 0.1, G_DEAD + 2.5); ctx.fillStyle = rgba(BL2, 0.9); ctx.beginPath(); ctx.ellipse(tx - 6, ledgeY(EL) - 3, 10 + 46 * a, 3 + 4 * a, 0, 0, 6.283); ctx.fill(); }
    drawStone(tx, y, 30, 0.4 + (y < ty ? u * 3 : 0), 77.7); crimsonText('PRIDE', tx, y + 2, 15); } // the chunk of the overhang his own punch broke loose
  for (const [th, side, r] of DEBRIS[i]) { const dt = th - t; if (dt > 1.4 || dt < -1.6) continue; const S1 = laneState(i, th).R, tx = S1.sh[side > 0 ? 1 : 0][0] + side * 36, ty = S1.sh[0][1];
    const x = dt > 0 ? tx - side * 20 * dt : tx + side * 6 * dt, y = dt > 0 ? ty - 700 * dt - 700 * dt * dt : ty - 700 * dt + 1300 * dt * dt; drawStone(x, y, r, t * 5 * side, th * 7.3); }
  for (let k = 0; k < 4; k++) { if (RAINK(t) < 0.3) break; const per = 2.6 + hash(k * 3 + i) * 2, ph = ((t + hash(k * 7 + i) * per) % per) / per, x = (hash(k * 5.1 + i * 2) - 0.5) * 150, py = laneState(i, t).R.pel[1]; drawStone(x, py - 520 + ph * 1100, 3 + 3 * hash(k), t * 4 + k, k * 9.1, 0.8); }
  if (i === 2 && t > N_KICK + 0.3 && t < 21.6) for (let k = 0; k < 4; k++) { const u = t - N_KICK - 0.3 - 0.12 * k, R0 = laneState(2, N_KICK + 0.5).R; if (u < 0) continue; // ENVY's kicked boulders crash across the divider
    drawStone(-PW + 140 * u + 10 * k, R0.head[1] - 60 + 30 * k + 900 * u * u, 9 + 4 * hash(k), u * 8, k * 4.4 + 2); }
  if (i === 0 && t > G_PUNCH && t < 22.6) for (let k = 0; k < 16; k++) { const u = t - G_PUNCH - 0.1 * hash(k * 2.2); if (u < 0) continue;
    const x = (hash(k * 4.4) - 0.5) * 170, y = Math.min(mY(79) - 160 + 160 * u + 700 * u * u * (0.6 + 0.4 * hash(k)), ledgeY(EL) - 10 - 40 * hash(k * 2.9)); drawStone(x, y, 6 + 9 * hash(k * 1.7), u * 5 * (hash(k) - 0.5), k * 3.3); }
}
function drawCrown(R, t) {
  const h = R.head, r = R.C.R * R.s, crook = sine(ramp(t, G_SLIDE, G_LAND)), wob = win(t, G_CROWN, G_SLIP, 0.15) * 0.25 * Math.sin(t * 9);
  ctx.save(); ctx.translate(h[0] + 5 * crook, h[1] - r * 0.95 + 2 * crook); ctx.rotate(0.55 * crook + wob + (R.P.rot || 0));
  const w = r * 1.2, hh = r * 0.9; ctx.beginPath(); ctx.moveTo(-w, 0); ctx.lineTo(-w, -hh * 0.55); ctx.lineTo(-w * 0.55, -hh * 0.2); ctx.lineTo(0, -hh); ctx.lineTo(w * 0.55, -hh * 0.2); ctx.lineTo(w, -hh * 0.55); ctx.lineTo(w, 0); ctx.closePath();
  ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 3; ctx.stroke(); glow(EGOC, 10, 0.8); ctx.fillStyle = '#FFD700'; ctx.fill(); noGlow(); ctx.strokeStyle = '#7A5A00'; ctx.lineWidth = 1.2; ctx.stroke();
  ctx.fillStyle = '#FF2424'; for (const x of [-w, 0, w]) { ctx.beginPath(); ctx.arc(x, x === 0 ? -hh : -hh * 0.55, 1.8, 0, 6.283); ctx.fill(); }
  if (win(t, G_CROWN, G_SLIP, 0.1) > 0.5) { ctx.globalCompositeOperation = 'lighter'; const sp = (t * 3) % 1; ctx.fillStyle = `rgba(255,255,220,${1 - sp})`; ctx.beginPath(); ctx.arc(w * (sp * 2 - 1), -hh * 0.4, 2.5 * (1 - sp) + 0.5, 0, 6.283); ctx.fill(); }
  ctx.restore();
}
function headTop(cam, t, i = 2) { const R = laneState(i, t).R, r = R.C.R * R.s; return camXY(cam, R.head[0], R.head[1] - r); }
function drawPhraseStones(i, cam, v, t) {
  ROCKS.forEach(([l, th, ph], h) => { if (l !== i) return; const PHRASE = { [h]: ph };
    const t0 = th - DROP, z = cam.z, rr = 20 * Math.sqrt(z / 1.5), fs = Math.round(19 * Math.sqrt(z / 1.5));
    if (t >= t0 && t < th) { const u = (t - t0) / DROP, [hx, hy] = headTop(cam, th, i), y = lerp(v.y + 15, hy - rr * 0.8, u * u);
      for (let g = 4; g >= 1; g--) { const ug = Math.max(0, u - g * 0.045), yg = lerp(v.y + 15, hy - rr * 0.8, ug * ug); drawStone(hx, yg, rr, h * 1.3, h * 9.7 + 1, 0.12 * (5 - g)); crimsonText(PHRASE[h], hx, yg + rr + fs * 0.7, fs, 0.1 * (5 - g)); }
      drawStone(hx, y, rr, h * 1.3, h * 9.7 + 1); crimsonText(PHRASE[h], hx, y + rr + fs * 0.7, fs); }
    const u = t - th; if (u < 0 || u > 1.4) return;
    const [hx, hy] = headTop(cam, Math.min(t, th + 0.05), i), letters = PHRASE[h].replace(/ /g, '').split('');
    for (let k = 0; k < 13; k++) { const an = -Math.PI / 2 + (hash(k * 3.9 + h) - 0.5) * 3.4, sp = (180 + 260 * hash(k * 1.7 + h)) * Math.sqrt(z / 1.5), px = hx + Math.cos(an) * sp * u, py = hy + Math.sin(an) * sp * u + 900 * u * u, a = 1 - ramp(u, 0.7, 1.4);
      if (k < letters.length) { ctx.save(); ctx.translate(px, py); ctx.rotate(u * (hash(k) - 0.5) * 14); crimsonText(letters[k], 0, 0, fs + 2, a); ctx.restore(); } else drawStone(px, py, rr * (0.25 + 0.2 * hash(k)), u * 9 * (hash(k) - 0.5), k + h * 3, a); }
    for (let k = 0; k < 24; k++) { const an = (hash(k * 2.3 + h * 5) - 0.5) * 6.283, sp = (90 + 260 * hash(k * 4.1 + h)) * Math.sqrt(z / 1.5), uu = Math.min(u, 0.35 + 0.3 * hash(k)), px = hx + Math.cos(an) * sp * uu, py = hy + Math.sin(an) * sp * uu * 0.8 + 500 * uu * uu, a = 1 - ramp(u, 0.6, 1.2);
      ctx.fillStyle = rgba(k % 2 ? BL1 : BL2, a); ctx.beginPath(); ctx.ellipse(px, py, 2.2 + 2 * hash(k), 1.6 + 1.4 * hash(k), an, 0, 6.283); ctx.fill(); }
    ctx.save(); ctx.globalCompositeOperation = 'screen';
    if (u < 0.22) { const k = Math.min(1, u / 0.14), R = 4 + 146 * eout(k), a = 1 - ramp(u, 0.1, 0.22), g = ctx.createRadialGradient(hx, hy, 0, hx, hy, R);
      g.addColorStop(0, `rgba(255,255,255,${a})`); g.addColorStop(0.35, `rgba(255,120,130,${0.75 * a})`); g.addColorStop(1, 'rgba(230,0,38,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(hx, hy, R, 0, 6.283); ctx.fill(); }
    for (let q = 0; q < 3; q++) { const uq = (u - q * 0.045) / 0.32; if (uq < 0 || uq > 1) continue; const R = 12 + 248 * eout(uq), w = (9 - 2.5 * q) * (1 - uq) + 0.8, a = (1 - uq) * (1 - 0.2 * q);
      for (const [dx, cc] of [[-2.5, `rgba(255,40,60,${0.55 * a})`], [2.5, `rgba(0,230,255,${0.5 * a})`], [0, `rgba(255,255,255,${0.85 * a})`]]) { ctx.strokeStyle = cc; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(hx + dx, hy, R, 0, 6.283); ctx.stroke(); } }
    ctx.restore();
  });
}
const BOFF = document.createElement('canvas'), BCTX = BOFF.getContext('2d');
function bloodText(lines, bx, by, lh, fs, bp, t, seed) { // text that fills with blood from the top and drips cleanly from the letters' lower edges
  const pad = 12, w = Math.ceil(Math.max(...lines.map((l) => ctx.measureText(l).width)) + pad * 2), hh = Math.ceil(lines.length * lh + pad * 2 + 140);
  if (BOFF.width < w || BOFF.height < hh) { BOFF.width = Math.max(BOFF.width, w); BOFF.height = Math.max(BOFF.height, hh); }
  const b = BCTX; b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, BOFF.width, BOFF.height);
  b.font = ctx.font; b.letterSpacing = ctx.letterSpacing; b.textBaseline = 'middle'; b.textAlign = 'left'; b.globalCompositeOperation = 'source-over';
  b.fillStyle = '#FFFFFF'; lines.forEach((ln, j) => b.fillText(ln, pad, pad + lh * (j + 0.5)));
  const th = lines.length * lh, mask = b.getImageData(0, 0, w, Math.ceil(th + pad * 2)).data;
  b.globalCompositeOperation = 'source-atop';
  const front = (x) => pad + (th + 6) * bp + 5 * Math.sin(x * 0.09 + seed) + 3 * Math.sin(x * 0.23 + seed * 2);
  const g = b.createLinearGradient(0, pad, 0, pad + th); g.addColorStop(0, '#6E0000'); g.addColorStop(0.5, '#B3001B'); g.addColorStop(1, '#E60026');
  b.fillStyle = g; b.beginPath(); b.moveTo(0, 0); for (let x = 0; x <= w; x += 4) b.lineTo(x, front(x)); b.lineTo(w, 0); b.closePath(); b.fill();
  b.strokeStyle = 'rgba(255,120,120,0.55)'; b.lineWidth = 1.5; b.beginPath(); for (let x = 0; x <= w; x += 4) b.lineTo(x, front(x) - 1.5); b.stroke(); // wet leading edge
  b.globalCompositeOperation = 'source-over';
  const dp = sat((bp - 0.35) / 0.65); // drips start once the blood reaches the letters' bottoms
  if (dp > 0) for (let k = 0; k < 9; k++) {
    const x = Math.round(pad + (w - 2 * pad) * (0.06 + 0.88 * hash(seed + k * 3.7))); let yb = -1;
    for (let y = Math.ceil(th + pad * 2) - 1; y > pad; y--) if (mask[(y * w + x) * 4 + 3] > 200) { yb = y; break; }
    if (yb < 0) continue; const L = (18 + 70 * hash(seed + k * 1.9)) * eout(sat(dp * 1.4 - 0.4 * hash(k + seed))), r = 2.4 + 1.6 * hash(seed + k * 5.3); if (L < 1) continue;
    const dg = b.createLinearGradient(0, yb, 0, yb + L); dg.addColorStop(0, '#B3001B'); dg.addColorStop(1, '#7A0010'); b.fillStyle = dg;
    b.beginPath(); b.moveTo(x - r * 1.5, yb - 2); b.quadraticCurveTo(x - r * 0.7, yb + L * 0.4, x - r * 0.55, yb + L); b.arc(x, yb + L, r, Math.PI, 0, true); b.quadraticCurveTo(x + r * 0.7, yb + L * 0.4, x + r * 1.5, yb - 2); b.closePath(); b.fill();
    b.fillStyle = 'rgba(255,170,170,0.6)'; b.beginPath(); b.ellipse(x - r * 0.35, yb + L - r * 0.2, r * 0.3, r * 0.45, 0, 0, 6.283); b.fill(); }
  ctx.drawImage(BOFF, 0, 0, w, hh, bx - pad, by - pad, w, hh);
}
let GZC = [-1, 1];
const gzoom = (t) => { if (GZC[0] !== t) GZC = [t, SC.GCAM(t)[0]]; return GZC[1]; };
function callout(cam, R, s, t, a, b, col, side, bs) { // pill badge: snap in, glitch out; death lines bleed
  const v = cam.v; if (v.w < 120) return;
  const gz = cam.fs > 0.5 ? 1 : gzoom(t), u = 1 / gz, [hx, hy] = camXY(cam, R.head[0], R.head[1]), lines = s.split('\n'), fs = 30 * u, padX = 10 * u, padY = 7 * u, maxW = Math.min(205 * u, v.w - 16 * u);
  const age = t - a, left = b - t, kin = eout(sat(age / 0.14)), gout = bs === undefined ? sat(1 - left / 0.2) : 0, sc = 1 + 0.35 * (1 - kin) - 0.04 * Math.sin(Math.PI * sat(age / 0.22));
  ctx.save(); ctx.font = `${fs}px Anton`; ctx.letterSpacing = '1px'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const tw = Math.min(maxW - 2 * padX, Math.max(...lines.map((l) => ctx.measureText(l).width))), lh = fs * 1.05, bh = lines.length * lh, bw = tw + 2 * padX, bhh = bh + 2 * padY;
  const lc = v.x + v.w / 2, x0 = clamp(hx + side * 20 * u - (side < 0 ? bw : 0), Math.max(v.x + 6 * u, lc - 95 * u * (v.w > 260 ? 2 : 1)), Math.min(v.x + v.w - 6 * u, lc + 95 * u * (v.w > 260 ? 2 : 1)) - bw);
  const y0 = clamp(hy - 46 * u - bhh, v.y + 8 * u, v.y + v.h - bhh - 8 * u), bx = x0 + padX, by = y0 + padY;
  ctx.globalAlpha = sat(age / 0.06) * (1 - sat((gout - 0.6) / 0.4)) * (bs === undefined ? 1 : sat(left / 0.3));
  const ax = clamp(hx, x0 + 10 * u, x0 + bw - 10 * u); ctx.strokeStyle = rgba(col, 0.9); ctx.lineWidth = 2 * u; ctx.beginPath(); ctx.moveTo(hx, hy - 14 * u); ctx.lineTo(ax, y0 + bhh); ctx.stroke();
  const cx = x0 + bw / 2, cy = y0 + bhh / 2; ctx.translate(cx, cy); ctx.scale(sc, sc); ctx.translate(-cx, -cy);
  ctx.fillStyle = 'rgba(8,10,14,0.88)'; ctx.beginPath(); ctx.roundRect(x0, y0, bw, bhh, 9 * u); ctx.fill(); ctx.strokeStyle = rgba(col, 1); ctx.lineWidth = 2 * u; glow(col, 8, 0.6); ctx.stroke(); noGlow();
  const body = (ox, fill) => { ctx.textAlign = 'left'; lines.forEach((ln, j) => { const y = by + lh * (j + 0.5); ctx.fillStyle = fill; ctx.fillText(ln, bx + ox, y, tw); }); };
  if (gout > 0) { const dx = (3 + 16 * gout) * u, f = Math.floor(t * 60);
    for (let q = 0; q < 6; q++) { const yq = y0 + bhh * q / 6, sh = (hash(f * 1.7 + q) - 0.5) * 40 * gout * u; ctx.save(); ctx.beginPath(); ctx.rect(x0 - 60 * u, yq, bw + 120 * u, bhh / 6); ctx.clip(); ctx.translate(sh, 0);
      ctx.globalCompositeOperation = 'lighter'; body(-dx, 'rgba(255,0,40,0.8)'); body(dx, 'rgba(0,230,255,0.8)'); ctx.globalCompositeOperation = 'source-over'; body(0, '#FFFFFF'); ctx.restore(); }
  } else { body(0, '#FFFFFF'); if (bs !== undefined && t > bs) bloodText(lines, bx, by, lh, fs, sat((t - bs) / 0.9), t, s.length * 1.3); }
  ctx.restore();
}
function drawRain28(v, t, a) { // torrential rain slanted 28 degrees
  if (a <= 0.01) return;
  const dx = Math.sin(28 * Math.PI / 180), dy = Math.cos(28 * Math.PI / 180);
  ctx.save(); ctx.strokeStyle = `rgba(190,215,235,${0.32 * a})`; ctx.lineWidth = 1.3; ctx.beginPath();
  const n = Math.round(90 * a * v.w / 232);
  for (let k = 0; k < n; k++) { const sp = 1500 + 700 * hash(k * 1.3), L = 26 + 30 * hash(k * 2.1), ph = (hash(k * 5.7) * (v.h + 200) + t * sp) % (v.h + 200), x = v.x + hash(k * 3.9) * (v.w + 300) - 150 - dx * ph * 0.5, y = v.y - 100 + ph;
    ctx.moveTo(x, y); ctx.lineTo(x - dx * L, y - dy * L); }
  ctx.stroke(); ctx.restore();
}
function drawBolt(v, t) { // jagged lightning in the storm sky behind the shaft
  for (const th of THUNDER) { const u = t - th; if (u < 0 || u > 0.22 || th === 0) continue; const a = (1 - u / 0.22) * (0.6 + 0.4 * Math.sin(u * 90));
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(220,235,255,${a})`; ctx.lineWidth = 2.2; glow('#BFE0FF', 16, a); ctx.beginPath();
    let x = v.x + v.w * (0.2 + 0.6 * hash(th)), y = v.y + 80; ctx.moveTo(x, y); for (let k = 0; k < 9; k++) { x += (hash(th * 7 + k) - 0.5) * 50; y += 40 + 30 * hash(th + k * 3); ctx.lineTo(x, y); } ctx.stroke(); noGlow(); ctx.restore(); }
}

// ------------------------------------------------------------------ eliminations: a dead climber's column collapses and the others widen
const OUTT = [G_DEAD + 1.3, N_DEAD + 1.2, D_GONE + 0.2, 999], AVAIL = 1080 - 2 * COLX;
const alive = (k, t) => Math.max(1 - sine(ramp(t, OUTT[k], OUTT[k] + 0.6)), sine(ramp(t, T_HEAD, T_HEAD + 0.5))); // all four return for the final comparison
function colRects(i, t) {
  const a = [0, 1, 2, 3].map((k) => alive(k, t)), n = a.reduce((s2, x) => s2 + x, 0), wFull = (AVAIL - COLG * (n - 1)) / n;
  let x = COLX; for (let k = 0; k < i; k++) x += a[k] * (wFull + COLG);
  return { x, y: COLY, w: Math.max(0.01, a[i] * wFull), h: COLH, r: 12, a: a[i] < 0.02 ? 0 : Math.min(1, a[i] * 1.6), ah: COLH };
}
const colZoom = (t) => { const n = [0, 1, 2, 3].reduce((s2, k) => s2 + alive(k, t), 0), wFull = (AVAIL - COLG * (n - 1)) / n; return 1.5 * Math.pow(wFull / COLW, 0.5); };

// ------------------------------------------------------------------ global spring camera (overview <-> close-ups)
function overviewXY(i, t, wx, wy) { const c = SC.cam(i, t), r = SC.RECTS(i, t), ay = r.y + r.h / 2 + (c[3] - 0.5) * r.ah; return [r.x + r.w / 2 + (wx - c[1]) * c[0], ay + (wy - c[2]) * c[0]]; }
function gcam(t) {
  let z = 1, fx = W / 2, fy = 955, best = 0;
  let roll = 0;
  for (const [i, a, b, zc, rl] of CUS) { const k = Math.min(eio(sat((t - a) / 0.6)), eio(sat((b - t) / 0.6))); if (k <= best) continue; best = k; roll = (rl || 0) * k; const R = laneState(i, t).R, p = overviewXY(i, t, R.head[0], (R.head[1] + R.pel[1]) / 2);
    z = lerp(1, zc, k); fx = lerp(W / 2, p[0], k); fy = lerp(955, p[1], k); }
  // keep the zoomed view inside the lane block
  const hw = W / 2 / z, hh = 780 / z; fx = clamp(fx, COLX - 20 + hw, W - COLX + 20 - hw); fy = clamp(fy, COLY - 60 + hh, COLY + COLH + 60 - hh);
  const B = 60 / 132; if (t > O_RUSH && t < O_OUT) z *= 1 + 0.015 * Math.exp(-(((t - 25) % B + B) % B) / 0.09); // pulse on every kick
  return [z, fx, fy, 960, roll];
}

// ------------------------------------------------------------------ impacts
const IMPACTS = [
  [0.0, 1.0, '#FFFFFF', 'thunder', null, { ring: false }], [3.0, 1.0, '#FFFFFF', 'thunder', null, { ring: false }],
  ...ROCKS.map(([l, th]) => [th, l === 2 ? 0.5 : 0.35, BL1, 'head', [l], { shake: 0, ring: false, silent: true }]),
  [G_SLIP, 0.45, EGOC, 'spark', [0], { ring: false }], [O_SNAP, 0.55, OBSC, 'spark', [3], { ring: false }], [N_CATCH, 0.45, ENV, 'spark', [1], { ring: false }],
  [O_SLAM + 0.15, 0.6, OBSC, 'slam', [3], { ring: false }], [N_KICK + 0.35, 0.4, ENV, 'rock', [1, 2], { ring: false, hit: 0 }], [G_PUNCH, 0.7, EGOC, 'punch', [0], { ring: false }],
  [G_LAND, 0.8, EGOC, 'crush', [0], { ring: false }], [N_LAND, 0.75, ENV, 'slam', [1], { ring: false }],
  [D_SPLASH, 1.0, '#BFE8FF', 'mud', [2], { ring: false }], [D_WAKE, 0.8, ICE, 'slam', [2], { ring: false, silent: true }], [D_SURF, 0.6, '#BFE8FF', 'mud', [2], { ring: false, hit: 0 }],
  [O_RUSH, 0.8, OBSC, 'crush', [3], { ring: false }], [O_OUT, 1.0, '#FFC34A', 'finish', [3], { ring: false }], [D_OUT, 1.0, '#FFC34A', 'finish', [2], { ring: false }],
];

for (let k = IMPACTS.length - 1; k >= 0; k--) if (IMPACTS[k][0] > 37) IMPACTS.splice(k, 1); // drop the cancelled rebirth beats
// ------------------------------------------------------------------ scene
const SC = {
  NAME: 'video_4lanes_sunrise_epic', DUR: 36.0, GRAIN: true, NLANES: 4, NORING: true,
  END_T: 9999, END: [], END_DIM: 0, SAFE: [180, 1740],
  IMPACTS, GCAM: gcam,
  LAYOUT: { x: COLX, y: COLY, w: COLW, h: COLH, gap: COLG, r: 12, hud: true, col: true, outer: true },
  RECTS: colRects,
  LANES: [{ name: 'EGO', color: EGOC }, { name: 'ENVY', color: ENV }, { name: 'DISCIPLINE', color: ICE }, { name: 'OBSESSION', color: OBSC }],
  FS_WIN: [[2, D_FALL, D_GONE]], FS_TR: 0.38, hudAlpha: () => 0, WCLIP: [410, 1110], // the scoreboard lives in fixed screen space
  progress(i, t) {
    const m = clamp(metres(i, t), 0, TOPM);
    return { label: Math.floor(m + 1e-6) + 'M', frac: m / TOPM, fail: i === 2 ? sine(ramp(t, D_GONE, D_GONE + 0.6)) : i === 1 ? sine(ramp(t, N_DEAD + 0.2, N_DEAD + 0.8)) : i === 0 ? sine(ramp(t, G_DEAD + 0.25, G_DEAD + 0.85)) : 0, tag: ['CRUSHED', 'DROWNED', 'KILLED', ''][i], name: i === 3 && t > O_POSS ? 'POSSESSED' : null,
      flash: (i === 3 && t >= O_OUT ? Math.exp(-(t - O_OUT) * 2) : 0) + (i === 2 && t >= D_OUT ? Math.exp(-(t - D_OUT) * 2) : 0) };
  },
  cam(i, t) {
    const py = (mY(metres(i, t, 1)) + mY(metres(i, t - 0.07, 1)) + mY(metres(i, t - 0.14, 1))) / 3;
    let kick = 0; for (const [l, th] of ROCKS) if (l === i && t >= th && t < th + 0.3) kick = Math.max(kick, 14 * Math.exp(-(t - th) / 0.07));
    const top = i === 3 ? sine(ramp(t, O_TOP - 0.3, O_OUT + 0.6)) : i === 2 ? sine(ramp(t, D_TOP - 0.3, D_OUT + 0.6)) : 0;
    return [colZoom(t) * (1 - 0.12 * top), 0, lerp(py - 20, RIM_G - 70, top) - kick / 1.5, 0.6];
  },
  fcam(i, t) { // full-screen DISCIPLINE: the hook, then the camera falls with him and dives under the water
    const R = laneState(2, t).R;
    if (t < 3) return [2.6, 0, R.sc[1] + 10, 0.66];
    if (t < D_SPLASH) return [1.7, R.pel[0] * 0.4, R.pel[1], 0.5];
    return [1.7, 0, Math.max(R.pel[1], WYt(t) - 60) + 30 * ramp(t, D_SPLASH, D_SPLASH + 0.6), 0.5];
  },
  ZPUNCH: (age) => 0.05 * Math.sin(Math.PI * clamp(age / 0.2, 0, 1)),
  shake(i, t) { return 1.2 * RAINK(t) + (i === 3 && t > O_RUSH ? 1.5 * (1 - ramp(t, O_TOP, O_OUT)) : 0); },
  flash(i, t) {
    let a = 0; for (const th of THUNDER) if (th > 1) a = Math.max(a, 0.16 * win(t, th, th + 0.1, 0.02) + 0.07 * win(t, th + 0.18, th + 0.26, 0.02));
    for (const [ti, int, , type, mask] of IMPACTS) if (mask && mask.includes(i) && type !== 'head' && type !== 'thunder') a = Math.max(a, 0.2 * int * win(t, ti, ti + 0.09, 0.015));
    const sunrise = (i === 3 && t > O_OUT) || (i === 2 && t > D_OUT);
    return [sunrise ? '#FFD27A' : '#E6F0FF', a];
  },
  border(i, t) { if ((i === 3 && t > O_OUT) || (i === 2 && t > D_OUT)) return rgba('#FFC34A', 0.95); return null; },
  dim(i, t) { return i === 0 ? 0.45 * ramp(t, G_DEAD + 0.5, G_DEAD + 1.5) : i === 1 ? 0.45 * ramp(t, N_DEAD + 0.5, N_DEAD + 1.5) : i === 2 ? 0.5 * ramp(t, D_GONE, D_GONE + 1) : 0; },
  drawWorld(i, t, cam, v) {
    const vis = visRect(cam, v), St = laneState(i, t);
    drawShaft(i, t, cam, v, vis);
    if (i === 3 && St.rage > 0.02) { drawRage(St.R, t, St.rage, 0.3, t > O_POSS ? 0.8 : 0.3);
      if (t > O_POSS) { ctx.save(); const g = ctx.createRadialGradient(St.R.sc[0], St.R.sc[1], 10, St.R.sc[0], St.R.sc[1], 130); g.addColorStop(0, 'rgba(20,0,4,0.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(St.R.sc[0] - 140, St.R.sc[1] - 140, 280, 280); ctx.restore(); } }
    drawPicto(i, St, t);
    drawStains(St.R, St.mud, St.blood, t, i);
    drawHandBlood(St.R, t, i === 3 ? St.blood : i === 2 ? 0.3 * bloodStage(t) / 4 : i === 0 && t > G_PUNCH ? 0.5 : 0);
    if (i === 3) { const OH = [7.8, O_SNAP, 14.0, O_SLAM, 27.0]; drawHeadBlood(St.R, t, OH.filter((th) => t >= th).length, OH); }
    if (i === 3 && t > O_POSS) for (let k = 0; k < 14; k++) { const R = St.R, src = [R.head, R.hand[0], R.hand[1], R.sc][k % 4], ph = (t * (1.6 + 0.5 * hash(k)) + hash(k * 3.3)) % 1, sg = hash(k * 7.1) > 0.5 ? 1 : -1; // blood flicks off him as he tears upward
      ctx.fillStyle = rgba(k % 3 ? BL1 : BL2, 1 - ph); ctx.beginPath(); ctx.ellipse(src[0] + sg * 70 * ph, src[1] + 40 * ph + 260 * ph * ph, 2.2, 3.4, sg * 0.6, 0, 6.283); ctx.fill(); }
    if (i === 2) { drawHeadBlood(St.R, t, bloodStage(t)); drawDrips(St.R, t, St.wet, '#BFEFFF'); }
    if (i === 0) drawCrown(St.R, t);
    if (!((i === 2 && t > HL) || (i === 1 && t > N_LAND) || (i === 0 && t > G_DEAD))) drawSweat(St.R, t, St.sweat * (0.4 + 0.6 * RAINK(t)), i * 7);
    drawTears(St.R, t, St.tears, i * 5);
    drawDebris(i, t);
    if (i === 0) sparks(St.R.hand[1][0] + 8, St.R.hand[1][1] - 6, G_PUNCH, t, EGOC, 18, 5);
    if (i === 3) { sparks(-HX - 6, mY(42) - REACHL[3] - 30, O_SNAP, t, OBSC, 18, 2); sparks(St.R.sc[0], St.R.sc[1], O_SLAM + 0.15, t, OBSC, 14, 4); }
    if (i === 1) sparks(St.R.hand[1][0], St.R.hand[1][1], N_CATCH, t, ENV, 12, 6);
    drawWater(i, t, vis, St);
    if ((i === 1 && t > N_LAND) || (i === 2 && t > D_SPLASH) || (i === 0 && St.R.pel[1] > WYt(t))) { ctx.save(); ctx.globalAlpha = 0.8; drawPicto(i, St, t); ctx.restore(); } // keep the underwater struggle readable
    if (i === 2) { splash(0, WYt(D_SPLASH), D_SPLASH, t, 60, 1.8);
      if (t > D_FALL && t < D_SPLASH) for (let k = 0; k < 12; k++) { const R = St.R, ph = (S2(t) * 3 + hash(k)) % 1; ctx.fillStyle = rgba(k % 2 ? BL1 : BL2, 1 - ph); ctx.beginPath(); ctx.ellipse(R.head[0] + (hash(k * 3) - 0.5) * 20, R.head[1] - 80 * ph, 1.8, 4 + 6 * ph, 0, 0, 6.283); ctx.fill(); } }
    if (i === 1) splash(0, WYt(N_LAND), N_LAND, t, 40, 1.3);
    for (const [ti, , , , mk] of IMPACTS) if (mk && mk.includes(i) && (ti === O_OUT || ti === D_OUT) && t > ti && t < ti + 0.9) { const u = (t - ti) / 0.9; ctx.save(); ctx.strokeStyle = rgba('#FFC34A', 1 - u); ctx.lineWidth = 6 * (1 - u) + 1; glow('#FFC34A', 20, 0.9); ctx.beginPath(); ctx.ellipse(0, RIM_G, 30 + 260 * eout(u), (30 + 260 * eout(u)) * 0.35, 0, 0, 6.283); ctx.stroke(); noGlow(); ctx.restore(); }
    drawMotes(vis, t, DAWN(t) > 0.3 ? '#FFC56A' : LCOL[i], 0.6 + 0.9 * DAWN(t), i * 5 + 1);
  },
  drawScreen(i, t, cam, v) {
    const slow = i === 2 ? S2(t) : t;
    drawBolt(v, t);
    drawRain28(v, slow, RAINK(t)); drawRain28(v, slow * 1.21 + 3, 0.5 * RAINK(t));
    { const dw = DAWN(t); if (dw > 0.01) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; // diagonal volumetric sunbeams from the upper shaft
      const vis = visRect(cam, v), up = sat((mOf(vis.y0) - 50) / 40), a = dw * up;
      if (a > 0.01) for (let k = 0; k < 4; k++) { const x0 = v.x + v.w * (0.15 + 0.25 * k) + 8 * Math.sin(t * 0.6 + k), w = v.w * (0.12 + 0.06 * hash(k)), dx = v.w * 0.45, g = ctx.createLinearGradient(x0, v.y, x0 - dx, v.y + v.h);
        g.addColorStop(0, `rgba(255,225,170,${0.24 * a})`); g.addColorStop(0.7, `rgba(255,190,120,${0.07 * a})`); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g;
        ctx.beginPath(); ctx.moveTo(x0, v.y); ctx.lineTo(x0 + w, v.y); ctx.lineTo(x0 + w - dx, v.y + v.h); ctx.lineTo(x0 - dx - w * 0.5, v.y + v.h); ctx.closePath(); ctx.fill(); }
      ctx.restore(); } }
    drawPhraseStones(i, cam, v, t);
    if (i === 3 && t > O_RUSH && t < O_TOP + 0.2) { const sp = win(t, O_RUSH, O_TOP + 0.2, 0.25); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; // red speed lines on the final rush
      for (let k = 0; k < 26; k++) { const x = v.x + v.w * hash(k * 3.7 + 1), y = v.y + ((hash(k * 1.3) * v.h + t * 1900 * (0.6 + 0.4 * hash(k))) % v.h), l = (60 + 160 * hash(k * 5.1)) * sp;
        ctx.strokeStyle = `rgba(255,${k % 3 ? 60 : 200},${k % 3 ? 60 : 160},${0.28 * sp})`; ctx.lineWidth = 1.5 + 2 * hash(k); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y - l); ctx.stroke(); }
      ctx.restore(); }
    if (i === 2) {
      if (t > D_FALL && t < D_SPLASH + 0.05) { const sp = ramp(t, D_FALL, D_FALL + 0.3); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; // speed lines
        for (let k = 0; k < 40; k++) { const x = v.x + v.w * hash(k * 3.7), y = v.y + ((hash(k * 1.3) * v.h - S2(t) * 2600 * (0.6 + 0.4 * hash(k))) % v.h + v.h) % v.h, l = (80 + 220 * hash(k * 5.1)) * sp;
          ctx.strokeStyle = `rgba(225,242,255,${0.3 * sp})`; ctx.lineWidth = 1.5 + 2.5 * hash(k); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + l); ctx.stroke(); }
        ctx.restore(); }
      if (t > D_SPLASH && t < D_GONE + 0.4) { const k = ramp(t, D_SPLASH, D_SPLASH + 0.2) * (1 - ramp(t, D_GONE - 0.1, D_GONE + 0.4)); ctx.fillStyle = `rgba(4,19,28,${0.4 * k})`; ctx.fillRect(v.x, v.y, v.w, v.h); drawTunnel(v, t, 0.6 * k, 1.1); }
    }
    const R = laneState(i, t).R;
    for (const [a, b, s, side, bs] of SAY[i]) if (t > a && t < b) callout(cam, R, s, t, a, b, LCOL[i], side, bs);
    if ((i === 3 && t > O_OUT) || (i === 2 && t > D_OUT)) drawGodRay(v, t, 0.8 * ramp(t, (i === 3 ? O_OUT : D_OUT) - 0.1, (i === 3 ? O_OUT : D_OUT) + 0.7));
  },
  drawTop2(t) {
    { const a = Math.max(0.92 * (1 - ramp(t, 0, 0.16)), 0.92 * (t >= 3.0 ? 1 - ramp(t, 3.0, 3.16) : 0)); if (a > 0.01) { ctx.fillStyle = `rgba(255,255,255,${a})`; ctx.fillRect(0, 0, W, H); } }
    { let a = Math.max(0.6 * win(t, HL - 0.05, D_GONE + 0.3, 0.3), 0.45 * win(t, G_DEAD - 0.1, G_DEAD + 0.9, 0.2), 0.4 * win(t, N_LAND, N_DEAD + 0.6, 0.3), 0.45 * win(t, O_POSS, O_POSS + 1.2, 0.3), 0.45 * win(t, 29.2, 30.5, 0.35), 0.4 * ramp(t, T_HEAD - 0.6, T_HEAD));
      for (const [, th] of ROCKS) if (t >= th && t < th + 0.6) a = Math.max(a, 0.5 * Math.exp(-(t - th) / 0.18));
      if (a > 0.01) { const g = ctx.createRadialGradient(W / 2, 960, 300, W / 2, 960, 1000); g.addColorStop(0, 'rgba(120,0,8,0)'); g.addColorStop(0.6, `rgba(140,0,10,${0.45 * a})`); g.addColorStop(1, `rgba(200,0,20,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 180, W, 1560); } }
    ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, 410); ctx.fillRect(0, 1520, W, H - 1520); // world never leaks over the HUD or the safe zones
    { const DEADH = [79, 76, D_TOPM], DEADT = [G_DEAD + 0.25, N_DEAD + 0.2, HL + 0.1], TAG = ['CRUSHED', 'DROWNED', 'KILLED'];
      for (let i = 0; i < 4; i++) { const r = colRects(i, t); if (r.w < 40) continue; const col = LCOL[i], dead = i < 3 && t > DEADT[i], win3 = i === 3 && t > O_OUT;
        ctx.save(); ctx.globalAlpha = Math.min(1, r.w / 120); ctx.fillStyle = 'rgba(8,10,14,0.92)'; ctx.beginPath(); ctx.roundRect(r.x, 325, r.w, 80, 10); ctx.fill();
        ctx.strokeStyle = rgba(dead ? '#FF2424' : win3 ? '#FFC34A' : col, 0.9); ctx.lineWidth = 2; ctx.stroke();
        ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.font = '19px Anton'; ctx.letterSpacing = '1px'; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(r.x + 14, 344, 4.5, 0, 6.283); ctx.fill();
        ctx.fillText(i === 3 && t > O_POSS ? 'POSSESSED' : LL_NAMES[i], r.x + 24, 345, r.w - 32);
        const val = dead ? DEADH[i] + 'M' : Math.max(0, Math.floor(metres(i, t, 1) + 1e-6)) + 'M'; ctx.font = '32px Anton'; ctx.fillStyle = dead ? '#FF5A5A' : '#FFFFFF'; ctx.fillText(val, r.x + 12, 381);
        const vw = ctx.measureText(val).width;
        if (dead) { const k = sat((t - DEADT[i]) / 0.4); ctx.strokeStyle = '#FF2424'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(r.x + 10, 383); ctx.lineTo(r.x + 10 + (vw + 6) * eout(k), 377); ctx.stroke(); }
        const tag = dead ? '— ' + TAG[i] : win3 ? '— RELENTLESS' : ''; if (tag) { ctx.font = '17px Anton'; ctx.fillStyle = dead ? '#FF2424' : '#FFC34A'; ctx.fillText(tag, r.x + 18 + vw, 383, r.w - vw - 26); }
        ctx.restore(); } }
    const mo = sine(ramp(t, T_HEAD, T_HEAD + 0.45)), y = 220;
    ctx.save(); ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.letterSpacing = '1px';
    const line = (parts, a, sz) => { if (a <= 0.01) return; ctx.save(); ctx.globalAlpha = a; ctx.font = `${Math.round(sz * 1.12)}px Anton`; ctx.translate(W / 2, y);
      const ws = parts.map((p) => ctx.measureText(p[0]).width), tot = ws.reduce((s2, w) => s2 + w, 0), sc = Math.min(1, 1000 / tot); ctx.scale(sc, sc); let x = -tot / 2; ctx.textAlign = 'left';
      parts.forEach(([s2, c], j) => { ctx.strokeStyle = 'rgba(0,0,0,0.92)'; ctx.lineWidth = sz * 0.17; ctx.strokeText(s2, x, 0); glow(c, 14, 0.7); ctx.fillStyle = c; ctx.fillText(s2, x, 0); noGlow(); x += ws[j]; }); ctx.restore(); };
    line([['WHO CLIMBS OUT OF THE ', '#FFFFFF'], ['PIT?', '#FF2424']], 1 - mo, 56);
    line([['WHICH ONE ARE ', '#FFFFFF'], ['YOU?', '#FFD700']], mo, lerp(70, 62, eout(ramp(t, T_HEAD, T_HEAD + 0.4))));
    ctx.letterSpacing = '0px'; ctx.restore();
  },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    const muted = (s) => s >= MUTE[0] && s < MUTE[1];
    impactAudio(add, smp);
    // music bus: dark 132 BPM synth until the splash, silence underwater, uplifting sunrise synth from the rebirth
    const B = 60 / 132, hz = (n) => 440 * Math.pow(2, (n - 69) / 12), PAT = [0, 1, 2, 3, 2, 1, 4, 2];
    const DARK = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], RISE = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]];
    const bar = (s, chs, b, build, bright) => { const ch = chs[Math.floor(b / 8) % 4];
      add(s, 'kick', 0, 0.75 * build); add(s, 'bass', 0, 0.55 * build, { f: hz(ch[0] - 24), dur: B * 0.45 }); add(s + B / 2, 'bass', 0, 0.4 * build, { f: hz(ch[0] - 24), dur: B * 0.35 });
      for (let q = 0; q < 4; q++) { const n = PAT[(b * 4 + q) % 8], note = (n === 3 ? ch[0] + 12 : n === 4 ? ch[1] + 12 : ch[n]) + bright; add(s + q * B / 4, 'arp', (q % 2 ? 0.25 : -0.25), (q ? 0.7 : 0.95) * build, { f: hz(note) }); } };
    for (let b = 0; b * B < 25.0; b++) bar(b * B, DARK, b, 0.6 + 0.3 * ramp(b * B, 1, 8), 0);
    for (let b = 0; 25.0 + b * B < SC.DUR - 0.5; b++) { const s = 25.0 + b * B; bar(s, RISE, b, 0.6 + 0.4 * ramp(s, 27, 31), 12); } // dawn: bittersweet major progression
    // storm: rain and thunder until 22 s
    for (let s = 0; s < 22; s += 1.5) smp(s, 'rain', 0, 0.62 * (1 - sine(ramp(s, 19.5, 22))), { dur: 1.6 });
    for (const th of THUNDER) { smp(th, 'crack', 0, th < 4 ? 0.8 : 0.55, { dur: 1.3 }); smp(th + 0.15, 'rock_rumble', 0, 0.5, { dur: 2.2 }); }
    add(0, 'subbam', 0, 1.0); add(3.0, 'subbam', 0, 1.0);
    // head stones: whistle in, bass BAM 90 -> 26 Hz, crack and grunt
    ROCKS.forEach(([l, th]) => { const gg = l === 2 ? 1 : 0.7; smp(th - DROP, 'whistle_fall', PAN[l], 0.55 * gg, { dur: DROP }); add(th, 'headbam', PAN[l], gg); smp(th, 'rock_crash', PAN[l], 0.55, { dur: 1.0 }); });
    // the fall, the splash, underwater heartbeat only
    add(D_FALL, 'wind', 0, 1.4, { dur: D_SPLASH - D_FALL }); add(D_FALL, 'whoomp', 0, 0.7);
    for (let k = 0; k < 10; k++) add(D_SPLASH + 0.05 + 0.09 * k, 'drip', 0, 1.4);
    add(D_SPLASH + 0.1, 'rumble', 0, 1.0, { dur: D_GONE - D_SPLASH });
    { let s = 29.4, gap = 0.62; while (s < HL - 0.05) { add(s, 'heart', 0, 1.0 + 0.4 * ramp(s, 29.4, HL)); s += gap; gap *= 0.94; } } // his heart races before the last stone, then stops
    smp(G_DEAD - 0.45, 'whistle_fall', PAN[0], 0.5, { dur: 0.45 }); smp(G_DEAD, 'rock_crash', PAN[0], 0.9, { dur: 1.2 }); add(G_DEAD, 'subbam', PAN[0], 0.8);
    for (let k = 0; k < 8; k++) add(N_LAND + 0.05 + 0.09 * k, 'drip', PAN[1], 1.2); add(N_LAND + 0.1, 'rumble', PAN[1], 0.6, { dur: N_DEAD - N_LAND + 0.5 });
    add(D_DEAD + 0.05, 'hum', 0, 0.9, { dur: D_GONE - D_DEAD + 0.6 });
    add(D_GONE, 'subbam', 0, 0.8);
    // climbing foley per lane
    for (let i = 0; i < 4; i++) { let n0 = null; for (let s = 0; s < SC.DUR; s += 1 / 120) { const n = Math.floor(metres(i, s) * PXM / STEPL[i]); if (n0 !== null && n > n0 && !muted(s)) add(s, 'step', PAN[i], 0.2); n0 = n; } }
    DEBRIS.forEach((L, i) => L.forEach(([th]) => smp(th - 0.6, 'whistle_fall', PAN[i], 0.1, { dur: 0.6 })));
    smp(N_LAUGH, 'laugh_bros', PAN[1], 0.5, { dur: 1.0 }); smp(N_FALL + 0.05, 'scream_a', PAN[1], 0.4, { dur: 0.9 }); smp(G_SLIP, 'scream_e', PAN[0], 0.25, { dur: 0.5 });
    smp(G_PUNCH + 0.3, 'rock_rumble', PAN[0], 0.9, { dur: 2 }); smp(G_SLIDE, 'rock_crash', PAN[0], 0.6, { dur: 1.4 });
    smp(HITS[2] + 0.05, 'strain', PAN[2], 0.45, { dur: 0.7 }); smp(O_SLAM + 0.1, 'strain', PAN[3], 0.45, { dur: 0.7 }); smp(O_RUSH + 0.2, 'wheeze', PAN[3], 0.4, { dur: 0.8 }); // three effort breaths in total
    smp(O_SNAP, 'scream_a', PAN[3], 0.3, { dur: 0.6 }); smp(O_RUSH, 'scream_e', PAN[3], 0.4, { dur: 1.0 }); add(O_RUSH, 'riser', 0, 0.5, { dur: 1.2 });
    add(O_OUT, 'subbam', 0, 1.0); smp(O_OUT, 'victory_hit', 0, 0.5, { dur: 2 }); 
    add(31, 'hum', 0, 0.5, { dur: SC.DUR - 31.2 });
    add(T_HEAD, 'subbam', 0, 0.9); add(T_HEAD, 'bam', 0, 0.6);
    const MUS = ['kick', 'arp', 'bass'], bams = ev.filter((e) => e.k === 'headbam' || e.k === 'subbam').map((e) => e.t);
    for (const e of ev) { if (MUS.includes(e.k)) { e.g *= 0.42; if (bams.some((b) => e.t >= b && e.t < b + 0.14)) e.g *= 0.5; } if (e.k === 'headbam') e.g *= 0.9; } // music bus -16 dB, ducked 6 dB under each BAM
    return ev.filter((e) => !(muted(e.t) && MUS.includes(e.k)));
  },
};

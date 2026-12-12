/* RISING WATER — OBSESSION vs EGO vs ENVY vs DISCIPLINE (32 s). Four climbing shafts in a cloudburst; the water is time and it rises
   faster and faster. Whoever it catches is out and the column collapses: 4 -> 3 -> 2 -> 1. ENVY lunges, sabotages, falls in.
   EGO shows off, smashes the rock, buries himself under the water. DISCIPLINE takes four phrase-stones to the head and keeps
   climbing, but the steady pace is not enough. OBSESSION outruns the flood by a metre. Scene object SC is read by engine.js. */
'use strict';
const ICE = '#00F0FF', ENV = '#39FF14', EGOC = '#FFD700', OBSC = '#FF1744', YRED = '#FF2424', BL1 = '#E60026', BL2 = '#8A0303';
const NL4 = 4, COLX = 44, COLW = 239, COLG = 12, COLY = 410, COLH = 1090, AVAIL = 1080 - 2 * COLX;
const PF = FLOOR, S = 0.85, PXM = 12, FOOTD = 86, H0 = FOOTD, PW = 104;
const STEPL = [26, 36, 30, 32], REACHL = [80, 78, 80, 80], HX = 34, FX = 22;
const TOPM = 100, RIM_G = PF - H0 - TOPM * PXM - 92;
const LCOL = [OBSC, EGOC, ENV, ICE];
const LL = [0, 1, 2, 3].map((i) => ({ i, C: [CH[0], CH[2], CH[2], CH[1]][i], x: 0, color: LCOL[i] }));
const PAN = [-0.3, -0.1, 0.1, 0.3];
const mY = (m) => PF - H0 - m * PXM;

// ------------------------------------------------------------------ beat sheet
const WM = (t) => Math.min(97.5, 100 * Math.pow(Math.max(0, t) / 27.2, 3.2)); // water level in metres
const G_STOP = 6.2, G_SNAP = 7.6, G_CATCH = 8.1, G_SMASH = 16.8, G_SLIDE = 17.2, G_BURY = 18.0;
const N_LAUGH = 7.8, N_LUNGE = 9.0, N_MISS = 9.3, N_KICK = 14.5, N_SLIP = 15.0, N_SPLASH = 15.55;
const HITS = [4.65, 11.25, 16.85, 21.95], DROP = 0.45, PHRASE = ['NOT ENOUGH', 'GIVE UP', 'NOBODY CARES', 'TOO WEAK'];
const O_TOP = 26.3, O_OUT = 26.8;
const CU = [[[12.3, 13.7], [20.8, 22.1], [O_OUT - 0.2, 28.6]], [[6.1, 8.5], [16.4, 18.5]], [[7.6, 10.0], [14.2, 16.0]], [[4.2, 5.3], [10.8, 11.9], [16.4, 17.5], [21.5, 22.2]]];
const D_FALL = 22.15, D_WL = 54.5, D_LAND = D_FALL + Math.sqrt(2 * (70 - D_WL) * PXM / 2400);
const ELIM = [99, G_BURY, 15.75, D_LAND], TAG = [null, 'BURIED', 'DROWNED', 'DROWNED'];
const COLL = { 2: [16.3, 16.9], 1: [18.6, 19.2], 3: [24.5, 25.1] };
// slow motion on DISCIPLINE's fall: lane time runs at 0.4x from 22.2 to 23.8 s
const TW3 = (t) => (t < 22.2 ? t : t < 23.8 ? 22.2 + 0.4 * (t - 22.2) : t - 0.96);
const R3 = (lt) => (lt < 22.2 ? lt : lt < 22.84 ? 22.2 + (lt - 22.2) / 0.4 : lt + 0.96);
const DAWN = (t) => sine(ramp(t, 20, 27.5));
const VAC = [23.05, 24.4], T_HEAD = 30.2;
const lin = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let k = 1; k < K.length; k++) if (t < K[k][0]) { const a = K[k - 1], b = K[k]; return lerp(a[1], b[1], (t - a[0]) / (b[0] - a[0])); } return K[K.length - 1][1]; };
const fallM = (h0, h1, t0, t) => { const u = t - t0; return Math.max(h1, h0 - 0.5 * (2400 / PXM) * u * u); };
// small slips: [t, metres dropped]; the climber catches himself and claws the height back
const SLIPS = [[[12.5, 6], [21.0, 4]], [[3.0, 2]], [[5.0, 2.5]], [[8.2, 1.5]]];
const slipDrop = (i, t) => SLIPS[i].reduce((s, [t0, d]) => s + d * ein(ramp(t, t0, t0 + 0.2)) * (1 - sine(ramp(t, t0 + 0.6, t0 + 1.7))), 0);
const slipping = (i, t) => SLIPS[i].find(([t0]) => t >= t0 && t < t0 + 0.55);
const OK_ = [[0, 1.5], [4, 20], [8, 40], [12.5, 58], [17, 72], [21, 86], [O_TOP, 100], [99, 100]];
const GK = [[0, 1], [5, 32], [G_STOP, 44], [99, 44]], GK2 = [[8.8, 28], [15.5, 44], [16.6, 55], [99, 55]];
const NK = [[0, 1], [4.5, 18], [6.2, 23], [99, 23]], NK2 = [[10.4, 18], [14.3, 46], [99, 46]];
const DK = [[0, 1], [6.5, 22], [11.5, 44], [16.4, 58], [HITS[3], 70], [24.6, 73.5], [99, 73.5]];
function rawM(i, t) {
  if (i === 0) return lin(OK_, t) - slipDrop(0, t);
  if (i === 1) {
    if (t < G_SNAP) return lin(GK, t) - slipDrop(1, t);
    if (t < 8.8) return fallM(44, 28, G_SNAP, t);
    if (t < G_SLIDE) return lin(GK2, t);
    if (t < G_BURY + 0.3) return lerp(55, 34, sine(ramp(t, G_SLIDE, G_BURY)));
    return 34 - 0.6 * (t - G_BURY - 0.3);
  }
  if (i === 2) {
    const jerk = 0.6 * noise(t * 2.2);
    if (t < N_LUNGE) return lin(NK, t) - slipDrop(2, t) + jerk * ramp(t, 0.5, 1);
    if (t < N_MISS) return 23 + 2.5 * eout(ramp(t, N_LUNGE, N_LUNGE + 0.2));
    if (t < 10.4) return lerp(25.5, 18, sine(ramp(t, N_MISS, 9.9)));
    if (t < N_SLIP) return lin(NK2, t) + jerk;
    if (t < N_SPLASH) return fallM(46, 16, N_SLIP, t);
    return 16 - 1.6 * ramp(t, N_SPLASH, N_SPLASH + 0.4) - 0.5 * (t - N_SPLASH);
  }
  if (t < HITS[3]) return lin(DK, t) - slipDrop(3, t);
  if (t < D_FALL) return 70;
  if (t < ELIM[3]) return fallM(70, D_WL, D_FALL, t);
  return D_WL - 1.5 * ramp(t, ELIM[3], ELIM[3] + 0.3) - 0.8 * (t - ELIM[3]);
}
const metres = rawM;
const dead = (i, t) => t >= ELIM[i];

// stones from the rim with the noise of life on them: [t pass, word, side, size]
const THROWS = [
  [[6.0, 'DEBT', 1, 11], [14.5, 'NO SLEEP', -1, 12], [19.5, 'RENT', 1, 11], [23.6, null, -1, 8]],
  [[4.2, 'BILLS', 1, 11], [10.6, null, -1, 8], [12.4, 'TOO OLD', -1, 12], [14.4, null, 1, 8]],
  [[3.3, 'BROKE', 1, 11], [6.9, null, -1, 8], [11.5, 'BEHIND', 1, 12], [13.0, null, -1, 8]],
  [[2.6, null, -1, 8], [8.0, null, 1, 9], [14.8, null, -1, 10], [14.95, null, -1, 8], [19.0, null, 1, 9]],
];
const SAY = [
  [[0.5, 2.0, 'MORE.', 1], [4.0, 5.7, "I'M NOT GOING\nBACK.", 1], [8.4, 10.0, "CAN'T STOP.", 1], [12.55, 13.9, 'NO! MORE!', 1], [17.0, 18.6, 'BLEED FOR IT.', 1], [21.05, 22.4, 'NOT ENOUGH!', 1], [24.6, 26.0, 'RUN.', 1], [27.4, 29.8, "I DON'T STOP.", 1]],
  [[0.8, 2.4, 'TOO EASY.', 1], [3.05, 4.1, 'WHOA!', 1], [4.4, 5.9, "I'M BUILT\nDIFFERENT.", 1], [6.3, 7.5, 'CATCH UP,\nSLOWPOKES.', 1], [8.1, 9.6, 'RIGGED!', 1], [11.8, 13.6, "I'LL GO HARD\nMONDAY.", 1], [16.6, 17.9, "I'M BETTER\nTHAN THIS!", 1]],
  [[0.8, 2.4, 'WHY HIM?!', -1], [3.4, 4.9, 'WHY IS EVERYONE\nAHEAD OF ME?', -1], [N_LAUGH, N_LUNGE, 'HAHA!\nMY TURN!', -1], [9.8, 11.2, 'NOT FAIR!', -1], [13.8, 14.9, 'STOP\nWINNING!', -1], [15.05, 16.0, 'NOOO!', -1]],
  [[0.8, 2.6, 'EYES UP.', -1], [5.2, 6.8, 'STILL HERE.', -1], [11.8, 13.4, 'ONE STEP.', -1], [17.4, 19.0, 'KEEP GOING.', -1], [21.2, 21.9, 'ONE MORE...', -1]],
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
function limb(sx, par, base, xo, lat, st) {
  const q = (sx - par) / 2, k = Math.floor(q), f = q - k, n0 = 2 * k + par, e = f < 0.5 ? sine(f * 2) : 1, lift = f < 0.5 ? Math.sin(Math.PI * f * 2) : 0;
  return [xo + lat * 6 * lift, PF - (H0 + lerp(n0, n0 + 2, e) * st + base)];
}
function climbSpec(i, H, t, o = {}) {
  const st = STEPL[i], sx = H / st, sway = (i === 0 ? 7 : 5) * Math.sin(Math.PI * sx);
  const hands = [0, 1].map((j) => ({ w: limb(sx, j, REACHL[i], (j ? 1 : -1) * HX, j ? 1 : -1, st) }));
  const feet = [0, 1].map((j) => limb(sx, 1 - j, -FOOTD, (j ? 1 : -1) * FX, j ? 1 : -1, st));
  return Object.assign({ x: sway, py: PF - H0 - H, hands, feet, hp: 0.1, eyes: 'angry', mouth: 0.1 }, o);
}
const holdPos = (i, n, hand) => { const st = STEPL[i]; return hand ? [(n % 2 ? 1 : -1) * HX, PF - (H0 + n * st + REACHL[i])] : [(n % 2 ? -1 : 1) * FX, PF - (H0 + n * st - FOOTD)]; };
const flail = (t, j, k = 1) => ({ v: [(j ? 1 : -1) * (36 + 6 * Math.sin(t * 23 + j)), (44 + 12 * Math.sin(t * 17 + 2 * j)) * k, 10] });
function fallSpec(t, t0, m, o = {}) {
  return Object.assign({ x: 0, py: mY(m), hands: [flail(t, 0), flail(t, 1)], feet: [{ loc: [-26, 30 + 18 * Math.sin(t * 19), 14] }, { loc: [26, 30 + 18 * Math.cos(t * 21), 14] }],
    rot: 0.22 * Math.sin((t - t0) * 6), eyes: 'scream', mouth: 0.85, hp: -0.25 }, o);
}
function drownSpec(t, t0, m) { // flails under the surface, then goes limp
  const k = 1 - sine(ramp(t, t0 + 0.4, t0 + 1.4));
  return { x: 6 * Math.sin(t * 1.3), py: mY(m), hands: [0, 1].map((j) => ({ v: arcLerp(hangV(CH[2], j), flail(t * (0.4 + 0.6 * k), j).v, k) })), feet: [{ loc: [-22, 24 * k + 6, 10] }, { loc: [22, 14 * k + 6, 10] }],
    rot: 0.35 * (1 - k) * Math.sin(t * 0.7) + 0.15 * k * Math.sin(t * 7), eyes: k > 0.3 ? 'scream' : 'dull', mouth: 0.6 * k + 0.1, hp: -0.2 * k + 0.3 * (1 - k), ko: 0.4 };
}
function slipSpec(i, t, H, sl) { // a hold gives: one hand flails, feet kick loose
  const u = t - sl[0], sp = climbSpec(i, H, sl[0], { eyes: 'scream', mouth: 0.75, hp: -0.3 }), j = hash(sl[0]) > 0.5 ? 1 : 0;
  sp.py = mY(metres(i, t)); sp.hands[j] = flail(t, j); sp.feet = [{ loc: [-24, 34 - 20 * Math.sin(u * 20), 14] }, { loc: [24, 14 + 20 * Math.sin(u * 17), 12] }];
  sp.x += 5 * Math.sin(u * 30);
  return sp;
}
const SCACHE = new Map();
const recoil = (t) => HITS.reduce((m, th) => Math.max(m, t >= th && t < th + 0.18 ? Math.sin(Math.PI * (t - th) / 0.18) : 0), 0);
const bloodStage = (t) => HITS.filter((th) => t >= th).length;
function laneState(i, t) {
  const key = i * 1e6 + Math.round(t * 600); if (SCACHE.has(key)) return SCACHE.get(key); if (SCACHE.size > 9000) SCACHE.clear();
  const L = LL[i], m = metres(i, t), H = m * PXM, sl = slipping(i, t);
  let sp, blood = 0, tears = 0, sweat = 0.4, rage = 0;
  if (i === 0) { // OBSESSION: frantic, bleeding, possessed
    rage = sine(ramp(t, 8, 10)) * (1 - 0.6 * ramp(t, O_OUT, O_OUT + 1));
    blood = 0.25 + 0.75 * ramp(t, 5, 18); sweat = 1;
    if (sl) sp = slipSpec(0, t, H, sl);
    else if (t < O_TOP) sp = climbSpec(0, H, t, { eyes: t > 8 ? 'slit' : 'angry', mouth: 0.25 + 0.35 * rage, hp: -0.25, jit: 0.25 * rage * Math.sin(t * 40) });
    else if (t < O_OUT) {
      const u = sine(ramp(t, O_TOP, O_OUT)), c = climbSpec(0, TOPM * PXM, O_TOP, {}), st = RIM_G - CH[0].hipY0 * S;
      sp = Object.assign(c, { py: lerp(c.py, st, u), hands: [0, 1].map((j) => ({ w: [(j ? 1 : -1) * 46, RIM_G], v: [(j ? 1 : -1) * 16, -54, 12], k: sine(ramp(u, 0.25, 0.8)) })),
        feet: c.feet.map((f, j) => [lerp(f[0], (j ? 1 : -1) * 18, u), lerp(f[1], RIM_G - 5, u)]), mouth: 0.6, eyes: 'scream', hp: -0.3 });
    } else { // stands over the flood, then both fists up
      const up = sine(ramp(t, 27.3, 27.7));
      sp = { x: 0, ground: RIM_G, hands: [0, 1].map((j) => ({ v: arcLerp(hangV(L.C, j), [(j ? 1 : -1) * 30, 56, 10], up) })), eyes: up > 0.5 ? 'scream' : 'angry', mouth: 0.15 + 0.7 * up * (0.7 + 0.3 * Math.sin(t * 9)), hp: -0.3 * up, ko: 0.55, sh: 2 * Math.sin(t * 5) };
    }
  } else if (i === 1) { // EGO: looks down on everyone
    if (t >= ELIM[1]) { const k = sine(ramp(t, ELIM[1], ELIM[1] + 0.4)); sp = { x: 0, py: mY(m) + 30 * k, rot: lerp(0.3, 1.35, k), hands: [{ v: [-40, -30, 10] }, flail(t * (1 - k), 1, 1 - 0.6 * k)], feet: [{ loc: [-20, 8, 6] }, { loc: [22, 18, 8] }], eyes: k > 0.6 ? 'dull' : 'scream', mouth: 0.3, blink: 0.5 * k, ko: 0.3 }; }
    else if (sl) sp = slipSpec(1, t, H, sl);
    else if (t < G_STOP) sp = climbSpec(1, H, t, { hp: 0.3, mouth: 0.12 });
    else if (t < G_SNAP) {
      sp = climbSpec(1, 44 * PXM, G_STOP, { hp: 0.5 + 0.1 * Math.sin(t * 3), eyes: 'flat', mouth: 0.4 + 0.2 * Math.abs(Math.sin(t * 8)), hy: 0.35 * Math.sin(t * 1.6) });
      const k = win(t, G_STOP + 0.1, G_STOP + 0.9, 0.2); sp.hands[1] = { w: sp.hands[1].w, v: [6, 74, 8], k };
    } else if (t < G_CATCH) sp = fallSpec(t, G_SNAP, m);
    else if (t < 8.8) { sp = climbSpec(1, 28 * PXM, 8.8, { eyes: 'scream', mouth: 0.5, hp: -0.2 }); sp.py = mY(m); }
    else if (t < G_SMASH - 0.25) sp = climbSpec(1, H, t, { hp: 0.2, eyes: t > 15.5 ? 'scream' : 'angry', mouth: t > 15.5 ? 0.5 : 0.15, jit: t > 15.5 ? 0.15 * Math.sin(t * 40) : 0 });
    else if (t < G_SLIDE) {
      sp = climbSpec(1, 55 * PXM, 16.6, { eyes: 'scream', mouth: 0.8, hp: 0.0 });
      const u = ramp(t, G_SMASH - 0.25, G_SMASH);
      sp.hands[1] = { v: t > G_SMASH ? [24, 52, -4] : arcLerp(arcLerp([18, 40, 30], [30, 20, -10], sine(ramp(u, 0, 0.6))), [24, 52, -4], ein(ramp(u, 0.6, 1))) };
    } else sp = fallSpec(t, G_SLIDE, m, { rot: 0.15 * Math.sin(t * 9) });
    if (t > G_SMASH) blood = 0.6;
    tears = win(t, G_CATCH, 10.6, 0.3) + ramp(t, G_SMASH + 0.2, G_SMASH + 0.6);
    sweat = 0.3 + 0.6 * ramp(t, 10, 16);
  } else if (i === 2) { // ENVY: head always turned toward the others
    const look = t < 7.6 ? -0.95 : t < 12.5 ? -0.8 : t < N_SLIP ? 0.95 : 0;
    tears = win(t, 9.8, 12.8, 0.4) + ramp(t, N_SLIP, N_SLIP + 0.3); sweat = 0.5;
    if (t >= ELIM[2] - 0.2) sp = drownSpec(t, N_SPLASH, m);
    else if (sl) sp = slipSpec(2, t, H, sl);
    else if (t < N_LAUGH) sp = climbSpec(2, H, t, { hy: look, hp: -0.05, mouth: 0.15 });
    else if (t < N_LUNGE) { sp = climbSpec(2, 23 * PXM, N_LAUGH, { hy: look, eyes: 'scream', mouth: 0.5 + 0.4 * Math.abs(Math.sin(t * 14)), hp: -0.2 }); sp.py += 2 * Math.sin(t * 28); }
    else if (t < N_MISS) {
      sp = climbSpec(2, 23 * PXM, N_LAUGH, { hy: look, eyes: 'scream', mouth: 0.6 }); sp.py = mY(m);
      const k = sine(ramp(t, N_LUNGE, N_LUNGE + 0.2)); sp.hands = [{ w: sp.hands[0].w, v: [-40, 50, 10], k }, { w: sp.hands[1].w, v: [10, 64, 10], k }];
      sp.feet = [{ loc: [-26, 40 * k, 14] }, { loc: [26, 10 + 30 * k, 14] }];
    } else if (t < 10.4) sp = fallSpec(t, N_MISS, m, { rot: 0.1 * Math.sin(t * 8), hp: -0.3 });
    else if (t < N_KICK) sp = climbSpec(2, H, t, { hy: t < 12.5 ? -0.8 : 0.9, eyes: 'angry', mouth: 0.3, jit: 0.1 * Math.sin(t * 33) });
    else if (t < N_SLIP) {
      sp = climbSpec(2, 46 * PXM, 14.3, { hy: 1.0, eyes: 'scream', mouth: 0.7 });
      const k = sine(ramp(t, N_KICK, N_KICK + 0.25)), kick = Math.sin(Math.PI * clamp((t - N_KICK) / 0.25, 0, 1) * 2);
      sp.feet[1] = { loc: [lerp(26, 70, k) + 8 * kick, lerp(24, 60, k), 10] }; sp.hands[1] = { w: sp.hands[1].w, v: [44, 30, 14], k }; sp.x += 8 * k;
    } else sp = fallSpec(t, N_SLIP, m);
  } else { // DISCIPLINE: eyes up, metronome, four stones to the head
    blood = 0.3 * ramp(t, HITS[0], HITS[0] + 0.3) + 0.25 * bloodStage(t); sweat = 0.5 + 0.2 * bloodStage(t);
    if (t >= ELIM[3]) sp = drownSpec(t, ELIM[3], m);
    else if (t >= D_FALL) { const u = t - D_FALL; sp = fallSpec(t, D_FALL, m, { rot: -3.4 * u - 0.4 * u * u * 6, eyes: 'scream', mouth: 0.9, hp: -0.4 }); }
    else if (t >= HITS[3] + 0.18) { sp = climbSpec(3, 70 * PXM, HITS[3], { hp: 0.45, eyes: 'dull', mouth: 0.25, blink: 0.4 }); const k = sine(ramp(t, HITS[3] + 0.18, D_FALL)); sp.hands[0] = { w: sp.hands[0].w, v: [-36, 40, 10], k }; }
    else if (sl) sp = slipSpec(3, t, H, sl);
    else sp = climbSpec(3, H, t, { hp: -0.4 + 0.5 * recoil(t), eyes: recoil(t) > 0.2 ? 'slit' : 'angry', mouth: 0.08 + 0.3 * recoil(t) + 0.15 * ramp(t, HITS[3], 23) });
  }
  const out = Object.assign(buildPose(L, sp), { m, blood, tears, sweat, rage, mud: 0.15 + 0.4 * ramp(t, 2, 20) });
  if (i === 3) { const k = recoil(t); if (k > 0) out.R.head = [out.R.head[0], out.R.head[1] + 12 / 1.5 * k]; }
  SCACHE.set(key, out); return out;
}

// ------------------------------------------------------------------ layout: columns collapse as people drop out
const alive = (i, t) => (COLL[i] ? 1 - eio(ramp(t, COLL[i][0], COLL[i][1])) : 1);
function colRects(i, t) {
  const a = [0, 1, 2, 3].map((k) => alive(k, t)), n = a.reduce((s, x) => s + x, 0), wFull = (AVAIL - COLG * (n - 1)) / n;
  let x = COLX; for (let k = 0; k < i; k++) x += a[k] * (wFull + COLG);
  return { x, y: COLY, w: Math.max(0.01, a[i] * wFull), h: COLH, r: 12, a: a[i] < 0.02 ? 0 : Math.min(1, a[i] * 1.6), ah: COLH };
}
const colZoom = (t) => { const n = [0, 1, 2, 3].reduce((s, k) => s + alive(k, t), 0), wFull = (AVAIL - COLG * (n - 1)) / n; return 1.5 * Math.pow(wFull / COLW, 0.5); };

// ------------------------------------------------------------------ drawing: shaft, water, figures, effects
function stonePoly(r, seed, n = 9) { ctx.beginPath(); for (let k = 0; k < n; k++) { const an = k / n * 6.283, rr = r * (0.72 + 0.4 * hash(seed + k * 1.7)); ctx.lineTo(Math.cos(an) * rr * 1.12, Math.sin(an) * rr * 0.86); } ctx.closePath(); }
const sunK = (y) => sat((mY(85) - y) / (15 * PXM));
const splats = []; // blood on the rock from the head impacts (deterministic)
HITS.forEach((th, h) => { for (let k = 0; k < 9; k++) splats.push({ t: th + 0.08 + 0.04 * hash(k + h * 9), m: lin(DK, th) + (hash(k * 3.1 + h) - 0.3) * 3.5, x: (hash(k * 7.7 + h * 2) - 0.5) * 2 * (PW - 6), r: 2 + 4 * hash(k * 5.3 + h) }); });
function drawShaft(i, t, cam, v, vis) {
  const col = LCOL[i], y0 = vis.y0, y1 = vis.y1;
  const dw = DAWN(t), tone = (y) => mixc(mixc(mixc('#06080A', '#3A2A26', 0.6 * dw), '#5A4020', 0.9 * sunK(y)), col, 0.04);
  let g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, rgba(tone(y0), 1)); g.addColorStop(1, rgba(tone(y1), 1));
  ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, y0 - 5, vis.x1 - vis.x0 + 10, y1 - y0 + 10);
  const RH = 40, r0 = Math.floor((PF - y1) / RH) - 1, r1 = Math.ceil((PF - y0) / RH) + 1;
  for (let r = r0; r <= r1; r++) {
    const yb = PF - r * RH; if (yb - RH > PF || yb < RIM_G) continue;
    let x = Math.floor((vis.x0 + PW) / 60) * 60 - PW - 30 * hash(r * 3.3);
    for (let c = 0; x < vis.x1; c++) {
      const w = 30 + 46 * hash(r * 7.1 + c * 3.7 + x * 0.01), h = RH - 3 - 10 * hash(r * 2.3 + c), sd = r * 13.7 + c * 5.1, sh = 0.7 + 0.6 * hash(sd), lit = sunK(yb);
      ctx.fillStyle = rgba(mixc(mixc(mixc('#101316', '#4A3830', 0.6 * DAWN(t)), '#6A4F2E', 0.85 * lit), col, 0.03), 0.92 * sh);
      ctx.beginPath(); ctx.moveTo(x + 3, yb - 2); ctx.lineTo(x + 1 + 4 * hash(sd), yb - h * 0.6); ctx.lineTo(x + 6, yb - h); ctx.lineTo(x + w - 5, yb - h + 3 * hash(sd * 2)); ctx.lineTo(x + w - 2, yb - h * 0.4); ctx.lineTo(x + w - 4, yb - 2); ctx.closePath(); ctx.fill();
      ctx.fillStyle = rgba(lit > 0.2 ? '#FFD9A0' : '#9FC7D6', 0.05 + 0.06 * hash(sd * 3)); ctx.fillRect(x + 7, yb - h + 2, w - 16, 2);
      x += w;
    }
  }
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 7; k++) { const x = (hash(k * 4.1 + i) - 0.5) * 2 * (PW - 10), ph = (t * (40 + 30 * hash(k)) + hash(k * 9) * 300) % 300;
    for (let y = Math.floor(y0 / 300) * 300 + ph; y < y1; y += 300) { ctx.fillStyle = 'rgba(190,230,245,0.35)'; ctx.beginPath(); ctx.ellipse(x + 0.8, y, 1.6, 3.2, 0, 0, 6.283); ctx.fill(); }
    ctx.fillStyle = 'rgba(150,200,220,0.06)'; ctx.fillRect(x, y0, 1.6, y1 - y0); }
  ctx.restore();
  const st = STEPL[i], n0 = Math.floor((PF - H0 - y1) / st) - 4, n1 = Math.ceil((PF - H0 - y0) / st) + 4;
  for (let n = Math.max(-2, n0); n <= n1; n++) for (const hand of [1, 0]) {
    const [x, y] = holdPos(i, n, hand); if (y < RIM_G + 10 || y > PF - 4) continue;
    if (i === 1 && hand && n === Math.round((44 * PXM + st) / st) && t > G_SNAP) continue;
    ctx.save(); ctx.translate(x, y + 3); ctx.fillStyle = 'rgba(0,0,0,0.55)'; stonePoly(hand ? 8.5 : 9.5, n * 3.1 + hand, 7); ctx.fill(); ctx.translate(0, -4);
    ctx.fillStyle = rgba(mixc('#3E3D3A', '#A08560', 0.7 * sunK(y)), 1); stonePoly(hand ? 8 : 9, n * 3.1 + hand, 7); ctx.fill();
    ctx.fillStyle = 'rgba(220,240,255,0.22)'; ctx.fillRect(-4, -5, 6, 1.6); ctx.restore();
  }
  if (i === 3) for (const s of splats) if (t > s.t) { const y = mY(s.m) - 70, a = ramp(t, s.t, s.t + 0.1);
    ctx.fillStyle = rgba(BL2, 0.85 * a); ctx.beginPath(); ctx.ellipse(s.x, y, s.r * 1.3, s.r, 0.4, 0, 6.283); ctx.fill(); ctx.fillStyle = rgba(BL1, 0.6 * a); ctx.fillRect(s.x - 1, y, 2, 6 + 30 * ramp(t, s.t, s.t + 4) * hash(s.x)); }
  if (i === 0) for (let k = 0; k < 12; k++) { const m = 8 + k * 7.5; if (metres(0, t) < m + 2) continue; const y = mY(m) - 80, x = (k % 2 ? 1 : -1) * HX + 3 * hash(k); ctx.fillStyle = rgba(BL2, 0.7); ctx.beginPath(); ctx.ellipse(x, y, 4, 3, 0, 0, 6.283); ctx.fill(); ctx.fillRect(x - 1, y, 2, 14 + 10 * hash(k)); }
  ctx.font = '700 11px Outfit'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  for (let m = 10; m <= 100; m += 10) { const y = mY(m); if (y < y0 - 20 || y > y1 + 20) continue; ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(-PW + 2, y); ctx.lineTo(-PW + 14, y); ctx.stroke(); ctx.fillStyle = 'rgba(255,255,255,0.5)'; ctx.fillText(m + 'M', -PW + 17, y); }
  for (const sg of [-1, 1]) {
    const ex = (y) => sg * (PW + 10 * noise(y * 0.021 + sg * 5 + i) + 6 * noise(y * 0.09 + sg));
    ctx.beginPath(); ctx.moveTo(sg * 600, y0 - 10); for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(ex(y), y); ctx.lineTo(sg * 600, y1 + 10); ctx.closePath();
    ctx.fillStyle = 'rgba(2,3,4,0.78)'; ctx.fill();
    ctx.save(); ctx.clip(); ctx.strokeStyle = rgba(col, 0.3); ctx.lineWidth = 3; glow(col, 8, 0.5); ctx.beginPath(); for (let y = Math.max(RIM_G, y0 - 10); y <= y1 + 10; y += 12) ctx.lineTo(ex(y), y); ctx.stroke(); noGlow(); ctx.restore();
  }
  if (y0 < RIM_G + 30) {
    g = ctx.createLinearGradient(0, RIM_G - 600, 0, RIM_G); { const dw = DAWN(t); g.addColorStop(0, rgba(mixc('#0A0E16', '#24304A', dw), 1)); g.addColorStop(0.55, rgba(mixc('#1A1C24', '#B0704A', dw), 1)); g.addColorStop(1, rgba(mixc('#2A2A30', '#FFC878', dw), 1)); }
    ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, Math.min(y0, RIM_G - 600) - 5, vis.x1 - vis.x0 + 10, RIM_G - Math.min(y0, RIM_G - 600) + 5);
    const sg = ctx.createRadialGradient(20, RIM_G - 30, 5, 20, RIM_G - 30, 260); sg.addColorStop(0, 'rgba(255,240,200,0.95)'); sg.addColorStop(0.25, 'rgba(255,205,130,0.5)'); sg.addColorStop(1, 'rgba(255,170,90,0)');
    ctx.fillStyle = sg; ctx.fillRect(-300, RIM_G - 300, 600, 300);
    ctx.fillStyle = '#0B0A09'; ctx.beginPath(); ctx.moveTo(vis.x0 - 10, RIM_G + 40); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3))); ctx.lineTo(vis.x1 + 10, RIM_G + 40); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(255,200,120,0.6)'; ctx.lineWidth = 2; ctx.beginPath(); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 8) ctx.lineTo(x, RIM_G - 2 - 6 * Math.abs(noise(x * 0.08 + 3))); ctx.stroke();
  }
  { const top = Math.max(y0, RIM_G), a = sat((mY(80) - top) / (15 * PXM));
    if (a > 0.01) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; g = ctx.createLinearGradient(0, RIM_G, 0, mY(82)); g.addColorStop(0, `rgba(255,190,110,${0.34 * a})`); g.addColorStop(1, 'rgba(255,190,110,0)'); ctx.fillStyle = g; ctx.fillRect(-PW, RIM_G, 2 * PW, mY(82) - RIM_G); ctx.restore(); } }
}
function drawWater(i, t, vis, St) {
  const wy = mY(WM(t)) + 10; if (wy > vis.y1 + 30) return;
  const sy = (x) => wy + 3 * Math.sin(x * 0.08 + t * 4 + i) + 2 * Math.sin(x * 0.21 - t * 6);
  ctx.save();
  ctx.beginPath(); ctx.moveTo(vis.x0 - 10, vis.y1 + 50); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 6) ctx.lineTo(x, sy(x)); ctx.lineTo(vis.x1 + 10, vis.y1 + 50); ctx.closePath();
  const g = ctx.createLinearGradient(0, wy, 0, wy + 520); g.addColorStop(0, 'rgba(34,70,80,0.82)'); g.addColorStop(0.3, 'rgba(14,32,40,0.9)'); g.addColorStop(1, 'rgba(4,10,14,0.97)');
  ctx.fillStyle = g; ctx.fill();
  ctx.clip();
  ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 10; k++) { const x = vis.x0 + (vis.x1 - vis.x0) * hash(k * 3.3 + Math.floor(t * 2.3 + k * 0.37)), y = sy(x) + 8 + 60 * hash(k * 1.9); ctx.strokeStyle = 'rgba(140,200,220,0.12)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x - 20, y); ctx.quadraticCurveTo(x, y - 4, x + 20, y); ctx.stroke(); }
  if (dead(i, t - 0.2) && i > 0) for (let k = 0; k < 14; k++) { const ph = (t * 0.9 + hash(k * 2.1)) % 1, x = St.R.head[0] + (hash(k * 5.7) - 0.5) * 40 + 6 * Math.sin(t * 3 + k), y = lerp(St.R.head[1], wy, ph); ctx.strokeStyle = `rgba(200,235,255,${0.6 * (1 - ph)})`; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(x, y, 1.5 + 3 * hash(k * 9.1), 0, 6.283); ctx.stroke(); }
  ctx.restore();
  ctx.strokeStyle = 'rgba(190,230,240,0.75)'; ctx.lineWidth = 2.2; ctx.beginPath(); for (let x = vis.x0 - 10; x <= vis.x1 + 10; x += 6) ctx.lineTo(x, sy(x)); ctx.stroke();
  for (let k = 0; k < 9; k++) { const per = 0.5 + 0.4 * hash(k), u = ((t + hash(k * 3.1) * per) % per) / per, x = vis.x0 + (vis.x1 - vis.x0) * hash(k * 7.3 + Math.floor((t + hash(k * 3.1) * per) / per) * 1.7);
    ctx.strokeStyle = `rgba(210,240,250,${0.5 * (1 - u)})`; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.ellipse(x, sy(x), 2 + 12 * u, (2 + 12 * u) * 0.3, 0, 0, 6.283); ctx.stroke(); }
  for (let k = 0; k < 3; k++) { const x = (hash(k * 2.9 + i) - 0.5) * 160 + 10 * Math.sin(t * 0.8 + k); ctx.save(); ctx.translate(x, sy(x) - 1); ctx.rotate(0.2 * Math.sin(t * 2 + k)); ctx.fillStyle = '#2A2118'; ctx.fillRect(-14 - 6 * hash(k), -2, 28 + 12 * hash(k), 4); ctx.restore(); }
}
const PIC = [{ tw: 19, aw: 5.6, lw: 6.8 }, { tw: 16, aw: 5.0, lw: 6.2 }, { tw: 15, aw: 4.8, lw: 6.0 }, { tw: 17, aw: 5.2, lw: 6.4 }];
function drawPicto(i, St, t) { // road-sign pictogram: thick torso, thinner limbs, one thin white outline around the whole silhouette
  const R = St.R, P = St.P, s = R.s, c = LCOL[i], pc = PIC[i], r = R.C.R * s;
  const top = [R.sc[0] + (R.pel[0] - R.sc[0]) * 0.08, R.sc[1] + (R.pel[1] - R.sc[1]) * 0.08];
  const body = (o, col) => {
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (let j = 0; j < 2; j++) { seg(R.hp[j], R.kn[j], pc.lw * s + o, col); seg(R.kn[j], R.an[j], (pc.lw - 0.6) * s + o, col); seg(R.an[j], R.toe[j], 4.6 * s + o, col); }
    seg(top, R.pel, pc.tw * s + o, col);
    for (let j = 0; j < 2; j++) { seg(R.sh[j], R.el[j], pc.aw * s + o, col); seg(R.el[j], R.hand[j], (pc.aw - 0.4) * s + o, col); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(R.hand[j][0], R.hand[j][1], 3.6 * s + o / 2, 0, 6.283); ctx.fill(); }
  };
  body(3, 'rgba(255,255,255,0.92)');
  ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.beginPath(); ctx.arc(R.head[0], R.head[1], r + 1.6 + 1.4, 0, 6.283); ctx.fill();
  glow(c, 9, 0.55); body(0, rgba(c, 1)); noGlow();
  ctx.strokeStyle = rgba(mixc(c, '#000000', 0.35), 0.8); ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(R.sc[0], R.sc[1] + 4 * s); ctx.lineTo(R.pel[0], R.pel[1] - 4 * s); ctx.stroke();
  drawHead(R, c, 1, P);
}
function drawSweat(R, t, k, seed) {
  if (k <= 0.02) return;
  const per = 0.55 / k, n1 = Math.floor(t / per);
  for (let n = n1 - 3; n <= n1; n++) { const age = t - n * per; if (age < 0 || age > 0.9) continue; const sg = hash(n * 3.1 + seed) > 0.5 ? 1 : -1, u = age;
    const x = R.head[0] + sg * (8 + 46 * u), y = R.head[1] - 6 - 40 * u + 200 * u * u;
    ctx.fillStyle = `rgba(200,235,255,${0.85 * (1 - u / 0.9)})`; ctx.beginPath(); ctx.ellipse(x, y, 1.4, 2.4, sg * 0.5, 0, 6.283); ctx.fill(); }
}
function drawTears(R, t, k, seed) {
  if (k <= 0.02) return;
  const r = R.C.R * R.s, a = Math.min(1, k);
  for (const sg of [-1, 1]) { const ex = R.head[0] + sg * r * 0.38, ey = R.head[1] - r * 0.05;
    ctx.strokeStyle = `rgba(150,215,255,${0.85 * a})`; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(ex, ey); ctx.quadraticCurveTo(ex + sg * 1.5, ey + r * 0.5, ex + sg * 0.5, ey + r * 0.95); ctx.stroke();
    const ph = ((t * 1.7 + hash(seed + sg)) % 1); ctx.fillStyle = `rgba(170,225,255,${a * (1 - ph)})`; ctx.beginPath(); ctx.ellipse(ex + sg * 0.5, ey + r * 0.95 + 60 * ph * ph, 1.3, 2.2, 0, 0, 6.283); ctx.fill(); }
}
function drawHeadBlood(R, t, stage) { // streaks from the crown over the face, neck and shoulders, growing with every hit
  if (stage <= 0) return;
  const r = R.C.R * R.s, h = R.head;
  ctx.save(); ctx.lineCap = 'round';
  const n = 2 * stage + 1;
  for (let k = 0; k < n; k++) { const ox = (hash(k * 3.7) - 0.5) * r * 1.4, len = r * (0.8 + 0.35 * stage) * (0.6 + 0.6 * hash(k * 1.3)) + 3 * Math.sin(t * 2 + k) * 0, grow = ramp(t, HITS[Math.min(stage - 1, k % stage)] , HITS[Math.min(stage - 1, k % stage)] + 1.2);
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
  ctx.save(); ctx.globalAlpha = a; ctx.font = `700 ${size}px Outfit`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.strokeStyle = 'rgba(0,0,0,0.95)'; ctx.lineWidth = size * 0.28; ctx.strokeText(s, x, y); glow('#FF1030', size * 0.6, 1); ctx.fillStyle = '#FF2A3D'; ctx.fillText(s, x, y); noGlow();
  ctx.fillStyle = 'rgba(255,220,220,0.5)'; ctx.fillText(s, x, y - size * 0.04); ctx.restore();
}
function drawThrows(i, t) {
  for (const [th, word, side, r] of THROWS[i]) {
    const dt = th - t; if (dt > 1.4 || dt < -1.6) continue;
    const S1 = laneState(i, Math.min(th, ELIM[i] - 0.01)).R, tx = S1.sh[side > 0 ? 1 : 0][0] + side * 36, ty = S1.sh[0][1];
    const x = dt > 0 ? tx - side * 20 * dt : tx - side * 6 * -dt, y = dt > 0 ? ty - 700 * dt - 700 * dt * dt : ty + 700 * -dt + 1300 * dt * dt;
    drawStone(x, y, r, t * 5 * side, th * 7.3);
    if (word) crimsonText(word, x, y + r + 10, 12);
  }
  for (let k = 0; k < 5; k++) { const per = 2.6 + hash(k * 3 + i) * 2, ph = ((t + hash(k * 7 + i) * per) % per) / per, x = (hash(k * 5.1 + i * 2) - 0.5) * 150, py = laneState(i, t).R.pel[1];
    drawStone(x, py - 520 + ph * 1100, 3 + 3 * hash(k), t * 4 + k, k * 9.1, 0.8); }
  if (i === 1 && t > G_SMASH && t < 19.2) for (let k = 0; k < 16; k++) { const u = t - G_SMASH - 0.1 * hash(k * 2.2), y0 = mY(55) - 240; if (u < 0) continue;
    const x = (hash(k * 4.4) - 0.5) * 170, y = Math.min(y0 + 200 * u + 900 * u * u * (0.6 + 0.4 * hash(k)), mY(34) - 70 + 110 * hash(k * 2.9)); drawStone(x, y, 6 + 9 * hash(k * 1.7), u * 5 * (hash(k) - 0.5), k * 3.3); }
}
function drawCrown(R, t) {
  const h = R.head, r = R.C.R * R.s, crook = sine(ramp(t, G_BURY - 0.4, G_BURY)), wob = win(t, G_STOP + 0.1, G_STOP + 0.9, 0.2) * 0.25 * Math.sin(t * 9);
  ctx.save(); ctx.translate(h[0] + 5 * crook, h[1] - r * 0.95 + 2 * crook); ctx.rotate(0.55 * crook + wob + (R.P.rot || 0));
  const w = r * 1.2, hh = r * 0.9; ctx.beginPath(); ctx.moveTo(-w, 0); ctx.lineTo(-w, -hh * 0.55); ctx.lineTo(-w * 0.55, -hh * 0.2); ctx.lineTo(0, -hh); ctx.lineTo(w * 0.55, -hh * 0.2); ctx.lineTo(w, -hh * 0.55); ctx.lineTo(w, 0); ctx.closePath();
  ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = 3; ctx.stroke();
  glow(EGOC, 10, 0.8); ctx.fillStyle = '#FFD700'; ctx.fill(); noGlow(); ctx.strokeStyle = '#7A5A00'; ctx.lineWidth = 1.2; ctx.stroke();
  ctx.fillStyle = '#FF2424'; for (const x of [-w, 0, w]) { ctx.beginPath(); ctx.arc(x, x === 0 ? -hh : -hh * 0.55, 1.8, 0, 6.283); ctx.fill(); }
  ctx.restore();
}
function sparks(x, y, t0, t, col, n = 12, seed = 0) {
  const u = t - t0; if (u < 0 || u > 0.45) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (let k = 0; k < n; k++) { const an = hash(k * 3.3 + seed) * 6.283, sp = 120 + 220 * hash(k * 1.9 + seed), px = x + Math.cos(an) * sp * u, py = y + Math.sin(an) * sp * u + 300 * u * u;
    ctx.strokeStyle = rgba(hash(k + seed) > 0.5 ? '#FFE08A' : col, 1 - u / 0.45); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px - Math.cos(an) * 8, py - Math.sin(an) * 8 - 6 * u); ctx.stroke(); }
  ctx.restore();
}
function splash(x, y, t0, t, n = 22) {
  const u = t - t0; if (u < 0 || u > 0.9) return;
  for (let k = 0; k < n; k++) { const an = -Math.PI / 2 + (hash(k * 2.7) - 0.5) * 2.2, sp = 160 + 260 * hash(k * 5.1), px = x + Math.cos(an) * sp * u, py = y + Math.sin(an) * sp * u + 700 * u * u;
    ctx.fillStyle = `rgba(200,235,250,${0.8 * (1 - u / 0.9)})`; ctx.beginPath(); ctx.arc(px, py, 1.5 + 2.5 * hash(k), 0, 6.283); ctx.fill(); }
  ctx.strokeStyle = `rgba(220,245,255,${0.7 * (1 - u / 0.9)})`; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(x, y, 20 + 90 * u, (20 + 90 * u) * 0.25, 0, 0, 6.283); ctx.stroke();
}
// DISCIPLINE: phrase-stones in screen space (start at the lane top, 450 ms to the head), point-origin bass flash, blood spray
function headTop(cam, t) { const R = laneState(3, t).R, r = R.C.R * R.s; return camXY(cam, R.head[0], R.head[1] - r); }
function drawPhraseStones(cam, v, t) {
  HITS.forEach((th, h) => {
    const t0 = th - DROP, z = cam.z, rr = 17 * Math.sqrt(z / 1.5), fs = Math.round(15 * Math.sqrt(z / 1.5));
    if (t >= t0 && t < th) { // telegraphed straight drop with a motion trail
      const u = (t - t0) / DROP, [hx, hy] = headTop(cam, th), x = hx, y = lerp(v.y + 15, hy - rr * 0.8, u * u);
      for (let g = 4; g >= 1; g--) { const ug = Math.max(0, u - g * 0.045), yg = lerp(v.y + 15, hy - rr * 0.8, ug * ug); drawStone(x, yg, rr, h * 1.3, h * 9.7 + 1, 0.12 * (5 - g)); crimsonText(PHRASE[h], x, yg + rr + fs * 0.7, fs, 0.1 * (5 - g)); }
      drawStone(x, y, rr, h * 1.3, h * 9.7 + 1); crimsonText(PHRASE[h], x, y + rr + fs * 0.7, fs);
    }
    const u = t - th; if (u < 0 || u > 1.4) return;
    const [hx, hy] = headTop(cam, Math.min(t, th + 0.05));
    // shatter: rock chips + glowing letters tumbling
    const letters = PHRASE[h].replace(/ /g, '').split('');
    for (let k = 0; k < 13; k++) { const an = -Math.PI / 2 + (hash(k * 3.9 + h) - 0.5) * 3.4, sp = (180 + 260 * hash(k * 1.7 + h)) * Math.sqrt(z / 1.5), px = hx + Math.cos(an) * sp * u, py = hy + Math.sin(an) * sp * u + 900 * u * u, a = 1 - ramp(u, 0.7, 1.4);
      if (k < letters.length) { ctx.save(); ctx.translate(px, py); ctx.rotate(u * (hash(k) - 0.5) * 14); crimsonText(letters[k], 0, 0, fs + 2, a); ctx.restore(); }
      else drawStone(px, py, rr * (0.25 + 0.2 * hash(k)), u * 9 * (hash(k) - 0.5), k + h * 3, a); }
    // blood spray
    for (let k = 0; k < 22; k++) { const an = (hash(k * 2.3 + h * 5) - 0.5) * 6.283, sp = (90 + 260 * hash(k * 4.1 + h)) * Math.sqrt(z / 1.5), uu = Math.min(u, 0.35 + 0.3 * hash(k)), px = hx + Math.cos(an) * sp * uu, py = hy + Math.sin(an) * sp * uu * 0.8 + 500 * uu * uu, a = 1 - ramp(u, 0.6, 1.2);
      ctx.fillStyle = rgba(k % 2 ? BL1 : BL2, a); ctx.beginPath(); ctx.ellipse(px, py, 2.2 + 2 * hash(k), 1.6 + 1.4 * hash(k), an, 0, 6.283); ctx.fill(); }
    // point-origin bass flash: core radial flash 0 -> 150 px in 140 ms, three chromatic shock rings 12 -> 260 px in 320 ms
    ctx.save(); ctx.globalCompositeOperation = 'screen';
    if (u < 0.22) { const k = Math.min(1, u / 0.14), R = 4 + 146 * eout(k), a = 1 - ramp(u, 0.1, 0.22); const g = ctx.createRadialGradient(hx, hy, 0, hx, hy, R);
      g.addColorStop(0, `rgba(255,255,255,${a})`); g.addColorStop(0.35, `rgba(255,120,130,${0.75 * a})`); g.addColorStop(1, 'rgba(230,0,38,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(hx, hy, R, 0, 6.283); ctx.fill(); }
    for (let q = 0; q < 3; q++) { const uq = (u - q * 0.045) / 0.32; if (uq < 0 || uq > 1) continue; const R = 12 + 248 * eout(uq), w = (9 - 2.5 * q) * (1 - uq) + 0.8, a = (1 - uq) * (1 - 0.2 * q);
      for (const [dx, cc] of [[-2.5, `rgba(255,40,60,${0.55 * a})`], [2.5, `rgba(0,230,255,${0.5 * a})`], [0, `rgba(255,255,255,${0.85 * a})`]]) { ctx.strokeStyle = cc; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(hx + dx, hy, R, 0, 6.283); ctx.stroke(); } }
    ctx.restore();
  });
}
function callout(cam, R, s, k, col, side) {
  const [hx, hy] = camXY(cam, R.head[0], R.head[1]), lines = s.split('\n'), fs = Math.round(24 * Math.min(1.5, Math.sqrt(cam.z / 1.5)));
  ctx.save(); ctx.globalAlpha = Math.min(1, k * 1.6); ctx.font = `700 ${fs}px Outfit`; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const tw = Math.max(...lines.map((l) => ctx.measureText(l).width)), lh = fs * 1.08, bh = lines.length * lh;
  const bx = clamp(hx + side * 34 - (side < 0 ? tw : 0), cam.v.x + 8, cam.v.x + cam.v.w - 8 - tw), by = clamp(hy - 64 * Math.min(2, cam.z / 1.5) - bh - 6 * (1 - eout(k)), cam.v.y + 96, cam.v.y + cam.v.h - bh - 10);
  const ax = clamp(hx, bx, bx + tw), ay = by + bh + 4;
  ctx.strokeStyle = rgba(col, 0.9); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(hx + (ax - hx) * 0.15, hy - 16 * cam.z / 1.5); ctx.lineTo(ax, ay); ctx.lineTo(ax + (side > 0 ? 1 : -1) * Math.min(tw * 0.5, 34), ay); ctx.stroke();
  ctx.textAlign = 'left';
  lines.forEach((ln, j) => { const y = by + lh * (j + 0.5); ctx.strokeStyle = 'rgba(0,0,0,0.95)'; ctx.lineWidth = 6; ctx.strokeText(ln, bx, y); ctx.fillStyle = '#FFFFFF'; ctx.fillText(ln, bx, y); });
  ctx.restore();
}

// ------------------------------------------------------------------ impacts
const IMPACTS = [
  [0.0, 1.0, '#BFE8FF', 'thunder'], [3.0, 1.0, '#CFEFFF', 'thunder'],
  [3.0, 0.35, EGOC, 'spark', [1], { hit: 0 }], [5.0, 0.35, ENV, 'spark', [2], { hit: 0 }], [8.2, 0.3, ICE, 'spark', [3], { hit: 0 }],
  [G_SNAP, 0.55, EGOC, 'spark', [1]], [N_LUNGE + 0.3, 0.4, ENV, 'spark', [2], { hit: 0 }], [12.5, 0.5, OBSC, 'spark', [0]], [21.0, 0.45, OBSC, 'spark', [0], { hit: 0 }],
  ...HITS.map((th) => [th, 0.5, BL1, 'head', [3], { shake: 0, ring: false, silent: true }]),
  [N_SPLASH, 0.9, ENV, 'mud', [2]], [ELIM[2], 0.6, YRED, 'slam', [2], { ring: false }],
  [G_SMASH, 0.7, EGOC, 'punch', [1]], [G_BURY - 0.1, 0.85, EGOC, 'crush', [1]],
  [R3(ELIM[3]), 1.0, '#BFE8FF', 'mud', [3], { ring: false }], [R3(ELIM[3]) + 0.5, 0.6, YRED, 'slam', [3], { ring: false, silent: true, hit: 0 }], [O_OUT, 1.0, '#FFC34A', 'finish', [0]],
];
const THUNDER = [7.4, 12.3, 17.6];
const RAINK = (t) => (0.9 + 0.5 * ramp(t, 4, 15)) * (1 - sine(ramp(t, 19.5, 25))) + 0.03;

// ------------------------------------------------------------------ scene
const SC = {
  NAME: 'video_rising_water_obsession', DUR: 32.0, GRAIN: true, NLANES: 4,
  END_T: 9999, END: [], END_DIM: 0, SAFE: [180, 1740],
  IMPACTS, NORING: false,
  CAPTIONS: [[0.4, 3.2, 'THE WATER IS TIME.', 1600, 40], [12.8, 15.2, 'IT NEVER STOPS RISING.', 1600, 40], [24.5, 26.6, "STEADY WASN'T FAST ENOUGH.", 1600, 38], [26.8, 30.0, 'OBSESSION OUTRUNS\nTHE FLOOD.', 1580, 40], [30.4, 32.2, "WHAT'S YOUR\nRISING WATER?", 1580, 44]],
  LAYOUT: { x: COLX, y: COLY, w: COLW, h: COLH, gap: COLG, r: 12, hud: true, col: true, outer: true },
  RECTS: colRects,
  LANES: [{ name: 'OBSESSION', color: OBSC }, { name: 'EGO', color: EGOC }, { name: 'ENVY', color: ENV }, { name: 'DISCIPLINE', color: ICE }],
  FS_WIN: [[3, 22.0, 24.1]], FS_TR: 0.4, TWARP: (i, t) => (i === 3 ? TW3(t) : t), hudAlpha: (i, t) => 1 - fsAt(i, i === 3 ? R3(t) : t),
  progress(i, t) {
    const m = Math.max(0, metres(i, Math.min(t, ELIM[i]))), f = ramp(t, ELIM[i], ELIM[i] + 0.3);
    return { label: Math.floor(m + 1e-6) + 'M', frac: m / 100, water: WM(t) / 100, fail: f, tag: f > 0 ? TAG[i] : null, flash: i === 0 && t >= O_OUT ? Math.exp(-(t - O_OUT) * 2) : 0 };
  },
  cam(i, t) { // each character gets a close-up on his epic moments
    const py = (mY(metres(i, t)) + mY(metres(i, t - 0.07)) + mY(metres(i, t - 0.14))) / 3, z0 = colZoom(t);
    let kick = 0; if (i === 3) for (const th of HITS) if (t >= th && t < th + 0.3) kick = Math.max(kick, 14 * Math.exp(-(t - th) / 0.07));
    const cu = CU[i].reduce((m, [a, b]) => Math.max(m, win(t, a, b, 0.3)), 0), hy = laneState(i, t).R.head[1];
    if (i === 0) { const top = sine(ramp(t, O_TOP - 0.3, O_OUT + 0.6)), z = z0 * (1 - 0.15 * top) * (1 + 0.6 * cu * (1 - top)); return [z, 0, lerp(lerp(py - 20, hy + 10, cu), RIM_G - 70, top), 0.6]; }
    const z = z0 * (1 + 0.75 * cu);
    return [z, 0, lerp(py - 20, hy + 10, cu) - kick / z, 0.6];
  },
  fcam(i, t) { // the camera falls with DISCIPLINE
    const R = laneState(3, t).R, u = ramp(t, D_FALL, ELIM[3]), y = lerp(R.pel[1] - 10, R.pel[1] + 40, u);
    return [2.6 - 0.4 * ramp(t, ELIM[3], ELIM[3] + 0.6), R.pel[0] * 0.5, y, 0.42];
  },
  ZPUNCH: (age) => 0.05 * Math.sin(Math.PI * clamp(age / 0.2, 0, 1)),
  shake(i, t) { return 1.0 + 0.8 * ramp(t, 15, 26) + (i === 0 ? 1.2 * ramp(t, 24, 26.3) : 0); },
  flash(i, t) {
    let a = 0; for (const th of THUNDER) a = Math.max(a, 0.18 * win(t, th, th + 0.12, 0.02) + 0.08 * win(t, th + 0.2, th + 0.28, 0.02));
    const fl = [[0, [12.5, 21.0]], [1, [3.0, G_SNAP, G_SMASH]], [2, [5.0, N_SPLASH]], [3, [8.2]]].find((e) => e[0] === i)[1];
    for (const th of fl) a = Math.max(a, 0.22 * win(t, th, th + 0.09, 0.015));
    if (i < 3 && t >= ELIM[i] && t < ELIM[i] + 0.4) return [YRED, 0.35 * (1 - (t - ELIM[i]) / 0.4)];
    if (i === 0 && t > O_OUT) a = Math.max(a, 0.25 * win(t, O_OUT, O_OUT + 0.4, 0.05));
    return [i === 0 && t > O_TOP ? '#FFD27A' : '#DDEEFF', a];
  },
  border(i, tr) { const t = i === 3 ? TW3(tr) : tr; if (t >= ELIM[i] && t < ELIM[i] + 1.2) return rgba(YRED, 0.6 + 0.4 * Math.abs(Math.sin((t - ELIM[i]) * 14))); if (i === 0 && t > O_OUT) return rgba('#FFC34A', 0.95); return null; },
  dim(i, t) { return i > 0 ? 0.45 * ramp(t, ELIM[i] + 0.2, ELIM[i] + 0.6) : 0; },
  drawWorld(i, t, cam, v) {
    const vis = visRect(cam, v), St = laneState(i, t);
    drawShaft(i, t, cam, v, vis);
    if (i === 0 && St.rage > 0.02) drawRage(St.R, t, St.rage, 0.3, 0.3);
    drawPicto(i, St, t);
    drawStains(St.R, St.mud, St.blood, t, i);
    drawHandBlood(St.R, t, i === 0 ? St.blood : i === 3 ? 0.3 * bloodStage(t) / 4 : 0);
    if (i === 3) drawHeadBlood(St.R, t, bloodStage(t));
    if (i === 1) drawCrown(St.R, t);
    drawSweat(St.R, t, dead(i, t) ? 0 : St.sweat, i * 7);
    drawTears(St.R, t, dead(i, t) ? 0 : St.tears, i * 5);
    drawThrows(i, t);
    if (i === 1) { const st = STEPL[1], hp = holdPos(1, Math.round((44 * PXM + st) / st), 1); sparks(hp[0], hp[1], G_SNAP, t, EGOC, 18, 3); sparks(St.R.hand[1][0] + 8, St.R.hand[1][1] - 6, G_SMASH, t, EGOC, 16, 5); }
    for (const [ti, , col, , mask] of IMPACTS) if (mask && mask[0] === i && ti > 1 && ti < t && t - ti < 0.45 && !HITS.includes(ti)) sparks(St.R.hand[0][0], St.R.hand[0][1], ti, t, col, 10, ti);
    drawWater(i, t, vis, St);
    if (i === 2) splash(0, mY(WM(N_SPLASH)) + 10, N_SPLASH, t, 26);
    if (i === 3) splash(0, mY(WM(ELIM[3])) + 10, ELIM[3], t, 46);
    if (i === 3 && t > D_FALL && t < ELIM[3]) for (let k = 0; k < 10; k++) { const R = St.R, ph = (t * 3 + hash(k)) % 1; ctx.fillStyle = rgba(k % 2 ? BL1 : BL2, 1 - ph); ctx.beginPath(); ctx.arc(R.head[0] + (hash(k * 3) - 0.5) * 16, R.head[1] - 60 * ph, 2, 0, 6.283); ctx.fill(); }
    if (i === 0 && t > O_OUT && t < O_OUT + 0.9) { const u = (t - O_OUT) / 0.9; ctx.save(); ctx.strokeStyle = rgba('#FFC34A', 1 - u); ctx.lineWidth = 6 * (1 - u) + 1; glow('#FFC34A', 20, 0.9); ctx.beginPath(); ctx.ellipse(0, RIM_G, 30 + 260 * eout(u), (30 + 260 * eout(u)) * 0.35, 0, 0, 6.283); ctx.stroke(); noGlow(); ctx.restore(); }
    drawMotes(vis, t, LCOL[i], 0.7, i * 5 + 1);
  },
  drawScreen(i, t, cam, v) {
    drawRain(v, t, RAINK(t)); drawRain(v, t * 1.3 + 3, 0.6 * RAINK(t));
    { const dw = DAWN(t); if (dw > 0.01) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, v.y, 0, v.y + v.h); g.addColorStop(0, `rgba(255,170,90,${0.22 * dw})`); g.addColorStop(0.6, `rgba(255,140,80,${0.06 * dw})`); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(v.x, v.y, v.w, v.h); ctx.restore(); } }
    if (i === 3 && t > D_FALL && t < ELIM[3] + 0.05) { const sp = ramp(t, D_FALL, D_FALL + 0.15); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
      for (let k = 0; k < 26; k++) { const x = v.x + v.w * hash(k * 3.7), y = v.y + ((hash(k * 1.3) * v.h - t * 2600 * (0.6 + 0.4 * hash(k))) % v.h + v.h) % v.h, l = (60 + 160 * hash(k * 5.1)) * sp; ctx.strokeStyle = `rgba(220,240,255,${0.28 * sp})`; ctx.lineWidth = 1.5 + 2 * hash(k); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + l); ctx.stroke(); }
      ctx.restore(); }
    if (i === 3 && t >= ELIM[3]) { const k = ramp(t, ELIM[3], ELIM[3] + 0.15) * (1 - ramp(t, 23.6, 24.2)); ctx.fillStyle = `rgba(6,30,40,${0.45 * k})`; ctx.fillRect(v.x, v.y, v.w, v.h); }
    if (i === 3) drawPhraseStones(cam, v, t);
    const R = laneState(i, t).R;
    for (const [a, b, s, side] of SAY[i]) { const k = win(t, a, b, 0.12); if (k > 0.01 && t < ELIM[i] + 0.6) callout(cam, R, s, k, LCOL[i], side); }
    if (i === 0) drawGodRay(v, t, 0.9 * ramp(t, O_OUT - 0.1, O_OUT + 0.7));
    if (i === 3) drawTunnel(v, t, 0.7 * win(t, 23.2, ELIM[3] + 0.4, 0.4), 1.4);
  },
  drawTop2(t) {
    { const a = Math.max(0.85 * (1 - ramp(t, 0.02, 0.16)), 0.6 * win(t, 3.0, 3.14, 0.02), 0.35 * win(t, 3.22, 3.3, 0.02)); if (a > 0.01) { ctx.fillStyle = `rgba(255,255,255,${a})`; ctx.fillRect(0, 0, W, H); } }
    const mo = sine(ramp(t, T_HEAD, T_HEAD + 0.45)), y = 235;
    ctx.save(); ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.letterSpacing = '1px';
    const line = (parts, a, sz) => { if (a <= 0.01) return; ctx.save(); ctx.globalAlpha = a; ctx.font = `700 ${sz}px Outfit`; ctx.translate(W / 2, y);
      const ws = parts.map((p) => ctx.measureText(p[0]).width), tot = ws.reduce((s2, w) => s2 + w, 0); const sc = Math.min(1, 1000 / tot); ctx.scale(sc, sc); let x = -tot / 2; ctx.textAlign = 'left';
      parts.forEach(([s2, c], j) => { ctx.strokeStyle = 'rgba(0,0,0,0.92)'; ctx.lineWidth = sz * 0.17; ctx.strokeText(s2, x, 0); glow(c, 14, 0.7); ctx.fillStyle = c; ctx.fillText(s2, x, 0); noGlow(); x += ws[j]; }); ctx.restore(); };
    line([['OBSESSION', OBSC], [' vs ', '#FFFFFF'], ['EGO', EGOC], [' vs ', '#FFFFFF'], ['ENVY', ENV], [' vs ', '#FFFFFF'], ['DISCIPLINE', ICE]], 1 - mo, 46);
    line([['WHO ARE ', '#FFFFFF'], ['YOU?', YRED]], mo, lerp(80, 72, eout(ramp(t, T_HEAD, T_HEAD + 0.4))));
    ctx.letterSpacing = '0px'; ctx.restore();
  },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    const inVac = (s) => s >= VAC[0] && s < VAC[1];
    impactAudio(add, smp);
    const B = 60 / 132, CH4 = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]], hz = (n) => 440 * Math.pow(2, (n - 69) / 12), PAT = [0, 1, 2, 3, 2, 1, 4, 2];
    for (let b = 0; b * B < SC.DUR - 0.6; b++) {
      const s = b * B, ch = CH4[Math.floor(b / 8) % 4], build = 0.6 + 0.3 * ramp(s, 1, 8) + 0.3 * ramp(s, 25, 27);
      if (inVac(s) || inVac(s + B * 0.9)) continue;
      add(s, 'kick', 0, 0.75 * build);
      add(s, 'bass', 0, 0.55 * build, { f: hz(ch[0] - 24), dur: B * 0.45 }); add(s + B / 2, 'bass', 0, 0.4 * build, { f: hz(ch[0] - 24), dur: B * 0.35 });
      for (let q = 0; q < 4; q++) { const n = PAT[(b * 4 + q) % 8], note = n === 3 ? ch[0] + 12 : n === 4 ? ch[1] + 12 : ch[n]; add(s + q * B / 4, 'arp', (q % 2 ? 0.25 : -0.25), (q ? 0.7 : 0.95) * build, { f: hz(note) }); }
    }
    for (let s = 0; s < 24.5; s += 1.5) smp(s, 'rain', 0, (0.45 + 0.25 * ramp(s, 4, 15)) * (1 - sine(ramp(s, 19.5, 24.5))), { dur: 1.6 });
    for (let s = 2; s < 27; s += 2.5) add(s, 'rumble', 0, 0.25 + 0.6 * ramp(s, 4, 24), { dur: 2.7 });
    add(24.6, 'hum', 0, 0.35, { dur: 2.0 }); // the water coming up
    for (const th of THUNDER) { smp(th, 'crack', 0, 0.55, { dur: 1.3 }); smp(th + 0.15, 'rock_rumble', 0, 0.5, { dur: 2.2 }); }
    HITS.forEach((th) => { smp(th - DROP, 'whistle_fall', PAN[3], 0.55, { dur: DROP }); add(th, 'headbam', 0.15, 1.0); smp(th, 'rock_crash', PAN[3], 0.55, { dur: 1.0 }); smp(th + 0.05, 'strain', PAN[3], 0.55, { dur: 0.7 }); });
    for (let s = VAC[0]; s < VAC[1]; s += 0.75) add(s, 'heart', 0, 1.0);
    for (let i = 0; i < 4; i++) { let n0 = null; for (let s = 0; s < Math.min(SC.DUR, ELIM[i]); s += 1 / 120) { const n = Math.floor(metres(i, s) * PXM / STEPL[i]); if (n0 !== null && n > n0) add(s, 'step', PAN[i], i === 0 ? 0.22 : 0.18); n0 = n; } }
    THROWS.forEach((L, i) => L.forEach(([th, w, , r]) => { if (th < ELIM[i]) smp(th - 0.6, 'whistle_fall', PAN[i], w ? 0.2 : 0.1, { dur: 0.6 }); }));
    smp(G_SNAP + 0.05, 'scream_a', PAN[1], 0.35, { dur: 0.7 }); smp(G_SMASH + 0.4, 'rock_rumble', PAN[1], 0.9, { dur: 2 }); smp(G_SLIDE, 'rock_crash', PAN[1], 0.6, { dur: 1.4 });
    smp(N_LAUGH, 'laugh_bros', PAN[2], 0.4, { dur: 1.0 }); smp(N_SLIP + 0.05, 'scream_e', PAN[2], 0.45, { dur: 0.9 });
    for (const i of [1, 2, 3]) { const te = i === 3 ? R3(ELIM[i]) : ELIM[i]; add(te, 'whoomp', PAN[i], 0.9); add(te + 0.05, 'subbam', 0, 0.7); for (let k = 0; k < 6; k++) add(te + 0.1 + 0.13 * k, 'drip', PAN[i], 1.2); }
    add(D_FALL, 'wind', 0, 1.3, { dur: 1.0 }); smp(D_FALL + 0.02, 'scream_e', PAN[3], 0.4, { dur: 0.9 }); add(D_FALL, 'whoomp', 0, 0.7);
    for (let s = 1; s < O_TOP; s += 1.9) smp(s, s > 12 ? 'strain' : 'panting', PAN[0], 0.18 + 0.12 * ramp(s, 15, 25), { dur: 1.2 });
    for (let s = 2.5; s < 23; s += 3.1) smp(s, 'panting', PAN[3], 0.15, { dur: 1.5 });
    smp(12.55, 'scream_a', PAN[0], 0.3, { dur: 0.6 }); smp(21.05, 'scream_e', PAN[0], 0.3, { dur: 0.6 });
    add(O_OUT, 'subbam', 0, 1.0); smp(O_OUT, 'victory_hit', 0, 0.55, { dur: 2 }); add(O_OUT + 0.1, 'hum', 0, 0.6, { dur: SC.DUR - O_OUT - 0.1 }); smp(27.4, 'scream_a', 0, 0.45, { dur: 1.2 });
    add(T_HEAD, 'subbam', 0, 0.9); add(T_HEAD, 'bam', 0, 0.6);
    return ev;
  },
};

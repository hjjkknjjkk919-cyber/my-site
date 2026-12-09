/* gym short v3 — background cast (jocks, bullies, the third guy), cameras, plates, bar sag, shake. */
'use strict';
function laughMod(P, t, k, ph) {
  if (k <= 0) return;
  const sh = Math.abs(Math.sin(2 * Math.PI * 4.2 * t + ph));
  P.bob += 2.2 * sh * k; P.lean -= 0.2 * k * (0.55 + 0.45 * sh); P.headPitch -= 0.34 * k;
  P.mouth = Math.max(P.mouth, k * (0.45 + 0.55 * sh));
  if (k > 0.5) P.eyes = 'laugh';
}

// ------------------------------------------------------------------ two jocks behind AGGRESSION
const JX = [COLS[0].cx - 44, COLS[0].cx + 46];
const jockLaugh = (t) => sine(ramp(t, 2.2, 2.5)) * (1 - ramp(t, AGG_SCREAM, AGG_SCREAM + 0.1));
function jockPose(j, t) {
  const P = basePose({ x: JX[j], C: JOCK, color: '#666673' }), sgJ = j ? 1 : -1;
  P.s = BG_S; P.yo = BG_YO; P.bar = 'none'; P.eyes = 'dot'; P.kneeOut = 0.4; P.lean = 0.02; P.handW = [1, 1];
  let hA = [[-12, -50, 6], [12, -50, 6]];
  P.headYaw = -sgJ * 0.5 * sine(ramp(t, 1.8, 2.2));
  P.shrug = 0.8 * Math.sin(t * 2 * Math.PI * 0.35 + j);
  const lk = jockLaugh(t);
  if (lk > 0) { // point at him and laugh, the other hand on the belly
    laughMod(P, t, lk, j * 1.3);
    const pi = j ? 0 : 1, bi = 1 - pi, sp = pi ? 1 : -1, sb = bi ? 1 : -1;
    const shake = 4 * Math.sin(2 * Math.PI * 4.2 * t + j);
    hA[pi] = arcLerp(hA[pi], [sp * 38, 6 + shake, 34], lk); hA[bi] = arcLerp(hA[bi], [-sb * 18, -42, 14], lk);
  }
  const st = sine(ramp(t, AGG_SCREAM + 0.03, AGG_SCREAM + 0.2)) * (1 - sine(ramp(t, 13.4, 14.0)));
  if (st > 0) { // startled by the scream
    P.lean -= 0.28 * st; P.mouth = Math.max(P.mouth * (1 - st), 0.6 * st); P.bob = lerp(P.bob, 0, st);
    hA = [arcLerp(hA[0], [-16, 30, 18], st), arcLerp(hA[1], [16, 30, 18], st)];
    if (st > 0.3) P.eyes = 'wide';
  }
  if (t >= AGG_SCREAM + 0.03) {
    if (st < 0.3) P.eyes = 'wide';
    P.lean -= 0.06; P.mouth = Math.max(P.mouth, 0.25);
    P.headYaw += sgJ * 0.4 * win(t, 20.0, 20.9);
  }
  const hd = sine(ramp(t, AGG_DONE + 0.4, AGG_DONE + 0.8)); // jaw drop at the flex
  if (hd > 0) { hA = [arcLerp(hA[0], [8, 34, 6], hd), arcLerp(hA[1], [-8, 34, 6], hd)]; P.mouth = lerp(P.mouth, 0.9, hd); }
  P.handAlt = hA;
  return P;
}

// ------------------------------------------------------------------ hoodie bullies behind EGO + the third guy
const BX = [COLS[2].cx + 22, COLS[2].cx + 52];
const KX0 = COLS[2].cx + 84, KX1 = COLS[2].cx + 40;
const KWALK = [15.2, 17.4], KSTEP = [EGO_RISE + 0.1, EGO_RISE + 0.6], KAWAY = [EGO_RISE + 0.75, EGO_RISE + 3.05];
const bullyLaugh = (t) => Math.max(sine(ramp(t, 0.3, 0.6)) * (1 - ramp(t, 5.55, 5.7)), win(t, 7.45, 10.2, 0.25), win(t, 15.4, EGO_RISE + 0.05, 0.25), sine(ramp(t, EGO_BREAK + 0.5, EGO_BREAK + 0.8)));
const kickerLaugh = (t) => Math.max(win(t, 7.7, 10.0, 0.25), win(t, EGO_KICK + 0.25, EGO_RISE + 0.05, 0.2), sine(ramp(t, EGO_BREAK + 0.55, EGO_BREAK + 0.85)));
const lyingWin = (t) => Math.max(win(t, EGO_KICK + 0.55, EGO_RISE + 0.05, 0.25), sine(ramp(t, EGO_BREAK + 0.5, EGO_BREAK + 0.8)));
const stunWin = (t) => win(t, EGO_RISE + 0.05, EGO_REPS0 - 0.25, 0.2);
const THROW_PATH = [[-0.3, [-4, -30, 14]], [-0.22, [-16, -4, 28]], [-0.15, [0, 30, 14]], [-0.08, [10, 26, -14]], [0, [-30, 12, 10]], [0.18, [-22, -18, 12]], [0.5, [-4, -30, 14]]];
function throwArm(P, who, t) {
  for (const q of THROWS) if (q.who === who) {
    const a = t - q.tt;
    if (a > -0.3 && a < 0.5) { P.handAlt[0] = pathAt(THROW_PATH, a); P.handW[0] = 1; }
  }
}
function bullyPose(i, t) {
  const P = basePose({ x: BX[i], C: BULLY, color: '#4A4A55' });
  P.s = BG_S; P.yo = BG_YO; P.bar = 'none'; P.headYaw = -0.62; P.lean = 0.06; P.eyes = 'dot'; P.kneeOut = 0.3;
  P.handW = [1, 1]; P.handAlt = [[5, -30, 11], [-5, -30, 11]];
  const lk = bullyLaugh(t);
  if (lk > 0) {
    laughMod(P, t, lk, i * 1.3);
    P.handAlt = [arcLerp(P.handAlt[0], [-4, -30, 14], lk), arcLerp(P.handAlt[1], [5, -30, 14], lk)];
    const pt = lyingWin(t);
    if (pt > 0) P.handAlt[0] = arcLerp(P.handAlt[0], [-38, -4, 30], pt);
  }
  const fl = win(t, 5.6, 6.6, 0.15) + 0.6 * win(t, 6.2, 7.4, 0.2); // flinch at the thrown bar and the scream
  if (fl > 0) { P.lean -= 0.16 * fl; P.shrug += 2.5 * fl; if (fl > 0.5) P.eyes = 'wide'; }
  const st = stunWin(t);
  if (st > 0) {
    P.lean = lerp(P.lean, -0.18, st); P.mouth = lerp(P.mouth, 0.5, st); P.bob = lerp(P.bob, 0, st);
    P.handAlt = [arcLerp(P.handAlt[0], [-14, 26, 18], st), arcLerp(P.handAlt[1], [14, 26, 18], st)];
    if (st > 0.3) P.eyes = 'wide';
  }
  throwArm(P, i, t);
  if (t > EGO_REPS0 && t < EGO_BREAK + 0.5) P.shrug += 0.5 * Math.sin(t * 2 * Math.PI * 0.4 + i);
  return P;
}
function kickerPlace(t) {
  if (t < KWALK[0]) return { x: KX0, yo: BG_YO, s: BG_S, dist: 0, ws: 0, yaw: -0.2 };
  if (t < KWALK[1]) { // walks up from his friends to EGO
    const u = ramp(t, KWALK[0], KWALK[1]), e = lerp(u, sine(u), 0.5);
    return { x: lerp(KX0, KX1, e), yo: lerp(BG_YO, 0, e), s: lerp(BG_S, 0.92, e), dist: 205 * e, ws: win(t, KWALK[0], KWALK[1], 0.25), yaw: lerp(-0.2, -0.35, sine(ramp(t, KWALK[0], KWALK[0] + 0.3))) };
  }
  const e1 = sine(ramp(t, KSTEP[0], KSTEP[1])); // stunned half step back when EGO rises
  const yawF = lerp(-0.35, -0.15, sine(ramp(t, KWALK[1], KWALK[1] + 0.2)));
  if (t < KAWAY[0]) return { x: KX1 + 10 * e1, yo: -12 * e1, s: 0.92 - 0.02 * e1, dist: 12 * e1, ws: win(t, KSTEP[0], KSTEP[1], 0.15), dir: -1, yaw: yawF };
  if (t < KAWAY[1]) { // turns his back and walks back to his friends
    const u = ramp(t, KAWAY[0], KAWAY[1]), e = lerp(u, sine(u), 0.5);
    const yaw = lerp(lerp(-0.15, 2.85, sine(ramp(t, KAWAY[0], KAWAY[0] + 0.45))), -0.2, sine(ramp(t, KAWAY[1] - 0.45, KAWAY[1])));
    return { x: lerp(KX1 + 10, KX0, e), yo: lerp(-12, BG_YO, e), s: lerp(0.9, BG_S, e), dist: 205 * e, ws: win(t, KAWAY[0], KAWAY[1], 0.3), yaw };
  }
  return { x: KX0, yo: BG_YO, s: BG_S, dist: 0, ws: 0, yaw: -0.2 };
}
const K_POCK = [[5, -30, 11], [-5, -30, 11]], K_HANG = [hangOff(BULLY, -1), hangOff(BULLY, 1)];
function kickerPose(t) {
  const P = basePose({ x: KX0, C: BULLY, color: '#3E3E4A' }), q = kickerPlace(t);
  P.x = q.x; P.yo = q.yo; P.s = q.s; P.yaw = q.yaw; P.bar = 'none'; P.eyes = 'dot'; P.kneeOut = 0.3; P.lean = 0.06;
  P.headYaw = -0.55 * (1 - win(t, KAWAY[0] + 0.05, KAWAY[1] - 0.05, 0.4));
  P.handW = [1, 1]; P.handAlt = K_POCK.map((v) => v.slice());
  if (q.ws > 0) {
    walkLegs(P, BULLY, q.dist, q.ws, q.dir || 1);
    P.handAlt = [0, 1].map((i) => arcLerp(K_POCK[i], vadd(K_HANG[i], [0, 0, P.swing[i]]), q.ws));
  }
  if (t > EGO_KICK - 0.4 && t < EGO_KICK + 0.45) { // the kick: chamber, strike the shin, retract
    const a = t - EGO_KICK + 0.4, ch = sine(ramp(a, 0, 0.25)), stk = sine(ramp(a, 0.25, 0.4)), bk = sine(ramp(a, 0.55, 0.85));
    const rest = [-BULLY.stance, 5, 0], cham = [-12, 34, 16], hit = [-35, 33, 6];
    const f = vlerp(vlerp(vlerp(rest, cham, ch), hit, stk), rest, bk);
    P.feet = [f, [BULLY.stance, 5, 0]];
    P.roll = 0.22 * (ch - bk * ch); P.lean -= 0.08 * stk * (1 - bk);
    P.handAlt = [arcLerp(K_POCK[0], [-30, 8, 16], ch * (1 - bk)), arcLerp(K_POCK[1], [34, 2, 10], ch * (1 - bk))];
  }
  const lk = kickerLaugh(t);
  if (lk > 0) { // laughs; points at EGO (to his left) while EGO lies on the floor
    laughMod(P, t, lk, 2.1);
    const pt = lyingWin(t);
    P.handAlt[1] = arcLerp(P.handAlt[1], [4, -30, 14], lk);
    P.handAlt[0] = arcLerp(P.handAlt[0], [-36, -8, 30], pt);
  }
  const st = stunWin(t) * (1 - ramp(t, KAWAY[0], KAWAY[0] + 0.35));
  if (st > 0) {
    P.lean = lerp(P.lean, -0.2, st); P.mouth = lerp(P.mouth, 0.55, st); P.bob = lerp(P.bob, 0, st);
    P.handAlt = [arcLerp(P.handAlt[0], [-14, 26, 18], st), arcLerp(P.handAlt[1], [14, 26, 18], st)];
    if (st > 0.3) P.eyes = 'wide';
  }
  if (t >= KSTEP[0] && t < KAWAY[1] + 0.3) P.eyes = 'wide';
  throwArm(P, 2, t);
  return P;
}
// he is in front of EGO only between the middle of his walk up and the stunned step back
const kickerBehind = (t) => t >= KSTEP[0] || kickerPlace(t).yo < BG_YO * 0.5;

// ------------------------------------------------------------------ cameras: [t, zoom, focus x, focus y, anchor y]
// three-column view: [t, zoom, focus x, focus y, anchor (0 = top, 1 = bottom of the view)]
const CAMS = [
  [[0, 1.45, 195, 1335, .785], [8.2, 1.45, 195, 1335, .785], [10.3, 1.7, 195, 1335, .758], [15.15, 1.45, 195, 1335, .785], [16.4, 1.36, 195, 1335, .788],
    [AGG_DONE - 0.1, 1.36, 195, 1335, .788], [AGG_DONE + 0.9, 1.8, 195, 1318, .735], [DUR, 1.86, 195, 1318, .732]],
  [[0, 1.45, 540, 1335, .785], [DUR, 1.52, 540, 1335, .782]],
  [[0, 1.45, 885, 1335, .785], [6.6, 1.45, 885, 1335, .785], [7.6, 1.75, 892, 1342, .765], [8.4, 1.45, 885, 1335, .785], [16.2, 1.45, 885, 1335, .785],
    [17.35, 2.0, 893, 1342, .765], [23.3, 1.75, 867, 1330, .77], [23.75, 1.6, 867, 1335, .775], [EGO_BREAK - 0.1, 1.6, 867, 1335, .775],
    [EGO_BREAK + 0.45, 1.7, 872, 1395, .802], [EGO_BREAK + 2.3, 1.74, 872, 1398, .802], [EGO_BREAK + 4, 1.45, 885, 1335, .785], [DUR, 1.45, 885, 1335, .785]],
];
// full-screen view (1080x1920) while a column takes the whole frame
const FCAMS = [
  [[0, 2.4, 195, 1328, .62], [10.3, 2.4, 195, 1328, .62], [11.9, 2.9, 195, 1322, .585], [12.15, 3.4, 195, 1318, .56], [13.65, 3.4, 195, 1318, .56],
    [14.05, 2.6, 195, 1330, .62], [15.2, 2.5, 195, 1332, .62]],
  [[0, 2.4, 540, 1330, .62]],
  [[0, 3.0, 882, 1330, .6], [3.45, 3.1, 878, 1330, .6], [17.3, 2.7, 895, 1340, .6], [18.0, 2.7, 893, 1342, .6], [18.6, 2.8, 872, 1392, .64],
    [EGO_RISE, 3.0, 870, 1398, .64], [EGO_RISE + 1.1, 2.6, 867, 1320, .58], [EGO_PL[1], 2.45, 867, 1312, .58], [23.75, 2.4, 867, 1330, .6]],
];
function camAt(i, t) {
  const f = fsAt(i, t), a = kf(CAMS[i], t);
  const b = f > 0 ? kf(FCAMS[i], t) : a;
  // zoom blends in log space so the push-in feels even
  const z = Math.exp(lerp(Math.log(a[0]), Math.log(b[0]), f));
  return { z, fx: lerp(a[1], b[1], f), fy: lerp(a[2], b[2], f), ar: lerp(a[3], b[3], f), fs: f };
}

// ------------------------------------------------------------------ plates, sag, shake
const plate = (th, h, kind) => ({ th, h, kind, a: 1, sc: 1, u: 0 });
function stackU(p) { let u = 68; for (const q of p) { q.u = u; u += q.th + 1; } return p; }
function platesAt(li, t, side) {
  if (li === 0) { const p = [plate(10, 104, 'iron'), plate(10, 104, 'iron')]; if (t >= AGG_SLAM[side]) p.push(plate(12, 124, 'rage')); return stackU(p); }
  if (li === 1) return stackU([plate(10, 100, 'iron'), plate(10, 100, 'iron')]);
  const k = ramp(t, EGO_PL[side], EGO_PL[side] + 0.22), out = [];
  if (k < 1) out.push({ th: 9, h: 60, kind: 'light', a: 1 - k, sc: 1, u: 68 });
  if (k > 0) out.push({ th: 22, h: 165, kind: 'p250', a: k, sc: lerp(0.55, 1, eout(k)), u: 68 });
  return out;
}
function whip(events, t, amp, w, k) {
  let s = 0;
  for (const te of events) if (t >= te && t < te + 1.5) s += amp * Math.exp(-(t - te) * k) * Math.sin((t - te) * w);
  return s;
}
function sagAt(li, t, b) {
  if (b.free) return [0.3, 0.3];
  if (li === 0) {
    const v = 2.5 + whip(AGG_LOCKS1, t, 3.5, 2 * Math.PI * 9, 6) + whip(AGG_LOCKS2, t, 5, 2 * Math.PI * 8, 5);
    return [v + 2 * (t >= AGG_SLAM[0]) + whip([AGG_SLAM[0]], t, 4, 30, 5), v + 2 * (t >= AGG_SLAM[1]) + whip([AGG_SLAM[1]], t, 4, 30, 5)];
  }
  if (li === 1) { const v = 2.5 + whip(DISC_LOCKS, t, 1.6, 2 * Math.PI * 8, 8); return [v, v]; }
  const hv = [7 * ramp(t, EGO_PL[0], EGO_PL[0] + 0.1), 7 * ramp(t, EGO_PL[1], EGO_PL[1] + 0.1)];
  const wv = whip([EGO_LAND].concat(EGO_LOCKS), t, 3.5, 2 * Math.PI * 4.5, 3.2);
  return [0.6 + hv[0] + wv, 0.6 + hv[1] + wv];
}
const KICKS = [
  AGG_LOCKS1.map((t) => [t, 1.4]).concat(AGG_LOCKS2.map((t) => [t, 2.4]), [[AGG_SLAM[0], 6], [AGG_SLAM[1], 6], [AGG_UNRACK + 0.2, 4], [AGG_DONE, 6]]),
  [[DISC_T1, 1.2]],
  [[EGO_B.relImpact, 3], [EGO_KICK, 5], [EGO_KICK + 0.55, 4.5], [EGO_RISE, 3], [EGO_PL[0], 3], [EGO_PL[1], 3], [EGO_LAND, 9], [EGO_BREAK, 7], [EGO_B.brkImpact, 9], [EGO_BREAK + 0.5, 4]].concat(EGO_LOCKS.map((t) => [t, 2])),
];
function shakeAt(i, t) {
  let x = 0, y = 0;
  KICKS[i].forEach(([tk, a], k) => {
    const dt = t - tk;
    if (dt >= 0 && dt < 1.2) { const m = a * Math.pow(0.86, dt * 60); x += m * noise(t * 31 + k * 3.3); y += m * noise(t * 29 + k * 7.1 + 50); }
  });
  let sus = 0; // sustained rumble during the screams and the rebirth
  if (i === 0) sus = 6.5 * win(t, AGG_SCREAM + 0.05, 13.7, 0.12);
  if (i === 2) sus = 2.5 * win(t, 6.15, 7.45, 0.12) + 1.2 * win(t, EGO_RISE, EGO_RISE + 1.55, 0.3);
  if (sus) { x += sus * noise(t * 43 + 11); y += sus * noise(t * 41 + 77); }
  return [x, y];
}

/* $1 vs $1,000,000 MINDSET — split screen, one life from 18 to 30 (34 s). Top: the $1 mindset (grey, cold room that rots).
   Bottom: the $1,000,000 mindset (gold, warm room that upgrades). Same body, same bed, same 6:00 alarm. Smash cuts every ~3.3 s,
   balance + age counters in each panel. Twist: VHS rewind to the same 18-year-old in the same bed — it was one person all along.
   Ends on the alarm ringing again (loops into the hook). Scene object SC is read by engine.js. */
'use strict';
const GLD = '#FFC83D', GREY = '#A9B2BD', RD = '#FF3B3B', GRN = '#3DFF7A';
const LW = 1032, LH = 690, LY = 330, LG = 20, LX = 24;
const S = 2.35, PF = FLOOR, KS = S / 1.45; // poses were authored at 1.45: buildPose scales body-relative targets by KS
const LL = [0, 1].map((i) => ({ i, C: CH[1], x: 0, color: i ? GLD : GREY }));

// ------------------------------------------------------------------ beats
const B = [0, 2.8, 6.0, 9.2, 12.4, 15.6, 19.2, 22.6, 26.6, 30.6, 34.0]; // hook, morning, payday, night, failure, age 25, temptation, age 30, rewind, end
const beatOf = (t) => { let k = 0; while (k < B.length - 2 && t >= B[k + 1]) k++; return k; };
const T_REW = 26.6, T_END = 30.6;
// HOOK = flash-forward: frame 0 opens on age 30 (eviction vs the $1,000,000), then a 0.8 s VHS rewind through all 12 years back to the 6:00 alarm.
// TS maps real time -> story time; INV maps a story time back (null when that story moment is cut).
const HK = 2.0, HR = 2.8, TS = (t) => { if (t < HK) return 23.6 + 0.75 * t; if (t < HR) return lerp(25.1, 0.8, sine((t - HK) / (HR - HK))); const s0 = t - HK; return s0 < T_REW ? s0 : s0 < T_REW + 1 ? s0 + 0.9 : s0 + 3.0; };
const INV = (s) => (s < 0.8 ? null : s < T_REW ? s + HK : s < T_REW + 0.9 ? null : s < T_REW + 1.9 ? s - 0.9 + HK : s < T_END ? null : s - 3.0 + HK);
const AGE = (t) => (t < 15.9 ? 18 : t < 22.9 ? 25 : t < T_REW + 1.2 ? 30 : t < T_REW + 1.9 ? Math.round(lerp(30, 18, ramp(t, T_REW + 1.2, T_REW + 1.9))) : 18);
const lin = (K, t) => { if (t <= K[0][0]) return K[0][1]; for (let k = 1; k < K.length; k++) if (t < K[k][0]) { const a = K[k - 1], b = K[k], u = sine((t - a[0]) / (b[0] - a[0])); return lerp(a[1], b[1], u); } return K[K.length - 1][1]; };
const BAL = [
  [[0, 0], [6.25, 0], [6.6, 1000], [7.5, 1000], [8.0, 20], [15.8, 20], [16.6, -12400], [20.4, -12400], [21.2, -15900], [23.0, -15900], [24.6, -48210], [T_REW + 1.2, -48210], [T_REW + 1.9, 0]],
  [[0, 0], [6.25, 0], [6.6, 1000], [8.6, 1000], [9.1, 1070], [15.8, 1070], [16.8, 84500], [23.0, 84500], [25.0, 1000000], [T_REW + 1.2, 1000000], [T_REW + 1.9, 0]],
];
const money = (v) => (v < 0 ? '-$' : '$') + Math.round(Math.abs(v)).toLocaleString('en-US');
const SAY = [ // [a, b, text, accent word]
  [[0.5, 2.7, '5 MORE MINUTES...'], [3.0, 5.9, 'JUST ONE MORE VIDEO'], [6.6, 9.1, 'NEW SHOES!'], [9.4, 12.3, 'ONE MORE GAME...'], [13.4, 15.5, 'I QUIT.', 'QUIT'],
    [16.2, 19.1, 'WHY ME?'], [19.8, 22.5, 'OMW!'], [23.2, 26.4, 'EVICTED.', 'EVICTED']],
  [[0.5, 2.7, "LET'S GO."], [3.0, 5.9, '100 REPS. EVERY DAY.'], [6.6, 9.1, 'PAY YOURSELF FIRST.'], [9.4, 12.3, 'LEARN A SKILL.'], [13.4, 15.5, 'AGAIN.', 'AGAIN'],
    [16.2, 19.1, "IT'S WORKING."], [19.8, 22.5, "CAN'T. BUILDING."], [23.2, 26.4, 'WORTH IT.', 'WORTH']],
];

// ------------------------------------------------------------------ rig
const hangV = (C, j) => hangOff(C, j ? 1 : -1);
function buildPose(L, sp) {
  const C = L.C, P = basePose(L), reach = (C.Lu + C.Lf) * 0.97;
  { const bx = sp.x || 0, ay = sp.py !== undefined ? sp.py : PF;
    if (sp.hands) sp.hands = sp.hands.map((h) => (h && h.w && !h.fur ? Object.assign({}, h, { w: [bx + (h.w[0] - bx) * KS, ay - (ay - h.w[1]) * KS] }) : h));
    if (sp.feet) sp.feet = sp.feet.map((f) => [bx + (f[0] - bx) * KS, f[1]]); if (sp.bob) sp.bob *= KS; }
  P.bar = 'none'; P.s = S; P.handW = [1, 1]; P.kneeOut = sp.ko === undefined ? 0.6 : sp.ko; P.d = sp.d || 0; P.lean = sp.lean || 0; P.roll = sp.roll || 0;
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
    const loc = (w) => cl([(w[0] - R1.sh[j][0]) / S, (R1.sh[j][1] - w[1]) / S, h.z === undefined ? 34 : h.z]);
    if (h.w && h.v) return cl(arcLerp(loc(h.w), h.v, h.k));
    if (h.w) return loc(h.w);
    return cl(h.v);
  });
  return { P, R: rig(L, C, P), grip: (sp.hands || []).map((h) => !!(h && h.w && !(h.k > 0.5))) };
}
// poses (front-facing room, x = world x of the body)
const DESK_X = 270, BED_X = -300, SEAT = PF - 150;
const stand = (x, o = {}) => Object.assign({ x, ground: PF, feet: [[x - 30, PF], [x + 30, PF]], eyes: 'angry', mouth: 0.06 }, o);
const sit = (x, o = {}) => Object.assign({ x, py: SEAT, d: 1, ko: 0.25, feet: [[x - 24, PF], [x + 24, PF]], eyes: 'angry' }, o);
function poseOf(i, t) {
  const k = beatOf(t), u = t - B[k], top = i === 0;
  const blink = blinkAt(t + i * 1.3, 3.4, 0.14);
  switch (k) {
    case 1: if (top) { // sits on the bed scrolling his phone
      const th = 0.5 + 0.5 * Math.sin(t * 9); return sit(BED_X + 70, { hands: [{ w: [BED_X + 58, PF - 215] }, { w: [BED_X + 84, PF - 215 - 6 * th] }], hp: 0.45, eyes: 'dull', mouth: 0.04, blink, prop: 'phone' }); }
      { const c = (t * 2.2) % 1, up = Math.sin(Math.PI * c); // jumping jacks
        return stand(0, { feet: [[-30 - 34 * up, PF], [30 + 34 * up, PF]], hands: [0, 1].map((j) => ({ v: arcLerp(hangV(LL[i].C, j), [(j ? 1 : -1) * 26, 60, 8], up) })), mouth: 0.25, eyes: 'angry', blink, sweat: 1, bob: -14 * up }); }
    case 2: { const buy = ramp(u, 1.0, 1.5);
      if (top) return stand(0, { hands: [{ w: [-46, lerp(PF - 250, PF - 400, buy)] }, { w: [46, lerp(PF - 250, PF - 400, buy)] }], mouth: 0.2 + 0.4 * buy, eyes: buy > 0.5 ? 'scream' : 'angry', hp: -0.3 * buy, blink, prop: 'box' });
      const drop = (u * 1.6) % 1; return stand(0, { hands: [{ w: [-24, PF - 185] }, { w: [lerp(30, 4, sine(drop / 0.5)), lerp(PF - 240, PF - 210, sine(drop / 0.5))] }], hp: 0.35, blink, prop: 'jar' }); }
    case 3: if (top) { const fl = Math.sin(t * 30) > 0; return sit(DESK_X, { hands: [{ w: [DESK_X - 30, PF - 250 + (fl ? 3 : 0)] }, { w: [DESK_X + 30, PF - 250] }], hp: 0.15, eyes: u > 1.8 ? 'dull' : 'scream', mouth: 0.3, blink: u > 2.4 ? 0.6 : blink, prop: 'pad' }); }
      return sit(DESK_X, { hands: [0, 1].map((j) => ({ w: [DESK_X + (j ? 44 : -44), PF - 214 - 6 * Math.abs(Math.sin(t * 22 + j * 1.7))], fur: 1 })), hp: 0.25, eyes: 'angry', blink });
    case 4: { const read = u < 1.0, slump = ramp(u, 1.0, 1.4);
      if (top) return stand(0, { hands: read ? [{ w: [-34, PF - 225] }, { w: [34, PF - 225] }] : ['hang', 'hang'], hp: lerp(0.3, 0.75, slump), sh: -4 * slump, eyes: read ? 'scream' : 'dull', mouth: 0.15, blink, prop: read ? 'letter' : null, lean: 0.1 * slump });
      const fist = ramp(u, 1.3, 1.6); return stand(0, { hands: read ? [{ w: [-34, PF - 225] }, { w: [34, PF - 225] }] : [{ w: [-14, PF - 200] }, { v: arcLerp([20, -20, 34], [18, 60, 14], fist) }], hp: read ? 0.3 : -0.2, eyes: 'angry', mouth: 0.1 + 0.4 * fist, blink, prop: read ? 'letter' : u < 1.3 ? 'ball' : null }); }
    case 5: if (top) return sit(BED_X + 70, { hands: [{ w: [BED_X + 60, PF - 200 - 30 * Math.abs(Math.sin(t * 3))] }, 'hang'], hp: 0.2, eyes: 'dull', mouth: 0.25 * Math.abs(Math.sin(t * 6)), blink, prop: 'noodle' });
      return sit(DESK_X, { hands: [0, 1].map((j) => ({ w: [DESK_X + (j ? 44 : -44), PF - 214 - 6 * Math.abs(Math.sin(t * 24 + j * 1.7))], fur: 1 })), hp: 0.2, eyes: 'angry', blink, mouth: 0.08 });
    case 6: { const go = ramp(u, 1.1, 1.3);
      if (top) { if (u > 1.9) return null; return stand(lerp(0, 380 / KS, ein(ramp(u, 1.3, 1.9))), { hands: [{ w: [-22 + lerp(0, 380 / KS, ein(ramp(u, 1.3, 1.9))), PF - 215] }, go > 0.5 ? { v: [24, 64, 6] } : { w: [22 + lerp(0, 380 / KS, ein(ramp(u, 1.3, 1.9))), PF - 215] }], hp: 0.3 - 0.6 * go, eyes: go > 0.5 ? 'scream' : 'angry', mouth: 0.6 * go, blink, prop: 'phone2' }); }
      const done = ramp(u, 1.6, 2.0); return done < 1 ? stand(0, { hands: [{ w: [-22, PF - 215] }, { w: [22, PF - 215 - 6 * Math.abs(Math.sin(t * 20))] }], hp: 0.35, blink, prop: 'phone2' }) : sit(DESK_X, { hands: [0, 1].map((j) => ({ w: [DESK_X + (j ? 44 : -44), PF - 214 - 6 * Math.abs(Math.sin(t * 22 + j))], fur: 1 })), hp: 0.25, blink }); }
    case 7: if (top) return sit(BED_X + 70, { hands: ['hang', 'hang'], hp: 0.7, sh: -5, eyes: 'dull', blink: 0.4, mouth: 0.05 });
      return stand(-60, { hands: [{ w: [-140, PF - 240] }, { w: [20, PF - 238] }], hy: 0, hp: -0.15, eyes: 'angry', blink, mouth: 0.04, back: true });
    default: return null; // in bed (0, 8, 9): drawn as a head on the pillow under the blanket
  }
}
const SCACHE = new Map();
function laneState(i, t) {
  const key = i * 1e6 + Math.round(t * 600); if (SCACHE.has(key)) return SCACHE.get(key); if (SCACHE.size > 4000) SCACHE.clear();
  const sp = poseOf(i, t); let out = null;
  if (sp) { sp.sh = (sp.sh || 0) + 1.4 * Math.sin(t * 2.3 + i * 1.7); sp.hr = (sp.hr || 0) + 0.03 * Math.sin(t * 0.9 + i); }
  if (sp) { out = Object.assign(buildPose(LL[i], sp), { sp }); if (sp.bob) out.R = shiftR(out.R, sp.bob); }
  SCACHE.set(key, out); return out;
}
function shiftR(R, dy) { const o = Object.assign({}, R); for (const k of ['head', 'sc', 'pel']) o[k] = [R[k][0], R[k][1] + dy]; for (const k of ['sh', 'el', 'hand', 'hp', 'kn']) o[k] = R[k].map((p) => [p[0], p[1] + dy]); return o; }

// ------------------------------------------------------------------ drawing helpers
const PIC = { tw: 16, aw: 5.2, lw: 6.2 };
function drawGuy(i, St, t) {
  const R = St.R, P = St.P, s = R.s, rc = i ? GLD : GREY, top = [R.sc[0] + (R.pel[0] - R.sc[0]) * 0.08, R.sc[1] + (R.pel[1] - R.sc[1]) * 0.08];
  const body = (o, col) => { ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (let j = 0; j < 2; j++) { seg(R.hp[j], R.kn[j], PIC.lw * s + o, col); seg(R.kn[j], R.an[j], (PIC.lw - 0.6) * s + o, col); seg(R.an[j], R.toe[j], 4.6 * s + o, col); }
    seg(top, R.pel, PIC.tw * s + o, col);
    for (let j = 0; j < 2; j++) { seg(R.sh[j], R.el[j], PIC.aw * s + o, col); seg(R.el[j], R.hand[j], (PIC.aw - 0.4) * s + o, col); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(R.hand[j][0], R.hand[j][1], 3.6 * s + o / 2, 0, 6.283); ctx.fill(); } };
  { ctx.save(); ctx.translate((R.sc[0] + R.pel[0]) / 2 + 10, PF - 6); ctx.scale(1, 0.18); const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 90); g.addColorStop(0, 'rgba(0,0,0,0.5)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 90, 0, 6.283); ctx.fill(); ctx.restore(); }
  glow(rc, 3, 0.5); body(3, rgba(rc, 0.95)); ctx.fillStyle = rgba(rc, 0.95); ctx.beginPath(); ctx.arc(R.head[0], R.head[1], R.C.R * s + 1.5, 0, 6.283); ctx.fill(); noGlow();
  { const g = ctx.createLinearGradient(R.head[0] - 40, R.head[1] - 20, R.pel[0] + 40, R.pel[1] + 80); g.addColorStop(0, i ? '#3A3020' : '#2A3038'); g.addColorStop(1, '#0B0D11'); body(0, g); }
  if (St.sp.back) { ctx.beginPath(); ctx.arc(R.head[0], R.head[1], R.C.R * s, 0, 6.283); ctx.fillStyle = '#0B0B0E'; ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = rgba(rc, 1); ctx.stroke(); }
  else drawHead(R, rc, 0.6, P);
  if (St.sp.sweat) for (let k = 0; k < 5; k++) { const ph = (t * 1.7 + hash(k)) % 1, sg = k % 2 ? 1 : -1; ctx.fillStyle = `rgba(170,220,255,${0.8 * (1 - ph)})`; ctx.beginPath(); ctx.ellipse(R.head[0] + sg * (16 + 30 * ph), R.head[1] - 10 + 60 * ph * ph, 2.2, 3.6, 0, 0, 6.283); ctx.fill(); }
}
function rr(x, y, w, h, r, fill, stroke, lw = 2) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.stroke(); } }
function label(s, x, y, size, col, a = 1, align = 'center') { ctx.save(); ctx.globalAlpha = a; ctx.font = `${size}px Anton`; ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.9)'; ctx.lineWidth = size * 0.18; ctx.strokeText(s, x, y); ctx.fillStyle = col; ctx.fillText(s, x, y); ctx.restore(); }
// props held in the hands (drawn after the figure)
function drawProp(St, t, i) {
  const R = St.R, p = St.sp.prop, hm = [(R.hand[0][0] + R.hand[1][0]) / 2, (R.hand[0][1] + R.hand[1][1]) / 2];
  if (p === 'phone' || p === 'phone2') { const x = p === 'phone' ? R.hand[0][0] + 12 : hm[0], y = p === 'phone' ? R.hand[0][1] - 10 : hm[1] - 8;
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createRadialGradient(x, y, 4, x, y, 120); g.addColorStop(0, 'rgba(120,170,255,0.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(x - 120, y - 120, 240, 240); ctx.restore();
    rr(x - 13, y - 22, 26, 44, 5, '#11151C', '#6E7A8A', 2); rr(x - 10, y - 18, 20, 34, 3, '#8FB4FF'); }
  if (p === 'box') { rr(hm[0] - 70, hm[1] - 44, 140, 60, 6, '#E8492E', '#7A1A0C', 3); label('KICKS', hm[0], hm[1] - 14, 26, '#FFFFFF'); label('-$980', hm[0], hm[1] - 72, 30, RD, sat((t - 7.2) / 0.2)); }
  if (p === 'jar') { const x = R.hand[0][0] + 4, y = R.hand[0][1] - 30; ctx.save(); ctx.globalAlpha = 0.9; rr(x - 32, y - 40, 64, 80, 12, 'rgba(170,230,255,0.18)', 'rgba(220,245,255,0.8)', 2.5); ctx.restore();
    for (let k = 0; k < 6 + Math.floor(ramp(t, 6.4, 9.2) * 8); k++) { ctx.fillStyle = GLD; ctx.beginPath(); ctx.ellipse(x - 22 + (k % 4) * 15, y + 32 - Math.floor(k / 4) * 7, 8, 3.5, 0, 0, 6.283); ctx.fill(); ctx.strokeStyle = '#8A6A10'; ctx.lineWidth = 1; ctx.stroke(); }
    label('INVEST', x, y - 4, 20, '#FFFFFF'); const c = R.hand[1]; ctx.fillStyle = GLD; ctx.beginPath(); ctx.arc(c[0], c[1] + 6, 8, 0, 6.283); ctx.fill(); }
  if (p === 'pad') { rr(hm[0] - 34, hm[1] - 12, 68, 26, 12, '#2B2F38', '#596273', 2); }
  if (p === 'letter') { ctx.save(); ctx.translate(hm[0], hm[1] - 30); rr(-58, -40, 116, 80, 3, '#F2EEE4', '#B8B2A4', 2); for (let k = 0; k < 4; k++) rr(-46, -28 + k * 11, 70 - 12 * (k % 2), 3, 1, '#9C978C');
    const st = sat((t - B[4] - 0.35) / 0.12); if (st > 0) { ctx.rotate(-0.2); ctx.globalAlpha = st; ctx.scale(lerp(1.6, 1, st), lerp(1.6, 1, st)); rr(-52, -14, 104, 30, 4, null, RD, 3); label('REJECTED', 0, 1, 22, RD); } ctx.restore(); }
  if (p === 'ball') { ctx.fillStyle = '#E8E2D4'; ctx.beginPath(); ctx.arc(R.hand[0][0] + 6, R.hand[0][1] - 4, 14, 0, 6.283); ctx.fill(); ctx.strokeStyle = '#9C978C'; ctx.lineWidth = 1.5; ctx.stroke(); }
  if (p === 'noodle') { const x = R.hand[0][0], y = R.hand[0][1]; rr(x - 18, y - 4, 36, 30, 5, '#F4F1EA', '#A39E92', 2); rr(x - 18, y + 4, 36, 6, 1, RD); }
}

// ------------------------------------------------------------------ the room (one room, two fates)
function roomRot(i, t) { return i ? 0 : sat((t - 12.4) / 14); } // how far the $1 room has decayed
function roomUp(i, t) { return i ? (t < 15.6 ? 0 : t < 22.6 ? 1 : 2) * (t < T_REW + 1.3 ? 1 : 0) : 0; } // bottom room upgrades: 0 student, 1 studio, 2 penthouse
function night(t) { const k = beatOf(t); return k === 3 ? 1 : k === 0 || k >= 8 ? 0.65 : 0; }
function drawRoom(i, t, vis) {
  const k = beatOf(t), rot = roomRot(i, t) * (t < T_REW + 1.3 ? 1 : 0), up = roomUp(i, t), nt = night(t);
  const base = i ? mixc('#3A2E22', '#4A3A26', up / 2) : mixc('#2C333B', '#1A1D21', rot);
  { const g = ctx.createLinearGradient(0, PF - 720, 0, PF); g.addColorStop(0, rgba(mixc(base, '#000000', 0.35 + 0.35 * nt), 1)); g.addColorStop(1, rgba(mixc(base, '#000000', 0.1 + 0.4 * nt), 1)); ctx.fillStyle = g; ctx.fillRect(-700, PF - 900, 1400, 900); }
  for (let x = -640; x < 640; x += 64) { ctx.fillStyle = `rgba(255,255,255,${0.025})`; ctx.fillRect(x, PF - 900, 2, 900); } // wallpaper stripes
  if (rot > 0.3) for (let k = 0; k < 6; k++) { ctx.fillStyle = `rgba(20,24,18,${0.35 * rot})`; ctx.beginPath(); ctx.ellipse(-500 + k * 190 + 40 * hash(k), PF - 600 + 180 * hash(k * 3), 60 + 40 * hash(k * 2), 30 + 20 * hash(k), 0, 0, 6.283); ctx.fill(); } // damp stains
  // window (city skyline in the penthouse)
  { const wide = up === 2, wx = wide ? -560 : -110, ww = wide ? 1120 : 220, wy = wide ? PF - 760 : PF - 560, wh = wide ? 700 : 210;
    const day = 1 - nt, sky = ctx.createLinearGradient(0, wy, 0, wy + wh); sky.addColorStop(0, rgba(wide ? '#FF9A4A' : mixc('#0A1022', i ? '#7FB6E8' : '#8A98A8', day), 1)); sky.addColorStop(1, rgba(wide ? '#FFD98A' : mixc('#141A2C', i ? '#F2D6A8' : '#A6ADB4', day), 1));
    ctx.fillStyle = sky; ctx.fillRect(wx, wy, ww, wh);
    if (wide) { const hz = wy + wh - 150; // far skyline sits on a hazy horizon well below eye level
      for (let L2 = 0; L2 < 2; L2++) for (let k = 0; k < 34; k++) { const bw = 16 + 26 * hash(k + L2 * 50), bh = (L2 ? 60 : 30) + (L2 ? 170 : 90) * hash(k * 2.3 + L2), bx = wx + k * 34 + L2 * 13;
        ctx.fillStyle = L2 ? 'rgba(52,36,48,0.95)' : 'rgba(120,80,90,0.55)'; ctx.fillRect(bx, hz - bh, bw, bh);
        if (L2) for (let q = 0; q < 10; q++) if (hash(k * 7 + q) > 0.45) { ctx.fillStyle = 'rgba(255,214,140,0.75)'; ctx.fillRect(bx + 3 + (q % 2) * (bw / 2), hz - bh + 8 + Math.floor(q / 2) * 14, 4, 6); } }
      const gg = ctx.createLinearGradient(0, hz, 0, wy + wh); gg.addColorStop(0, 'rgba(90,60,70,1)'); gg.addColorStop(1, 'rgba(40,28,36,1)'); ctx.fillStyle = gg; ctx.fillRect(wx, hz, ww, wy + wh - hz);
      for (let q = 0; q < 60; q++) { ctx.fillStyle = `rgba(255,${200 + 40 * hash(q)},150,${0.5 + 0.4 * Math.sin(t * 3 + q)})`; ctx.fillRect(wx + ww * hash(q * 1.3), hz + 10 + (wy + wh - hz - 20) * hash(q * 2.9), 3, 2); }
      ctx.fillStyle = 'rgba(255,190,120,0.25)'; ctx.fillRect(wx, hz - 30, ww, 30);
      ctx.fillStyle = '#16110E'; for (let q = 0; q <= 4; q++) ctx.fillRect(wx + q * ww / 4 - 7, wy, 14, wh); ctx.fillRect(wx, wy + wh - 10, ww, 14); }
    else if (nt > 0.5) { ctx.fillStyle = 'rgba(255,255,230,0.9)'; ctx.beginPath(); ctx.arc(wx + 160, wy + 50, 18, 0, 6.283); ctx.fill(); }
    ctx.strokeStyle = i ? '#2A2016' : '#15181C'; ctx.lineWidth = 10; ctx.strokeRect(wx, wy, ww, wh); if (!wide) { ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(wx + ww / 2, wy); ctx.lineTo(wx + ww / 2, wy + wh); ctx.moveTo(wx, wy + wh / 2); ctx.lineTo(wx + ww, wy + wh / 2); ctx.stroke(); } }
  // calendar with the age
  if (up < 2) { const cx = -250, cy = PF - 380; rr(cx - 50, cy - 50, 100, 104, 6, '#EDE8DD', '#8F8A80', 2); rr(cx - 50, cy - 50, 100, 26, 6, i ? '#C0392B' : '#6B7480'); label('AGE', cx, cy - 37, 18, '#FFFFFF'); label(String(AGE(t)), cx, cy + 16, 46, '#1A1A1A'); }
  // floor
  { const g = ctx.createLinearGradient(0, PF, 0, PF + 160); g.addColorStop(0, i ? (up === 2 ? '#C9B79A' : '#5A4632') : '#3A3D40'); g.addColorStop(1, '#0B0B0C'); ctx.fillStyle = g; ctx.fillRect(-700, PF, 1400, 200); ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-700, PF - 4, 1400, 6); }
  if (up === 2) { rr(-520, PF - 150, 300, 80, 18, '#3B3B44'); rr(-540, PF - 200, 340, 70, 22, '#4A4A55'); rr(-555, PF - 170, 40, 120, 14, '#4A4A55'); rr(-225, PF - 170, 40, 120, 14, '#4A4A55'); rr(-500, PF - 70, 12, 70, 2, '#111'); rr(-250, PF - 70, 12, 70, 2, '#111');
    rr(-420, PF - 200, 70, 50, 12, GLD); rr(420, PF - 120, 80, 120, 10, '#E8E2D4'); for (let q = 0; q < 7; q++) { ctx.fillStyle = q % 2 ? '#2F7A3A' : '#3D9A48'; ctx.beginPath(); ctx.ellipse(460 + (q - 3) * 18, PF - 170 - 50 * (1 - Math.abs(q - 3) / 3), 16, 60, (q - 3) * 0.3 + 0.04 * Math.sin(t * 1.5 + q), 0, 6.283); ctx.fill(); } }
  // door + eviction notice
  if (up < 2) { rr(-120 + 520, PF - 430, 0, 0, 0); }
  // bed (left)
  if (up < 2) { rr(BED_X - 220, PF - 270, 26, 270, 4, i ? '#6B4A2E' : '#2E3238'); rr(BED_X - 210, PF - 150, 400, 70, 10, i ? '#D9CDB8' : mixc('#9AA2AA', '#6E6A5E', rot).map((v) => v | 0) && rgba(mixc('#9AA2AA', '#6E6A5E', rot), 1)); rr(BED_X - 205, PF - 90, 390, 90, 4, i ? '#5A3F27' : '#25282C'); rr(BED_X - 190, PF - 178, 90, 36, 14, '#F1EDE6', '#B8B2A6', 2); }
  // desk (right) with laptop / monitors
  if (up < 2) { rr(DESK_X - 70, SEAT - 10, 140, 18, 6, i ? '#3B2A1C' : '#202327'); rr(DESK_X - 60, SEAT + 8, 10, PF - SEAT - 8, 2, '#111'); rr(DESK_X + 50, SEAT + 8, 10, PF - SEAT - 8, 2, '#111'); rr(DESK_X - 70, SEAT - 150, 140, 140, 10, i ? '#4A3424' : '#2A2D32'); } // chair
}
// ------------------------------------------------------------------ set dressing that makes the two rooms feel lived in
function drawDecor(i, t, k) {
  const rot = roomRot(i, t) * (t < T_REW + 1.3 ? 1 : 0), up = roomUp(i, t), nt = night(t), pent = up === 2;
  // rug
  if (!pent) { ctx.save(); ctx.translate(30, PF + 14); ctx.scale(1, 0.12); ctx.fillStyle = i ? '#7A2A22' : mixc('#3E4650', '#2C2A24', rot) && rgba(mixc('#3E4650', '#2C2A24', rot), 1); ctx.beginPath(); ctx.arc(0, 0, 230, 0, 6.283); ctx.fill();
    ctx.strokeStyle = i ? 'rgba(255,200,120,0.5)' : 'rgba(0,0,0,0.3)'; ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(0, 0, 190, 0, 6.283); ctx.stroke(); ctx.restore(); }
  // curtains (sway a little)
  if (!pent) for (const sg of [-1, 1]) { const x0 = sg * 112, sw = 4 * Math.sin(t * 1.3 + sg), g = ctx.createLinearGradient(x0, 0, x0 + sg * 60, 0); const c = i ? '#8C3B2E' : mixc('#4A5560', '#383A36', rot);
    g.addColorStop(0, rgba(c, 1)); g.addColorStop(0.5, rgba(mixc(c, '#000000', 0.35), 1)); g.addColorStop(1, rgba(c, 1)); ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(x0, PF - 590); ctx.lineTo(x0 + sg * 62, PF - 590); ctx.quadraticCurveTo(x0 + sg * 70 + sw, PF - 450, x0 + sg * 58 + sw * 1.5, PF - 320); ctx.lineTo(x0 + sg * 6 + sw * 1.5, PF - 320); ctx.quadraticCurveTo(x0 + sg * 18, PF - 450, x0, PF - 590); ctx.fill();
    rr(-190, PF - 600, 380, 10, 5, '#1A1A1A'); }
  // wall: top = crooked game poster, bottom = goals board
  if (!pent) { ctx.save(); ctx.translate(-430, PF - 370);
    if (!i) { ctx.rotate(-0.08 - 0.1 * rot); rr(-60, -80, 120, 160, 4, '#2A1A3A', '#111', 3); label('GAME', 0, -40, 30, '#FF4FD8'); label('ON', 0, -6, 30, '#4FE3FF'); ctx.fillStyle = '#FF4FD8'; ctx.beginPath(); ctx.moveTo(-30, 60); ctx.lineTo(0, 20); ctx.lineTo(30, 60); ctx.fill(); if (rot > 0.5) { ctx.fillStyle = 'rgba(0,0,0,0.6)'; ctx.beginPath(); ctx.moveTo(60, -80); ctx.lineTo(20, -80); ctx.lineTo(60, -40); ctx.fill(); } }
    else { rr(-90, -70, 180, 140, 6, '#B8865A', '#5A3A1C', 4); const notes = [['1M', GLD], ['GYM', '#7FD0FF'], ['READ', '#9DFF9D'], ['5AM', '#FFB0B0']]; notes.forEach(([n, c], q) => { ctx.save(); ctx.translate(-45 + (q % 2) * 90, -28 + Math.floor(q / 2) * 62); ctx.rotate((hash(q) - 0.5) * 0.3); rr(-32, -22, 64, 44, 2, c); label(n, 0, 1, 20, '#1A1A1A'); ctx.restore(); });
      for (let q = 0; q < 4; q++) { ctx.fillStyle = RD; ctx.beginPath(); ctx.arc(-45 + (q % 2) * 90, -46 + Math.floor(q / 2) * 62, 4, 0, 6.283); ctx.fill(); }
      const done = Math.floor(ramp(t, 3, 24) * 4); for (let q = 0; q < done; q++) { ctx.strokeStyle = '#1FAF4A'; ctx.lineWidth = 5; ctx.beginPath(); const x = -45 + (q % 2) * 90 + 18, y = -28 + Math.floor(q / 2) * 62 + 6; ctx.moveTo(x - 8, y); ctx.lineTo(x - 2, y + 7); ctx.lineTo(x + 10, y - 9); ctx.stroke(); } }
    ctx.restore(); }
  // shelf above the desk: books and trophy grow below, cans pile up above
  if (!pent) { rr(110, PF - 400, 300, 10, 3, i ? '#5A3A22' : '#2A2D31');
    if (i) { const nb = 4 + Math.floor(ramp(t, 3, 22) * 9); for (let q = 0; q < nb; q++) { const h = 44 + 16 * hash(q * 3.3); rr(120 + q * 18, PF - 400 - h, 15, h, 2, ['#C0392B', '#2E86C1', '#F1C40F', '#27AE60', '#8E44AD'][q % 5]); }
      if (up >= 1) { ctx.fillStyle = GLD; ctx.beginPath(); ctx.moveTo(360, PF - 400); ctx.lineTo(380, PF - 400); ctx.lineTo(376, PF - 420); ctx.lineTo(364, PF - 420); ctx.fill(); ctx.beginPath(); ctx.arc(370, PF - 438, 16, 0, Math.PI); ctx.fill(); rr(352, PF - 454, 36, 6, 2, GLD); } }
    else { const nc = 1 + Math.floor((ramp(t, 3, 24) + rot) * 6); for (let q = 0; q < nc; q++) rr(122 + q * 26, PF - 428, 18, 28, 4, q % 3 ? '#7A8C3A' : '#B0302A', '#222', 1.5); } }
  // wall clock: hands race at every time jump
  if (!pent) { const cx = 520, cy = PF - 470, spin = B.slice(1).reduce((a, b) => a + 6.283 * 3 * eout(sat((t - b + 0.35) / 0.35)), 0), hr = t * 0.05 + spin / 12, mn = t * 0.6 + spin;
    ctx.fillStyle = '#E9E4D8'; ctx.beginPath(); ctx.arc(cx, cy, 38, 0, 6.283); ctx.fill(); ctx.lineWidth = 5; ctx.strokeStyle = '#1A1A1A'; ctx.stroke();
    for (let q = 0; q < 12; q++) { const a = q / 12 * 6.283; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * 30, cy + Math.sin(a) * 30); ctx.lineTo(cx + Math.cos(a) * 34, cy + Math.sin(a) * 34); ctx.stroke(); }
    ctx.lineCap = 'round'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.sin(hr) * 18, cy - Math.cos(hr) * 18); ctx.stroke(); ctx.lineWidth = 2.5; ctx.strokeStyle = RD; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.sin(mn) * 28, cy - Math.cos(mn) * 28); ctx.stroke(); }
  // ceiling lamp: warm pool of light; in the $1 room it starts to flicker as the place rots
  { const lx = pent ? 0 : 0, on = !i && rot > 0.25 ? (hash(Math.floor(t * 14)) > 0.12 + 0.25 * rot ? 1 : 0.25) : 1, a = (0.1 + 0.12 * nt) * on;
    ctx.strokeStyle = '#111'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(lx, PF - 900); ctx.lineTo(lx, PF - 622); ctx.stroke();
    ctx.fillStyle = i ? '#2A2018' : '#1D2024'; ctx.beginPath(); ctx.moveTo(lx - 22, PF - 624); ctx.lineTo(lx + 22, PF - 624); ctx.lineTo(lx + 48, PF - 592); ctx.lineTo(lx - 48, PF - 592); ctx.fill();
    ctx.fillStyle = `rgba(255,${i ? 214 : 236},${i ? 150 : 200},${0.4 + 0.6 * on})`; ctx.beginPath(); ctx.arc(lx, PF - 590, 9, 0, 6.283); ctx.fill();
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, PF - 592, 0, PF); g.addColorStop(0, `rgba(255,${i ? 190 : 225},${i ? 120 : 190},${a})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(lx - 46, PF - 592); ctx.lineTo(lx + 46, PF - 592); ctx.lineTo(lx + 330, PF); ctx.lineTo(lx - 330, PF); ctx.fill(); ctx.restore(); }
  // dust in the window light
  { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (let q = 0; q < 26; q++) { const ph = (t * (0.03 + 0.04 * hash(q * 1.9)) + hash(q * 4.1)) % 1, x = -160 + 320 * hash(q * 2.7) + 30 * Math.sin(t * 0.7 + q), y = PF - 560 + 520 * ph;
    ctx.fillStyle = `rgba(255,240,210,${0.22 * Math.sin(Math.PI * ph)})`; ctx.beginPath(); ctx.arc(x, y, 1.5 + 1.5 * hash(q), 0, 6.283); ctx.fill(); } ctx.restore(); }
}
// beat-specific motion graphics drawn in the world
function bubble(x, y, txt, col, a, tail = 1) { if (a <= 0) return; ctx.save(); ctx.globalAlpha = a; ctx.font = '26px Anton'; const w = ctx.measureText(txt).width + 34; ctx.translate(x, y); ctx.scale(0.8 + 0.2 * eout(a), 0.8 + 0.2 * eout(a));
  rr(-w / 2, -26, w, 52, 18, col); ctx.beginPath(); ctx.moveTo(-10 * tail, 24); ctx.lineTo(-24 * tail, 42); ctx.lineTo(4 * tail, 24); ctx.fill(); ctx.fillStyle = '#0B0B0E'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, 1); ctx.restore(); }
function drawBeatFx(i, t, k, St) {
  const u = t - B[k];
  // payday: the $1 guy's cash flies off as bills; the $1M guy's coins clink in
  if (k === 2 && i === 0 && u > 1.2) for (let q = 0; q < 14; q++) { const s0 = (u - 1.2 - q * 0.05); if (s0 < 0 || s0 > 1.4) continue; const x = (hash(q) - 0.5) * 120 + (hash(q * 2) - 0.5) * 700 * s0, y = PF - 420 - 420 * s0 + 260 * s0 * s0;
    ctx.save(); ctx.translate(x, y); ctx.rotate(s0 * 8 * (hash(q * 3) - 0.5)); ctx.scale(1, Math.cos(s0 * 9 + q)); rr(-22, -11, 44, 22, 2, '#5DAA5D', '#2E6B2E', 2); label('$', 0, 1, 16, '#E8FFE8'); ctx.restore(); }
  // night: VICTORY/DEFEAT flashes over the game, SKILL bar fills over the course
  if (k === 3 && i === 0) { const w = Math.floor(u / 0.7) % 2; label(w ? 'DEFEAT' : 'VICTORY!', DESK_X, PF - 320 - 6 * Math.sin(u * 9), 44, w ? RD : '#4FE3FF', 0.6 + 0.4 * Math.sin(u * 14)); label('2:47 AM', DESK_X - 230, PF - 330, 30, '#9AA3AE'); }
  if (k === 3 && i === 1) { const f = ramp(u, 0.2, 3.0); rr(DESK_X - 120, PF - 330, 240, 30, 15, 'rgba(8,10,14,0.85)', GLD, 2); rr(DESK_X - 116, PF - 326, 232 * f, 22, 11, GRN); label('SKILL ' + Math.round(f * 100) + '%', DESK_X, PF - 362, 30, '#FFFFFF'); label('10:30 PM', DESK_X - 230, PF - 330, 30, '#9AA3AE'); }
  // age 25: bills pile up on one side, clients ping on the other
  if (k === 5 && i === 0) { const n = Math.floor(ramp(u, 0, 3) * 6); for (let q = 0; q < n; q++) { ctx.save(); ctx.translate(40 + q * 22, PF - 10 - q * 9); ctx.rotate((hash(q) - 0.5) * 0.5); rr(-40, -16, 80, 32, 2, '#F2EEE4', '#8F8A80', 1.5); label('OVERDUE', 0, 1, 16, RD); ctx.restore(); } }
  if (k === 5 && i === 1) for (let q = 0; q < 4; q++) { const s0 = u - 0.4 - q * 0.8; if (s0 < 0 || s0 > 1.2) continue; label('+$5,000', DESK_X + (q % 2 ? 140 : -140), PF - 300 - 100 * eout(s0 / 1.2), 34, GRN, 1 - ramp(s0, 0.7, 1.2)); label('NEW CLIENT', DESK_X + (q % 2 ? 140 : -140), PF - 272 - 100 * eout(s0 / 1.2), 20, '#FFFFFF', 1 - ramp(s0, 0.7, 1.2)); }
  // temptation: the chat
  if (k === 6 && St) { const h = St.R.head; if (u > 0.3 && u < 0.7) { const d = Math.floor(u * 8) % 3; bubble(h[0] + 150, h[1] - 30, '•'.repeat(d + 1), '#E9ECF1', 1); }
    bubble(h[0] + 170, h[1] - 30, 'PARTY TONIGHT??', '#E9ECF1', sat((u - 0.7) / 0.15) * (1 - ramp(u, 2.6, 2.9)));
    bubble(h[0] - 150, h[1] + 40, i ? "CAN'T. BUILDING." : 'OMW!! 🍻'.replace(' 🍻', ''), i ? GLD : '#7FD0FF', sat((u - 1.2) / 0.15) * (1 - ramp(u, 2.6, 2.9)), -1); }
}
// floating balance deltas beside the counter (screen space)
const DELTA = [[[6.6, '+$1,000', GRN], [7.9, '-$980', RD], [16.3, '-$12,420', RD], [21.0, '-$3,500', RD], [23.8, '-$32,310', RD]], [[6.6, '+$1,000', GRN], [9.0, '+$70', GRN], [16.4, '+$83,430', GRN], [24.0, '+$915,500', GLD]]];
function drawDeltas(i, t, v) { for (const [a, s, c] of DELTA[i]) { const u = t - a; if (u < 0 || u > 1.1) continue; label(s, v.x + v.w - 40, v.y + 150 - 40 * eout(u / 1.1), 40, c, 1 - ramp(u, 0.7, 1.1), 'right'); } }
function drawDeskFront(i, t) { // desk in front of the seated body
  const up = roomUp(i, t), rot = roomRot(i, t) * (t < T_REW + 1.3 ? 1 : 0), k = beatOf(t); if (up === 2) return;
  rr(DESK_X - 200, PF - 200, 400, 22, 4, i ? '#7A5536' : '#3C4046', 'rgba(0,0,0,0.5)', 2); rr(DESK_X - 190, PF - 178, 18, 178, 2, '#151515'); rr(DESK_X + 172, PF - 178, 18, 178, 2, '#151515');
  const lit = k === 3 || k === 5 || (k === 6 && t > B[6] + 1.6);
  if (i && up === 1) for (const dx of [-150, 150]) { rr(DESK_X + dx - 70, PF - 340, 140, 96, 6, '#0E1117', '#3A4250', 3); rr(DESK_X + dx - 62, PF - 332, 124, 80, 3, lit ? '#1E3A5A' : '#0E1117'); if (lit) for (let q = 0; q < 6; q++) rr(DESK_X + dx - 54, PF - 324 + q * 12, 40 + 60 * hash(q + dx + Math.floor(t * 4)), 4, 2, q % 2 ? GRN : '#7FB6FF'); rr(DESK_X + dx - 6, PF - 246, 12, 46, 2, '#222'); }
  else { ctx.save(); ctx.translate(DESK_X, PF - 202); rr(-55, -50, 110, 50, 5, i ? '#C9CCD2' : '#1B1E24', '#555', 2); ctx.fillStyle = i ? '#8C9099' : '#333'; ctx.beginPath(); ctx.arc(0, -25, 7, 0, 6.283); ctx.fill(); if (!i && k === 3) { ctx.globalCompositeOperation = 'lighter'; const fl = Math.sin(t * 40) > 0, g = ctx.createRadialGradient(0, -110, 10, 0, -110, 240); g.addColorStop(0, fl ? 'rgba(255,60,90,0.3)' : 'rgba(60,120,255,0.3)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(-240, -350, 480, 350); } ctx.restore(); }
  if (!i && rot > 0.2) { for (let q = 0; q < Math.floor(rot * 6); q++) { rr(DESK_X - 380 + q * 70, PF - 22 - (q % 2) * 18, 60, 18, 3, '#C24A2A', '#6A2010', 2); } for (let q = 0; q < Math.floor(rot * 8); q++) { rr(-80 + q * 34, PF - 26, 16, 26, 4, '#7A8C3A', '#33401A', 1.5); } } // pizza boxes, cans
  if (i && up >= 1) { rr(-470, PF - 150, 50, 150, 6, '#3B2A1C'); for (let q = 0; q < 5; q++) { ctx.fillStyle = '#3D8B3D'; ctx.beginPath(); ctx.ellipse(-445 + (q - 2) * 14, PF - 175 - 20 * Math.abs(q - 2), 14, 30, (q - 2) * 0.4, 0, 6.283); ctx.fill(); } } // plant
}
function drawLap(i, t, St) { // blanket bunched over the lap: sells 'sitting on the bed edge' in a front view
  const x = St.R.pel[0], y = St.R.pel[1], g = ctx.createLinearGradient(0, y - 30, 0, y + 60); g.addColorStop(0, i ? '#C0392B' : '#56606C'); g.addColorStop(1, i ? '#7A1F16' : '#2E343C');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - 95, y + 70); ctx.bezierCurveTo(x - 85, y + 5, x - 40, y - 12, x, y - 6); ctx.bezierCurveTo(x + 45, y - 14, x + 90, y + 4, x + 100, y + 70); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x - 50, y + 4); ctx.quadraticCurveTo(x - 10, y + 24, x + 40, y + 8); ctx.stroke();
}
function drawBed(i, t) { // the head on the pillow, the blanket and the alarm clock (hook, rewind, end)
  const k = beatOf(t), u = t - B[k], wake = i === 1 && k === 0 ? ramp(u, 1.5, 1.8) : 0;
  const hx = BED_X - 140, hy = PF - 182;
  if (wake < 1) { ctx.save(); ctx.globalAlpha = 1 - wake; ctx.beginPath(); ctx.arc(hx, hy, 30, 0, 6.283); ctx.fillStyle = '#0B0B0E'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = i ? GLD : GREY; ctx.stroke();
    const open = (k === 0 && i === 1 && u > 0.6) || k === 8 || (k === 9) ? 1 : 0; ctx.strokeStyle = i ? GLD : GREY; ctx.lineWidth = 2.5;
    for (const sg of [-1, 1]) { ctx.beginPath(); if (open) ctx.arc(hx + sg * 11, hy - 2, 3.4, 0, 6.283); else { ctx.moveTo(hx + sg * 11 - 4, hy - 1); ctx.lineTo(hx + sg * 11 + 4, hy - 1); } ctx.stroke(); }
    ctx.restore(); }
  { const lift = 260 * ein(wake), g = ctx.createLinearGradient(0, PF - 170, 0, PF - 100); g.addColorStop(0, i ? '#C0392B' : '#56606C'); g.addColorStop(1, i ? '#7A1F16' : '#2E343C');
    ctx.save(); ctx.translate(0, -lift); ctx.rotate(-0.25 * wake); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(BED_X - 115, PF - 150); ctx.bezierCurveTo(BED_X - 60, PF - 190, BED_X + 60, PF - 186, BED_X + 190, PF - 150); ctx.lineTo(BED_X + 196, PF - 92); ctx.lineTo(BED_X - 118, PF - 92); ctx.closePath(); ctx.fill(); ctx.restore(); }
  if (k === 0 && i === 0 && u > 1.1) for (let q = 0; q < 3; q++) { const ph = ((t * 0.8 + q / 3) % 1); label('z', hx + 30 + 30 * ph, hy - 30 - 70 * ph, 20 + 16 * ph, '#CFD6E0', 1 - ph); }
}
function drawAlarm(i, t) { // the alarm clock on the nightstand
  const k = beatOf(t), ring = (k === 0 && t < 1.7 - 0.6 * (1 - i)) || (k === 9) || (k === 8 && t > T_REW + 2.2), x = BED_X + 250, y = PF - 150, sh = ring ? 3 * Math.sin(t * 70) : 0;
  rr(x - 40, PF - 110, 80, 110, 4, '#2A2420'); ctx.save(); ctx.translate(x + sh, y); ctx.rotate(ring ? 0.06 * Math.sin(t * 55) : 0); rr(-46, -32, 92, 54, 10, '#15181C', ring ? RD : '#444', 3); label('6:00', 0, -4, 30, ring ? RD : '#7A8088');
  if (ring) for (const sg of [-1, 1]) { ctx.strokeStyle = 'rgba(255,90,90,0.8)'; ctx.lineWidth = 3; for (let q = 0; q < 2; q++) { ctx.beginPath(); ctx.arc(sg * 30, -30, 18 + q * 12, sg > 0 ? -1.2 : Math.PI + 0.2, sg > 0 ? -0.2 : Math.PI + 1.2); ctx.stroke(); } }
  ctx.restore();
}

// ------------------------------------------------------------------ cameras
const CAMK = [ // per beat: [zoom0, zoom1, focusX, focusY]
  [1.7, 1.9, BED_X + 60, PF - 150], [1.6, 1.75, 0, PF - 190], [1.55, 1.7, 0, PF - 210], [1.65, 1.8, DESK_X, PF - 200], [1.6, 1.8, 0, PF - 200],
  [1.4, 1.55, 0, PF - 200], [1.45, 1.6, 0, PF - 200], [1.3, 1.45, 0, PF - 230], [1.7, 1.85, BED_X + 60, PF - 150], [1.7, 1.95, BED_X + 60, PF - 150]];
function camOf(i, t) {
  const k = beatOf(t), u = ramp(t, B[k], B[k + 1]), c = CAMK[k];
  let fx = c[2]; if (k === 1 && i === 0) fx = BED_X + 70; if (k === 5) fx = i ? DESK_X : BED_X + 70; if (k === 1 && i === 1) fx = 0; if (k === 2 || k === 4) fx = 0; if (k === 7 && i === 0) fx = BED_X + 160; if (k === 3) fx = DESK_X - 40;
  return [0.6 * lerp(c[0], c[1], eout(u)), fx + 5 * Math.sin(t * 0.83 + i * 2) + 3 * Math.sin(t * 1.9), c[3] - 150 + 4 * Math.sin(t * 1.13 + i) + 2 * Math.sin(t * 2.7), 0.42];
}

// ------------------------------------------------------------------ impacts & scene
const IMPACTS = [
  ...B.slice(1, -1).map((b) => [b, 0.35, '#FFFFFF', 'cut', null, { ring: false, shake: 6 }]),
  [7.2, 0.4, RD, 'buy', [0], { ring: false }], [6.6, 0.4, GLD, 'pay', [0, 1], { ring: false }], [B[4] + 0.35, 0.5, RD, 'stamp', [0, 1], { ring: false }],
  [24.9, 0.9, GLD, 'million', [1], { ring: false, shake: 10 }], [T_END, 0.6, RD, 'alarm', [0, 1], { ring: false }],
];
for (const im of IMPACTS) im[0] = INV(im[0]);
for (let q = IMPACTS.length - 1; q >= 0; q--) if (IMPACTS[q][0] === null) IMPACTS.splice(q, 1);
IMPACTS.push([0, 0.6, '#FFFFFF', 'cut', null, { ring: false, shake: 8 }], [1.73, 0.9, GLD, 'million', [1], { ring: false, shake: 10 }], [HK, 0.5, '#FFFFFF', 'cut', null, { ring: false, shake: 6 }]);
const SC = {
  NAME: 'video_1_vs_1m_mindset', DUR: 33.0, GRAIN: true, NLANES: 2, NORING: true, END_T: 9999, END: [], SAFE: [180, 1740],
  LAYOUT: { x: LX, y: LY, w: LW, h: LH, gap: LG, r: 14, hud: true, outer: false }, IMPACTS, FS_WIN: [],
  LANES: [{ name: '$1', color: GREY }, { name: '$1M', color: GLD }], hudAlpha: () => 0,
  progress: () => ({ label: '', frac: 0 }),
  cam(i, t) { return camOf(i, TS(t)); },
  shake(i, t) { return 0; },
  dim(i, t) { t = TS(t); return i === 0 && t > 22.6 && t < T_REW ? 0.25 * ramp(t, 22.6, 24) : 0; },
  border(i, t) { return i ? rgba(GLD, 0.8) : rgba(GREY, 0.6); },
  flash(i, t) { t = TS(t); let a = 0; for (const b of B.slice(1, -1)) a = Math.max(a, 0.35 * Math.exp(-Math.max(0, t - b) / 0.06) * (t >= b ? 1 : 0)); if (i === 1) a = Math.max(a, 0.3 * win(t, 24.9, 25.3, 0.05)); return [i && t > 24.9 && t < 25.5 ? GLD : '#FFFFFF', a]; },
  drawWorld(i, t, cam, v) {
    t = TS(t);
    const k = beatOf(t), St = laneState(i, t);
    drawRoom(i, t); drawDecor(i, t, k);
    if (k === 0 || k >= 8) { drawBed(i, t); drawAlarm(i, t); }
    else { if (roomUp(i, t) < 2) { const sit2 = St && St.sp.d === 1 && St.sp.x === DESK_X; drawAlarm(i, t); }
      if (St) { drawGuy(i, St, t); if (St.sp.x === BED_X + 70) drawLap(i, t, St); drawProp(St, t, i); }
      drawDeskFront(i, t); drawBeatFx(i, t, k, St);
      if (k === 4 && i === 1 && t > B[4] + 1.3) { const u = t - B[4] - 1.3, x = 40 + 300 * u, y = PF - 300 - 200 * u + 900 * u * u; if (y < PF + 40) { ctx.fillStyle = '#E8E2D4'; ctx.beginPath(); ctx.arc(x, Math.min(y, PF - 14), 14, 0, 6.283); ctx.fill(); } } // crumpled letter thrown away
      if (k === 4 && i === 0 && t > B[4] + 1.0) { const u = Math.min(1, (t - B[4] - 1.0) / 0.5); ctx.save(); ctx.translate(-20 + 60 * u, lerp(PF - 310, PF - 8, u * u)); ctx.rotate(1.2 * u); rr(-58, -40 * (1 - 0.8 * u), 116, 80 * (1 - 0.8 * u), 3, '#F2EEE4', '#B8B2A4', 2); ctx.restore(); } // the letter drops
      if (k === 6 && i === 0 && t > B[6] + 1.9) { const u = t - B[6] - 1.9; rr(380, PF - 430, 150, 430, 4, '#1B1E22', '#555', 3); label('BRB', 455, PF - 230, 26, '#888', 1 - ramp(u, 0, 1.2)); } // door slams
      if (k === 7 && i === 0) { ctx.save(); ctx.translate(-10, PF - 330); ctx.rotate(0.06); rr(-56, -44, 112, 88, 3, '#F2EEE4'); label('EVICTION', 0, -20, 20, RD); label('NOTICE', 0, 4, 20, RD); ctx.restore(); }
    }
  },
  drawScreen(i, t, cam, v) {
    const rt = t; t = TS(t);
    const k = beatOf(t);
    // panel HUD: mindset tag + age + balance
    { const tag = i ? '$1,000,000 MINDSET' : '$1 MINDSET', col = i ? GLD : GREY; ctx.save(); ctx.font = '30px Anton'; const tw = ctx.measureText(tag).width; ctx.restore();
      rr(v.x + 16, v.y + 16, tw + 32, 48, 10, 'rgba(8,10,14,0.85)', rgba(col, 0.9), 2); label(tag, v.x + 32, v.y + 41, 30, col, 1, 'left');
      const bal = lin(BAL[i], t), bc = bal < 0 ? RD : i ? GRN : '#FFFFFF', bs = money(bal);
      const bf = rt < HK ? 78 : 46; ctx.save(); ctx.font = bf + 'px Anton'; const bw = ctx.measureText(bs).width; ctx.restore(); rr(v.x + v.w - bw - 48, v.y + 16, bw + 32, bf + 16, 10, 'rgba(8,10,14,0.85)', rgba(bc, 0.8), 2); label(bs, v.x + v.w - 32, v.y + 24 + bf / 2, bf, bc, 1, 'right');
      label('AGE ' + AGE(t), v.x + v.w - 32, v.y + 54 + bf, 28, '#E8ECF2', 1, 'right'); }
    // what he says / thinks in this beat (sharp, bare text)
    for (const [a, b, s, acc] of SAY[i]) { if (t < a || t > b) continue; const kin = eout(sat((t - a) / 0.12)), al = sat((b - t) / 0.2), sc = 1 + 0.3 * (1 - kin);
      ctx.save(); ctx.globalAlpha = al; ctx.translate(v.x + v.w / 2, v.y + v.h - 70); ctx.scale(sc, sc); label(s, 0, 0, 54, acc ? (i ? GLD : RD) : '#FFFFFF'); ctx.restore(); }
    drawDeltas(i, t, v);
    // the million: gold coins burst
    if (i === 1 && t > 24.9 && t < 26.5) { const u = t - 24.9; for (let q = 0; q < 40; q++) { const an = hash(q * 3.1) * 6.283, sp = 300 + 500 * hash(q * 1.7), x = v.x + v.w / 2 + Math.cos(an) * sp * u, y = v.y + v.h * 0.45 + Math.sin(an) * sp * u + 900 * u * u;
      ctx.fillStyle = rgba(GLD, 1 - ramp(u, 0.9, 1.6)); ctx.beginPath(); ctx.ellipse(x, y, 10, 10 * Math.abs(Math.cos(u * 12 + q)), 0, 0, 6.283); ctx.fill(); } }
    // VHS rewind
    const rwA = rt > HK - 0.05 && rt < HR + 0.05 ? win(rt, HK - 0.05, HR + 0.05, 0.08) : rt > HR + 1 && t > T_REW && t < T_REW + 2.0 ? win(t, T_REW + 0.9, T_REW + 1.95, 0.1) : 0;
    if (rwA > 0) { const a = rwA; ctx.save(); ctx.globalAlpha = a; for (let q = 0; q < 14; q++) { const y = v.y + ((hash(q * 7.7) * v.h + t * 1600 * (0.5 + hash(q))) % v.h); ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(v.x, y, v.w, 3 + 8 * hash(q)); }
      ctx.fillStyle = 'rgba(40,0,60,0.25)'; ctx.fillRect(v.x, v.y, v.w, v.h); label('◀◀ REWIND', v.x + 40, v.y + v.h - 60, 40, '#FFFFFF', 0.6 + 0.4 * Math.sin(t * 20), 'left'); ctx.restore(); }
  },
  drawTop2(rt) {
    const t = TS(rt);
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, LY); ctx.fillRect(0, LY + 2 * LH + LG, W, H - (LY + 2 * LH + LG));
    const mid = LY + LH + LG / 2;
    if ((t < T_END - 0.2 && rt > HR) || (rt > HR - 0.01 && rt < HR + 0.01)) { const pop = eout(sat((rt - HR) / 0.25)); ctx.save(); ctx.translate(W / 2, 220); ctx.scale(lerp(1.3, 1, pop), lerp(1.3, 1, pop));
      ctx.font = '74px Anton'; const parts = [['$1', GREY], [' vs ', '#FFFFFF'], ['$1,000,000', GLD]], ws = parts.map((p) => ctx.measureText(p[0]).width), tot = ws.reduce((a, b) => a + b, 0); let x = -tot / 2;
      parts.forEach(([s, c], j) => { label(s, x + ws[j] / 2, -38, 74, c); x += ws[j]; }); label('MINDSET', 0, 40, 64, '#FFFFFF'); ctx.restore(); }
    if (t > T_REW + 1.9 && t < T_END + 0.2) { const a = win(t, T_REW + 1.9, T_END + 0.2, 0.25); rr(60, mid - 60, W - 120, 120, 16, `rgba(8,10,14,${0.9 * a})`, rgba('#FFFFFF', 0.7 * a), 2); label('SAME GUY. SAME START.', W / 2, mid, 64, '#FFFFFF', a); }
    if (rt < HK) { const pop = eout(sat(rt / 0.18)); ctx.save(); ctx.translate(W / 2, 200); ctx.scale(lerp(1.5, 1, pop), lerp(1.5, 1, pop));
      label('SAME GUY.', 0, -30, 104, '#FFFFFF'); label('12 YEARS LATER', 0, 62, 60, GLD, sat((rt - 0.25) / 0.12)); ctx.restore(); }
    else if (rt < HR) label('◀◀ AGE ' + AGE(t), W / 2, 210, 104, GLD, 0.75 + 0.25 * Math.sin(rt * 30));
    if (t > T_END) { const a = sine(ramp(t, T_END, T_END + 0.4)); ctx.fillStyle = `rgba(0,0,0,${0.5 * a})`; ctx.fillRect(0, 0, W, H); label('WHICH ONE', W / 2, mid - 70, 96, '#FFFFFF', a); label('WAKES UP TOMORROW?', W / 2, mid + 30, 76, GLD, a); }
  },
  audio() {
    const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
    const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
    // chill lo-fi bed at 90 BPM: Fmaj7 Em7 Dm7 Cmaj7; it stalls in the rewind and comes back for the question
    const BT = 60 / 90, hz = (n) => 440 * Math.pow(2, (n - 69) / 12), CH4 = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]];
    for (let b = 0; b * BT < SC.DUR - 0.3; b++) { const s = HR + b * BT; if (s > SC.DUR - 0.3) break; if (s > INV(T_REW + 0.9) - 0.1 && s < INV(T_REW + 1.9)) continue; const ch = CH4[Math.floor(b / 4) % 4], bld = 0.7 + 0.3 * ramp(s, 2.8, 8);
      if (b % 2 === 0) add(s, 'kick', 0, 0.6 * bld); else add(s, 'puff', 0, 0.9 * bld);
      add(s, 'tick', 0.3, 0.6); add(s + BT / 2, 'tick', -0.3, 0.45);
      if (b % 4 === 0) add(s, 'bass', 0, 0.45 * bld, { f: hz(ch[0] - 12), dur: BT * 1.6 });
      for (let q = 0; q < 2; q++) add(s + q * BT / 2, 'keys', q ? 0.25 : -0.25, 0.5 * bld, { f: hz(ch[(b * 2 + q) % 4] + 12) }); }
    const n0 = ev.length;
    for (const b of B.slice(1, -1)) smp(b - 0.05, 'whoosh', 0, 0.5, { dur: 0.4 });
    smp(T_END, 'alarm', 0, 0.8, { dur: 3.2 }); smp(T_REW + 2.4, 'alarm', 0, 0.4, { dur: 1.5 });
    smp(6.6, 'kaching', 0, 0.7, { dur: 1.2 }); smp(7.2, 'kaching', -0.4, 0.4, { dur: 1.0 }); add(B[4] + 0.35, 'bam', 0, 0.8); smp(B[4] + 1.3, 'crumple', 0.4, 0.6, { dur: 0.8 });
    smp(B[3] + 0.2, 'typing', 0.4, 0.4, { dur: 2.8 }); smp(B[5] + 0.3, 'typing', 0.4, 0.4, { dur: 3 }); smp(B[6] + 0.4, 'buzz', 0, 0.5, { dur: 0.8 }); smp(B[6] + 1.9, 'door_slam', -0.4, 0.6, { dur: 1.0 });
    add(24.9, 'subbam', 0, 1.0); smp(24.9, 'kaching', 0.3, 0.9, { dur: 1.5 }); add(23.0, 'riser', 0, 0.4, { dur: 1.9 });
    add(T_REW, 'whoomp', 0, 0.8); add(T_REW + 0.1, 'riser', 0, 0.6, { dur: 1.8 }); add(T_END, 'subbam', 0, 0.9);
    for (const e of ev.slice(n0)) e.t = INV(e.t);
    for (let q = ev.length - 1; q >= n0; q--) if (ev[q].t === null) ev.splice(q, 1);
    // hook: hit on frame 0, counters race, the million lands, tape rewinds, alarm
    add(0, 'bam', 0, 0.9); add(0, 'riser', 0, 0.5, { dur: 1.4 }); smp(0.3, 'kaching', -0.3, 0.5, { dur: 0.6 }); smp(0.75, 'kaching', 0.3, 0.6, { dur: 0.6 });
    add(1.73, 'subbam', 0, 1.0); smp(1.73, 'kaching', 0, 0.9, { dur: 1.2 }); add(HK, 'whoomp', 0, 0.7); add(HK, 'riser', 0, 0.5, { dur: HR - HK });
    for (let q = 0; q < 12; q++) add(HK + q * 0.065, 'tick', q % 2 ? 0.4 : -0.4, 1.4); smp(HR, 'alarm', 0, 0.8, { dur: 1.2 });
    { const r0 = INV(T_REW + 0.9); add(r0, 'whoomp', 0, 0.8); add(r0, 'riser', 0, 0.6, { dur: 1.0 }); for (let q = 0; q < 14; q++) add(r0 + q * 0.07, 'tick', q % 2 ? 0.4 : -0.4, 1.2); }
    const MUS = ['kick', 'keys', 'bass', 'puff', 'tick'];
    for (const e of ev) if (MUS.includes(e.k)) e.g *= 0.5;
    return ev;
  },
};

/* gym short v3 — simulation (particles, paper balls, ribbons), frame composition, public API, audio events. */
'use strict';
let SIM = null;
const PAPER_G = 1100;
const throwerHand = (q, t) => rig(BGL, BULLY, q.who === 2 ? kickerPose(t) : bullyPose(q.who, t)).hand[0];
const PAPERS = THROWS.map((q, k) => {
  const p0 = throwerHand(q, q.tt), hd = rig(LANES[2], CH[2], egoPose(q.th)).head, p1 = [hd[0] + 6, hd[1] - 7], T = q.th - q.tt;
  const v0 = [(p1[0] - p0[0]) / T, (p1[1] - p0[1]) / T - 0.5 * PAPER_G * T];
  const r = rng(500 + k), verts = [];
  for (let j = 0; j < 9; j++) verts.push(5 + r() * 3.2);
  return { ...q, p0, p1, v0, verts, spin: (r() - 0.5) * 30, crease: r() };
});
STATS.maxElbow = 0; STATS.minKneeFwd = 1; STATS.at = null;

function lifterState(i, t) {
  const L = LANES[i], P = [aggPose, discPose, egoPose][i](t), C = i === 0 ? aggC(t) : L.C;
  return { P, C, R: rig(L, C, P) };
}
function resetSim() {
  SIM = { f: -1, parts: [], rings: [], rnd: rng(1234), acc: { ember: 0, gold: 0 }, audio: [], cur: null, lastBr: 0,
    papers: PAPERS.map((p) => ({ st: 'wait', x: p.p0[0], y: p.p0[1], vx: 0, vy: 0, ang: 0, spin: p.spin, src: p })),
    rope: [0, 1].map(() => ({ pts: null })) };
}
const addPart = (o) => SIM.parts.push(o);
function burst(kind, lane, x, y, n, sp, life, size, extra) {
  const r = SIM.rnd;
  for (let j = 0; j < n; j++) {
    const a = r() * Math.PI * 2, v = sp * (0.35 + r() * 0.65);
    addPart(Object.assign({ k: kind, lane, x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.7 - sp * 0.25, age: 0, life: life * (0.6 + r() * 0.6), size: size * (0.6 + r() * 0.8), ph: r() * 9 }, extra || {}));
  }
}
const ring = (lane, t, x, y, kind, r0, r1, w, life) => SIM.rings.push({ lane, t0: t, x, y, kind, r0, r1, w, life });
const inWin = (te, t) => te > t - DT - 1e-9 && te <= t + 1e-9;
const mouthPt = (R) => R.S(vadd(vadd(R.headL, vmul(R.hf, R.C.R * 0.9)), vmul(R.hu, -R.C.R * 0.45)));

function stepSim(f) {
  const t = f * DT, r = SIM.rnd;
  CUR_T = t;
  const cur = [0, 1, 2].map((i) => lifterState(i, t)), RA = cur[0].R, RD = cur[1].R, RE = cur[2].R;
  SIM.cur = cur;
  // AGGRESSION: embers grow with anger, breath while panting, chalk and sweat on lockouts
  const A = aggAnger(t);
  SIM.acc.ember += lerp(6, 46, A) * (t > AGG_DONE + 0.3 ? 0.4 : 1) * DT;
  while (SIM.acc.ember >= 1) {
    SIM.acc.ember -= 1;
    const u = r(), base = [lerp(RA.sh[0][0], RA.sh[1][0], u), lerp(RA.sh[0][1], RA.sh[1][1], u)];
    addPart({ k: r() < 0.7 ? 'ember' : 'emberO', lane: 0, x: base[0] + (r() - 0.5) * 34, y: base[1] + (r() - 0.5) * 22, vx: (r() - 0.5) * 30, vy: -(60 + r() * 95), age: 0, life: 1.0 + r() * 1.3, size: 2 + r() * 3.5, ph: r() * 9 });
  }
  const br = Math.sin(2 * Math.PI * 1.9 * t);
  if (t > 9.3 && t < AGG_SCREAM && br > 0.97 && SIM.lastBr <= 0.97) { const m = mouthPt(RA); for (let j = 0; j < 4; j++) addPart({ k: 'breath', lane: 0, x: m[0], y: m[1] + 2, vx: (r() - 0.5) * 30, vy: 15 + r() * 20, age: 0, life: 0.7, size: 4 + r() * 3 }); }
  SIM.lastBr = br;
  for (const te of AGG_LOCKS1) if (inWin(te, t)) for (const h of RA.hand) burst('chalk', 0, h[0], h[1], 10, 140, 0.8, 8);
  for (const te of AGG_LOCKS2) if (inWin(te, t)) {
    for (const h of RA.hand) burst('chalk', 0, h[0], h[1], 12, 170, 0.8, 9);
    for (let j = 0; j < 3; j++) addPart({ k: 'sweat', lane: 0, x: RA.head[0] + (r() - 0.5) * 16, y: RA.head[1] - 6, vx: (r() - 0.5) * 160, vy: -120 - r() * 120, age: 0, life: 0.9, size: 1.6 + r() });
  }
  if (inWin(AGG_SCREAM + 0.15, t)) {
    burst('ember', 0, RA.head[0], RA.head[1] + 20, 60, 420, 1.2, 4); burst('emberO', 0, RA.head[0], RA.head[1] + 20, 30, 300, 1.0, 3);
    ring(0, t, RA.head[0], RA.head[1] + 10, 'red', 20, 160, 5, 0.7); ring(0, t + 0.25, RA.head[0], RA.head[1] + 10, 'red', 20, 190, 3, 0.8);
  }
  if (inWin(12.9, t)) ring(0, t, RA.head[0], RA.head[1] + 10, 'red', 20, 170, 4, 0.7);
  for (const [side, ts] of [[0, AGG_SLAM[0]], [1, AGG_SLAM[1]]]) if (inWin(ts, t)) {
    const x = LANES[0].rx + (side ? 1 : -1) * 96, y = LANES[0].hookY;
    burst('dust', 0, x, y + 70, 24, 260, 1.0, 13); burst('ember', 0, x, y, 22, 380, 0.6, 3); ring(0, t, x, y, 'red', 10, 90, 4, 0.45);
  }
  if (inWin(AGG_DONE, t)) { burst('ember', 0, RA.sc[0], RA.sc[1], 40, 380, 1.1, 3.5); ring(0, t, RA.sc[0], RA.sc[1], 'red', 30, 170, 5, 0.8); }
  if (inWin(AGG_DONE + 0.85, t)) { burst('ember', 0, RA.head[0], RA.head[1], 50, 460, 1.3, 4); burst('chalk', 0, RA.hand[0][0], RA.hand[0][1], 10, 120, 0.7, 7); burst('chalk', 0, RA.hand[1][0], RA.hand[1][1], 10, 120, 0.7, 7); }
  // DISCIPLINE: metronome rings, chalk
  for (const te of DISC_BOTTOMS) if (inWin(te, t) && t < DISC_T1) ring(1, t, RD.sc[0], (RD.sc[1] + RD.pel[1]) / 2, 'hud', 0, 0, 0, 1.3);
  for (const te of DISC_LOCKS) if (inWin(te, t)) for (const h of RD.hand) burst('chalk', 1, h[0], h[1], 8, 110, 0.7, 7);
  // EGO
  if (t >= EGO_RISE && t < EGO_BREAK) {
    const rp = repPhase(EGO_R2, t), hard = rp.ph === 'up' || t < EGO_LAND;
    SIM.acc.gold += (hard ? 26 : 12) * DT;
    while (SIM.acc.gold >= 1) {
      SIM.acc.gold -= 1;
      const u = r(), base = [lerp(RE.sh[0][0], RE.sh[1][0], u), lerp(RE.sh[0][1], RE.pel[1], r())];
      addPart({ k: 'gold', lane: 2, x: base[0] + (r() - 0.5) * 34, y: base[1], vx: (r() - 0.5) * 40, vy: -(50 + r() * 110), age: 0, life: 0.8 + r() * 1.1, size: 1.6 + r() * 3, ph: r() * 9 });
    }
  }
  const ex = LANES[2].x;
  if (inWin(EGO_B.relImpact, t)) { burst('dust', 2, ex - 70, FLOOR - 6, 14, 200, 0.9, 11); burst('dust', 2, ex + 70, FLOOR - 6, 14, 200, 0.9, 11); }
  if (inWin(EGO_KICK, t)) { const k = RE.kn[1]; burst('dust', 2, k[0], k[1] + 20, 10, 160, 0.6, 8); ring(2, t, k[0], k[1] + 18, 'white', 4, 40, 3, 0.3); }
  if (inWin(EGO_KICK + 0.55, t)) burst('dust', 2, RE.pel[0], FLOOR - 4, 26, 240, 1.0, 13);
  if (inWin(EGO_RISE, t)) { burst('gold', 2, RE.pel[0], RE.pel[1], 60, 420, 1.2, 3.5); ring(2, t, RE.pel[0], RE.pel[1], 'gold', 10, 200, 6, 0.9); }
  if (inWin(EGO_RISE + 1.5, t)) ring(2, t, RE.sc[0], RE.sc[1], 'gold', 20, 170, 4, 0.8);
  for (const [side, ts] of [[0, EGO_PL[0]], [1, EGO_PL[1]]]) if (inWin(ts, t)) {
    const x = RE.bar.c[0] + (side ? 1 : -1) * 79, y = RE.bar.c[1];
    burst('gold', 2, x, y, 40, 420, 0.7, 3); ring(2, t, x, y, 'gold', 8, 110, 5, 0.5); burst('dust', 2, x, y + 40, 12, 180, 0.8, 10);
  }
  if (inWin(EGO_LAND, t)) { burst('dust', 2, ex - 50, FLOOR - 6, 26, 300, 1.1, 14); burst('dust', 2, ex + 50, FLOOR - 6, 26, 300, 1.1, 14); burst('gold', 2, ex, FLOOR - 10, 30, 380, 0.7, 3); ring(2, t, ex, FLOOR - 10, 'gold', 20, 150, 5, 0.5); }
  for (const te of EGO_LOCKS) if (inWin(te, t)) burst('gold', 2, RE.sc[0], RE.sc[1], 12, 220, 0.6, 2.5);
  if (inWin(EGO_BREAK, t)) {
    const m = [lerp(RE.kn[1][0], RE.an[1][0], 0.5), lerp(RE.kn[1][1], RE.an[1][1], 0.5)];
    for (let j = 0; j < 22; j++) { const a = r() * Math.PI * 2, v = 200 + r() * 380; addPart({ k: 'spark', lane: 2, x: m[0], y: m[1], vx: Math.cos(a) * v, vy: Math.sin(a) * v - 120, age: 0, life: 0.35 + r() * 0.3, size: 1.2 + r() * 1.2, c: r() < 0.5 ? '#FFFFFF' : '#FF3A50' }); }
    ring(2, t, m[0], m[1], 'red', 6, 90, 5, 0.5);
  }
  if (inWin(EGO_B.brkImpact, t)) { burst('dust', 2, ex - 80, FLOOR - 8, 30, 320, 1.2, 15); burst('dust', 2, ex + 80, FLOOR - 8, 30, 320, 1.2, 15); }
  if (inWin(EGO_BREAK + 0.5, t)) burst('dust', 2, RE.pel[0], FLOOR - 4, 22, 220, 1.0, 12);
  // paper balls
  for (const b of SIM.papers) {
    const q = b.src;
    if (b.st === 'wait' && t >= q.tt) b.st = 'fly';
    if (b.st === 'fly') {
      const a = t - q.tt;
      b.x = q.p0[0] + q.v0[0] * a; b.y = q.p0[1] + q.v0[1] * a + 0.5 * PAPER_G * a * a; b.ang = q.spin * a;
      if (t >= q.th) { b.st = 'free'; b.x = q.p1[0]; b.y = q.p1[1]; b.vx = -60 - r() * 50; b.vy = -230 - r() * 60; }
    } else if (b.st === 'free') physPaper(b);
  }
  // particles
  for (const p of SIM.parts) {
    p.age += DT;
    if (p.k === 'ember' || p.k === 'emberO' || p.k === 'gold') { p.vx += Math.sin(p.age * 3 + p.ph) * 40 * DT; p.vy -= 12 * DT; p.x += p.vx * DT; p.y += p.vy * DT; }
    else if (p.k === 'chalk' || p.k === 'dust' || p.k === 'breath') { p.vx *= 0.9; p.vy = p.vy * 0.9 + (p.k === 'dust' ? -10 : p.k === 'breath' ? 8 : 40) * DT; p.x += p.vx * DT; p.y += p.vy * DT; p.size += DT * (p.k === 'breath' ? 14 : 10); }
    else if (p.k === 'sweat' || p.k === 'spark') { p.vy += 1500 * DT; p.x += p.vx * DT; p.y += p.vy * DT; if (p.y >= FLOOR) p.age = p.life; }
  }
  SIM.parts = SIM.parts.filter((p) => p.age < p.life);
  SIM.rings = SIM.rings.filter((g) => t - g.t0 < g.life);
  stepRopes(t, RE);
  SIM.f = f;
}
function physPaper(b) {
  b.vy += PAPER_G * DT; b.x += b.vx * DT; b.y += b.vy * DT; b.ang += b.spin * DT;
  if (b.y >= FLOOR - 4) {
    b.y = FLOOR - 4;
    if (Math.abs(b.vy) > 60) SIM.audio.push({ t: SIM.f * DT + DT, k: 'tick', pan: 0.6, g: Math.min(1, Math.abs(b.vy) / 400) });
    b.vy = -b.vy * 0.36; b.vx *= 0.55; b.spin *= 0.6;
    if (Math.abs(b.vy) < 45) { b.vy = 0; b.vx *= 0.86; b.spin = b.vx * 0.15; if (Math.abs(b.vx) < 3) b.st = 'rest'; }
  }
}
function knotOf(R) {
  const r = R.C.R, dir = vnorm(vadd(vmul(R.hf, -0.8), vmul(R.hl, 0.6)));
  return R.S(vadd(vadd(R.headL, vmul(dir, r * 0.93)), vmul(R.hu, r * 0.35)));
}
function stepRopes(t, RE) {
  const k = knotOf(RE), flare = egoFlare(t), droop = clamp(egoDroop(t), 0, 1);
  SIM.rope.forEach((rp, j) => {
    const n = 8, sg = (j ? 4.2 : 4.8) * RE.s;
    if (!rp.pts) { rp.pts = []; for (let i = 0; i < n; i++) rp.pts.push({ x: k[0] + i * 0.5, y: k[1] + i * sg, px: k[0] + i * 0.5, py: k[1] + i * sg }); }
    const P = rp.pts;
    P[0].x = k[0]; P[0].y = k[1]; P[0].px = k[0]; P[0].py = k[1];
    for (let i = 1; i < n; i++) {
      const q = P[i], damp = lerp(0.9, 0.8, droop), vx = (q.x - q.px) * damp, vy = (q.y - q.py) * damp;
      q.px = q.x; q.py = q.y;
      const ax = 220 * (1 - droop) * (0.4 + 0.6 * flare) + flare * 900 * noise(t * 7 + i * 0.7 + j * 5), ay = lerp(lerp(650, -1600, flare), 950, droop);
      q.x += vx + ax * DT * DT; q.y += vy + ay * DT * DT;
    }
    for (let it = 0; it < 6; it++) for (let i = 1; i < n; i++) {
      const a = P[i - 1], b = P[i], dx = b.x - a.x, dy = b.y - a.y, dl = Math.hypot(dx, dy) || 1, diff = (dl - sg) / dl;
      if (i === 1) { b.x -= dx * diff; b.y -= dy * diff; } else { a.x += dx * diff * 0.5; a.y += dy * diff * 0.5; b.x -= dx * diff * 0.5; b.y -= dy * diff * 0.5; }
    }
  });
}

// ------------------------------------------------------------------ frame
// view rect of a column: its slot in the three-column layout, growing to the whole frame with fs
function viewOf(i, fs) {
  const c = COLS[i];
  return { x: lerp(c.x0, 0, fs), y: lerp(CY0, 0, fs), w: lerp(CW, W, fs), h: lerp(CY1 - CY0, H, fs), r: lerp(11, 0, fs), fs };
}
const VREL = (y) => (y - CY0) / (CY1 - CY0); // column-space y as a fraction of the view height
const camXY = (i, cam, ox, oy, x, y) => [cam.v.x + cam.v.w / 2 + ox + (x - cam.fx) * cam.z, cam.v.y + cam.ar * cam.v.h + oy + (y - cam.fy) * cam.z];
function haTexts(i, t, cam, ox, oy, laughers) {
  ctx.save();
  for (const h of laughers) {
    const per = 0.42, n0 = Math.floor((t + h.ph) / per);
    for (let n = n0 - 2; n <= n0; n++) {
      const born = n * per - h.ph, age = t - born;
      if (age < 0 || age > 0.9 || h.k(born) < 0.45) continue;
      const side = hash(n * 1.7 + h.ph) < 0.5 ? -1 : 1;
      const [x, y] = camXY(i, cam, ox, oy, h.R.head[0] + side * (10 + 8 * hash(n)), h.R.head[1] - 14 - age * 34);
      const s = ['HA', 'HA!', 'HAHA'][Math.floor(hash(n * 3.3 + h.ph) * 3)];
      punch(s, x, y, 24 * (1 + 0.5 * cam.fs), 'rgba(236,236,244,1)', Math.min(1, age * 6), { from: 1.4, alpha: Math.sin(Math.PI * age / 0.9) * clamp(h.k(t) * 2, 0, 1), rot: side * 0.18, glow: '#FFFFFF' });
    }
  }
  ctx.restore();
}
function colTexts(i, t, cam, ox, oy, cur) {
  const v = cam.v, R = cur.R, cx = v.x + v.w / 2, vy = (y) => v.y + VREL(y) * v.h, sz = 1 + 0.6 * cam.fs;
  const c = { cx, x0: v.x, x1: v.x + v.w };
  if (i === 0) {
    const k = ramp(t, AGG_SCREAM + 0.02, AGG_SCREAM + 0.2), out = 1 - ramp(t, 13.55, 13.85);
    if (k > 0 && out > 0) {
      const j = 5 * win(t, AGG_SCREAM, 13.8, 0.1);
      punch('AAAAAAA', c.cx + j * sz * noise(t * 37), vy(600) + j * sz * noise(t * 41 + 5), 58 * sz, '#FF2A4A', k, { alpha: out, sp: '-1px', core: '#FFFFFF', glow: RED });
    }
    const pk = ramp(t, AGG_SLAM[1] + 0.02, AGG_SLAM[1] + 0.2) * (1 - ramp(t, 15.2, 15.5));
    if (pk > 0) { const [x, y] = camXY(0, cam, ox, oy, LANES[0].rx, LANES[0].hookY - 80); punch('+100 KG', x, y, 34 * sz, '#FF2A4A', pk, { glow: RED }); }
    const wk = ramp(t, AGG_DONE + 0.55, AGG_DONE + 0.75);
    if (wk > 0) {
      punch('WIN', c.cx, vy(610) + 4 * Math.sin(t * 3), 120 * sz, '#FF2A4A', wk, { from: 2.2, core: '#FFE0E4', glow: RED, sp: '4px' });
      txt('100% FIRST', c.cx, vy(690), `700 ${Math.round(24 * sz)}px Outfit`, rgba('#FFFFFF', 0.8 * ramp(t, AGG_DONE + 0.9, AGG_DONE + 1.2)), '3px');
    }
  }
  if (i === 2) {
    const k = ramp(t, 6.17, 6.32), out = 1 - ramp(t, 7.25, 7.5);
    if (k > 0 && out > 0) {
      const [x, y] = camXY(2, cam, ox, oy, R.head[0] + 34, R.head[1] - 40), j = 3 * win(t, 6.15, 7.45, 0.1);
      punch('AAAH!', clamp(x, c.x0 + 80, c.x1 - 80) + j * noise(t * 39), y + j * noise(t * 35), 50 * sz, GOLD, k, { alpha: out, core: '#FFFFFF' });
    }
    const kk = ramp(t, EGO_KICK, EGO_KICK + 0.12) * (1 - ramp(t, EGO_KICK + 0.55, EGO_KICK + 0.85));
    if (kk > 0) { const [x, y] = camXY(2, cam, ox, oy, R.kn[1][0] + 20, R.kn[1][1] + 10); punch('BAM!', clamp(x, c.x0 + 60, c.x1 - 60), y, 40 * sz, '#F2F2F6', kk, { rot: 0.2 }); }
    const ck = ramp(t, EGO_BREAK, EGO_BREAK + 0.12) * (1 - ramp(t, EGO_BREAK + 1.2, EGO_BREAK + 1.5));
    if (ck > 0) {
      const m = [lerp(R.kn[1][0], R.an[1][0], 0.5), lerp(R.kn[1][1], R.an[1][1], 0.5)], [x, y] = camXY(2, cam, ox, oy, m[0], m[1]);
      punch('CRACK!', clamp(x + 10, c.x0 + 80, c.x1 - 80), y - 70 * sz, 46 * sz, '#FF2A4A', ck, { rot: -0.15, core: '#FFFFFF', glow: RED });
    }
  }
}
function drawColumn(i, t) {
  const c = COLS[i], cam = camAt(i, t), v = viewOf(i, cam.fs), sh = shakeAt(i, t), ox = sh[0] * (1 + 0.4 * cam.fs), oy = sh[1] * (1 + 0.4 * cam.fs);
  const cur = SIM.cur[i], laughers = [];
  cam.v = v;
  ctx.save();
  ctx.beginPath(); ctx.roundRect(v.x + 0.75, v.y + 0.75, v.w - 1.5, v.h - 1.5, v.r); ctx.clip();
  ctx.fillStyle = '#000000'; ctx.fillRect(v.x, v.y, v.w, v.h);
  ctx.save();
  ctx.translate(v.x + v.w / 2 + ox, v.y + cam.ar * v.h + oy); ctx.scale(cam.z, cam.z); ctx.translate(-cam.fx, -cam.fy);
  drawSet(i, t);
  let kick = null;
  if (i === 0) for (let j = 0; j < 2; j++) {
    const P = jockPose(j, t), R = rig(BGL, JOCK, P); drawJock(P, R, j); laughers.push({ R, k: jockLaugh, ph: j * 0.21 });
    drawShock(R.head[0] + (j ? 6 : -6), R.head[1] - 22, eout(ramp(t, AGG_SCREAM + 0.05, AGG_SCREAM + 0.2)), 1 - ramp(t, 13.2, 13.6));
  }
  const shk = [eout(ramp(t, EGO_RISE + 0.05, EGO_RISE + 0.2)), 1 - ramp(t, EGO_RISE + 1.35, EGO_RISE + 1.75)];
  if (i === 2) {
    for (let j = 0; j < 2; j++) {
      const P = bullyPose(j, t), R = rig(BGL, BULLY, P); drawBully(P, R, '#4A4A55', '#3A3A44'); laughers.push({ R, k: bullyLaugh, ph: j * 0.19 + 0.05 });
      drawShock(R.head[0], R.head[1] - 22, shk[0], shk[1]);
    }
    const P = kickerPose(t), R = rig(BGL, BULLY, P); kick = { P, R }; laughers.push({ R, k: kickerLaugh, ph: 0.33 });
    if (kickerBehind(t)) { drawBully(P, R, '#3E3E4A', '#2E2E38'); drawShock(R.head[0], R.head[1] - 22, shk[0], shk[1]); }
  }
  if (LANES[i].rack) drawRack(LANES[i], false);
  drawRings(i, t);
  if (i === 0) for (const [side, ts] of [[0, AGG_SLAM[0]], [1, AGG_SLAM[1]]]) if (t >= ts - 0.3 && t < ts) { // the extra plates drop in from above
    const u = ramp(t, ts - 0.3, ts), x = LANES[0].rx + (side ? 1 : -1) * 96, yEnd = LANES[0].hookY, y = lerp(yEnd - 700, yEnd, ein(u));
    for (let g = 3; g >= 1; g--) drawPlate(x, y - g * 26 * u, 0, 12, 124, 'rage', RED, 1, 0.12 * g);
    drawPlate(x, y, 0, 12, 124, 'rage', RED, 1, 1);
  }
  drawLifter(LANES[i], t, cur);
  if (i === 2) {
    if (!kickerBehind(t)) { drawBully(kick.P, kick.R, '#3E3E4A', '#2E2E38'); drawShock(kick.R.head[0], kick.R.head[1] - 22, shk[0], shk[1]); }
    for (const b of SIM.papers) {
      if (b.st === 'wait') { if (t > b.src.tt - 0.7) { const h = throwerHand(b.src, t); drawPaper({ x: h[0], y: h[1] - 3, ang: 0, src: b.src }); } }
      else drawPaper(b);
    }
  }
  drawParts(i);
  ctx.restore();
  haTexts(i, t, cam, ox, oy, laughers);
  colTexts(i, t, cam, ox, oy, cur);
  ctx.drawImage(VIG, v.x, v.y, v.w, v.h);
  if (i === 2) { const dk = win(t, EGO_KICK + 0.45, EGO_RISE + 0.1, 0.5); if (dk > 0) { ctx.fillStyle = `rgba(0,0,0,${0.35 * dk})`; ctx.fillRect(v.x, v.y, v.w, v.h); ctx.globalAlpha = dk; ctx.drawImage(VIG, v.x, v.y, v.w, v.h); ctx.globalAlpha = 1; } }
  if (i === 2) { const fl = Math.max(win(t, EGO_RISE - 0.03, EGO_RISE + 0.35, 0.08), 0.6 * win(t, EGO_LAND - 0.02, EGO_LAND + 0.2, 0.05)); if (fl > 0) { ctx.fillStyle = `rgba(255,226,140,${0.45 * fl})`; ctx.fillRect(v.x, v.y, v.w, v.h); } }
  if (i === 0) { const fl = win(t, AGG_SCREAM + 0.1, AGG_SCREAM + 0.45, 0.08); if (fl > 0) { ctx.fillStyle = `rgba(255,30,60,${0.3 * fl})`; ctx.fillRect(v.x, v.y, v.w, v.h); } }
  ctx.restore();
  drawBorder(v, 1 - cam.fs);
  drawHeader(i, t, 1, cam.fs);
}
function drawFrame(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; noGlow();
  ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, H);
  // the column that takes the full frame is drawn last, over the other two
  const fs = [0, 1, 2].map((i) => fsAt(i, t)), top = fs.indexOf(Math.max(...fs));
  for (const i of [0, 1, 2].filter((k) => k !== top).concat([top])) if (i === top || fs[top] < 0.999) drawColumn(i, t);
  if (t >= END_T) {
    const a = eout(ramp(t, END_T, END_T + 0.35));
    ctx.fillStyle = `rgba(0,0,0,${0.8 * a})`; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 3; i++) drawHeader(i, t, 0.45 * a, 0);
    drawFrames();
    const lines = [['IGNORE THOSE WHO LIFT', '#FFFFFF', 880], ['5X LESS THAN YOU.', '#FFFFFF', 958], ["THEY'RE JUST JEALOUS.", '#FF2A4A', 1070]];
    lines.forEach(([s, col, y], j) => {
      const k = ramp(t, END_T + 0.15 + 0.4 * j, END_T + 0.45 + 0.4 * j);
      punch(s, W / 2, y, j === 2 ? 66 : 60, col, k, { from: 1.15, sp: '1px', glow: j === 2 ? RED : '#FFFFFF', core: j === 2 ? '#FFE0E4' : null });
    });
  }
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
  const ev = SIM.audio.slice(), add = (t, k, pan, g, extra) => ev.push(Object.assign({ t, k, pan, g }, extra || {}));
  const smp = (t, name, pan, g, extra) => add(t, 'smp', pan, g, Object.assign({ name }, extra || {}));
  add(0, 'bed', 0, 1, { end: DUR - 0.3 }); add(0, 'sub', 0, 0.8);
  // AGGRESSION
  AGG_LOCKS1.forEach((t) => { add(t, 'clank', -0.55, 0.8, { w: 1.1 }); add(t + 0.01, 'puff', -0.55, 0.3); });
  smp(2.35, 'laugh_bros', -0.6, 0.5); smp(5.4, 'laugh_bros', -0.6, 0.42); smp(8.0, 'laugh_bros', -0.6, 0.38, { dur: 2.6 });
  add(AGG_RACK + 0.32, 'clank', -0.55, 0.9, { w: 1.4 });
  smp(9.15, 'panting', -0.45, 0.85);
  let bt = 9.3; while (bt < AGG_SCREAM - 0.15) { add(bt, 'heart', -0.2, lerp(0.5, 1, ramp(bt, 9.3, 11.9))); bt += 60 / lerp(72, 130, ramp(bt, 9.3, 11.9)); }
  add(AGG_SCREAM - 0.6, 'riser', -0.4, 0.7, { dur: 0.6 });
  smp(AGG_SCREAM + 0.02, 'scream_a', -0.4, 1.0); add(AGG_SCREAM + 0.05, 'whoomp', -0.4, 0.9); add(AGG_SCREAM + 0.05, 'sub', -0.4, 0.8);
  AGG_SLAM.forEach((t) => { add(t, 'plate', -0.55, 1.0); add(t, 'sub', -0.55, 0.5); });
  add(AGG_UNRACK + 0.2, 'unrack', -0.55, 1.0); add(AGG_UNRACK + 0.2, 'sub', -0.55, 0.5);
  AGG_LOCKS2.forEach((t, k) => { add(t, 'clank', -0.55, 0.9, { w: 1.4 }); if (k % 2) add(t, 'sub', -0.55, 0.3); });
  add(AGG_DONE, 'lock', -0.55, 1.0, { tone: 'red' }); add(AGG_DONE + 0.4, 'clank', -0.55, 0.7, { w: 1.3 });
  smp(AGG_DONE + 0.55, 'victory_hit', -0.35, 0.95); add(AGG_DONE + 0.85, 'whoomp', -0.4, 0.7);
  // DISCIPLINE
  DISC_LOCKS.forEach((t) => t > 0 && add(t, 'clank', 0.0, 0.5, { w: 0.85 }));
  DISC_BOTTOMS.forEach((t) => t < DISC_T1 && add(t, 'tick', 0.0, 0.15));
  add(DISC_T1, 'lock', 0.0, 0.9, { tone: 'cyan' }); add(DISC_T1 + 0.66, 'clank', 0.0, 0.5, { w: 0.9 });
  for (let s = DISC_WALK + 0.06; s < DISC_WALK + 1.2; s += 0.377) add(s, 'step', -0.1, 0.45);
  // EGO
  EGO_R1.forEach((p) => p.t1 > 0 && add(p.t1, 'clank', 0.55, 0.35, { w: 0.6 }));
  THROWS.forEach((q) => { add(q.tt, 'flick', 0.65, 0.5); add(q.th, 'paper', 0.5, 0.7); smp(q.th, 'paper', 0.5, 0.45); });
  smp(0.55, 'laugh_group', 0.6, 0.4, { dur: 3.0 }); smp(3.3, 'laugh_bros', 0.65, 0.35);
  add(EGO_REL, 'flick', 0.5, 0.9); add(EGO_B.relImpact, 'slam', 0.5, 0.55);
  smp(6.17, 'scream_e', 0.5, 0.95); smp(7.5, 'laugh_group', 0.6, 0.5); smp(15.45, 'laugh_bros', 0.65, 0.4);
  // the third guy's footsteps follow his legs: a contact every half stride
  const stepsAlong = (a, b, g) => { let n0 = null; for (let s = a; s <= b; s += 1 / 240) { const q = kickerPlace(s), n = Math.floor((q.dist / 18 - Math.PI / 2) / Math.PI); if (n0 !== null && n !== n0 && q.ws > 0.2) add(s, 'step', 0.6, g * q.ws * lerp(0.7, 1, (q.yo - BG_YO) / -BG_YO), { dur: 0.35 }); n0 = n; } };
  stepsAlong(KWALK[0], KWALK[1], 0.5); stepsAlong(KSTEP[0], KSTEP[1], 0.5); stepsAlong(KAWAY[0], KAWAY[1], 0.5);
  smp(EGO_KICK - 0.03, 'kick_hit', 0.5, 1.0); add(EGO_KICK, 'sub', 0.5, 0.6);
  add(EGO_KICK + 0.55, 'thud', 0.45, 1.0);
  smp(EGO_KICK + 0.6, 'laugh_group', 0.55, 0.85); smp(EGO_KICK + 0.95, 'laugh_bros', 0.65, 0.5);
  add(EGO_RISE - 0.85, 'heart', 0.4, 0.6); add(EGO_RISE - 0.25, 'heart', 0.4, 0.8);
  smp(EGO_RISE - 0.05, 'rebirth', 0.45, 0.95); add(EGO_RISE, 'shimmer', 0.5, 0.8); add(EGO_RISE, 'whoomp', 0.45, 0.8); add(EGO_RISE + 0.25, 'riser', 0.4, 0.5, { dur: 1.2 }); add(EGO_RISE + 1.5, 'whoomp', 0.45, 0.6);
  add(EGO_BARUP[0], 'riser', 0.5, 0.45, { dur: EGO_BARUP[1] - EGO_BARUP[0] });
  EGO_PL.forEach((t) => { add(t, 'shimmer', 0.55, 0.7); add(t, 'plate', 0.55, 0.85); });
  add(EGO_LAND, 'slam', 0.5, 1.0); add(EGO_LAND, 'sub', 0.5, 0.8);
  EGO_R2.slice(0, 9).forEach((p) => { add(p.tb2, 'creak', 0.55, 0.35, { dur: p.t1 - p.tb2 }); add(p.t1, 'clank', 0.55, 0.85, { w: 1.7 }); });
  smp(EGO_BREAK, 'crack', 0.5, 1.0); add(EGO_BREAK, 'sub', 0.5, 0.9);
  add(EGO_B.brkImpact, 'slam', 0.5, 1.0); add(EGO_BREAK + 0.5, 'thud', 0.45, 0.8);
  smp(EGO_BREAK + 0.6, 'wheeze', 0.5, 0.9); smp(EGO_BREAK + 0.85, 'laugh_group', 0.6, 0.9); smp(EGO_BREAK + 1.15, 'laugh_bros', 0.65, 0.55);
  smp(EGO_BREAK + 3.7, 'wheeze', 0.5, 0.5, { dur: 2.4 });
  // end card
  add(END_T, 'whoomp', 0, 0.9); add(END_T, 'sub', 0, 0.9); add(END_T + 0.05, 'shimmer', 0, 0.6);
  [0, 1, 2].forEach((j) => add(END_T + 0.15 + 0.4 * j, 'tick', 0, 0.5));
  resetSim();
  return ev.sort((a, b) => a.t - b.t);
};
window.META = { W, H, FPS, DUR, NF };
window.ready = document.fonts.load('700 64px Outfit').then(() => document.fonts.ready).then(() => true);

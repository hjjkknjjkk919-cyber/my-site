/* lanes 9x16 — engine: three horizontal lanes inside the Shorts safe area, a camera per lane, full-screen moments,
   lane HUD (name, value, progress bar), title, end card and the public API used by render.js. The scene (SC) is loaded before. */
'use strict';
// Shorts safe area: title from y 200, lanes 330..1534; the right edge (like/comment buttons) only holds background
const LANE_Y0 = 330, LANE_H = 392, LANE_GAP = 14, LANE_X0 = 24, LANE_W = 1032;
const LAY = SC.LAYOUT || null; // optional custom layout: {x, y, w, h, gap, r, hud: true, outer: true}
const NL = SC.NLANES || 3, LI = Array.from({ length: NL }, (_, k) => k);
const LANE_RECT = LI.map((i) => (LAY ? { x: LAY.x, y: LAY.y + i * (LAY.h + LAY.gap), w: LAY.w, h: LAY.h, r: LAY.r }
  : { x: LANE_X0, y: LANE_Y0 + i * (LANE_H + LANE_GAP), w: LANE_W, h: LANE_H, r: 14 }));
const DUR = SC.DUR, NF = Math.round(DUR * FPS), END_T = SC.END_T, FS_TR = SC.FS_TR || 0.45;

// lane rectangle at time t: static, or animated by the scene (SC.RECTS) for lane elimination: {x, y, w, h, r, a (opacity), ah (content anchor height)}
const rectAt = (i, t) => (SC.RECTS ? SC.RECTS(i, t) : Object.assign({ a: 1, ah: LANE_RECT[i].h }, LANE_RECT[i]));
function viewOf(i, fs, t) {
  const a = rectAt(i, t);
  return { x: lerp(a.x, 0, fs), y: lerp(a.y, 0, fs), w: lerp(a.w, W, fs), h: lerp(a.h, H, fs), r: lerp(a.r, 0, fs), fs, a: a.a, ah: lerp(a.ah, H, fs) };
}
function fsAt(i, t) {
  let f = 0;
  for (const [c, a, b] of SC.FS_WIN) if (c === i) f = Math.max(f, sine(ramp(t, a, a + FS_TR)) * (1 - sine(ramp(t, b, b + FS_TR))));
  return f;
}
function camAt(i, t, tr = t) {
  const f = fsAt(i, tr), a = SC.cam(i, t), b = f > 0 ? SC.fcam(i, t) : a;
  return { z: Math.exp(lerp(Math.log(a[0]), Math.log(b[0]), f)), fx: lerp(a[1], b[1], f), fy: lerp(a[2], b[2], f), ar: lerp(a[3], b[3], f), fs: f };
}
// world point -> screen point for a lane camera (after drawLane filled cam.v / ox / oy)
const camXY = (cam, x, y) => [cam.v.x + cam.v.w / 2 + cam.ox + (x - cam.fx) * cam.z, cam.ay + cam.oy + (y - cam.fy) * cam.z];

function vignette(v) {
  const cx = v.x + v.w / 2, cy = v.y + v.h / 2, r = Math.hypot(v.w, v.h) * 0.62;
  const g = ctx.createRadialGradient(cx, cy, r * 0.35, cx, cy, r);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.62)');
  ctx.fillStyle = g; ctx.fillRect(v.x, v.y, v.w, v.h);
  const tg = ctx.createLinearGradient(0, v.y, 0, v.y + 110 + 200 * v.fs);
  tg.addColorStop(0, 'rgba(0,0,0,0.75)'); tg.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = tg; ctx.fillRect(v.x, v.y, v.w, 110 + 200 * v.fs);
}
function drawBorder(v, a, col) {
  if (a <= 0.01) return;
  ctx.save(); ctx.globalAlpha = a; ctx.lineWidth = 1.5;
  ctx.shadowColor = 'rgba(255,255,255,0.30)'; ctx.shadowBlur = 9; ctx.strokeStyle = col || 'rgba(255,255,255,0.72)';
  ctx.beginPath(); ctx.roundRect(v.x, v.y, v.w, v.h, v.r + 1); ctx.stroke();
  ctx.shadowBlur = 0; ctx.restore();
}
function ltxt(s, x, y, size, color, sp = 0) {
  ctx.font = `700 ${size}px Outfit`; ctx.letterSpacing = sp + 'px'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillStyle = color; ctx.fillText(s, x, y); const w = ctx.measureText(s).width; ctx.letterSpacing = '0px';
  return w;
}
function drawLaneHud(i, t, v, fs) {
  const L = SC.LANES[i], p = SC.progress(i, t), sc = 1 + 0.35 * fs, a = (SC.hudAlpha ? SC.hudAlpha(i, t) : 1) * (v.a === undefined ? 1 : v.a);
  if (a <= 0.01) return;
  let col = toRgb(L.color);
  if (p.fail) col = mixc(col, RED, p.fail);
  if (LAY && LAY.col) { // narrow column HUD: name, big value under it, bar under that
    const cx = v.x + 14 * sc, cy = v.y + lerp(26, 236, fs);
    ctx.save(); ctx.globalAlpha = a;
    ctx.fillStyle = rgba(col, 1); ctx.beginPath(); ctx.arc(cx + 4, cy, 4 * sc, 0, 6.283); ctx.fill();
    ltxt(p.name || L.name, cx + 14 * sc, cy, 18 * sc, rgba(mixc(col, '#FFFFFF', 0.35), 1), 1.5);
    const fl = p.flash || 0; glow(col, 6 + 16 * fl, 0.5 + 0.4 * fl);
    const vw = ltxt(p.label, cx, cy + 34 * sc, 38 * sc, rgba(mixc(mixc('#FFFFFF', col, 0.1 + 0.5 * fl), RED, 0.7 * (p.fail || 0)), 1)); noGlow();
    if (p.fail) { ctx.strokeStyle = rgba(RED, p.fail); ctx.lineWidth = 4 * sc; ctx.lineCap = 'round'; glow(RED, 8, 0.9);
      ctx.beginPath(); ctx.moveTo(cx - 4, cy + 38 * sc); ctx.lineTo(cx - 4 + (vw + 8) * eout(p.fail), cy + 30 * sc); ctx.stroke(); noGlow();
      if (p.tag) { glow(RED, 8, 0.8); ltxt(p.tag, cx + vw + 10 * sc, cy + 36 * sc, 20 * sc, rgba(RED, p.fail), 1.5); noGlow(); } }
    const by = cy + 62 * sc, bx1 = v.x + v.w - 14 * sc, bw = (bx1 - cx) * clamp(p.frac, 0, 1);
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.beginPath(); ctx.roundRect(cx, by, bx1 - cx, 6 * sc, 3 * sc); ctx.fill();
    if (p.water) { ctx.fillStyle = 'rgba(40,150,255,0.75)'; ctx.beginPath(); ctx.roundRect(cx, by + 1, Math.max(4, (bx1 - cx) * clamp(p.water, 0, 1)), 4 * sc, 2 * sc); ctx.fill(); }
    glow(col, 10 + 14 * fl, 0.9); ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.4 * fl), 1); ctx.beginPath(); ctx.roundRect(cx, by, Math.max(6, bw), 6 * sc, 3 * sc); ctx.fill(); noGlow();
    ctx.restore(); return;
  }
  const cu = LAY && LAY.hud, x0 = v.x + (cu ? 24 : 26) * sc, y0 = v.y + (cu ? lerp(38, 236, fs) : lerp(34, 236, fs));
  ctx.save(); ctx.globalAlpha = a;
  glow(col, 10, 0.7); const nw = ltxt(L.name, x0, y0, 25 * sc, rgba(col, 1), 3); noGlow();
  const vx = x0 + nw + 18 * sc;
  const fl = p.flash || 0;
  glow(col, 8 + 18 * fl, 0.6 + 0.3 * fl);
  const vw = ltxt(p.label, vx, y0 + 1, 33 * sc, rgba(mixc(mixc('#FFFFFF', col, 0.15 + 0.5 * fl), RED, 0.7 * (p.fail || 0)), 1)); noGlow();
  if (p.fail && SC.noStrike) { if (p.tag) { glow(RED, 8, 0.8); ltxt(p.tag, vx + vw + 16 * sc, y0 + 1, 22 * sc, rgba(RED, p.fail), 2); noGlow(); } }
  else if (p.fail) { // frozen and struck through
    ctx.strokeStyle = rgba(RED, p.fail); ctx.lineWidth = 4 * sc; ctx.lineCap = 'round'; glow(RED, 8, 0.9);
    ctx.beginPath(); ctx.moveTo(vx - 6, y0 + 4); ctx.lineTo(vx - 6 + (vw + 12) * eout(p.fail), y0 - 4); ctx.stroke(); noGlow();
    if (p.tag) { glow(RED, 8, 0.8); ltxt(p.tag, vx + vw + 16 * sc, y0 + 1, 22 * sc, rgba(RED, p.fail), 2); noGlow(); }
  }
  const bx0 = x0, bx1 = cu ? v.x + v.w - 24 * sc : v.x + Math.min(v.w - 150, 880 * sc), by = cu ? y0 + 18 * sc : y0 + 30 * sc, bw = (bx1 - bx0) * clamp(p.frac, 0, 1);
  ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.beginPath(); ctx.roundRect(bx0, by, bx1 - bx0, 6 * sc, 3 * sc); ctx.fill();
  glow(col, 10 + 14 * fl, 0.9); ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.4 * fl), 1);
  ctx.beginPath(); ctx.roundRect(bx0, by, Math.max(6, bw), 6 * sc, 3 * sc); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(bx0 + Math.max(3, bw - 3), by + 3 * sc, 3.4 * sc, 0, Math.PI * 2); ctx.fill(); noGlow();
  if (cu) { ctx.restore(); return; }
  // finish flag at the end of the bar
  const fx = bx1 + 12 * sc, fy = by + 3 * sc, q = 5 * sc;
  ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.fillRect(fx - 1, fy - 14 * sc, 2, 20 * sc);
  for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) { ctx.fillStyle = (r + c) % 2 ? 'rgba(255,255,255,0.85)' : 'rgba(30,30,36,0.9)'; ctx.fillRect(fx + 1 + c * q, fy - 14 * sc + r * q, q, q); }
  ctx.restore();
}
const IMP = SC.IMPACTS || [];
const hitFrames = (int) => (int >= 0.9 ? 4 : int >= 0.7 ? 3 : int >= 0.5 ? 2 : 0);
function impactFx(i, tr) { // directional damped shake, zoom punch, horizon tilt, rim flash, shockwave rings
  const o = { ox: 0, oy: 0, zoom: 1, tilt: 0, rim: null, ring: [], thunder: 0 };
  for (const [ti, int, col, type, mask, opt] of IMP) {
    if (mask && mask.indexOf(i) < 0) continue;
    const age = tr - ti; if (age < 0 || age > 0.55) continue;
    const op = opt || {}, dec = Math.exp(-age / (0.1 + 0.1 * int)), A = (op.shake !== undefined ? op.shake : 10 + 16 * int) * dec, ang = hash(ti * 7.3) * 6.283, ph = Math.cos(age * 70);
    o.ox += A * ph * Math.cos(ang); o.oy += A * ph * Math.sin(ang);
    o.zoom *= 1 + (SC.ZPUNCH ? SC.ZPUNCH(age) * int : 0.045 * int * Math.sin(Math.PI * clamp(age / 0.3, 0, 1)));
    o.tilt += (hash(ti * 3.1) < 0.5 ? -1 : 1) * 1.8 * int * dec * Math.cos(age * 40) * Math.PI / 180;
    if (age < 0.034) o.rim = col;
    if (type === 'thunder' && age < 0.05) o.thunder = Math.max(o.thunder, 0.55 * int);
    if (age < 0.45 && !SC.NORING && op.ring !== false) o.ring.push([int, col, age]);
  }
  return o;
}
function drawLane(i, tr) {
  const t = SC.TWARP ? SC.TWARP(i, tr) : tr, fx = impactFx(i, tr);
  const cam = camAt(i, t, tr), v = viewOf(i, cam.fs, tr), amp = SC.shake(i, t) * (1 + 0.4 * cam.fs);
  if (v.h < 3 || v.a < 0.01) return;
  cam.z *= fx.zoom;
  cam.v = v; cam.ay = v.y + v.h / 2 + (cam.ar - 0.5) * v.ah; cam.ox = amp * noise(t * 31 + i * 7) + fx.ox; cam.oy = amp * noise(t * 29 + i * 3 + 50) + fx.oy;
  ctx.save();
  ctx.beginPath(); ctx.roundRect(v.x + 0.75, v.y + 0.75, v.w - 1.5, v.h - 1.5, v.r); ctx.clip();
  ctx.fillStyle = '#000000'; ctx.fillRect(v.x, v.y, v.w, v.h);
  ctx.save();
  ctx.translate(v.x + v.w / 2 + cam.ox, cam.ay + cam.oy); ctx.rotate(fx.tilt); ctx.scale(cam.z, cam.z); ctx.translate(-cam.fx, -cam.fy);
  SC.drawWorld(i, t, cam, v);
  ctx.restore();
  if (SC.drawScreen) SC.drawScreen(i, t, cam, v);
  if (SC.GRAIN) { const fr = Math.round(t * FPS); ctx.fillStyle = 'rgba(255,255,255,0.07)'; for (let k = 0; k < 160; k++) ctx.fillRect(v.x + hash(k * 3.7 + fr * 17.3) * v.w, v.y + hash(k * 5.9 + fr * 11.1) * v.h, 1.4, 1.4);
    ctx.fillStyle = 'rgba(0,0,0,0.12)'; for (let k = 0; k < 160; k++) ctx.fillRect(v.x + hash(k * 7.1 + fr * 13.7) * v.w, v.y + hash(k * 2.3 + fr * 19.9) * v.h, 1.6, 1.6); }
  vignette(v);
  { const cx = v.x + v.w / 2, cy = v.y + v.h * 0.6;
    for (const [int, col, age] of fx.ring) { const u = age / 0.45, r = 30 + (380 + 300 * int) * eout(u), a = (1 - u) * 0.8;
      ctx.save(); ctx.strokeStyle = rgba(col, a); ctx.lineWidth = 1.5 + 7 * (1 - u); glow(col, 14, 0.8 * a); ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke(); noGlow();
      ctx.lineWidth = 2; ctx.beginPath(); for (let k = 0; k < 16; k++) { const an = k / 16 * 6.283 + hash(k * 2.1) * 0.3, r0 = r * 0.55, r1 = r0 + (30 + 90 * hash(k * 5.3)) * (1 - u); ctx.moveTo(cx + Math.cos(an) * r0, cy + Math.sin(an) * r0); ctx.lineTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); }
      ctx.stroke(); ctx.restore(); }
    if (fx.thunder > 0) { ctx.fillStyle = rgba('#E6F6FF', fx.thunder); ctx.fillRect(v.x, v.y, v.w, v.h); } }
  const fl = SC.flash ? SC.flash(i, t) : null;
  if (fl && fl[1] > 0.005) { ctx.fillStyle = rgba(fl[0], fl[1]); ctx.fillRect(v.x, v.y, v.w, v.h); }
  const dm = Math.min(1, (SC.dim ? SC.dim(i, t) : 0) + (1 - v.a));
  if (dm > 0.005) { ctx.fillStyle = `rgba(0,0,0,${dm})`; ctx.fillRect(v.x, v.y, v.w, v.h); }
  ctx.restore();
  drawBorder(v, (1 - cam.fs) * v.a, SC.border ? SC.border(i, tr) : null);
  if (fx.rim) { ctx.save(); ctx.globalAlpha = v.a; ctx.lineWidth = 5; ctx.strokeStyle = rgba(fx.rim, 0.95); glow(fx.rim, 16, 0.9); ctx.beginPath(); ctx.roundRect(v.x, v.y, v.w, v.h, v.r + 1); ctx.stroke(); noGlow(); ctx.restore(); }
  ctx.save(); ctx.beginPath(); ctx.roundRect(v.x + 0.75, v.y + 0.75, v.w - 1.5, v.h - 1.5, v.r); ctx.clip();
  drawLaneHud(i, t, v, cam.fs);
  ctx.restore();
  if (SC.drawAfter) SC.drawAfter(i, t, cam, v);
}
function drawTitle(t, a) {
  if (a <= 0.01 || !SC.TITLE) return;
  const k = eout(ramp(t, 0, 0.35));
  ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2, 262); ctx.scale(lerp(1.25, 1, k), lerp(1.25, 1, k));
  ctx.font = '700 54px Outfit'; ctx.letterSpacing = '1px'; ctx.textBaseline = 'middle';
  const parts = SC.TITLE, ws = parts.map((p) => ctx.measureText(p[0]).width), tot = ws.reduce((s, w) => s + w, 0);
  let x = -tot / 2;
  parts.forEach(([s, c], j) => {
    ctx.textAlign = 'left'; ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.9)'; ctx.lineWidth = 9; ctx.strokeText(s, x, 0);
    glow(c, 16, 0.8); ctx.fillStyle = c; ctx.fillText(s, x, 0); noGlow(); x += ws[j];
  });
  ctx.letterSpacing = '0px'; ctx.restore();
}
function drawFrame(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; noGlow();
  ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, H);
  const fs = LI.map((i) => fsAt(i, t)), top = fs.indexOf(Math.max(...fs));
  drawTitle(t, 1 - fs[top]);
  const gc = SC.GCAM ? SC.GCAM(t) : null, gz = gc && (gc[0] > 1.001 || Math.abs(gc[4] || 0) > 1e-4); // global camera over the whole lane layout: [zoom, focusX, focusY]
  if (gz) { ctx.save(); ctx.beginPath(); { const wc = SC.WCLIP || [180, 1560]; ctx.rect(0, wc[0], W, wc[1]); } ctx.clip(); ctx.translate(W / 2, gc[3] || 955); if (gc[4]) ctx.rotate(gc[4]); ctx.scale(gc[0], gc[0]); ctx.translate(-gc[1], -gc[2]); }
  for (const i of LI.filter((k) => k !== top).concat([top])) if (i === top || fs[top] < 0.999) drawLane(i, t);
  if (gz) ctx.restore();
  if (SC.drawTop) SC.drawTop(t);
  if (SC.NOEND) { /* no end card */ }
  for (const [a0, a1, s, cy, fsz] of (SC.CAPTIONS || [])) { // clean spaced-out caption at the emotional beat (optional y, multi-line with \n)
    const k = sine(ramp(t, a0, a0 + 0.4)) * (1 - sine(ramp(t, a1 - 0.4, a1)));
    if (k <= 0.01) continue;
    ctx.save(); ctx.globalAlpha = k; ctx.font = `700 ${fsz || 36}px Outfit`; ctx.letterSpacing = (fsz ? Math.round(fsz * 0.2) : 10) + 'px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    s.split('\n').forEach((ln, j) => { const y = (cy || 1418) + (fsz ? fsz * 1.45 : 54) * j;
      ctx.shadowColor = 'rgba(0,0,0,0.9)'; ctx.shadowBlur = 14; ctx.fillStyle = 'rgba(0,0,0,0.9)'; ctx.fillText(ln, W / 2 + 5, y + 2);
      ctx.shadowBlur = 0; ctx.fillStyle = '#F2F4F8'; ctx.fillText(ln, W / 2 + 5, y); });
    ctx.letterSpacing = '0px'; ctx.restore();
  }
  if (t >= END_T) {
    const a = eout(ramp(t, END_T, END_T + 0.35));
    ctx.fillStyle = `rgba(0,0,0,${(SC.END_DIM === undefined ? 0.82 : SC.END_DIM) * a})`; ctx.fillRect(0, 0, W, H);
    SC.END.forEach(([s, col, y, size], j) => {
      const k = ramp(t, END_T + 0.12 + 0.32 * j, END_T + 0.4 + 0.32 * j);
      punch(s, W / 2, y, size, col, k, { from: 1.2, sp: '1px', glow: col === '#FFFFFF' ? '#FFFFFF' : col, core: col === '#FFFFFF' ? null : '#FFFFFF' });
    });
  }
  if (LAY && LAY.outer) { // thin glowing white perimeter
    ctx.save(); ctx.lineWidth = 1.5; ctx.strokeStyle = 'rgba(255,255,255,0.50)'; ctx.shadowColor = 'rgba(255,255,255,0.28)'; ctx.shadowBlur = 8;
    ctx.beginPath(); ctx.rect(2, 2, W - 4, H - 4); ctx.stroke(); ctx.shadowBlur = 0; ctx.restore();
  }
  if (SC.drawTop2) SC.drawTop2(t);
}

// ------------------------------------------------------------------ public API
window.renderAtTime = (t) => {
  const f = clamp(Math.round(t * FPS), 0, NF - 1);
  let ff = f; // hit-stop: the whole frame freezes for 4 frames on a heavy impact
  for (const m of IMP) { const hf = Math.round(m[0] * FPS), n = m[5] && m[5].hit !== undefined ? m[5].hit : hitFrames(m[1]); if (n && f >= hf && f < hf + n) ff = hf; }
  CUR_T = ff * DT;
  drawFrame(ff * DT);
  return f;
};
window.rigStats = () => ({ ...STATS });
window.getAudioEvents = () => SC.audio().sort((a, b) => a.t - b.t);
window.META = { W, H, FPS, DUR, NF, NAME: SC.NAME, SAFE: SC.SAFE || [200, 1540] };
window.ready = document.fonts.load('700 64px Outfit').then(() => document.fonts.load('64px Anton')).then(() => document.fonts.ready).then(() => true);

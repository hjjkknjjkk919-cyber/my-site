/* EARTHEN PIT EPIC — "EVERY STONE THROWN AT YOU IS A STEP" (27 s, 9:16, content y 190..1750, 60 fps).
   A 270 px chimney dug into wet loam (world x 405..675, surface y 420, floor y 2500). Stones are thrown down from the unseen rim, ricochet
   off the opposite wall and wedge; DISCIPLINE (cyan) climbs them, slips on a wet cobble, is pinned by "NO ONE BELIEVES IN YOU.", tears free
   before "STAY DOWN." lands, drags himself out into an apocalyptic sunset storm where EGO and ENVY back away in shame, vaults clear,
   and the undercut lip collapses under them. A volumetric spotlight finds him at the top. */
'use strict';
const ICE = '#00F0FF', EGO_C = '#FFD700', ENVY_C = '#A8B2BD';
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
// ------------------------------------------------------------------ the earthen shaft: world y 420 (surface) .. 2500 (floor), x 405..675
const TOP = 420, PITF = 2500, SL = 405, SR = 675, SCX = 540;
const T_PIN = 15.0, T_FREE = 17.6, T_SD = 17.8, T_KNEE = 19.8, T_REV = 19.2, T_VAULT = 21.2, T_LAND = 22.2, T_COLL = 22.25, T_SPOT = 24.0, T_END = 27.0;
const SOIL = ['#1E1610', '#2B2017', '#140F0B'], CLAY = '#3A2C20';
const OFF = {};
function offCanvas(w, h, fn) { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); const g = c.getContext('2d'); fn(g, c.width, c.height); return c; }
const CRUST = [150, SL], CAV_Y = 560; // the undercut lip on the left bank: a thin crust (y 420..452) over a hollow
const edgeL = (y) => SL + 5 * noise(y * 0.031) + 3 * noise(y * 0.11 + 4), edgeR = (y) => SR + 5 * noise(y * 0.027 + 9) + 3 * noise(y * 0.13 + 2);
const WS = 1.5; // wall canvas scale
function soilTexture(g, x0, y0, w, h, seed) { // loamy soil, clay strata, flecks, embedded pebbles (in world units, g pre-scaled)
  const r = rng(seed);
  const gr = g.createLinearGradient(0, y0, 0, y0 + h); gr.addColorStop(0, '#2B2017'); gr.addColorStop(0.3, '#1E1610'); gr.addColorStop(1, '#140F0B');
  g.fillStyle = gr; g.fillRect(x0, y0, w, h);
  for (let k = 0; k < 26; k++) { // wavy clay strata, some glistening wet
    const y = y0 + r() * h, th = 4 + 16 * r(), wet = r() < 0.5;
    g.beginPath(); for (let x = x0; x <= x0 + w + 20; x += 20) g.lineTo(x, y + 8 * noise(x * 0.01 + k * 3) + 4 * noise(x * 0.05 + k));
    for (let x = x0 + w + 20; x >= x0; x -= 20) g.lineTo(x, y + th + 8 * noise(x * 0.01 + k * 3) + 3 * noise(x * 0.07 + k * 2));
    g.closePath(); g.fillStyle = r() < 0.5 ? CLAY : 'rgba(58,44,32,0.7)'; g.fill();
    if (wet) { g.strokeStyle = 'rgba(150,130,110,0.22)'; g.lineWidth = 1; g.beginPath(); for (let x = x0; x <= x0 + w + 20; x += 20) g.lineTo(x, y + 1 + 8 * noise(x * 0.01 + k * 3) + 4 * noise(x * 0.05 + k)); g.stroke(); }
  }
  for (let k = 0; k < w * h / 260; k++) { g.fillStyle = r() < 0.5 ? `rgba(0,0,0,${0.25 + 0.3 * r()})` : `rgba(120,100,80,${0.12 + 0.2 * r()})`; g.fillRect(x0 + r() * w, y0 + r() * h, 1 + 2 * r(), 1 + 2 * r()); }
  for (let k = 0; k < w * h / 9000; k++) { const x = x0 + r() * w, y = y0 + r() * h, rr = 2 + 7 * r(); // pebbles in the dirt
    g.fillStyle = `rgb(${60 + 40 * r() | 0},${55 + 35 * r() | 0},${50 + 30 * r() | 0})`; g.beginPath(); g.ellipse(x, y, rr, rr * (0.6 + 0.3 * r()), r() * 3, 0, 7); g.fill();
    g.fillStyle = 'rgba(0,0,0,0.5)'; g.beginPath(); g.ellipse(x + rr * 0.2, y + rr * 0.4, rr * 0.9, rr * 0.35, 0, 0, 7); g.fill(); }
}
function rootPath(g, x, y, dir, len, w, seed) { // a gnarled root growing out of the wall into the shaft
  const r = rng(seed); let px = x, py = y, a = dir > 0 ? 0.25 : Math.PI - 0.25;
  const pts = [[px, py]];
  for (let k = 0; k < 9; k++) { a += (r() - 0.45) * 0.7 * (dir > 0 ? 1 : -1); px += Math.cos(a) * len / 9; py += Math.abs(Math.sin(a)) * len / 9 + 2; pts.push([px, py]); }
  for (const [lw, col] of [[w + 2, '#0D0906'], [w, '#3B2A1C'], [w * 0.35, '#6B5038']]) { g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); pts.forEach((p, i) => { const k = i / pts.length; g.lineWidth = lw * (1 - 0.8 * k); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); }); g.stroke(); }
  for (let k = 0; k < 4; k++) { const p = pts[2 + k * 2]; g.strokeStyle = '#2B1F15'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(p[0], p[1]); g.quadraticCurveTo(p[0] + dir * 8, p[1] + 10, p[0] + dir * (4 + 10 * r()), p[1] + 18 + 10 * r()); g.stroke(); }
}
function wallCanvases() {
  if (OFF.wallL) return;
  const H0 = TOP, H1 = PITF + 140, M = 70;
  // left: world x -200..SL+M
  OFF.wallL = offCanvas((SL + M + 200) * WS, (H1 - H0) * WS, (g) => { g.scale(WS, WS); g.translate(200, -H0);
    g.save(); g.beginPath(); g.moveTo(-200, H0 + 32); g.lineTo(CRUST[0], H0 + 32); g.lineTo(CRUST[0], CAV_Y);
    for (let y = CAV_Y; y <= H1; y += 8) g.lineTo(edgeL(y), y); g.lineTo(-200, H1); g.closePath(); g.clip();
    soilTexture(g, -200, H0, SL + M + 200, H1 - H0, 11);
    const sh = g.createLinearGradient(SL - 70, 0, SL + 4, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.45)'); g.fillStyle = sh; g.fillRect(SL - 70, H0, 80, H1 - H0);
    g.restore();
    g.save(); g.fillStyle = '#0B0806'; g.beginPath(); g.moveTo(CRUST[0], H0 + 32); g.quadraticCurveTo(CRUST[0] - 30, CAV_Y - 40, CRUST[0], CAV_Y); g.lineTo(SL, CAV_Y); g.lineTo(SL, H0 + 32); g.closePath(); g.fill(); g.restore(); // the hollow
    g.strokeStyle = 'rgba(160,140,120,0.35)'; g.lineWidth = 1.4; g.beginPath(); for (let y = CAV_Y; y <= H1; y += 8) g.lineTo(edgeL(y) + 0.5, y); g.stroke();
    const r = rng(5); for (let k = 0; k < 16; k++) { const y = CAV_Y + 40 + r() * (PITF - CAV_Y - 80); rootPath(g, edgeL(y) - 4, y, 1, 22 + 40 * r(), 3 + 4 * r(), 50 + k); }
    for (let k = 0; k < 6; k++) rootPath(g, CRUST[0] + 40 + r() * 200, H0 + 30, 1, 30 + 40 * r(), 2 + 3 * r(), 80 + k); // roots hanging out of the crust underside
  });
  OFF.wallR = offCanvas((1300 - SR + M) * WS, (H1 - H0) * WS, (g) => { g.scale(WS, WS); g.translate(-(SR - M), -H0);
    g.save(); g.beginPath(); g.moveTo(1300, H0); g.lineTo(SR, H0); for (let y = H0; y <= H1; y += 8) g.lineTo(edgeR(y), y); g.lineTo(1300, H1); g.closePath(); g.clip();
    soilTexture(g, SR - M, H0, 1300 - SR + M, H1 - H0, 23);
    const sh = g.createLinearGradient(SR - 4, 0, SR + 70, 0); sh.addColorStop(0, 'rgba(0,0,0,0.45)'); sh.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = sh; g.fillRect(SR - 10, H0, 80, H1 - H0);
    g.restore();
    g.strokeStyle = 'rgba(160,140,120,0.35)'; g.lineWidth = 1.4; g.beginPath(); for (let y = H0; y <= H1; y += 8) g.lineTo(edgeR(y) - 0.5, y); g.stroke();
    const r = rng(9); for (let k = 0; k < 16; k++) { const y = TOP + 30 + r() * (PITF - TOP - 80); rootPath(g, edgeR(y) + 4, y, -1, 22 + 40 * r(), 3 + 4 * r(), 90 + k); }
  });
  OFF.back = offCanvas(300 * WS, (H1 - H0) * WS, (g) => { g.scale(WS, WS); g.translate(-(SL - 15), -H0); soilTexture(g, SL - 15, H0, 300, H1 - H0, 37);
    g.fillStyle = 'rgba(5,4,3,0.72)'; g.fillRect(SL - 15, H0, 300, H1 - H0); });
}
function drawWalls(t, lf, ext) {
  wallCanvases();
  const H0 = TOP, H1 = PITF + 140;
  ctx.drawImage(OFF.back, SL - 15, H0, 300, H1 - H0);
  { const g = ctx.createLinearGradient(0, H0, 0, PITF); g.addColorStop(0, `rgba(30,24,30,${0.25 + 0.25 * ext})`); g.addColorStop(0.25, 'rgba(0,0,0,0.1)'); g.addColorStop(1, 'rgba(0,0,0,0.55)'); ctx.fillStyle = g; ctx.fillRect(SL - 15, H0, 300, H1 - H0); }
  ctx.drawImage(OFF.wallL, -200, H0, SL + 70 + 200, H1 - H0);
  ctx.drawImage(OFF.wallR, SR - 70, H0, 1300 - SR + 70, H1 - H0);
  // muddy water streaming down both inner faces
  ctx.save(); ctx.lineCap = 'round';
  for (let k = 0; k < 26; k++) { const side = k % 2, y0 = TOP + 60 + hash(k * 3.3) * (PITF - TOP - 200), len = 60 + 160 * hash(k * 1.7), x = side ? edgeR(y0) - 1.5 : edgeL(y0) + 1.5;
    ctx.strokeStyle = `rgba(70,52,38,${0.55})`; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(side ? edgeR(y0 + len) - 1.5 : edgeL(y0 + len) + 1.5, y0 + len); ctx.stroke();
    for (let d = 0; d < 2; d++) { const u = ((t * (0.5 + hash(k)) + hash(k * 7.1) + d * 0.5) % 1), yy = y0 + u * len, xx = side ? edgeR(yy) - 1.5 : edgeL(yy) + 1.5;
      ctx.fillStyle = `rgba(${150 + 80 * lf | 0},${140 + 80 * lf | 0},${130 + 90 * lf | 0},${0.6 * (1 - u)})`; ctx.beginPath(); ctx.ellipse(xx, yy, 1.6, 3, 0, 0, 7); ctx.fill(); } }
  ctx.restore();
  // mist hanging in the shaft (dark, thickening upward so the stones drop "out of the dark")
  sprites();
  for (let k = 0; k < 10; k++) { const y = TOP + 120 + (k / 10) * (PITF - TOP), x = SCX + 60 * Math.sin(t * 0.2 + k * 1.7); ctx.globalAlpha = 0.16; ctx.drawImage(OFF.mist, x - 230, y - 90, 460, 180); }
  ctx.globalAlpha = 1;
}
function sprites() {
  if (OFF.mist) return;
  const blob = (col) => offCanvas(256, 256, (g) => { const gr = g.createRadialGradient(128, 128, 8, 128, 128, 128); gr.addColorStop(0, col(1)); gr.addColorStop(0.55, col(0.5)); gr.addColorStop(1, col(0)); g.fillStyle = gr; g.fillRect(0, 0, 256, 256); });
  OFF.mist = blob((a) => `rgba(110,104,100,${a})`); OFF.cloudD = blob((a) => `rgba(14,14,24,${a})`); OFF.cloudM = blob((a) => `rgba(32,24,38,${a})`);
  OFF.cloudF = blob((a) => `rgba(255,110,40,${a})`); OFF.dust = blob((a) => `rgba(92,72,54,${a})`); OFF.mote = blob((a) => `rgba(255,236,200,${a})`);
}
// ------------------------------------------------------------------ the surface: banks, grass, the undercut crust, the storm sky
const LB = [[-700, TOP], ...Array.from({ length: 12 }, (_, k) => [-600 + k * 62, TOP + 1.5 * noise(k * 0.9)]), [CRUST[0], TOP]];
function skyCanvas() {
  if (OFF.sky) return;
  OFF.sky = offCanvas(1800, 1100, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#07080F'); gr.addColorStop(0.35, '#0B0E17'); gr.addColorStop(0.62, '#1A1423'); gr.addColorStop(0.8, '#3A1620'); gr.addColorStop(0.9, '#C93818'); gr.addColorStop(0.96, '#FF5E1A'); gr.addColorStop(1, '#FF9436');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(77); sprites();
    for (let k = 0; k < 70; k++) { const x = r() * w, y = h * (0.05 + 0.75 * r()), s = 180 + 320 * r(); g.globalAlpha = 0.55 + 0.4 * r(); g.drawImage(y > h * 0.6 ? OFF.cloudM : OFF.cloudD, x - s, y - s * 0.4, s * 2, s * 0.8); }
    g.globalCompositeOperation = 'lighter';
    for (let k = 0; k < 26; k++) { const x = w * (0.15 + 0.7 * r()), y = h * (0.74 + 0.16 * r()), s = 160 + 260 * r(); g.globalAlpha = 0.25 + 0.3 * r(); g.drawImage(OFF.cloudF, x - s, y - s * 0.25, s * 2, s * 0.5); } // the torn sunset gap
    g.globalCompositeOperation = 'source-over';
    for (let k = 0; k < 30; k++) { const x = r() * w, y = h * (0.62 + 0.2 * r()), s = 120 + 240 * r(); g.globalAlpha = 0.6; g.drawImage(OFF.cloudD, x - s, y - s * 0.3, s * 2, s * 0.6); } // bruised thunderheads across the glow
    g.globalAlpha = 1;
  });
}
function drawSky(t, cam, lf) {
  skyCanvas();
  const px = (cam.fx - 540) * 0.6;
  ctx.drawImage(OFF.sky, -360 + px, TOP - 1060 + (cam.fy - 600) * 0.25, 1800, 1100);
  if (lf > 0.01) { ctx.fillStyle = `rgba(220,215,240,${0.35 * lf})`; ctx.fillRect(-400 + px, TOP - 1100, 1900, 1110); }
  // far ridges at the horizon: black silhouettes with a sunset rim
  ctx.beginPath(); ctx.moveTo(-500, TOP + 2); for (let x = -500; x <= 1600; x += 30) ctx.lineTo(x, TOP - 18 - 22 * Math.abs(noise(x * 0.004 + 2)) - 10 * noise(x * 0.02)); ctx.lineTo(1600, TOP + 2); ctx.closePath();
  ctx.fillStyle = '#0A0709'; ctx.fill(); ctx.strokeStyle = 'rgba(255,120,50,0.55)'; ctx.lineWidth = 1.2; ctx.stroke();
}
const BOLTS = [[T_REV + 0.05, 260, 1], [20.4, 860, 0.85], [T_LAND, 120, 1.25], [23.1, 940, 0.7], [25.9, 300, 0.55]];
const INNER = [2.9, 6.3, 9.9, 13.6]; // the storm flashing far above while he is deep in the shaft
function LF(t) { let a = 0; for (const [b, , s] of BOLTS) { const u = t - b; if (u >= 0 && u < 0.45) a = Math.max(a, s * (u < 0.05 ? 1 : u < 0.1 ? 0.35 : u < 0.16 ? 0.8 : Math.exp(-(u - 0.16) * 9) * 0.8)); } return a; }
function LFin(t) { let a = 0; for (const b of INNER) { const u = t - b; if (u >= 0 && u < 0.35) a = Math.max(a, u < 0.06 ? 0.6 : Math.exp(-(u - 0.06) * 10) * 0.5); } return a; }
function boltPath(seed, x0, y0, x1, y1) { const r = rng(seed), main = [[x0, y0]]; const n = 14; for (let k = 1; k <= n; k++) { const u = k / n; main.push([lerp(x0, x1, u) + (r() - 0.5) * 90 * (1 - u * 0.4), lerp(y0, y1, u)]); }
  const br = []; for (let b = 0; b < 4; b++) { const i = 2 + Math.floor(r() * 9), p = main[i].slice(), pts = [p]; let a = (r() < 0.5 ? -1 : 1) * (0.5 + 0.6 * r()); for (let k = 0; k < 6; k++) { const q = pts[pts.length - 1]; pts.push([q[0] + Math.sin(a) * 30 + (r() - 0.5) * 20, q[1] + 28 + 10 * r()]); a += (r() - 0.5) * 0.6; } br.push(pts); }
  return { main, br }; }
function drawBolts(t) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const [b, x, s] of BOLTS) { const u = t - b; if (u < 0 || u > 0.3) continue; const a = (u < 0.06 ? 1 : u < 0.1 ? 0.3 : u < 0.16 ? 0.9 : Math.exp(-(u - 0.16) * 14)) * Math.min(1, s);
    const B = boltPath(Math.round(b * 100), x, TOP - 900, x + 60, TOP - 20);
    const line = (pts, w, col, gl) => { ctx.strokeStyle = col; ctx.lineWidth = w; ctx.shadowColor = '#C8B8FF'; ctx.shadowBlur = gl; ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.stroke(); };
    line(B.main, 9, `rgba(170,150,255,${0.35 * a})`, 40); line(B.main, 3.2, `rgba(255,255,255,${a})`, 16); for (const p of B.br) { line(p, 4, `rgba(170,150,255,${0.3 * a})`, 20); line(p, 1.4, `rgba(240,240,255,${0.9 * a})`, 8); } }
  ctx.shadowBlur = 0; ctx.restore();
}
const CRUST_PTS = (() => { const p = []; for (let x = CRUST[0]; x <= SL; x += 15) p.push([x, TOP + 1.2 * noise(x * 0.05)]); return p; })();
const CHUNKS = (() => { const B = [], r = rng(404); // the crust and the lip break into tumbling dirt blocks with roots
  for (let k = 0; k < 16; k++) { const x0 = CRUST[0] + 10 + (SL - CRUST[0] - 20) * (k / 15), w = 20 + 26 * r(), h = 18 + 18 * r(); B.push({ x0, y0: TOP + h / 2 + 4, w, h, vx: 20 + 120 * r() + (x0 - CRUST[0]) * 0.15, vy: -60 * r(), sp: (r() - 0.5) * 6, t0: T_COLL + 0.12 * r(), seed: 600 + k }); }
  return B; })();
function chunkAt(C, t) { const a = t - C.t0; if (a < 0) return { x: C.x0, y: C.y0, ang: 0 }; return { x: C.x0 + C.vx * a, y: C.y0 + C.vy * a + 0.5 * 2200 * a * a, ang: C.sp * a }; }
function drawGround(t, lf) {
  const coll = t >= T_COLL;
  ctx.save();
  // left bank beyond the crust and the right bank: dark topsoil with a lit wet edge
  for (const [x0, x1] of [[-700, CRUST[0]], [SR, 1500]]) { const g = ctx.createLinearGradient(0, TOP, 0, TOP + 60); g.addColorStop(0, '#2B2017'); g.addColorStop(1, 'rgba(30,22,16,0)'); ctx.fillStyle = g; ctx.fillRect(x0, TOP, x1 - x0, 60); }
  if (!coll) { ctx.fillStyle = '#251B13'; ctx.beginPath(); CRUST_PTS.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.lineTo(SL, TOP + 26); for (let x = SL; x >= CRUST[0]; x -= 15) ctx.lineTo(x, TOP + 30 + 5 * noise(x * 0.07)); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(0,0,0,0.6)'; ctx.lineWidth = 1.5; ctx.beginPath(); for (let x = SL; x >= CRUST[0]; x -= 15) ctx.lineTo(x, TOP + 30 + 5 * noise(x * 0.07)); ctx.stroke();
    const cr = sat((t - 21.4) / 0.8); if (cr > 0) { ctx.strokeStyle = `rgba(0,0,0,${0.8 * cr})`; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(CRUST[0] + 8, TOP); ctx.lineTo(CRUST[0] + 14, TOP + 10); ctx.lineTo(CRUST[0] + 6, TOP + 22); ctx.stroke(); } } // the crack opening behind them
  else for (const C of CHUNKS) { const p = chunkAt(C, t); if (p.y > PITF) continue; ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.ang); ctx.fillStyle = '#2A1E15'; ctx.beginPath(); ctx.roundRect(-C.w / 2, -C.h / 2, C.w, C.h, 4); ctx.fill(); ctx.fillStyle = '#3B2A1C'; ctx.fillRect(-C.w / 2, -C.h / 2, C.w, 4); ctx.strokeStyle = '#3B2A1C'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(-C.w * 0.2, C.h / 2); ctx.quadraticCurveTo(-C.w * 0.1, C.h, C.w * 0.1, C.h * 1.3); ctx.stroke(); ctx.restore(); }
  // the wet surface edge line
  ctx.strokeStyle = `rgba(255,${130 + 100 * lf | 0},${70 + 160 * lf | 0},${0.35 + 0.5 * lf})`; ctx.lineWidth = 1.6;
  ctx.beginPath(); ctx.moveTo(-700, TOP); ctx.lineTo(coll ? CRUST[0] : SL, TOP); ctx.moveTo(SR, TOP); ctx.lineTo(1500, TOP); ctx.stroke();
  // grass whipping in the wind along both edges
  ctx.lineCap = 'round';
  for (let k = 0; k < 140; k++) { const x = -300 + k * 13 + 6 * hash(k); if (x > (coll ? CRUST[0] : SL) && x < SR) continue; if (x > 1400) break;
    const h = 8 + 16 * hash(k * 3.3), bend = 0.6 + 0.35 * Math.sin(t * 6 + k * 0.7) + 0.2 * noise(t * 3 + k);
    ctx.strokeStyle = hash(k * 7.1) < 0.5 ? '#1F2A14' : '#2C3618'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(x, TOP + 1); ctx.quadraticCurveTo(x + 4 * bend, TOP - h * 0.6, x + 10 * bend, TOP - h * (1 - 0.3 * bend)); ctx.stroke(); }
  ctx.restore();
}
// ------------------------------------------------------------------ natural stones: procedural sprites (granite, slate, river cobble, split boulder, gravel, clods)
const STYPE = { granite: { cols: ['#5A6068', '#7D848E', '#3B4046'], n: 8, ex: 1.0, chip: 0.3 }, slab: { cols: ['#4E5258', '#6C6A66', '#34363A'], n: 10, ex: 0.35, chip: 0.15 },
  cobble: { cols: ['#8A8277', '#ABA397', '#5E574E'], n: 16, ex: 2.2, chip: 0 }, pyramid: { cols: ['#55585C', '#77797A', '#36383B'], n: 6, ex: 1.0, chip: 0.25 },
  clod: { cols: ['#3B2A1C', '#4D3826', '#24180F'], n: 9, ex: 1.6, chip: 0.2 } };
function stoneShape(type, w, h, seed) { // outline in local coords, centred
  const r = rng(seed), T = STYPE[type], p = [];
  if (type === 'pyramid') { // a wedge: broad top, faces running down to a blunt point that bites into the soil
    return [[-w * 0.5, -h * 0.42], [-w * 0.3, -h * 0.5], [w * (0.1 + 0.1 * r()), -h * 0.5], [w * 0.5, -h * 0.38], [w * 0.32, h * 0.05], [w * 0.08, h * 0.5], [-w * 0.12, h * 0.46], [-w * 0.42, 0]]; }
  for (let k = 0; k < T.n; k++) { const an = (k + (r() - 0.5) * 0.45) / T.n * 2 * Math.PI, c = Math.cos(an), s = Math.sin(an), rad = 1 - (r() < T.chip ? 0.12 : 0) - 0.05 * r();
    const e = 2 / (2 + T.ex * 1.5); p.push([Math.sign(c) * Math.pow(Math.abs(c), e) * w / 2 * rad, Math.sign(s) * Math.pow(Math.abs(s), e) * h / 2 * rad]); }
  if (type === 'slab') for (const q of p) q[1] = clamp(q[1], -h / 2, h / 2); // flat bedding planes
  return p;
}
const SPRSC = 2;
function stoneSprite(type, w, h, seed) { // offscreen: body + facets + mineral speckle + wet sheen + occlusion
  const T = STYPE[type], pad = 8, poly = stoneShape(type, w, h, seed), r = rng(seed + 99);
  const c = offCanvas((w + 2 * pad) * SPRSC, (h + 2 * pad) * SPRSC, (g) => {
    g.scale(SPRSC, SPRSC); g.translate(w / 2 + pad, h / 2 + pad);
    const path = () => { g.beginPath(); poly.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); };
    path(); g.save(); g.clip();
    const gr = g.createLinearGradient(-w * 0.4, -h * 0.5, w * 0.3, h * 0.5); gr.addColorStop(0, T.cols[1]); gr.addColorStop(0.5, T.cols[0]); gr.addColorStop(1, T.cols[2]); g.fillStyle = gr; g.fillRect(-w, -h, 2 * w, 2 * h);
    if (type !== 'cobble' && type !== 'clod') { // chiselled facets: fan of triangles from an off-centre point, each shaded by its own normal
      const cp = [(r() - 0.5) * w * 0.25, -h * 0.08 + (r() - 0.5) * h * 0.2];
      poly.forEach((q, i) => { const n = poly[(i + 1) % poly.length], mx = (q[0] + n[0]) / 2 - cp[0], my = (q[1] + n[1]) / 2 - cp[1], l = Math.hypot(mx, my) || 1, lit = (-mx * 0.6 - my * 0.8) / l;
        g.fillStyle = lit > 0 ? `rgba(220,230,240,${0.16 * lit})` : `rgba(0,0,0,${-0.28 * lit})`; g.beginPath(); g.moveTo(cp[0], cp[1]); g.lineTo(q[0], q[1]); g.lineTo(n[0], n[1]); g.closePath(); g.fill();
        g.strokeStyle = 'rgba(20,20,24,0.35)'; g.lineWidth = 0.6; g.beginPath(); g.moveTo(cp[0], cp[1]); g.lineTo(q[0], q[1]); g.stroke(); });
    }
    if (type === 'slab') { g.strokeStyle = 'rgba(25,25,28,0.55)'; g.lineWidth = 0.8; for (let k = 1; k < 5; k++) { const y = -h / 2 + h * k / 5 + (r() - 0.5) * 3; g.beginPath(); g.moveTo(-w, y); for (let x = -w / 2; x <= w / 2; x += 12) g.lineTo(x, y + 1.6 * noise(x * 0.08 + k * 5)); g.stroke(); } }
    if (type === 'cobble') for (let k = 0; k < 14; k++) { g.fillStyle = r() < 0.5 ? 'rgba(60,54,48,0.35)' : 'rgba(200,192,180,0.25)'; g.beginPath(); g.ellipse((r() - 0.5) * w * 0.8, (r() - 0.5) * h * 0.7, 3 + w * 0.08 * r(), 2 + h * 0.08 * r(), r() * 3, 0, 7); g.fill(); } // mottling
    for (let k = 0; k < w * h / 18; k++) { const v = r(); g.fillStyle = v < 0.4 ? 'rgba(10,10,12,0.55)' : v < 0.75 ? 'rgba(235,235,240,0.45)' : 'rgba(150,120,90,0.45)'; g.fillRect((r() - 0.5) * w, (r() - 0.5) * h, 0.6 + 0.9 * r(), 0.6 + 0.9 * r()); } // mineral speckle
    const ao = g.createLinearGradient(0, -h / 2, 0, h / 2); ao.addColorStop(0, 'rgba(0,0,0,0)'); ao.addColorStop(0.55, 'rgba(0,0,0,0.05)'); ao.addColorStop(1, 'rgba(0,0,0,0.6)'); g.fillStyle = ao; g.fillRect(-w, -h, 2 * w, 2 * h); // occlusion toward the bottom
    const sh = g.createRadialGradient(-w * 0.22, -h * 0.32, 1, -w * 0.22, -h * 0.32, Math.max(w, h) * (type === 'cobble' ? 0.38 : 0.5)); sh.addColorStop(0, `rgba(235,240,250,${type === 'cobble' ? 0.55 : 0.28})`); sh.addColorStop(1, 'rgba(235,240,250,0)'); g.fillStyle = sh; g.fillRect(-w, -h, 2 * w, 2 * h); // wet sheen
    g.strokeStyle = 'rgba(220,230,245,0.35)'; g.lineWidth = 0.7; for (let k = 0; k < 5; k++) { const x = (r() - 0.5) * w * 0.7, y = -h * 0.3 + r() * h * 0.3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 3, y + 6 + h * 0.3 * r()); g.stroke(); } // rain running down
    g.restore();
    path(); g.strokeStyle = 'rgba(12,12,14,0.9)'; g.lineWidth = 1.2; g.stroke();
    g.strokeStyle = 'rgba(210,220,235,0.4)'; g.lineWidth = 0.8; g.beginPath(); const top = poly.filter((q) => q[1] < 0).sort((a, b) => a[0] - b[0]); top.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.stroke(); // lit top rim
  });
  return { c, w, h, pad, poly };
}
// ------------------------------------------------------------------ the 16 major stones: 2 already on the floor, 14 thrown down from the unseen rim
const STEP = 140, SXL = 432, SXR = 648;
const GY = (k) => PITF - STEP * k, SX = (k) => (k % 2 ? SXR : SXL);
const WORDS6 = ['WORTHLESS', 'NOBODY', "YOU CAN'T", 'FAIL', 'WEAK', 'GIVE UP'];
const TYPES12 = ['granite', 'slab', 'cobble', 'pyramid', 'slab', 'granite', 'cobble', 'slab', 'granite', 'pyramid', 'slab', 'granite'];
const LANDT = [1.0, 2.2, 3.4, 4.6, 5.8, 7.0, 8.2, 9.4, 10.6, 11.8, 13.0, 14.2];
const MS = [];
MS.push({ id: 'F0', type: 'cobble', w: 112, h: 56, c: [560, PITF - 26], ang: 0.04, tL: -1, word: '' });
MS.push({ id: 'F1', type: 'pyramid', w: 70, h: 92, c: [638, PITF - 40], ang: -0.1, tL: -1, word: '' });
LANDT.forEach((tL, j) => { const k = j + 1, R = k % 2 === 1, type = TYPES12[j], w = 206 + 12 * hash(k * 2.1), h = type === 'slab' ? 46 : type === 'cobble' ? 58 : 54 + 6 * hash(k);
  const top = GY(k), cx = R ? SR + 6 - w / 2 : SL - 6 + w / 2;
  MS.push({ id: 'S' + k, k, type, w, h, c: [cx, top + h / 2], ang: (R ? -1 : 1) * 0.015, tL, side: R ? 1 : -1, word: WORDS6[j % 6] }); });
{ // the flagstone that pins him: low end on his ankle, high end bitten into the right wall
  const A = [486, GY(12) - 3], a = -0.42, w = 246, h = 38, d = [Math.cos(a), Math.sin(a)], n = [Math.sin(a), -Math.cos(a)];
  MS.push({ id: 'NO', type: 'slab', w, h, c: [A[0] + d[0] * w / 2 + n[0] * h / 2, A[1] + d[1] * w / 2 + n[1] * h / 2], ang: a, tL: T_PIN, side: -1, word: 'NO ONE BELIEVES IN YOU.', big: true }); }
MS.push({ id: 'SD', type: 'granite', w: 214, h: 142, c: [SR + 4 - 107, 0], ang: 0, tL: T_SD, side: 0, word: 'STAY DOWN.', big: true });
{ const SD = MS[MS.length - 1], NO = MS[MS.length - 2]; const xr = SR - 30, ytop = NO.c[1] + (xr - NO.c[0]) * Math.tan(NO.ang) - NO.h / 2 / Math.cos(NO.ang); SD.c[1] = ytop - SD.h / 2; SD.top = ytop - SD.h; }
for (const S of MS) { S.top = S.top || S.c[1] - S.h / 2; S.spr = stoneSprite(S.type, S.w, S.h, 700 + MS.indexOf(S) * 13); S.poly = S.spr.poly; }
const MSI = Object.fromEntries(MS.map((S) => [S.id, S]));
// extra variants + gravel/clod sprites (32+ distinct in all)
const PEB_SPR = [];
{ const tys = ['granite', 'cobble', 'pyramid', 'slab', 'clod', 'clod'];
  for (let k = 0; k < 20; k++) { const ty = tys[k % tys.length], s = 6 + 11 * hash(k * 3.9); PEB_SPR.push(stoneSprite(ty, s * (1 + 0.4 * hash(k)), s * (0.7 + 0.3 * hash(k * 2)), 900 + k)); } }
const GV = 2600;
function msState(S, t) { // thrown: out of the dark, ricochet off the opposite wall, wedge (with a little settling rock)
  if (S.tL < 0 || t >= S.tL) { const a = t - S.tL, wob = S.tL > 0 && a < 0.4 ? 0.07 * Math.exp(-a * 9) * Math.sin(a * 45) : 0; let ang = S.ang + wob;
    if (S.id === 'NO' && t >= T_FREE) ang += 0.018 * sine(ramp(t, T_FREE, T_FREE + 0.08)); return { c: S.c, ang, mode: 'rest' }; }
  if (S.id === 'SD') { const T = 0.45, tR = S.tL - T, a = t - tR; if (a < 0) return null; const v0 = (650 - 0.5 * GV * T * T) / T; return { c: [S.c[0], S.c[1] - 650 + v0 * a + 0.5 * GV * a * a], ang: 0.04 * (1 - a / T), mode: 'fly' }; } // straight down
  const tW = S.tL - 0.3, tR = S.tL - 0.95, side = S.side; if (t < tR) return null;
  const W = [side > 0 ? SL + S.w * 0.38 : SR - S.w * 0.38, S.c[1] - 300], P0 = [side > 0 ? SR - S.w * 0.45 : SL + S.w * 0.45, S.c[1] - 1150];
  const seg = (a, b, T, tt) => { const vy = (b[1] - a[1] - 0.5 * GV * T * T) / T; return [lerp(a[0], b[0], tt / T), a[1] + vy * tt + 0.5 * GV * tt * tt]; };
  if (t < tW) return { c: seg(P0, W, tW - tR, t - tR), ang: S.ang + 2.2 * side * (t - tR), mode: 'fly' };
  return { c: seg(W, S.c, S.tL - tW, t - tW), ang: S.ang + side * (2.2 * (tW - tR) * (1 - sine(ramp(t, tW, S.tL)))), mode: 'fly' };
}
const WALLHIT = MS.filter((S) => S.tL > 0 && S.id !== 'SD').map((S) => ({ t: S.tL - 0.3, x: S.side > 0 ? SL : SR, y: S.c[1] - 300, side: S.side }));
function drawStone(S, st, lf, ext) {
  const sp = S.spr; ctx.save(); ctx.translate(st.c[0], st.c[1]); ctx.rotate(st.ang);
  if (st.mode === 'rest') { ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.beginPath(); ctx.ellipse(0, S.h / 2 + 1, S.w * 0.48, 5, 0, 0, 7); ctx.fill(); } // contact shadow
  ctx.drawImage(sp.c, -S.w / 2 - sp.pad, -S.h / 2 - sp.pad, S.w + 2 * sp.pad, S.h + 2 * sp.pad);
  const L = lf + 0.35 * ext; if (L > 0.01) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, 0.55 * L); ctx.drawImage(sp.c, -S.w / 2 - sp.pad, -S.h / 2 - sp.pad, S.w + 2 * sp.pad, S.h + 2 * sp.pad); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
  if (S.word) { // red-ember stamped word
    const lines = S.big && S.word.length > 12 ? ['NO ONE BELIEVES', 'IN YOU.'] : [S.word], fs = Math.min(S.h * (lines.length > 1 ? 0.36 : 0.5), (S.w * 0.86) / (Math.max(...lines.map((l) => l.length)) * 0.47));
    ctx.font = `${fs}px Anton`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.letterSpacing = '1px';
    lines.forEach((ln, j) => { const y = (j - (lines.length - 1) / 2) * fs * 1.05 + 1;
      ctx.fillStyle = 'rgba(10,2,2,0.85)'; ctx.fillText(ln, 1.2, y + 1.6); // the chiselled cut
      glow('#FF2A0A', fs * 0.6, 0.95); ctx.fillStyle = '#E8321A'; ctx.fillText(ln, 0, y); noGlow();
      ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = `rgba(255,170,90,${0.35 + 0.15 * Math.sin(CUR_T * 7 + S.c[1])})`; ctx.fillText(ln, 0, y - 0.6); ctx.globalCompositeOperation = 'source-over'; });
    ctx.letterSpacing = '0px';
  }
  ctx.restore();
}
// ------------------------------------------------------------------ 140+ gravel pebbles and mud clods: simulated once (walls, stone tops, floor), replayed per frame
function surfTop(x, t) { // the highest landed solid under x at time t
  let y = PITF;
  for (const S of MS) { if (S.tL > 0 && t < S.tL) continue; const st = msState(S, t); if (!st) continue; const dx = x - st.c[0], ca = Math.cos(st.ang);
    if (Math.abs(dx) > S.w / 2 * ca - 3) continue; const yy = st.c[1] + dx * Math.tan(st.ang) - S.h / 2 / ca; if (yy < y) y = yy; }
  return y;
}
const PEBS = (() => {
  const P = [], r = rng(31), dt = 1 / 240;
  const throws = MS.filter((S) => S.tL > 0);
  for (const S of throws) for (let q = 0; q < 10; q++) {
    const t0 = S.tL - (S.id === 'SD' ? 0.4 : 0.95) + 0.05 + 0.25 * r(), s = PEB_SPR[(q * 7 + S.tL * 13 | 0) % PEB_SPR.length], rad = s.w / 2;
    let x = (S.id === 'SD' ? S.c[0] : S.side > 0 ? SR - 60 : SL + 60) + (r() - 0.5) * 160, y = S.c[1] - (S.id === 'SD' ? 500 : 1150) - 80 * r(), vx = (r() - 0.5) * 360, vy = 100 * r(), t = t0, ang = r() * 6, w = (r() - 0.5) * 14, rest = false;
    x = clamp(x, SL + rad, SR - rad);
    const fr = []; let hits = [];
    while (t < T_END && !rest) {
      for (let s2 = 0; s2 < 4; s2++) { vy += GV * dt; x += vx * dt; y += vy * dt; ang += w * dt; t += dt;
        if (x < SL + rad) { x = SL + rad; vx = -vx * 0.45; if (Math.abs(vx) > 60) hits.push(t); } if (x > SR - rad) { x = SR - rad; vx = -vx * 0.45; if (Math.abs(vx) > 60) hits.push(t); }
        const g = surfTop(x, t) - s.h / 2; if (y > g && vy > 0) { y = g; if (vy > 220) hits.push(t); vy = -vy * 0.32; vx *= 0.55; w *= 0.5; if (Math.abs(vy) < 90) { vy = 0; vx *= 0.3; if (Math.abs(vx) < 25) rest = true; } } }
      fr.push([x, y, ang]);
    }
    P.push({ t0, fr, s, hits, last: [x, y, ang], S });
  }
  for (let q = 0; q < 24; q++) { const s = PEB_SPR[q % PEB_SPR.length], x = SL + 12 + (SR - SL - 24) * r(); P.push({ t0: -1, fr: [], s, hits: [], last: [x, PITF - s.h / 2 + 1, r() * 6] }); } // already lying on the floor
  return P;
})();
function drawPebbles(t, lf) {
  const f0 = Math.round(t * 60);
  for (const p of PEBS) { if (t < p.t0) continue; const i = Math.round((t - p.t0) * 60), q = i < p.fr.length ? p.fr[i] : p.last;
    let y = q[1]; if (i >= p.fr.length && p.S) y = Math.min(y, surfTop(q[0], t) - p.s.h / 2); // ride the stone if something settled under it later
    ctx.save(); ctx.translate(q[0], y); ctx.rotate(q[2]); ctx.drawImage(p.s.c, -p.s.w / 2 - p.s.pad, -p.s.h / 2 - p.s.pad, p.s.w + 2 * p.s.pad, p.s.h + 2 * p.s.pad);
    if (lf > 0.02) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.5 * lf; ctx.drawImage(p.s.c, -p.s.w / 2 - p.s.pad, -p.s.h / 2 - p.s.pad, p.s.w + 2 * p.s.pad, p.s.h + 2 * p.s.pad); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
    ctx.restore(); }
  void f0;
}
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
// ------------------------------------------------------------------ DISCIPLINE: the climb up the chimney of wedged stones
const breathK = (t, f = 0.9) => 0.5 + 0.5 * Math.sin(t * 2 * Math.PI * f);
const tremble = (t, a) => [a * noise(t * 23), a * noise(t * 21 + 40)];
const G12 = GY(12), SD = MSI.SD, NO = MSI.NO, SDT = SD.top;
const LEAP = {}; // leap k: from stone k-1 onto stone k
for (let k = 1; k <= 12; k++) { const tL = LANDT[k - 1]; let tc = tL + 0.22;
  if (k === 7) tc = 8.2; if (k === 9) tc = 10.82; if (k === 10) tc = 12.6; if (k === 11) tc = 13.25; if (k === 12) tc = 14.22;
  const fast = k === 7 ? 0.62 : 1;
  LEAP[k] = { tc, tt: tc + 0.12 * fast, tl: tc + (k === 7 ? 0.3 : 0.44), te: tc + (k === 7 ? 0.34 : 0.62), A: [SX(k - 1), GY(k - 1)], B: [SX(k), GY(k)], f: SX(k) > SX(k - 1) ? 1 : -1, apex: k === 7 ? 30 : 52, d0: 0.25, hp0: -0.5, hp1: -0.45 }; }
function onStone(t) { let k = 0; for (let j = 1; j <= 12; j++) if (t >= LEAP[j].tc) k = j; return k; }
const nextFace = (k) => (k % 2 ? -1 : 1); // on the right he faces left (the next stone lands on the left), and the other way round
const PUSHN = [[494, G12 - 12], [488, G12 - 24]];
function heroSpec(t) {
  const br = breathK(t);
  if (t < 14.85) {
    const k = onStone(t), L = LEAP[k];
    if (k > 0 && t < L.te) return leapSpec(t, L);
    if (k === 7 && t < 9.5) { // the wet cobble shoots out from under him: down hard on a knee, both hands slap the stone
      const x = SX(7), g = GY(7), fall = sine(ramp(t, 8.54, 8.68)), rise = sine(ramp(t, 9.1, 9.5)), e = fall * (1 - rise);
      const sp = standSpec(x - 6 * e, g, SIDEF(1), { d: 0.15 + 0.72 * e, lean: 0.95 * e, hp: -0.25 + 0.4 * e, eyes: e > 0.3 ? 'scream' : 'angry', mouth: 0.15 + 0.7 * e, sh: 1 + 3 * e, fa: lerp(13, 30, e), fb: lerp(9, 34, e) });
      sp.hands = [0, 1].map((i) => (e > 0.6 ? { w: [x + 26 + 8 * i, g - 2] } : { v: arcLerp(hang(i), av('fwd', i), e) }));
      return sp;
    }
    if (k === 9 && t < 12.6) { // a hard landing on the wet granite: crouched, palms flat on the stone, shaking (the macro)
      const x = SX(9), g = GY(9), e = sine(ramp(t, 11.26, 11.4)) * (1 - sine(ramp(t, 12.4, 12.6))), tr = tremble(t, 0.6 * e);
      const sp = standSpec(x - 8, g, SIDEF(-1), { d: 0.15 + 0.7 * e, lean: 0.85 * e, hp: -0.2 - 0.25 * e, eyes: 'angry', mouth: 0.3 + 0.35 * Math.max(0, Math.sin(t * 4.2)) * e, sh: 1 + 2 * e + br, fa: lerp(13, 22, e), fb: lerp(9, 16, e) });
      sp.hands = [0, 1].map((i) => (e > 0.55 ? { w: [x - 44 - 10 * i + tr[0] * 0.3, g - 1.5] } : { v: arcLerp(hang(i), av('down', i), e) }));
      sp.at[0] += tr[0]; sp.at[1] += tr[1]; return sp;
    }
    const nk = k + 1, fl = nk <= 12 ? win(t, LANDT[nk - 1] - 0.05, LANDT[nk - 1] + 0.3, 0.06) : 0; // a flinch when the next stone slams in above him
    return standSpec(SX(k), GY(k), SIDEF(nextFace(k)), { d: 0.2 + 0.2 * fl + 0.06 * br, lean: 0.1, hp: kfs([[0, -0.9], [0.6, -0.7]], (t * 0.7) % 1.2) - 0.1 * fl, eyes: fl > 0.3 ? 'wide' : 'angry', mouth: 0.15 + 0.3 * fl, sh: 1 + br + 3 * fl });
  }
  if (t < T_PIN) { const e = sine(ramp(t, 14.85, 15.0)); return standSpec(lerp(SXL, 452, e), G12, SIDEF(1), { d: 0.2, hp: -0.8, eyes: 'wide', mouth: 0.2, fa: lerp(13, 36, e), fb: 9 }); }
  const sit0 = [448, G12 - 14];
  if (t < T_FREE) { // pinned: the flagstone crushes his right ankle; hands wedged under its lip, straining
    const c = sine(ramp(t, T_PIN, T_PIN + 0.22)), tr = tremble(t, 1.0 * ramp(t, 15.4, 15.8)), eff = Math.max(0, Math.sin((t - 15.4) * 3.1)) * ramp(t, 15.4, 15.8);
    const sp = { yaw: SIDE, at: [lerp(452 - 4, sit0[0], c) - 3 * eff + tr[0] * 0.3, lerp(G12 - pelH(0.2), sit0[1], c) + tr[1] * 0.3], d: lerp(0.2, 0.5, c), lean: 0.5 * sine(ramp(t, 15.2, 15.5)) - 0.12 * eff - 0.3 * (1 - c) * c,
      hp: kfs([[15.0, -0.4], [15.2, 0.35], [15.6, 0.15], [16.3, 0.3], [17.0, 0.1], [17.5, 0.3]], t), eyes: t < 15.4 ? 'scream' : 'angry', mouth: t < 15.4 ? 0.95 : 0.45 + 0.4 * eff, sh: 2 + 2.5 * eff + 1.4 * br };
    sp.feet = [kfp([[T_PIN, [488, G12 - AK]], [T_PIN + 0.08, [492, G12 - AK]]], t), kfp([[T_PIN, [440, G12 - AK]], [T_PIN + 0.25, [446, G12 - AK]]], t)];
    sp.hands = [0, 1].map((i) => (t < 15.4 ? { v: arcLerp(hang(i), av('fwd', i), c) } : { w: [PUSHN[i][0] + tr[0], PUSHN[i][1] + tr[1] - 1.5 * eff] }));
    return sp;
  }
  if (t < 18.3) { // tears free and throws himself against the left wall as STAY DOWN comes down
    const e = sine(ramp(t, T_FREE, T_FREE + 0.12)), up = sine(ramp(t, 17.95, 18.3));
    const sp = { yaw: SIDE, at: [lerp(sit0[0], 428, e), lerp(sit0[1], G12 - lerp(48, pelH(0.3), up), e)], d: lerp(0.5, 0.75, e) - 0.45 * up, lean: lerp(0.2, -0.15, e) + 0.2 * up, hp: -0.3, eyes: 'wide', mouth: 0.7, sh: 3 + 2 * br };
    sp.feet = [kfp([[T_FREE, [492, G12 - AK]], [T_FREE + 0.12, [452, G12 - AK]]], t), [418, G12 - AK]];
    sp.hands = [{ w: [410, G12 - 64] }, { v: av('low', 1) }];
    return sp;
  }
  const corner = [SD.c[0] - SD.w / 2 + 6, SDT];
  if (t < 18.75) { // limping, looking up at the block, a small desperate hop to its lip
    const hop = sine(ramp(t, 18.58, 18.75)), tr = tremble(t, 0.5);
    const sp = standSpec(432 + tr[0] * 0.3, G12, SIDEF(1), { d: 0.3 - 0.15 * hop, lean: 0.05, hp: -0.85, eyes: 'angry', mouth: 0.4, sh: 3 + br, bob: -24 * hop, fa: 10, fb: 12 });
    sp.feet[1][1] -= 6; // the injured leg barely takes weight
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(hang(i), av('upf', i), sine(ramp(t, 18.45, 18.7))) }));
    return sp;
  }
  if (t < T_KNEE) { // hangs from the lip, then drags himself up over it onto one knee
    const pull = sine(ramp(t, 19.15, 19.5)), over = sine(ramp(t, 19.5, T_KNEE)), tr = tremble(t, 0.8 * (1 - over));
    const hangAt = [440, corner[1] + 112], upAt = [452, corner[1] - 20], kneeAt = [512, SDT - 44];
    const at = [lerp(lerp(hangAt[0], upAt[0], pull), kneeAt[0], over) + tr[0], lerp(lerp(hangAt[1], upAt[1], pull), kneeAt[1], over) + tr[1]];
    const sp = { yaw: SIDE, at, d: lerp(lerp(0.12, 0.7, pull), 0.6, over), lean: lerp(lerp(0.05, 0.9, pull), 0.15, over), hp: lerp(-0.7, 0.1, pull), eyes: 'angry', mouth: 0.6 + 0.3 * Math.abs(Math.sin(t * 5)), sh: 3 + 2 * br };
    sp.feet = over > 0.5 ? [[kneeAt[0] + 22, SDT - AK], [kneeAt[0] - 30, SDT - AK]] : [[at[0] + 12 + 10 * Math.sin(t * 9), at[1] + 96 - 40 * pull], [at[0] - 6, at[1] + 104 - 60 * pull]];
    sp.hands = [0, 1].map((i) => ({ w: over > 0.6 ? [kneeAt[0] + 36 + 6 * i, SDT - 2] : [corner[0] + 4 + 8 * i, corner[1] - 1] }));
    return sp;
  }
  const K = HS / 0.85, x0 = 512;
  if (t < T_VAULT) { // on one knee on STAY DOWN, just under the rim, heaving for air
    const b2 = breathK(t, 1.3), tr = tremble(t, 0.6), g = sine(ramp(t, T_VAULT - 0.1, T_VAULT));
    const sp = { yaw: SIDE, at: [x0 + tr[0] * 0.4 + 3 * g, SDT - 44 + 6 * g], d: 0.6 + 0.05 * g, lean: 0.2 + 0.08 * b2 + 0.3 * g, hp: kfs([[T_KNEE, 0.5], [20.4, 0.3], [20.9, -0.6]], t), eyes: 'angry', mouth: 0.4 + 0.3 * b2, sh: 2 + 4 * b2, roll: 0.02 * noise(t * 15) };
    sp.feet = [[x0 + 22, SDT - AK], [x0 - 30, SDT - AK]];
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(i ? [9, -42, 30] : [-9, -48, 18], av('back', i), g) }));
    return sp;
  }
  const pL = [790, TOP - pelH(0.85)];
  if (t < T_LAND) { // the vault out of the pit, off the good leg
    const u = (t - T_VAULT) / (T_LAND - T_VAULT), p0 = [x0 + 3, SDT - 38];
    const at = [lerp(p0[0], pL[0], u), lerp(p0[1], pL[1], u) - 4 * 120 * u * (1 - u)];
    const dy = kfs([[0, 44 * K], [0.1, 86 * K], [0.45, 42 * K], [0.85, 70 * K], [1, pelH(0.85) - AK]], u);
    const sp = { yaw: SIDE, at, d: kfs([[0, 0.65], [0.12, 0.08], [0.5, 0.5], [1, 0.85]], u), lean: kfs([[0, 0.5], [0.2, -0.05], [0.6, 0.2], [1, 0.45]], u), hp: kfs([[0, -0.45], [0.4, -0.25], [1, 0.1]], u), eyes: 'angry', mouth: 0.6, sh: 2 };
    sp.feet = [[at[0] + kfs([[0, -32], [0.15, -14], [0.5, 18], [1, 20]], u) * K, at[1] + dy], [at[0] + kfs([[0, 40], [0.15, -30], [0.5, -6], [1, -18]], u) * K, at[1] + dy]];
    sp.hands = [0, 1].map((i) => ({ v: arcLerp(arcLerp(av('back', i), av('upf', i), sine(ramp(u, 0, 0.25))), i ? [8, -30, -34] : av('low', i), sine(ramp(u, 0.6, 1))) }));
    return sp;
  }
  if (t < 22.6) { const k = Math.exp(-(t - T_LAND) * 10); const sp = { yaw: SIDE, at: [pL[0], pL[1] + 6 * k], d: 0.85, lean: 0.45 + 0.1 * k, hp: 0.05, eyes: 'angry', mouth: 0.3, sh: 3 * k + 2 };
    sp.feet = [[812, TOP - AK], [772, TOP - AK]]; sp.hands = [{ w: [826, TOP - 3] }, { v: [8, -30, -34] }]; return sp; }
  if (t < 23.05) { const sp = turnSpec(t, 22.6, 23.05, 790, TOP, 1, -1, { d: lerp(0.75, 0.45, ramp(t, 22.6, 23.05)), hp: 0.25 }); sp.feet = [[790 + 20 * Math.sin(sp.yaw) * 0.9, TOP - AK], [790 - 14 * Math.sin(sp.yaw), TOP - AK]]; return sp; }
  if (t < 24.3) return standSpec(790, TOP, SIDEF(-1), { d: 0.4, lean: 0.12, hp: kfs([[23.05, 0.25], [23.4, 0.6], [24.3, 0.5]], t), eyes: 'angry', mouth: 0.15, sh: 1 + br, fa: 18, fb: 14 });
  { const e = sine(ramp(t, 24.3, 24.9)), y = lerp(SIDEF(-1), -0.95, sine(ramp(t, 24.4, 25.0)));
    return standSpec(790, TOP, y, { d: lerp(0.4, 0.04, e), lean: lerp(0.12, -0.06, e), hp: lerp(0.5, -0.12, e), eyes: 'angry', mouth: 0.08, sh: 1.2 * breathK(t, 0.55), fa: lerp(18, 12, e), fb: lerp(14, 11, e), bob: 0.6 * breathK(t, 0.55) }); }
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
// ------------------------------------------------------------------ EGO and ENVY on the undercut left lip: shame, backing away, the collapse
const VX = { 1: 250, 2: 330 }, VBACK = { 1: 205, 2: 288 }, VFALLX = { 1: 448, 2: 520 };
const vh = (i, v) => [(i ? 1 : -1) * v[0], v[1], v[2]];
const RC = new Map();
function villainPose(L, t) {
  const key = L.i * 1e7 + Math.round(t * 600); if (RC.has(key)) return RC.get(key); if (RC.size > 8000) RC.clear();
  const C = L.C, P = basePose(L), envy = L === ENVY;
  const back = sine(ramp(t, envy ? 19.95 : 20.1, envy ? 21.3 : 21.5)), x = lerp(VX[L.i], VBACK[L.i], back);
  P.bar = 'none'; P.handW = [1, 1]; P.kneeOut = 0.35; P.pivot = 'feet'; P.yaw = SIDE; P.s = envy ? 1.05 : 1.1;
  P.x = x; P.yo = TOP - FLOOR;
  const stp = Math.sin(Math.PI * 4 * back) * (back > 0 && back < 1 ? 1 : 0); // shuffling steps backward
  P.feet = [[-8 + 6 * Math.max(0, stp), 5 - 5 * Math.max(0, stp), 9], [8 - 6 * Math.max(0, -stp), 5 - 5 * Math.max(0, -stp), -7]];
  const sh = sine(ramp(t, T_REV + 0.2, T_REV + 1.0)); // shame: hunched, head bowed, eyes on the ground
  P.handAlt = [0, 1].map((i) => arcLerp(hangOff(C, i ? 1 : -1), vh(i, [10, -48, 14]), sh * 0.7));
  P.eyes = sh > 0.4 ? 'dull' : 'slit'; P.mouth = 0.06; P.headPitch = lerp(0.2, 0.95, sh); P.lean = lerp(0.1, 0.32, sh); P.shrug = 3.2 * sh; P.blink = blinkAt(t, 3.1, envy ? 1.3 : 0.2);
  P.headRoll = envy ? 0.08 + 0.1 * sh : 0.22 * sh; // EGO's head tilts and the crown slides
  P.d = 0.12 + 0.12 * sh;
  if (t >= T_COLL) { const a = t - T_COLL, dur = 1.4, pre = P.handAlt.slice(); fallPose(P, C, a, dur, false, 1.45, 1); P.handAlt = [0, 1].map((i) => arcLerp(pre[i], P.handAlt[i], sine(ramp(a, 0, 0.2))));
    P.rot = (envy ? 1 : -1) * 2.4 * a; P.x = lerp(x, VFALLX[L.i], eout(ramp(a, 0, 0.35))); P.yo = TOP - FLOOR + 0.5 * 2600 * a * a; P.eyes = 'scream'; P.mouth = 0.85; P.feet = [[-6, 5, 0], [6, 5, 0]]; }
  const out = { P, R: rig(L, C, P) }; RC.set(key, out); return out;
}
const egoPose = (t) => villainPose(EGO, t), envyPose = (t) => villainPose(ENVY, t);
function crownState(t) { // slides off EGO's bowed head, bounces once and rolls toward the hole
  const R = egoPose(Math.min(t, 21.0)).R; if (t < 21.0) return null;
  const a = t - 21.0, x0 = R.head[0], y0 = R.head[1] - R.C.R * R.s * 1.3, land = 0.32;
  if (a < land) return { x: x0 + 70 * a, y: Math.min(TOP - 7, y0 - 120 * a + 1300 * a * a), ang: 5 * a };
  const b = a - land, f = t >= T_COLL ? t - T_COLL : 0; return { x: x0 + 70 * land + 60 * (1 - Math.exp(-b * 2)) + 90 * f, y: TOP - 7 - 14 * Math.max(0, Math.sin(Math.min(b, 0.35) * 9)) * Math.exp(-b * 6) + 1300 * f * f, ang: 5 * land + 2.5 * (1 - Math.exp(-b * 2)) + 6 * f };
}
function drawCrownAt(x, y, ang, sc) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc);
  const w = 12, hh = 13, pts = [[-w, 0], [-w * 1.1, -hh], [-w * 0.46, -hh * 0.4], [0, -hh * 1.22], [w * 0.46, -hh * 0.4], [w * 1.1, -hh], [w, 0]];
  const g = ctx.createLinearGradient(-w, -hh, w * 0.8, 0); g.addColorStop(0, '#FFF7C8'); g.addColorStop(0.4, '#FFD430'); g.addColorStop(1, '#8E6200');
  glow(EGO_C, 14, 0.9); ctx.fillStyle = g; ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); ctx.fill(); noGlow();
  ctx.strokeStyle = '#3E2A00'; ctx.lineWidth = 0.9; ctx.stroke(); ctx.restore();
}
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
// ------------------------------------------------------------------ grit: mud, blood, snot, sweat
function heroGrit(R, t) {
  const s = R.s, mudK = 0.35 + 0.65 * sat(t / 14), r = rng(17);
  ctx.save();
  const blob = (p, rx, ry, a) => { ctx.fillStyle = `rgba(38,26,16,${0.85 * a})`; ctx.beginPath(); ctx.ellipse(p[0], p[1], rx * s, ry * s, r() * 3, 0, 7); ctx.fill(); ctx.fillStyle = `rgba(120,96,70,${0.35 * a})`; ctx.beginPath(); ctx.ellipse(p[0] - rx * 0.3 * s, p[1] - ry * 0.3 * s, rx * 0.35 * s, ry * 0.3 * s, 0, 0, 7); ctx.fill(); };
  for (const i of [0, 1]) { for (const u of [0.25, 0.55, 0.85]) blob([lerp(R.kn[i][0], R.an[i][0], u), lerp(R.kn[i][1], R.an[i][1], u)], 3.2, 2.2, mudK); blob(R.kn[i], 3.6, 2.6, mudK);
    blob([lerp(R.el[i][0], R.hand[i][0], 0.5), lerp(R.el[i][1], R.hand[i][1], 0.5)], 2.6, 1.8, mudK); }
  blob([lerp(R.sc[0], R.pel[0], 0.55) + 2, lerp(R.sc[1], R.pel[1], 0.55)], 4.5, 3, mudK * 0.8); blob([lerp(R.sc[0], R.pel[0], 0.85) - 2, lerp(R.sc[1], R.pel[1], 0.85)], 3.5, 2.5, mudK * 0.8);
  ctx.restore();
  handBlood(R, t > 8.6 ? 0.45 + 0.5 * ramp(t, 8.6, 16) : 0);
  if (t >= T_PIN + 0.05) legBlood(R, 0, sat((t - T_PIN - 0.05) / 0.6));
}
function faceFluids(R, t, k) { // snot and saliva strands, blood-flecked, swaying under the nose and chin; sweat flying off
  if (k <= 0.01) return;
  const s = R.s, dir = Math.sin(R.P.yaw) >= 0 ? 1 : -1, h = R.head, r = R.C.R * s;
  const strands = [[0.78, 0.18, 9, 0.9], [0.5, 0.78, 14, 0.7], [0.62, 0.7, 7, 0.6]];
  ctx.save(); ctx.lineCap = 'round';
  strands.forEach(([fx, fy, len, w], j) => { const x0 = h[0] + dir * r * fx, y0 = h[1] + r * fy, L = len * s * (0.75 + 0.25 * Math.sin(t * 1.3 + j)) * k, sw = 2.2 * s * Math.sin(t * 3.1 + j * 2);
    ctx.strokeStyle = `rgba(215,232,240,${0.55 * k})`; ctx.lineWidth = w * s * 0.55; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(x0 + sw * 0.5, y0 + L * 0.6, x0 + sw, y0 + L); ctx.stroke();
    ctx.fillStyle = `rgba(225,240,248,${0.7 * k})`; ctx.beginPath(); ctx.ellipse(x0 + sw, y0 + L + 0.8 * s, 1.2 * w * s, 1.6 * w * s, 0, 0, 7); ctx.fill();
    if (j === 1) { ctx.fillStyle = `rgba(180,20,30,${0.8 * k})`; ctx.beginPath(); ctx.arc(x0 + sw * 0.6, y0 + L * 0.55, 0.7 * s, 0, 7); ctx.fill(); } });
  for (let q = 0; q < 6; q++) { const u = (t * 1.4 + hash(q * 3.7)) % 1, a = -1.2 + 2.4 * hash(q * 5.1), x = h[0] + Math.cos(a) * (r + 14 * u * s), y = h[1] - r * 0.3 + Math.sin(a) * r + 30 * u * u * s;
    ctx.fillStyle = `rgba(200,230,255,${0.6 * k * (1 - u)})`; ctx.beginPath(); ctx.ellipse(x, y, 0.6 * s, 1 * s, 0, 0, 7); ctx.fill(); }
  ctx.restore();
}
function palmMacro(R, i, t) { // a flat palm on the wet stone: fingers fanned from the knuckles, thumb at the side, blood and rain
  const h = R.hand[i], e = R.el[i], dir = h[0] < e[0] ? -1 : 1, col = ICE;
  ctx.save(); ctx.translate(h[0], h[1]); ctx.scale(dir, 1); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const limb = (pts, w) => { ctx.beginPath(); pts.forEach((p, k) => (k ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); glow(col, 6, 0.8); ctx.strokeStyle = col; ctx.lineWidth = w + 0.6; ctx.stroke(); noGlow(); ctx.beginPath(); pts.forEach((p, k) => (k ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.strokeStyle = '#0B0B0E'; ctx.lineWidth = w; ctx.stroke(); };
  const sl = 0.5 * Math.max(0, Math.sin(t * 2.6)), K = [[-1.4, -0.6], [0.6, -0.9], [2.4, -0.7], [4.0, -0.2]];
  K.forEach(([x, y], n) => { const a = -0.25 + n * 0.17, L = [2.6, 3.1, 2.9, 2.2][n] - sl * 0.3; limb([[x, y + 0.3], [x + Math.cos(a) * L * 0.55, y + 0.3 + Math.sin(a) * L * 0.3 - 0.2], [x + Math.cos(a) * L, y + 0.4 + Math.sin(a) * L * 0.4]], 1.5); });
  limb([[-2.6, 0.2], [-4.6, 0.6], [-6.0, 1.0]], 1.7); // thumb from the side of the palm
  ctx.beginPath(); ctx.ellipse(1.2, -0.2, 4.2, 1.5, 0, 0, 7); ctx.fillStyle = '#0B0B0E'; glow(col, 7, 0.8); ctx.strokeStyle = col; ctx.lineWidth = 0.45; ctx.fill(); ctx.stroke(); noGlow(); // back of the hand
  ctx.fillStyle = 'rgba(140,12,20,0.95)'; for (const [x, y, rx] of [[0.2, 0.9, 1.6], [3.4, 0.7, 1.1], [-3.5, 1.1, 0.9]]) { ctx.beginPath(); ctx.ellipse(x, y, rx, 0.45, 0, 0, 7); ctx.fill(); } // blood squeezing out on the stone
  ctx.fillStyle = 'rgba(56,40,26,0.9)'; ctx.beginPath(); ctx.ellipse(0.5, -0.6, 2.2, 0.5, 0.1, 0, 7); ctx.fill(); // mud on the knuckles
  for (let k = 0; k < 5; k++) { const u = (t * 2 + hash(k * 3.1)) % 1; ctx.fillStyle = `rgba(210,235,255,${0.6 * (1 - u)})`; ctx.beginPath(); ctx.ellipse(-5 + 11 * hash(k * 5.3), -8 + 9 * u, 0.25, 0.7, 0, 0, 7); ctx.fill(); }
  ctx.restore();
}
function stoneBlood(t) { // smears where his hands hit the stones
  const spots = [[SX(7) + 30, GY(7), 8.7], [SX(9) - 50, GY(9), 11.45], [490, G12 - 10, 15.3]];
  for (const [x, y, t0] of spots) { const k = sat((t - t0) / 0.8); if (k <= 0) continue;
    ctx.fillStyle = `rgba(110,10,16,${0.85 * k})`; ctx.beginPath(); ctx.ellipse(x, y + 2, 10 * k + 3, 2.5, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = `rgba(110,10,16,${0.8 * k})`; ctx.lineWidth = 1.3; for (let q = 0; q < 3; q++) { const l = 6 + 16 * hash(q + x) * sat((t - t0) / 1.6); ctx.beginPath(); ctx.moveTo(x - 6 + 6 * q, y + 3); ctx.lineTo(x - 6 + 6 * q + 0.5, y + 3 + l); ctx.stroke(); } }
}
// ------------------------------------------------------------------ bursts: wall ricochets, wedging, the slab, the block, the collapse
const BURSTS = (() => {
  const B = [], mud = (t0, x, y, n, seed, ang, k = 1) => { B.push({ t0, x, y, n: Math.round(n * k), kind: 'chip', sp: 420, life: 0.9, size: 3.2, seed, g: 1300, c: '#3A2A1C', ang, spread: 1.6 }); B.push({ t0, x, y, n: Math.round(n * 0.5 * k), kind: 'chip', sp: 300, life: 0.8, size: 2, seed: seed + 1, g: 1300, c: '#5A4632', ang, spread: 2 }); B.push({ t0, x, y, n: 10, kind: 'dust', sp: 120, life: 1.1, size: 16, seed: seed + 2, g: -20, up: 20 }); };
  const spark = (t0, x, y, n, seed) => B.push({ t0, x, y, n, kind: 'spark', sp: 560, life: 0.3, size: 1.8, seed, c: '#FFD9A0' });
  for (const W of WALLHIT) { mud(W.t, W.x, W.y, 20, 10 + W.t * 7, W.side > 0 ? 0 : Math.PI); spark(W.t, W.x, W.y, 12, 20 + W.t * 3); }
  for (const S of MS) if (S.tL > 0) { const k = S.big ? 2 : 1; mud(S.tL, S.c[0] - S.w * 0.45, S.c[1] + S.h * 0.3, 16, 40 + S.tL * 5, -Math.PI / 2, k); mud(S.tL, S.c[0] + S.w * 0.45, S.c[1] + S.h * 0.3, 16, 44 + S.tL * 5, -Math.PI / 2, k); spark(S.tL, S.c[0], S.c[1] + S.h / 2, 10 * k, 60 + S.tL); }
  mud(8.55, SX(7) + 20, GY(7), 18, 90, -Math.PI / 2); spark(8.55, SX(7) + 20, GY(7), 26, 91);
  mud(T_PIN, 490, G12 - 6, 30, 95, -Math.PI / 2, 1.5); B.push({ t0: T_PIN, x: 492, y: G12 - 8, n: 20, kind: 'chip', sp: 300, life: 0.8, size: 2.2, seed: 97, g: 1300, c: '#9B0F18' });
  mud(T_FREE, 470, G12 - 6, 16, 98, -2.2);
  for (let q = 0; q < 5; q++) mud(T_SD + 0.02 * q, SD.c[0] - 90 + 45 * q, SD.c[1] + SD.h / 2, 26, 120 + q * 4, -Math.PI / 2, 1.4); // heavy dirt shower
  for (let q = 0; q < 6; q++) B.push({ t0: T_SD + 0.05 * q, x: SD.c[0] - 100 + 40 * q, y: SD.top - 30, n: 14, kind: 'dust', sp: 200, life: 1.8, size: 30, seed: 140 + q, g: -10, up: 40 });
  mud(T_VAULT, 512, SDT, 20, 150, -Math.PI / 2);
  mud(T_LAND, 790, TOP, 30, 160, -Math.PI / 2, 1.6); spark(T_LAND, 790, TOP, 30, 161);
  for (let q = 0; q < 8; q++) { B.push({ t0: T_COLL + 0.03 * q, x: CRUST[0] + 30 * q, y: TOP + 10, n: 16, kind: 'dust', sp: 260, life: 2.0, size: 34, seed: 170 + q, g: -30, up: 50 }); mud(T_COLL + 0.03 * q, CRUST[0] + 30 * q, TOP + 8, 14, 180 + q * 3, Math.PI / 2); }
  for (let q = 0; q < 5; q++) B.push({ t0: 23.0 + 0.1 * q, x: 420 + 40 * q, y: TOP + 60, n: 12, kind: 'dust', sp: 160, life: 2.2, size: 40, seed: 200 + q, g: -60, up: 60 }); // dust boiling up out of the hole
  return B;
})();
// ------------------------------------------------------------------ the 22 bass hits (BAM) and the camera impacts
const BAM = [[1.0, 0.8], [2.2, 0.8], [3.4, 0.8], [4.6, 0.8], [5.8, 0.85], [7.0, 0.85], [8.2, 0.85], [8.55, 0.9, 'slip'], [9.4, 0.85], [10.6, 0.85], [11.8, 0.85], [13.0, 0.9], [14.2, 0.9],
  [T_PIN, 1.0, 'mega'], [T_FREE, 0.9, 'free'], [T_SD, 1.0, 'mega'], [T_REV + 0.05, 0.9, 'bolt'], [20.4, 0.85, 'bolt'], [T_VAULT, 1.0, 'mega'], [T_LAND, 1.0, 'mega'], [23.6, 0.85, 'deep'], [T_SPOT, 0.9, 'spot']];
const IMPACTS = BAM.map(([t, int, kind]) => [t, int, kind === 'bolt' ? '#E8DFFF' : '#FFFFFF', 'slam', null, { shake: kind === 'mega' ? 26 : kind === 'spot' ? 6 : 14 + 6 * int, hit: kind === 'mega' && t !== T_VAULT ? 4 : kind === 'spot' || t === T_VAULT ? 0 : int >= 0.9 ? 3 : 2, ring: false, silent: true }]);
// ------------------------------------------------------------------ camera
const HP = (t) => heroPose(clamp(t, 0, 26.99)).R;
function follow(t, lag = 0.25) { let x = 0, y = 0; for (let k = 0; k < 6; k++) { const R = HP(t - lag * k / 5); x += R.pel[0]; y += R.pel[1]; } return [x / 6, y / 6]; }
const VH = 1560;
function shotRaw(t) {
  const fp = () => { const p = follow(t); return [540 + 0.35 * (p[0] - 540), p[1] - 90]; };
  if (t < 1.6) { const p = fp(); return [1.3, p[0], lerp(1950, p[1], sine(ramp(t, 0, 1.6)))]; }
  if (t >= 8.5 && t < 9.4) { const p = fp(); return [1.75, p[0] + 30, p[1] + 30]; }
  if (t >= 11.25 && t < 12.4) { const R = HP(t), h = [(R.hand[0][0] + R.hand[1][0]) / 2, (R.hand[0][1] + R.hand[1][1]) / 2]; return [4.6 + 0.5 * ramp(t, 11.25, 12.4), h[0] + 10, h[1] - 12]; }
  if (t >= 14.85 && t < 15.5) return [1.55, 520, G12 - 130];
  if (t >= 15.5 && t < 16.4) return [3.3 + 0.3 * ramp(t, 15.5, 16.4), 486, G12 - 40];
  if (t >= 16.4 && t < 17.3) { const R = HP(t); return [3.8 + 0.4 * ramp(t, 16.4, 17.3), R.head[0] + 20, R.head[1] + 30]; }
  if (t >= 17.3 && t < 17.6) return [1.2, 540, G12 - 300];
  if (t >= 17.6 && t < 18.2) return [1.55, 500, G12 - 160];
  if (t >= 18.2 && t < T_REV) { const p = fp(); return [1.4, 520, p[1]]; }
  if (t >= T_REV && t < T_VAULT) { const u = sine(ramp(t, T_REV, 20.1)); return [lerp(1.4, 1.2, u), lerp(520, 470, u), lerp(HP(T_REV).pel[1] - 90, 560, u)]; }
  if (t >= T_VAULT && t < T_LAND) { const u = sine(ramp(t, T_VAULT, T_LAND)); return [1.3, lerp(500, 690, u), lerp(540, 470, u)]; }
  if (t >= T_LAND && t < 24.0) return [t < T_COLL + 0.05 ? 1.35 : 1.05, t < T_COLL + 0.05 ? 690 : 520, t < T_COLL + 0.05 ? 470 : 640];
  if (t >= 24.0) return [1.45 + 0.12 * sine(ramp(t, 24, 27)), 740, 300 + 20 * sine(ramp(t, 24, 27))];
  const p = fp(); return [1.3, p[0], p[1]];
}
function shot(t) { const s = shotRaw(t); if (t < T_REV - 0.02) s[2] = Math.max(s[2], TOP + VH / 2 / s[0] + 40); return s; } // the surface stays out of sight until the reveal
function twarp(tr) { // 0.35x slow motion through the push-off, then snap back to real time
  if (tr < T_VAULT || tr >= 22.1) return tr;
  if (tr < 21.8) return T_VAULT + 0.35 * (tr - T_VAULT);
  return T_VAULT + 0.21 + (tr - 21.8) * (22.1 - T_VAULT - 0.21) / 0.3;
}
const MACRO = (t) => (t >= 11.25 && t < 12.4) || (t >= 15.5 && t < 17.3);
// ------------------------------------------------------------------ the spotlight finale
function spotlight(t) {
  const k = sine(ramp(t, T_SPOT, T_SPOT + 0.5)); if (k <= 0.01) return;
  const src = [590, TOP - 1200], hot = [790, TOP], wS = 60, wT = 150, d = vnorm([hot[0] - src[0], hot[1] - src[1], 0]), n = [-d[1], d[0]];
  const quad = (ws, wt, a, off = 0) => { const s0 = [src[0] + n[0] * off, src[1] + n[1] * off], h0 = [hot[0] + n[0] * off * 2, hot[1]];
    const g = ctx.createLinearGradient(s0[0], s0[1], h0[0], h0[1]); g.addColorStop(0, `rgba(255,240,215,${0.05 * a * k})`); g.addColorStop(0.6, `rgba(255,236,205,${0.2 * a * k})`); g.addColorStop(1, `rgba(255,245,225,${0.42 * a * k})`);
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(s0[0] - n[0] * ws, s0[1] - n[1] * ws); ctx.lineTo(s0[0] + n[0] * ws, s0[1] + n[1] * ws); ctx.lineTo(h0[0] + wt, h0[1]); ctx.lineTo(h0[0] - wt, h0[1]); ctx.closePath(); ctx.fill(); };
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  ctx.filter = `blur(${Math.round(26 / ZOOM)}px)`; quad(wS * 1.5, wT * 1.35, 0.7); // the feathered outer cone
  ctx.filter = `blur(${Math.round(9 / ZOOM)}px)`; quad(wS, wT, 0.9);
  for (let r = 0; r < 7; r++) { const off = (hash(r * 2.3) - 0.5) * 70, fl = 0.5 + 0.5 * noise(t * 0.8 + r * 3); quad(6 + 10 * hash(r), 10 + 22 * hash(r * 1.7), 0.45 * fl, off); } // internal god-ray streaks
  ctx.filter = 'none';
  const hs = ctx.createRadialGradient(hot[0], hot[1], 4, hot[0], hot[1], 190); hs.addColorStop(0, `rgba(255,245,225,${0.85 * k})`); hs.addColorStop(0.35, `rgba(255,220,180,${0.35 * k})`); hs.addColorStop(1, 'rgba(255,220,180,0)');
  ctx.save(); ctx.translate(hot[0], hot[1]); ctx.scale(1, 0.16); ctx.translate(-hot[0], -hot[1]); ctx.fillStyle = hs; ctx.fillRect(hot[0] - 200, hot[1] - 200, 400, 400); ctx.restore(); // hotspot on the wet mud
  sprites();
  for (let m = 0; m < 190; m++) { // dust motes, ash and mist: bright inside the beam, gone outside it
    const u = (hash(m * 1.7) + t * (0.012 + 0.02 * hash(m * 3.1))) % 1, y = lerp(src[1] + 500, hot[1] + 6, u), cx = lerp(src[0], hot[0], (y - src[1]) / (hot[1] - src[1])), half = lerp(wS, wT, (y - src[1]) / (hot[1] - src[1]));
    const x = cx + (hash(m * 5.3) - 0.5) * 2 * half * 1.5 + 18 * Math.sin(t * 0.6 + m), inside = 1 - sat((Math.abs(x - cx) - half * 0.7) / (half * 0.6));
    const a = k * (0.15 + 0.85 * inside) * (0.4 + 0.6 * Math.sin(t * 2 + m) ** 2), sz = 1.2 + 2.6 * hash(m * 7.7);
    if (a < 0.03) continue; ctx.globalAlpha = Math.min(1, a); ctx.drawImage(OFF.mote, x - sz * 2, y - sz * 2, sz * 4, sz * 4); }
  ctx.globalAlpha = 1; ctx.restore();
}
// ------------------------------------------------------------------ the scene
const RECT0 = { x: 0, y: 190, w: 1080, h: 1560, r: 0, a: 1, ah: 1560 }, RECTX = { x: 0, y: 900, w: 1080, h: 0, r: 0, a: 0, ah: 0 };
function lightShadow(Q, lx, a) { // a lightning-thrown shadow stretched across the wet ground
  if (a <= 0.02) return; const g = TOP, fx = (Q.R.an[0][0] + Q.R.an[1][0]) / 2, kx = clamp((fx - lx) / 500, -2.2, 2.2);
  ctx.save(); ctx.globalAlpha = Math.min(0.85, a); ctx.transform(1, 0, -kx, -0.14, kx * g, g * 1.14); drawDark(Q, '#000000', { glow: 0 }); ctx.restore();
}
function boltNow(t) { let best = null; for (const [b, x, s] of BOLTS) { const u = t - b; if (u >= 0 && u < 0.45) best = { x, s }; } return best; }
const SC = {
  NAME: 'video_earthen_pit_epic', DUR: 27.0, GRAIN: true, END_T: 9999, END: [], END_DIM: 0, noStrike: true, NORING: true, SAFE: [190, 1750],
  ZPUNCH: (age) => (age < 2 / 60 ? 0.1 * age * 30 : 0.1 * Math.max(0, 1 - (age - 2 / 60) / (14 / 60))),
  IMPACTS, CAPTIONS: [],
  LAYOUT: { x: 0, y: 190, w: 1080, h: 1560, gap: 0, r: 0, hud: true, outer: false },
  RECTS: (i) => (i === 0 ? RECT0 : RECTX),
  LANES: [{ name: '', color: ICE }, { name: '', color: GOLD }, { name: '', color: GOLD }],
  FS_WIN: [], hudAlpha: () => 0, STILLS: {},
  progress() { return { label: '', frac: 0 }; },
  TWARP: (i, tr) => twarp(tr),
  cam(i, t) { const s = shot(t); return [s[0], s[1], s[2], 0.5]; },
  fcam(i, t) { const s = shot(t); return [s[0], s[1], s[2], 0.5]; },
  shake(i, t) { return MACRO(t) ? 0.4 : 1.1; },
  flash(i, t) { let a = 0; for (const [b, , s] of BOLTS) { const u = t - b; if (u >= 0 && u < 0.12 && s > 1.1) a = Math.max(a, 0.55 * (1 - u / 0.12)); } for (const [ti, int, kind] of BAM) { const age = t - ti; if (kind === 'mega' && age >= 0 && age < 6 / 60) a = Math.max(a, 0.12 * (1 - age * 10)); } return ['#FFFFFF', a]; },
  border() { return 'rgba(255,255,255,0.75)'; },
  dim() { return 0; },
  drawWorld(i, t, cam, v) {
    if (i !== 0) return;
    sprites(); ZOOM = cam.z; V3.ex = cam.fx; V3.ey = cam.fy;
    const lf = LF(t), lfi = LFin(t), ext = t >= T_REV - 0.02 ? 1 : 0, viewTop = cam.fy - VH / 2 / cam.z;
    if (viewTop < TOP + 10) drawSky(t, cam, lf);
    if (viewTop < TOP + 10) drawBolts(t);
    drawWalls(t, lf + lfi * 0.4, ext);
    { const g = ctx.createLinearGradient(0, PITF, 0, PITF + 300); g.addColorStop(0, '#1A120C'); g.addColorStop(1, '#0B0806'); ctx.fillStyle = g; ctx.fillRect(-700, PITF, 2400, 1200); ctx.strokeStyle = 'rgba(150,130,110,0.35)'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(SL, PITF); ctx.lineTo(SR, PITF); ctx.stroke(); } // the floor of the pit
    if (lfi > 0.01) { const g = ctx.createLinearGradient(0, viewTop, 0, viewTop + 600); g.addColorStop(0, `rgba(200,190,230,${0.35 * lfi})`); g.addColorStop(1, 'rgba(200,190,230,0)'); ctx.fillStyle = g; ctx.fillRect(SL - 20, viewTop, SR - SL + 40, 600); } // the storm flashing far above
    ctx.save(); ctx.beginPath(); ctx.rect(SL - 2, TOP - 400, SR - SL + 4, PITF - TOP + 600); ctx.clip();
    for (const S of MS) { if (S.id === 'NO' || S.id === 'SD') continue; const st = msState(S, t); if (st) drawStone(S, st, lf, ext); }
    drawPebbles(t, lf); stoneBlood(t);
    ctx.restore();
    drawGround(t, lf);
    const H = heroPose(t), E = egoPose(t), N = envyPose(t), bolt = boltNow(t);
    if (t >= T_REV - 0.5) { // the villains (hidden under the top of the frame until the reveal)
      for (const [Q, L] of [[N, ENVY], [E, EGO]]) { if (bolt && t < T_COLL) lightShadow(Q, bolt.x, lf * 0.9); drawDark(Q, L.color, { glow: 0.8 + 1.2 * lf }); if (L === EGO && t < 21.0) drawCrown3D(Q.R); if (t < T_COLL) drawBreath(Q.R, t, 0.7, 0.3, L.i + 5); }
      const c = crownState(t); if (c && c.y < PITF) drawCrownAt(c.x, c.y, c.ang, 1);
    }
    if (bolt && H.R.an[0][1] < TOP + 6) lightShadow(H, bolt.x, lf * 0.9);
    const m = MACRO(t);
    drawDark(H, ICE, { glow: 0.9 + 1.5 * lf + (t > T_SPOT ? 0.8 * sine(ramp(t, T_SPOT, T_SPOT + 0.6)) : 0), grip: H.grip, leg0: null });
    heroGrit(H.R, t);
    if (t >= 11.3 && t < 12.45) for (const k of [0, 1]) palmMacro(H.R, k, t);
    faceFluids(H.R, t, Math.max(win(t, 11.2, 12.4, 0.15), win(t, 15.5, 18.0, 0.2)));
    drawBreath(H.R, t, t > 15 && t < 21.2 ? 1.6 : 1.0, m ? 0.9 : 0.6, 5);
    ctx.save(); ctx.beginPath(); ctx.rect(SL - 2, TOP - 400, SR - SL + 4, PITF - TOP + 600); ctx.clip(); // the slab and the block in front of his leg
    for (const id of ['NO', 'SD']) { const S = MSI[id], st = msState(S, t); if (st) drawStone(S, st, lf, ext); }
    ctx.restore();
    drawBursts(BURSTS, t);
    spotlight(t);
  },
  drawScreen(i, t, cam, v) {
    if (i !== 0) return;
    const lf = LF(t), m = MACRO(t), cx = v.x + v.w / 2;
    drawRain35(v, t, t >= T_REV ? 1.2 : 0.8, cam);
    const H = heroPose(t), E = egoPose(t), N = envyPose(t), boxes = [];
    if (!m) { drawLabel(cam, v, H.R, 'DISCIPLINE', ICE, 1, 0, 0, boxes); if (t >= T_REV && t < T_COLL + 0.3) { drawLabel(cam, v, E.R, 'EGO', EGO_C, 1, 0, E.R.C.R * E.R.s * 1.1, boxes); drawLabel(cam, v, N.R, 'ENVY', ENVY_C, 1, 0, 0, boxes); } }
    drawTunnel(v, t, win(t, 15.2, 17.6, 0.25) * 0.9, 1.35);
    // the line, clean in the lower frame
    const e = t - 24.7; if (e > -0.3) { const gk = sat((e + 0.3) / 0.4), g = ctx.createLinearGradient(0, v.y + v.h - 520, 0, v.y + v.h); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.45, `rgba(0,0,0,${0.8 * gk})`); g.addColorStop(1, `rgba(0,0,0,${0.95 * gk})`); ctx.fillStyle = g; ctx.fillRect(v.x, v.y + v.h - 520, v.w, 520); }
    if (e > 0) { const a = sat(e / 0.25), sc = 1 + 0.25 * (1 - eout(sat(e / 0.25)));
      ctx.save(); ctx.globalAlpha = a; ctx.translate(cx, v.y + v.h - 250); ctx.scale(sc, sc); antonLines(['EVERY STONE THROWN', 'AT YOU IS A STEP.'], 'STEP.', ICE, 76, 0.02); ctx.restore(); }
  },
  audio() { return epAudio(); },
};
function drawRain35(v, t, a, cam) { // wind-driven sheets at 35 degrees, layered near and far
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  const sl = Math.tan(35 * Math.PI / 180);
  for (const [n, sp, len, w, al] of [[160, 2.2, 46, 1.2, 0.22], [70, 3.2, 90, 2.2, 0.16]]) {
    ctx.strokeStyle = `rgba(${t >= T_REV ? '220,190,180' : '170,185,210'},${al * a})`; ctx.lineWidth = w; ctx.beginPath();
    for (let k = 0; k < n; k++) { const y = v.y + (((hash(k * 1.7 + n) + t * sp * (0.8 + 0.4 * hash(k))) % 1) * (v.h + 200)) - 100, x = v.x + ((hash(k * 4.1 + n) * (v.w + 400) + (y - v.y) * sl + cam.fx * 0.3) % (v.w + 400)) - 200;
      ctx.moveTo(x, y); ctx.lineTo(x - len * sl, y - len); }
    ctx.stroke(); }
  ctx.restore();
}
function epAudio() {
  const ev = [], add = (t, k, pan, g, ex) => ev.push(Object.assign({ t, k, pan, g }, ex || {}));
  const smp = (t, name, pan, g, ex) => add(t, 'smp', pan, g, Object.assign({ name }, ex || {}));
  for (const [t, int, kind] of BAM) add(t, 'subbam', 0, kind === 'mega' ? 1.25 : 0.95 + 0.2 * int); // the 22 sub drops
  const VAC = [15.2, 17.6];
  for (let s = 0; s < VAC[0]; s += 5.5) smp(s, 'rain', 0, 0.75, { dur: Math.min(5.9, VAC[0] + 0.15 - s), lp: 2600 });
  smp(VAC[0] - 0.05, 'rain', 0, 0.45, { dur: VAC[1] - VAC[0] + 0.2, lp: 380 });
  for (let s = VAC[1]; s < 27; s += 5.5) smp(s, 'rain', 0, s >= T_REV - 1 ? 1.0 : 0.8, { dur: Math.min(5.9, 27 - s) });
  for (const [a, b, g] of [[0, 5, 0.45], [5, 10, 0.5], [10, VAC[0], 0.5], [VAC[1], T_REV, 0.55], [T_REV, 23.5, 1.25], [23.5, 27, 0.9]]) add(a, 'wind', 0, g, { dur: b - a + 0.3 });
  for (const [a, b] of [[0, 8], [8, VAC[0]], [VAC[1], 27]]) add(a, 'rumble', 0, 0.22, { dur: b - a + 0.1 });
  for (const b of INNER) { smp(b + 0.25, 'crack', 0, 0.35, { dur: 1.6, lp: 700 }); smp(b + 0.4, 'rock_rumble', 0, 0.35, { dur: 2.0 }); }
  for (const [b, , s] of BOLTS) { smp(b + 0.02, 'crack', (hash(b) - 0.5) * 0.6, Math.min(1, 0.7 + 0.25 * s), { dur: 1.6 }); smp(b + 0.12, 'rock_rumble', 0, 0.6, { dur: 2.4 }); }
  for (const S of MS) if (S.tL > 0) { smp(S.tL, 'rock_crash', S.side * 0.2, S.big ? 0.95 : 0.6, { dur: 1.2 }); add(S.tL + 0.01, 'thud', 0, 0.8); add(S.tL + 0.02, 'puff', 0, 0.9);
    if (S.id !== 'SD') { const tw = S.tL - 0.3; add(tw, 'thud', -S.side * 0.4, 0.45); add(tw, 'puff', -S.side * 0.4, 0.6); for (let q = 0; q < 3; q++) add(tw + 0.02 * q, 'tick', -S.side * 0.4, 0.6); } }
  { let last = -1; for (const p of PEBS) for (const h of p.hits) if (h - last > 0.035 && h < 27) { add(h, 'tick', (hash(h) - 0.5) * 0.6, 0.45); last = h; } } // gravel clatter
  smp(2.5, 'laugh_group', 0, 0.3, { dur: 1.6, wet: 0.7, lp: 1400 }); // the only laugh, far above
  for (const k of Object.keys(LEAP)) { const L = LEAP[k]; add(L.tt, 'step', 0, 0.6); add(L.tl, 'step', 0, 0.8); add(L.tl + 0.01, 'thud', 0, 0.35); }
  smp(8.56, 'strain', 0, 0.8, { dur: 0.7 }); add(8.6, 'thud', 0, 0.6); for (let q = 0; q < 4; q++) add(8.56 + 0.03 * q, 'tick', 0, 0.7);
  smp(11.3, 'strain', 0, 0.6, { dur: 0.6 }); smp(T_PIN + 0.04, 'strain', 0, 1.0, { dur: 1.0 }); smp(16.3, 'strain', 0, 0.75, { dur: 0.9 }); smp(T_FREE, 'strain', 0, 1.0, { dur: 0.8 }); smp(19.25, 'strain', 0, 0.8, { dur: 0.9 }); smp(T_VAULT, 'strain', 0, 0.9, { dur: 0.8 });
  add(T_FREE, 'yank', 0, 1.0); smp(T_FREE + 0.02, 'rock_rumble', 0, 0.6, { dur: 0.5 }); // the rock scrape as the leg tears free
  for (let s = VAC[0] + 0.05; s < VAC[1] - 0.05; s += 0.72) add(s, 'heart', 0, 1.2);
  { const br = (a, b, per, g, f1, f2) => { for (let s = a; s < b; s += per) { add(s, 'breath', 0, g, { dur: 0.34, f: f1 }); add(s + per * 0.45, 'breath', 0, g * 0.85, { dur: 0.46, f: f2 }); } };
    br(0.3, 1.0, 0.6, 0.5, 1300, 760); br(11.4, 12.4, 0.55, 0.9, 1300, 760); br(15.5, 17.5, 0.62, 1.1, 1250, 700); br(18.3, 21.1, 0.58, 0.95, 1350, 780); br(24.4, 26.8, 1.3, 0.5, 1150, 700); }
  smp(T_COLL, 'rock_rumble', 0, 1.0, { dur: 2.6 }); smp(T_COLL + 0.03, 'rock_crash', 0, 0.9, { dur: 1.5 }); for (let q = 0; q < 10; q++) add(T_COLL + 0.05 + 0.09 * q, 'thud', (q % 2 ? 0.3 : -0.3), 0.4);
  add(23.6, 'whoomp', 0, 0.7); smp(23.62, 'rock_crash', 0, 0.5, { dur: 1.2, lp: 600 });
  add(T_SPOT, 'hum', 0, 1.0, { dur: 3.0 });
  return ev;
}

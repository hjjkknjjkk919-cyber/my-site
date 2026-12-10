/* lanes 9x16 — shared world drawing: sky with parallax ridges, terrain, markers, light pool, rain, particle bursts, cartoon stars, bubbles. */
'use strict';
// world-space rectangle the camera shows inside a view
function visRect(cam, v) {
  const hw = v.w / 2 / cam.z;
  if (cam.ay !== undefined) return { x0: cam.fx - hw, x1: cam.fx + hw, y0: cam.fy - (cam.ay - v.y) / cam.z, y1: cam.fy + (v.y + v.h - cam.ay) / cam.z };
  return { x0: cam.fx - hw, x1: cam.fx + hw, y0: cam.fy - cam.ar * v.h / cam.z, y1: cam.fy + (1 - cam.ar) * v.h / cam.z };
}
function ridge(vis, par, cam, base, amp, seed, colr, step) {
  const off = cam.fx * (1 - par);
  ctx.fillStyle = colr; ctx.beginPath(); ctx.moveTo(vis.x0 - 10, vis.y1 + 10);
  for (let x = vis.x0 - 10; x <= vis.x1 + step; x += step) {
    const u = (x - off) / 260;
    const y = base - amp * (0.55 + 0.45 * noise(u + seed)) - amp * 0.35 * Math.max(0, noise(u * 2.7 + seed * 3));
    ctx.lineTo(x, y);
  }
  ctx.lineTo(vis.x1 + step, vis.y1 + 10); ctx.closePath(); ctx.fill();
}
function drawBackdrop(cam, v, t, col, mood, seed) {
  const vis = visRect(cam, v);
  let g = ctx.createLinearGradient(0, vis.y0, 0, vis.y1);
  g.addColorStop(0, '#020204'); g.addColorStop(0.7, rgba(mixc('#0B0C12', col, 0.06 * mood), 1)); g.addColorStop(1, '#050507');
  ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, vis.y0 - 5, vis.x1 - vis.x0 + 10, vis.y1 - vis.y0 + 10);
  // faint horizon glow in the lane colour
  const hy = cam.fy - 30;
  g = ctx.createLinearGradient(0, hy - 260, 0, hy + 40);
  g.addColorStop(0, rgba(col, 0)); g.addColorStop(1, rgba(col, 0.07 * mood));
  ctx.fillStyle = g; ctx.fillRect(vis.x0 - 5, hy - 260, vis.x1 - vis.x0 + 10, 300);
  ridge(vis, 0.12, cam, cam.fy - 70, 150, seed, rgba(mixc('#0B0C12', col, 0.05), 1), 24);
  ridge(vis, 0.35, cam, cam.fy - 20, 90, seed + 7, rgba(mixc('#111219', col, 0.04), 1), 18);
  return vis;
}
// terrain: h(x) = height above FLOOR; texture ticks are tied to world x so they scroll with the camera
function drawGround(vis, h, col, mood, opt = {}) {
  const st = 6, x0 = Math.floor(vis.x0 / st) * st - st, x1 = vis.x1 + st;
  ctx.beginPath(); ctx.moveTo(x0, vis.y1 + 20);
  for (let x = x0; x <= x1; x += st) ctx.lineTo(x, FLOOR - h(x));
  ctx.lineTo(x1, vis.y1 + 20); ctx.closePath();
  const g = ctx.createLinearGradient(0, FLOOR - h((vis.x0 + vis.x1) / 2), 0, vis.y1 + 20);
  g.addColorStop(0, opt.top || '#14141A'); g.addColorStop(0.25, '#0B0B0F'); g.addColorStop(1, '#030304');
  ctx.fillStyle = g; ctx.fill();
  // rim light on the edge of the ground
  ctx.beginPath(); for (let x = x0; x <= x1; x += st) { const y = FLOOR - h(x); if (x === x0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }
  glow(col, 10, 0.5 * mood); ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.35), 0.35 + 0.25 * mood); ctx.lineWidth = 2; ctx.stroke(); noGlow();
  // pebbles and cracks
  ctx.fillStyle = 'rgba(255,255,255,0.07)';
  for (let k = Math.floor(x0 / 23); k * 23 < x1; k++) {
    const r = hash(k * 1.37 + (opt.seed || 0)); if (r > 0.55) continue;
    const x = k * 23 + 10 * hash(k * 2.1), y = FLOOR - h(x) + 6 + 40 * hash(k * 3.3);
    ctx.fillRect(x, y, 2 + 4 * r, 1.5);
  }
}
function drawPool(x, y, col, a, r = 170) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(x, y, 4, x, y, r);
  g.addColorStop(0, rgba(col, 0.16 * a)); g.addColorStop(1, rgba(col, 0));
  ctx.translate(x, y); ctx.scale(1, 0.2); ctx.translate(-x, -y);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const c = ctx.createRadialGradient(x, y - 110, 10, x, y - 110, 260);
  c.addColorStop(0, rgba(col, 0.07 * a)); c.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = c; ctx.fillRect(x - 260, y - 370, 520, 520); ctx.restore();
}
function drawMotes(vis, t, col, a, seed) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 22; k++) {
    const fx = (hash(k * 3.1 + seed) + t * 0.012 * (0.5 + hash(k * 7.7))) % 1, fy = (hash(k * 5.3 + seed) - t * 0.02 * (0.3 + hash(k * 1.9))) % 1;
    spr(SPR.chalk, vis.x0 + fx * (vis.x1 - vis.x0), vis.y0 + ((fy + 1) % 1) * (vis.y1 - vis.y0), 2, 0.25 * a);
  }
  ctx.restore(); ctx.globalAlpha = 1;
}
// rain over a view (screen space): slanted streaks plus splashes near the bottom
function drawRain(v, t, a) {
  if (a <= 0.01) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(170,190,220,${0.32 * a})`; ctx.lineWidth = 1.4;
  ctx.beginPath();
  const n = Math.round(90 * (v.w * v.h) / (1032 * 392) ** 1 * 0.5 + 40);
  for (let k = 0; k < n; k++) {
    const sp = 1.6 + hash(k * 2.3), y = v.y + (((hash(k * 1.7) + t * sp) % 1) * (v.h + 80)) - 40, x = v.x + ((hash(k * 4.1) * (v.w + 120) - (y - v.y) * 0.18) % (v.w + 120));
    ctx.moveTo(x, y); ctx.lineTo(x - 7, y + 34);
  }
  ctx.stroke(); ctx.restore();
}
// particle bursts as pure functions of time: [{t0, x, y, n, kind, sp, life, size, seed, g, up, drag}]
function drawBursts(list, t) {
  ctx.save();
  for (const b of list) {
    const age0 = t - b.t0; if (age0 < 0 || age0 > b.life * 1.6) continue;
    const r = rng(b.seed || 1), g = b.g === undefined ? 600 : b.g, k = b.drag || 3;
    for (let j = 0; j < b.n; j++) {
      const a = (b.ang !== undefined ? b.ang + (r() - 0.5) * (b.spread || 1.2) : r() * Math.PI * 2), v = b.sp * (0.35 + r() * 0.65), life = b.life * (0.6 + r() * 0.6), size = b.size * (0.6 + r() * 0.8);
      const age = age0; if (age > life) continue;
      const vx = Math.cos(a) * v, vy = Math.sin(a) * v - (b.up || 0);
      const e = (1 - Math.exp(-k * age)) / k, x = b.x + vx * e, y = b.y + vy * e + 0.5 * g * age * age * 0.4, u = age / life;
      if (b.kind === 'dust') { ctx.globalCompositeOperation = 'source-over'; spr(SPR.dust, x, y, size * (1 + 1.5 * u), 0.45 * (1 - u)); }
      else if (b.kind === 'spark') { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 1 - u; ctx.strokeStyle = b.c || '#FFFFFF'; ctx.lineWidth = size; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - vx * 0.02, y - vy * 0.02); ctx.stroke(); }
      else if (b.kind === 'confetti') { ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1 - u * u; ctx.fillStyle = b.cols[j % b.cols.length]; ctx.save(); ctx.translate(x, y); ctx.rotate(age * 9 + j); ctx.scale(1, Math.cos(age * 11 + j)); ctx.fillRect(-size, -size * 0.5, size * 2, size); ctx.restore(); }
      else if (b.kind === 'chip') { ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1 - u; ctx.fillStyle = b.c || '#3A3A44'; ctx.save(); ctx.translate(x, y); ctx.rotate(age * 8 + j); ctx.fillRect(-size, -size * 0.7, size * 2, size * 1.4); ctx.restore(); }
      else { ctx.globalCompositeOperation = 'lighter'; spr(SPR[b.kind] || SPR.white, x, y, size * 2.2, 1 - u); }
    }
  }
  ctx.restore(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
}
// cartoon dizzy stars circling over a head
function drawStars(x, y, t, k, s = 1) {
  if (k <= 0) return;
  ctx.save(); ctx.globalAlpha = k;
  for (let j = 0; j < 4; j++) {
    const a = t * 7 + j * Math.PI / 2, px = x + Math.cos(a) * 26 * s, py = y + Math.sin(a) * 7 * s, sc = (0.7 + 0.3 * Math.sin(a)) * s;
    ctx.save(); ctx.translate(px, py); ctx.scale(sc, sc); ctx.fillStyle = '#FFE45C'; glow('#FFE45C', 8, 0.9);
    ctx.beginPath(); for (let q = 0; q < 10; q++) { const r = q % 2 ? 2.6 : 6.5, an = q * Math.PI / 5 - Math.PI / 2; ctx.lineTo(Math.cos(an) * r, Math.sin(an) * r); }
    ctx.closePath(); ctx.fill(); noGlow(); ctx.restore();
  }
  ctx.restore();
}
// comic speech bubble with a tail toward (tx, ty), screen space
function drawBubble(s, x, y, tx, ty, k, col = '#FFFFFF', size = 40) {
  if (k <= 0.01) return;
  ctx.save(); ctx.translate(x, y); const sc = lerp(0.3, 1, eout(k)); ctx.scale(sc, sc); ctx.globalAlpha = Math.min(1, k * 2);
  ctx.font = `700 ${size}px Outfit`; const w = ctx.measureText(s).width + size * 0.9, h = size * 1.5;
  ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = '#000000'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-10, h / 2 - 2); ctx.lineTo((tx - x) / sc * 0.35, (ty - y) / sc * 0.5); ctx.lineTo(12, h / 2 - 2); ctx.closePath(); ctx.fill();
  ctx.fillStyle = col === '#FFFFFF' ? '#000000' : col; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s, 0, 2);
  ctx.restore();
}

// ------------------------------------------------------------------ shared mud / blood look (muddy ground, stains on the rig)
const MUD = '#3A2E28', BLOOD = '#8C0B12';
const lerpV = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];
function drawMudBed(vis, col, seed, terH) { // churned mud: dark wet earth under the track with lumps, ruts and a faint rim light
  const y0 = (x) => FLOOR - terH(x) + 2;
  ctx.beginPath(); ctx.moveTo(vis.x0, FLOOR + 600);
  for (let x = vis.x0; x <= vis.x1 + 8; x += 8) ctx.lineTo(x, y0(x) + 1.6 * Math.sin(x * 0.21 + seed) + 1.2 * Math.sin(x * 0.57));
  ctx.lineTo(vis.x1 + 8, FLOOR + 600); ctx.closePath();
  const g = ctx.createLinearGradient(0, FLOOR - 200, 0, FLOOR + 90); g.addColorStop(0, '#34271E'); g.addColorStop(1, '#0F0A08');
  ctx.fillStyle = g; ctx.fill();
  ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.3), 0.35); ctx.lineWidth = 1.4; ctx.beginPath();
  for (let x = vis.x0; x <= vis.x1 + 8; x += 8) { const y = y0(x) + 1.6 * Math.sin(x * 0.21 + seed) + 1.2 * Math.sin(x * 0.57); x === vis.x0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
  ctx.stroke();
  for (let k = 0; k < 40; k++) { const x = vis.x0 + hash(k * 2.9 + seed) * (vis.x1 - vis.x0), y = y0(x) + 8 + 30 * hash(k * 1.1 + seed), w = 8 + 22 * hash(k * 4.4);
    ctx.fillStyle = `rgba(90,68,52,${0.12 + 0.1 * hash(k)})`; ctx.beginPath(); ctx.ellipse(x, y, w, 2.4, 0, 0, Math.PI * 2); ctx.fill(); }
}
function drawPuddles(vis, col, seed, terH, x0 = 0) {
  for (let k = 0; k < 18; k++) {
    const x = vis.x0 + hash(k * 3.1 + seed) * (vis.x1 - vis.x0); if (x < x0 - 20) continue;
    const y = FLOOR - terH(x) + 5 + 4 * hash(k * 1.3), w = 20 + 38 * hash(k * 7.7 + seed);
    ctx.fillStyle = 'rgba(14,10,8,0.8)'; ctx.beginPath(); ctx.ellipse(x, y, w, 3.6, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.5), 0.12); ctx.beginPath(); ctx.ellipse(x - w * 0.2, y - 0.8, w * 0.55, 1.1, 0, 0, Math.PI * 2); ctx.fill();
  }
}
// mud patches and blood on the rig, with blood running down in the rain
// mud splatters and dark blood on the rig: irregular blobs (never neat dots); blood only on the gripping hands/forearms (and the knees when heavy)
const BLOOD_DK = '#8C0B12';
function drawStains(R, m, b, t, i) {
  const s = R.s, bl = (a, rr, sq, ang, col, al) => { ctx.fillStyle = rgba(col, al); ctx.beginPath(); ctx.ellipse(a[0], a[1], rr * s, rr * s * sq, ang, 0, Math.PI * 2); ctx.fill(); };
  ctx.save();
  if (m > 0.02) {
    for (let k = 0; k < 2; k++) {
      for (let q = 0; q < 4; q++) { const u = 0.15 + 0.22 * q, p = lerpV(R.an[k], R.kn[k], u); bl([p[0] + (hash(q * 3.1 + k) - 0.5) * 3, p[1]], (2.6 + 2.8 * hash(q + k * 5)) * (0.5 + m), 1.5, hash(q) * 3, MUD, 0.8 * Math.min(1, m * 1.3)); }
      bl(R.kn[k], 4.5 + 3 * m, 1.3, 0.6, MUD, 0.85 * m); bl([R.kn[k][0] + 3, R.kn[k][1] - 3], 2.6 + 2 * m, 1, 0, '#2A201B', 0.7 * m);
      for (let q = 0; q < 2; q++) bl(lerpV(R.el[k], R.hand[k], 0.35 + 0.35 * q), (2 + 2 * m) * (1 + 0.3 * q), 1.4, hash(q * 7 + k) * 3, MUD, 0.8 * m);
    }
    bl(lerpV(R.pel, R.sc, 0.4), 6 + 5 * m, 1.4, 0.4, MUD, 0.65 * m); bl(lerpV(R.pel, R.sc, 0.75), 4 + 3 * m, 1.2, 1.1, MUD, 0.55 * m); bl(lerpV(R.hp[0], R.kn[0], 0.5), 4 * m + 1.5, 1.4, 0.2, MUD, 0.6 * m);
  }
  if (b > 0.02) {
    for (let k = 0; k < 2; k++) {
      const h = R.hand[k], e = R.el[k], ang = Math.atan2(e[1] - h[1], e[0] - h[0]);
      bl(h, 3 + 2.2 * b, 1, 0, BLOOD_DK, 0.9 * Math.min(1, b * 1.4)); bl([h[0] + 2, h[1] + 1.5], 1.8 + b, 1, 0, '#B3121B', 0.75 * b);
      ctx.strokeStyle = rgba(BLOOD_DK, 0.7 * b); ctx.lineWidth = (1.6 + 1.2 * b) * s; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(h[0], h[1]); ctx.lineTo(lerp(h[0], e[0], 0.55), lerp(h[1], e[1], 0.55) + 2); ctx.stroke();
      if (b > 0.8) bl([R.kn[k][0] - 2, R.kn[k][1] + 1], 2.2, 1.3, 0.5, BLOOD_DK, 0.75);
      for (let d = 0; d < 2; d++) { // drips falling off the hands
        const u = (t * (0.9 + 0.3 * d) + hash(d * 3 + k * 7 + i * 11)) % 1;
        ctx.fillStyle = rgba('#A5121A', 0.85 * (1 - u) * Math.min(1, b * 1.5)); ctx.beginPath(); ctx.ellipse(h[0] + (d - 0.5) * 4, h[1] + 4 + u * u * 40 * s, 1.3, 2.3, 0, 0, Math.PI * 2); ctx.fill();
      }
    }
  }
  ctx.restore();
}

// ------------------------------------------------------------------ cinematic layer (depth, scars, breath, light)
// two parallax layers inside a lane: far jagged dark silhouettes and drifting mid-ground fog / dust bands
function drawDepth(cam, vis, col, t, seed, mood = 1) {
  const jag = (par, base, amp, step, colr, sd) => {
    const off = cam.fx * (1 - par); ctx.fillStyle = colr; ctx.beginPath(); ctx.moveTo(vis.x0 - 20, vis.y1 + 40);
    for (let x = Math.floor((vis.x0 - off) / step) * step - step; x < vis.x1 - off + step * 2; x += step) { const hh = amp * (0.35 + 0.65 * hash(x * 0.071 + sd)) * (hash(x * 0.19 + sd) > 0.55 ? 1 : 0.45); ctx.lineTo(x + off, base - hh); ctx.lineTo(x + off + step * 0.5, base - hh * 0.3); }
    ctx.lineTo(vis.x1 + 40, vis.y1 + 40); ctx.closePath(); ctx.fill();
  };
  ctx.save();
  jag(0.22, cam.fy - 40, 240, 46, rgba(mixc('#06070B', col, 0.05 * mood), 0.96), seed);
  jag(0.45, cam.fy + 10, 150, 34, rgba(mixc('#0A0B10', col, 0.04 * mood), 0.96), seed + 5);
  // drifting fog bands (mid-ground)
  for (let b = 0; b < 4; b++) {
    const y = cam.fy - 70 + b * 46 + 10 * Math.sin(t * 0.3 + b * 2), sp = 14 + 9 * b, off = (t * sp * (b % 2 ? -1 : 1) + b * 211) % 520;
    for (let k = -1; k < 5; k++) { const cx = vis.x0 + k * 520 + off + hash(b * 3 + k) * 80; const g = ctx.createRadialGradient(cx, y, 10, cx, y, 330); g.addColorStop(0, rgba(mixc('#8FA0B4', col, 0.15), 0.11 * mood)); g.addColorStop(1, 'rgba(120,140,160,0)'); ctx.fillStyle = g; ctx.fillRect(cx - 340, y - 80, 680, 160); }
  }
  ctx.restore();
}
// permanent mud gouges / skid marks left where something slipped, fell or was dragged: [{x, len, dir, t0, seed}]
function drawScars(list, t, h) {
  for (const sc of list) {
    if (t < sc.t0) continue;
    const a = Math.min(1, (t - sc.t0) / 0.3), n = sc.n || 3;
    ctx.save(); ctx.lineCap = 'round'; ctx.globalAlpha = a;
    for (let k = 0; k < n; k++) {
      const off = (k - (n - 1) / 2) * 4.2, len = sc.len * (0.7 + 0.3 * hash(k * 3.3 + sc.seed));
      ctx.strokeStyle = '#080503'; ctx.lineWidth = 3.2 - 0.5 * k; ctx.beginPath();
      for (let s = 0; s <= 12; s++) { const x = sc.x + sc.dir * len * s / 12, y = FLOOR - h(x) + 7 + off + 1.4 * Math.sin(s * 1.3 + k + sc.seed); s ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      ctx.stroke();
      ctx.strokeStyle = 'rgba(110,84,64,0.5)'; ctx.lineWidth = 1.1; ctx.beginPath();
      for (let s = 0; s <= 12; s++) { const x = sc.x + sc.dir * len * s / 12, y = FLOOR - h(x) + 5 + off + 1.4 * Math.sin(s * 1.3 + k + sc.seed); s ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      ctx.stroke();
    }
    ctx.restore();
  }
}
// cold breath: white vapour puffs from the mouth, faster and denser under load
function drawBreath(R, t, rate, k, seed = 0) {
  if (k <= 0.02) return;
  const dir = Math.sin(R.P.yaw) >= 0 ? 1 : -1, s = R.s, per = 1 / rate, LIFE = 1.15;
  const n1 = Math.floor(t / per), n0 = Math.floor((t - LIFE) / per);
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let n = n0; n <= n1; n++) {
    const age = t - n * per; if (age < 0 || age > LIFE) continue; const u = age / LIFE, j = hash(n * 2.7 + seed);
    for (let q = 0; q < 3; q++) {
      const uu = Math.max(0, u - 0.06 * q), px = R.head[0] + dir * (11 + (30 + 16 * j) * uu) * s + 4 * q * dir, py = R.head[1] + (5 - (26 + 14 * j) * uu) * s - 3 * q;
      spr(SPR.breath, px, py, (3.5 + 11 * uu + q * 1.5) * s, 0.4 * (1 - u) * Math.min(1, u * 8) * k * (q ? 0.7 : 1));
    }
  }
  ctx.globalAlpha = 1; ctx.restore();
}
// diagonal volumetric light shaft with floating embers (screen space inside a lane)
function drawGodRay(v, t, k, tc) {
  if (k <= 0.01) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const sh = (x0, w, a, dx) => { const g = ctx.createLinearGradient(x0, v.y, x0 - dx, v.y + v.h); g.addColorStop(0, rgba('#DFF8FF', 0.55 * a * k)); g.addColorStop(0.7, rgba('#9FEFFF', 0.22 * a * k)); g.addColorStop(1, rgba('#9FEFFF', 0.05 * a * k));
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x0, v.y); ctx.lineTo(x0 + w, v.y); ctx.lineTo(x0 + w - dx - w * 0.2, v.y + v.h); ctx.lineTo(x0 - dx - w * 0.6, v.y + v.h); ctx.closePath(); ctx.fill(); };
  const sway = 6 * Math.sin(t * 0.7);
  sh(v.x + v.w * 0.62 + sway, 150, 1, 330); sh(v.x + v.w * 0.78 - sway, 70, 0.7, 300); sh(v.x + v.w * 0.5, 40, 0.45, 280);
  const g = ctx.createRadialGradient(v.x + v.w * 0.4, v.y + v.h * 0.82, 10, v.x + v.w * 0.4, v.y + v.h * 0.82, 280); g.addColorStop(0, rgba('#CFF6FF', 0.3 * k)); g.addColorStop(1, 'rgba(160,230,255,0)'); ctx.fillStyle = g; ctx.fillRect(v.x, v.y, v.w, v.h);
  // embers rising in slow motion
  for (let e = 0; e < 46; e++) {
    const hh = hash(e * 5.3), sp = 14 + 26 * hash(e * 1.7), x = v.x + v.w * (0.15 + 0.7 * hash(e * 2.9)) + 16 * Math.sin(t * 0.8 + e), y = v.y + v.h + 20 - ((t * sp + hh * (v.h + 60)) % (v.h + 60));
    const fl = 0.55 + 0.45 * Math.sin(t * 5 + e * 3); ctx.fillStyle = rgba(hh > 0.5 ? '#FFC27A' : '#FF8F4A', 0.9 * fl * k); ctx.beginPath(); ctx.arc(x, y, 1 + 1.9 * hash(e * 3.1), 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
}
// tunnel vision: the screen edges close in and pulse with the breathing
function drawTunnel(v, t, k, rate = 1.15) {
  if (k <= 0.01) return;
  const br = 0.5 + 0.5 * Math.sin(t * 2 * Math.PI * rate), cx = v.x + v.w / 2, cy = v.y + v.h / 2, r = Math.hypot(v.w, v.h) * (0.2 + 0.07 * br);
  const g = ctx.createRadialGradient(cx, cy, r * 0.5, cx, cy, r * 1.9); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.55, `rgba(0,0,0,${0.55 * k})`); g.addColorStop(1, `rgba(0,0,0,${0.97 * k})`);
  ctx.fillStyle = g; ctx.fillRect(v.x, v.y, v.w, v.h);
}

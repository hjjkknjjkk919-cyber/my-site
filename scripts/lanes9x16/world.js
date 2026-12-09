/* lanes 9x16 — shared world drawing: sky with parallax ridges, terrain, markers, light pool, rain, particle bursts, cartoon stars, bubbles. */
'use strict';
// world-space rectangle the camera shows inside a view
function visRect(cam, v) {
  const hw = v.w / 2 / cam.z;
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

/* gym short v2 — effects (rage, halo, wings, crack), background cast drawing, particles, HUD, texts. */
'use strict';
function drawRage(R, t, amp, m) {
  const cx = (R.sc[0] + R.head[0]) / 2, cy = R.sc[1] * 0.6 + R.head[1] * 0.4, sz = 1 + 0.35 * m + 0.5 * win(t, AGG_SCREAM, 13.8, 0.15);
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let layer = 0; layer < 2; layer++) {
    const rx = (layer ? 44 : 36) * R.s * sz, ry = (layer ? 50 : 42) * R.s * sz, n = 30, flick = 0.65 + 0.35 * noise(t * 23 + layer * 9);
    ctx.beginPath();
    for (let j = 0; j < n; j++) {
      const a = (j / n) * Math.PI * 2, up = Math.max(0, -Math.sin(a));
      let k = 1 + 0.22 * noise(j * 1.7 + t * (9 + layer * 4)) + 0.55 * up * Math.max(0, noise(j * 3.1 + t * 14 + layer * 5));
      if (j % 2) k *= 0.8;
      const x = cx + Math.cos(a) * rx * k, y = cy + Math.sin(a) * ry * k * (1 + 0.35 * up);
      if (j) ctx.lineTo(x, y); else ctx.moveTo(x, y);
    }
    ctx.closePath();
    const g = ctx.createRadialGradient(cx, cy, 6, cx, cy, ry * 1.4);
    g.addColorStop(0, 'rgba(255,23,68,0)'); g.addColorStop(0.6, `rgba(255,23,68,${0.05 * amp * flick})`); g.addColorStop(1, `rgba(255,40,60,${0.2 * amp * flick})`);
    ctx.fillStyle = g; ctx.fill();
    glow(RED, 12, 0.8 * amp); ctx.lineWidth = layer ? 1.2 : 1.6; ctx.strokeStyle = `rgba(255,40,70,${(layer ? 0.3 : 0.55) * amp * flick})`; ctx.stroke(); noGlow();
  }
  ctx.restore();
}
function drawGoldAura(R, t, gl) {
  const cx = R.sc[0], cy = (R.sc[1] + R.pel[1]) / 2, rr = (95 + 8 * Math.sin(t * 5)) * Math.min(1.3, gl);
  const g = ctx.createRadialGradient(cx, cy, 10, cx, cy, rr);
  g.addColorStop(0, `rgba(255,215,0,${0.14 * gl})`); g.addColorStop(1, 'rgba(255,215,0,0)');
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, rr, 0, Math.PI * 2); ctx.fill(); ctx.restore();
}
// big warm glow and slow rays behind the reborn EGO
function drawHalo(R, t, k) {
  const x = R.sc[0], y = lerp(R.sc[1], R.pel[1], 0.3), burst = win(t, EGO_RISE - 0.05, EGO_RISE + 1.75, 0.3), rr = 150 + 60 * burst;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createRadialGradient(x, y, 4, x, y, rr);
  g.addColorStop(0, `rgba(255,236,150,${0.5 * k})`); g.addColorStop(0.3, `rgba(255,205,40,${0.2 * k})`); g.addColorStop(1, 'rgba(255,200,0,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, rr, 0, Math.PI * 2); ctx.fill();
  for (let j = 0; j < 14; j++) {
    const a = j / 14 * Math.PI * 2 + t * 0.22, w = 0.05 + 0.03 * hash(j), L2 = rr * (1.05 + 0.35 * hash(j * 3.3));
    ctx.fillStyle = `rgba(255,215,80,${(0.06 + 0.06 * burst) * k * (0.6 + 0.4 * Math.sin(t * 2 + j))})`;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a - w) * L2, y + Math.sin(a - w) * L2); ctx.lineTo(x + Math.cos(a + w) * L2, y + Math.sin(a + w) * L2); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}
// light wings fanning out from the shoulder blades
function drawWings(R, t, k) {
  const up = n2([R.neck[0] - R.pel[0], R.neck[1] - R.pel[1]]), rt = [-up[1], up[0]], sc = R.sc;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineJoin = 'round';
  for (const sg of [-1, 1]) {
    const base = [sc[0] + rt[0] * sg * 6 - up[0] * 4, sc[1] + rt[1] * sg * 6 - up[1] * 4];
    for (let j = 0; j < 7; j++) {
      const f = j / 6, ang = lerp(0.3, 1.55, f) * lerp(0.2, 1, k) + 0.05 * Math.sin(t * 5 + j * 0.7);
      const len = lerp(98, 52, f) * lerp(0.35, 1, k) * R.s;
      const d = [up[0] * Math.cos(ang) + rt[0] * sg * Math.sin(ang), up[1] * Math.cos(ang) + rt[1] * sg * Math.sin(ang)];
      const nrm = [-d[1] * sg, d[0] * sg], w = lerp(10, 6, f) * R.s;
      const tip = [base[0] + d[0] * len, base[1] + d[1] * len], mid = [base[0] + d[0] * len * 0.55, base[1] + d[1] * len * 0.55];
      const g = ctx.createLinearGradient(base[0], base[1], tip[0], tip[1]);
      g.addColorStop(0, `rgba(255,225,120,${0.5 * k})`); g.addColorStop(1, `rgba(255,190,30,${0.08 * k})`);
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.moveTo(base[0], base[1]);
      ctx.quadraticCurveTo(mid[0] + nrm[0] * w, mid[1] + nrm[1] * w, tip[0], tip[1]);
      ctx.quadraticCurveTo(mid[0] - nrm[0] * w * 0.35, mid[1] - nrm[1] * w * 0.35, base[0], base[1]);
      ctx.fill();
      ctx.strokeStyle = `rgba(255,230,140,${0.55 * k})`; ctx.lineWidth = 1; ctx.stroke();
    }
  }
  ctx.restore();
}
// the shin cracks: flash, jagged fracture lines, then a throbbing pain glow (the leg itself stays whole)
function drawCrack(R, t) {
  const a = t - EGO_BREAK, k = R.kn[1], an = R.an[1], m = [lerp(k[0], an[0], 0.5), lerp(k[1], an[1], 0.5)];
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  if (a < 0.5) {
    const g = ctx.createRadialGradient(m[0], m[1], 1, m[0], m[1], 46 * (1 + a * 2));
    g.addColorStop(0, `rgba(255,255,255,${0.9 * (1 - a / 0.5)})`); g.addColorStop(0.35, `rgba(255,40,60,${0.6 * (1 - a / 0.5)})`); g.addColorStop(1, 'rgba(255,0,40,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(m[0], m[1], 46 * (1 + a * 2), 0, Math.PI * 2); ctx.fill();
  }
  if (a < 1.3) {
    const al = 1 - ramp(a, 0.7, 1.3), r = rng(77);
    ctx.lineCap = 'round';
    for (let j = 0; j < 6; j++) {
      let ang = j / 6 * Math.PI * 2 + r(), p = m.slice();
      const pts = [p];
      for (let q = 0; q < 3; q++) { ang += (r() - 0.5) * 1.2; const L2 = (5 + r() * 7) * eout(ramp(a, 0, 0.12)); p = [p[0] + Math.cos(ang) * L2, p[1] + Math.sin(ang) * L2]; pts.push(p); }
      for (const [w, c] of [[4, `rgba(255,30,60,${0.7 * al})`], [1.4, `rgba(255,255,255,${al})`]]) {
        ctx.lineWidth = w; ctx.strokeStyle = c; ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]))); ctx.stroke();
      }
    }
  }
  if (a > 0.3) {
    const pa = (0.35 + 0.2 * Math.sin(t * 6)) * ramp(a, 0.3, 0.6);
    const g = ctx.createRadialGradient(m[0], m[1], 1, m[0], m[1], 16);
    g.addColorStop(0, `rgba(255,40,60,${pa})`); g.addColorStop(1, 'rgba(255,40,60,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(m[0], m[1], 16, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
}

// ------------------------------------------------------------------ background cast
function drawJock(P, R, j) {
  const s = R.s, C = JOCK, skin = '#6C6C79', skinD = '#50505C', top = j ? '#26344E' : '#4C2128', topD = j ? '#1A2538' : '#35161C';
  contactShadow(R.pel[0], 34 * s, FLOOR + P.yo, 0.8);
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const k of [0, 1]) { seg(R.hp[k], R.kn[k], C.thighW * s, '#2E2E37'); seg(R.kn[k], R.an[k], C.calfW * s, skinD); seg(R.an[k], R.toe[k], 5.5 * s, '#1E1E25'); }
  const T = torsoPoly(R, 6.5 * s, 0.5 * s, top, topD); ctx.fill();
  seg(R.sc, R.neck, 9 * s, skin);
  ctx.strokeStyle = skin; ctx.lineWidth = 3 * s; ctx.beginPath(); // traps
  ctx.moveTo(R.sh[0][0], R.sh[0][1]); ctx.quadraticCurveTo(R.neck[0], R.neck[1] + 4 * s, R.sh[1][0], R.sh[1][1]); ctx.stroke();
  for (const k of [0, 1]) {
    ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(R.sh[k][0], R.sh[k][1], 6.8 * s, 0, Math.PI * 2); ctx.fill();
    seg(R.sh[k], R.el[k], C.armW * s, skin); bicep(R, k, C.armW * s, 0.95, skin); seg(R.el[k], R.hand[k], C.foreW * s, skin);
    ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(R.hand[k][0], R.hand[k][1], C.fist * s * 0.9, 0, Math.PI * 2); ctx.fill();
  }
  ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 1; ctx.beginPath(); // rim light on the tank top
  ctx.moveTo(T.tc[0] + T.nx * T.wt, T.tc[1] + T.ny * T.wt); ctx.lineTo(T.bc[0] + T.nx * T.wt * 0.55, T.bc[1] + T.ny * T.wt * 0.55); ctx.stroke();
  const h = R.head, r = C.R * s;
  ctx.fillStyle = '#24242C'; ctx.beginPath(); ctx.arc(h[0], h[1], r, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = skin; ctx.lineWidth = 2; ctx.stroke();
  for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, 'rgba(232,232,240,0.95)', 0);
  drawMouth(R, P.mouth, 'rgba(200,200,210,0.8)');
}
function drawBully(P, R, body, dark) {
  const s = R.s, C = BULLY;
  contactShadow(R.pel[0], 30 * s, FLOOR + P.yo, 0.8);
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (let j = 0; j < 2; j++) { seg(R.hp[j], R.kn[j], C.thighW * s, dark); seg(R.kn[j], R.an[j], C.calfW * s, dark); seg(R.an[j], R.toe[j], 5 * s, '#26262E'); }
  torsoPoly(R, 4 * s, 4.5 * s, body, rgba(mixc(body, '#000000', 0.15), 1)); ctx.fill();
  ctx.lineWidth = 3 * s; ctx.strokeStyle = body; ctx.stroke();
  for (let j = 0; j < 2; j++) { seg(R.sh[j], R.el[j], C.armW * s, body); seg(R.el[j], R.hand[j], C.foreW * s, body); ctx.fillStyle = '#5A5A66'; ctx.beginPath(); ctx.arc(R.hand[j][0], R.hand[j][1], 3.4 * s, 0, Math.PI * 2); ctx.fill(); }
  const h = R.head, r = C.R * s;
  ctx.fillStyle = body; ctx.beginPath(); ctx.arc(h[0], h[1] - 1, r * 1.16, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.08)'; ctx.lineWidth = 1; ctx.stroke();
  // the face opening shows only while the head turns toward the camera; from behind, the hood's seam
  const fa = clamp(0.5 + 2.5 * Math.cos(P.yaw + P.headYaw), 0, 1);
  if (fa < 1) { ctx.globalAlpha = 0.35 * (1 - fa); ctx.strokeStyle = mixc(body, '#000000', 0.45); ctx.lineWidth = 1.6 * s; ctx.beginPath(); ctx.moveTo(h[0], h[1] - r * 1.05); ctx.quadraticCurveTo(h[0] + r * 0.1, h[1], h[0], h[1] + r * 0.95); ctx.stroke(); ctx.globalAlpha = 1; }
  if (fa > 0) {
    ctx.globalAlpha = fa;
    const face = R.S(vadd(R.headL, R.hf)), fx = h[0] + (face[0] - h[0]) * r * 0.32 / s;
    ctx.fillStyle = '#1C1C23'; ctx.beginPath(); ctx.ellipse(clamp(fx, h[0] - r * 0.4, h[0] + r * 0.4), h[1] + 1.5 * s, r * 0.72, r * 0.8, 0, 0, Math.PI * 2); ctx.fill();
    for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, 'rgba(228,228,238,0.92)', 0);
    drawMouth(R, P.mouth, 'rgba(200,200,210,0.75)');
    ctx.globalAlpha = 1;
  }
}
function drawShock(x, y, k, a) {
  if (k <= 0 || a <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.globalAlpha = a;
  ctx.strokeStyle = '#F2F2F6'; ctx.lineWidth = 2.6; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, -9); ctx.lineTo(0, 1); ctx.stroke(); ctx.fillStyle = '#F2F2F6'; ctx.beginPath(); ctx.arc(0, 6, 1.7, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

// ------------------------------------------------------------------ particles, rings, paper
function drawRings(lane, t) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const g of SIM.rings) {
    if (g.lane !== lane) continue;
    const a = (t - g.t0) / g.life;
    if (g.kind === 'hud') {
      const r = 22 + 150 * eout(a), al = 0.32 * (1 - a);
      ctx.strokeStyle = `rgba(0,240,255,${al})`; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(g.x, g.y, r, 0, Math.PI * 2); ctx.stroke();
      ctx.lineWidth = 2;
      for (let q = 0; q < 4; q++) { const an = q * Math.PI / 2 + a * 0.6; ctx.beginPath(); ctx.moveTo(g.x + Math.cos(an) * (r - 5), g.y + Math.sin(an) * (r - 5)); ctx.lineTo(g.x + Math.cos(an) * (r + 5), g.y + Math.sin(an) * (r + 5)); ctx.stroke(); }
    } else {
      const c = g.kind === 'gold' ? '255,215,60' : g.kind === 'white' ? '255,255,255' : '255,40,70';
      const r = g.r0 + g.r1 * eout(a);
      glow(g.kind === 'gold' ? GOLD : RED, 14, 0.8 * (1 - a));
      ctx.strokeStyle = `rgba(${c},${0.85 * (1 - a)})`; ctx.lineWidth = g.w * (1 - a) + 0.5;
      ctx.beginPath(); ctx.arc(g.x, g.y, r, 0, Math.PI * 2); ctx.stroke(); noGlow();
    }
  }
  ctx.restore();
}
function drawPaper(b) {
  const q = b.src;
  ctx.save(); ctx.translate(b.x, b.y); ctx.rotate(b.ang); ctx.scale(b.sc || 1, b.sc || 1);
  ctx.beginPath();
  q.verts.forEach((r, j) => { const a = (j / q.verts.length) * Math.PI * 2, x = Math.cos(a) * r * 0.95, y = Math.sin(a) * r * 0.95; if (j) ctx.lineTo(x, y); else ctx.moveTo(x, y); });
  ctx.closePath(); ctx.fillStyle = '#F1F1F4'; ctx.fill(); ctx.strokeStyle = '#A9A9B4'; ctx.lineWidth = 0.8; ctx.stroke();
  ctx.strokeStyle = 'rgba(120,120,135,0.8)'; ctx.beginPath(); ctx.moveTo(-3, -1 + q.crease * 2); ctx.lineTo(1, 1); ctx.lineTo(3, -2); ctx.moveTo(-1, 3); ctx.lineTo(1, 1); ctx.stroke();
  ctx.restore();
}
function drawParts(lane) {
  ctx.save();
  for (const p of SIM.parts) {
    if (p.lane !== lane) continue;
    const u = p.age / p.life;
    if (p.k === 'ember' || p.k === 'emberO' || p.k === 'gold') {
      ctx.globalCompositeOperation = 'lighter';
      spr(SPR[p.k], p.x, p.y, p.size * 2.2, (1 - u) * (0.7 + 0.3 * noise(p.age * 20 + p.ph)));
    } else if (p.k === 'chalk' || p.k === 'dust' || p.k === 'breath') {
      ctx.globalCompositeOperation = 'source-over';
      spr(SPR[p.k], p.x, p.y, p.size, (p.k === 'dust' ? 0.4 : p.k === 'breath' ? 0.3 : 0.5) * (1 - u));
    } else if (p.k === 'sweat') {
      ctx.globalCompositeOperation = 'lighter'; spr(SPR.sweat, p.x, p.y, p.size * 1.6, 0.8 * (1 - u));
    } else if (p.k === 'spark') {
      ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 1 - u;
      ctx.strokeStyle = p.c; ctx.lineWidth = p.size; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p.x - p.vx * 0.025, p.y - p.vy * 0.025); ctx.stroke();
    }
  }
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  ctx.restore();
}

// ------------------------------------------------------------------ HUD and screen texts
const VIG = (() => {
  const c = document.createElement('canvas'); c.width = CW; c.height = CY1 - CY0;
  const g = c.getContext('2d'), k = c.height / c.width;
  g.save(); g.scale(1, k);
  const gr = g.createRadialGradient(CW / 2, c.width * 0.52, 40, CW / 2, c.width * 0.52, CW * 0.78);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.6, 'rgba(0,0,0,0.1)'); gr.addColorStop(1, 'rgba(0,0,0,0.62)');
  g.fillStyle = gr; g.fillRect(0, 0, CW, c.width); g.restore();
  const tg = g.createLinearGradient(0, 0, 0, 230);
  tg.addColorStop(0, 'rgba(0,0,0,0.92)'); tg.addColorStop(0.75, 'rgba(0,0,0,0.6)'); tg.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = tg; g.fillRect(0, 0, CW, 230);
  return c;
})();
function weightLabel(i, t) {
  if (i === 0) return t >= AGG_SLAM[1] ? '200 KG' : t >= AGG_SLAM[0] ? '150 KG' : '100 KG';
  if (i === 1) return '100 KG';
  return t >= EGO_PL[1] ? '520 KG' : t >= EGO_PL[0] ? '270 KG' : '40 KG';
}
function drawHeader(i, t, alpha, fs = 0) {
  const c0 = COLS[i], sc = 1 + 0.3 * fs, hx = lerp(c0.cx, W / 2, fs), hw = lerp(CW / 2 - 38, 300 / sc, fs);
  const c = { name: c0.name, color: c0.color, cx: c0.cx, x0: c0.cx - hw - 38, x1: c0.cx + hw + 38 };
  const p = PCT[i](t), n = Math.min(100, Math.floor(p + 1e-6));
  const lt = LOCK_T[i] === null ? -1 : t - LOCK_T[i], flash = lt >= 0 ? Math.exp(-lt * 3.2) : 0;
  const fail = i === 2 ? ramp(t, EGO_BREAK + 0.05, EGO_BREAK + 0.4) : 0;
  let col = toRgb(c.color);
  if (i === 2) col = mixc(col, RED, fail);
  if (i === 1) col = mixc(col, '#3A6B70', 0.45 * ramp(t, DISC_WALK + 0.6, DISC_WALK + 1.6));
  ctx.save(); ctx.globalAlpha = alpha;
  ctx.translate(hx, 300); ctx.scale(sc, sc); ctx.translate(-c.cx, -300);
  glow(col, 12, 0.6); txt(c.name, c.cx, 265, '700 30px Outfit', rgba(col, 1), '4px'); noGlow();
  ctx.font = '700 64px Outfit'; const cw = ctx.measureText('0').width * 1.04;
  const ds = String(n), pw = 34, total = ds.length * cw + 4 + pw;
  let x = c.cx - total / 2;
  glow(col, 10 + 24 * flash, 0.55 + 0.4 * flash);
  const numC = rgba(mixc(mixc('#FFFFFF', col, 0.12 + 0.5 * flash), RED, 0.6 * fail), 1);
  const x0 = x;
  for (const ch of ds) { txt(ch, x + cw / 2, 347, '700 64px Outfit', numC); x += cw; }
  txt('%', x + 4 + pw / 2, 355, '700 38px Outfit', rgba(col, 1)); noGlow();
  if (fail > 0) { // frozen and struck through
    ctx.strokeStyle = rgba(RED, fail); ctx.lineWidth = 5; ctx.lineCap = 'round'; glow(RED, 10, 0.9);
    ctx.beginPath(); ctx.moveTo(x0 - 8, 352); ctx.lineTo(lerp(x0 - 8, x + pw + 10, eout(fail)), 340); ctx.stroke(); noGlow();
  }
  const bx0 = c.x0 + 38, bx1 = c.x1 - 38, bw = (bx1 - bx0) * Math.min(1, p / 100);
  ctx.fillStyle = 'rgba(255,255,255,0.09)'; ctx.beginPath(); ctx.roundRect(bx0, 372, bx1 - bx0, 6, 3); ctx.fill();
  glow(col, 10 + 16 * flash, 0.9); ctx.fillStyle = rgba(mixc(col, '#FFFFFF', 0.4 * flash), 1);
  ctx.beginPath(); ctx.roundRect(bx0, 372, Math.max(6, bw), 6, 3); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(bx0 + Math.max(3, bw - 3), 375, 3.2, 0, Math.PI * 2); ctx.fill(); noGlow();
  txt(weightLabel(i, t), c.cx, 404, '700 20px Outfit', 'rgba(255,255,255,0.55)', '2px');
  ctx.restore();
}
// thin glowing border around one view; no outer frame around the whole picture
function drawBorder(v, a) {
  if (a <= 0.01) return;
  ctx.save(); ctx.globalAlpha = a; ctx.lineWidth = 1.5;
  ctx.shadowColor = 'rgba(255, 255, 255, 0.30)'; ctx.shadowBlur = 9; ctx.strokeStyle = 'rgba(255, 255, 255, 0.72)';
  ctx.beginPath(); ctx.roundRect(v.x, v.y, v.w, v.h, v.r + 1); ctx.stroke();
  ctx.shadowBlur = 0; ctx.restore();
}
function drawFrames() { for (const c of COLS) drawBorder({ x: c.x0, y: CY0, w: CW, h: CY1 - CY0, r: 11 }, 1); }
// outlined punchy text in screen space
function punch(s, x, y, size, fill, k, opt = {}) {
  if (k <= 0.01) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(opt.rot || 0);
  const sc = lerp(opt.from || 1.6, 1, eout(k)); ctx.scale(sc, sc); ctx.globalAlpha = Math.min(1, k * 1.5) * (opt.alpha === undefined ? 1 : opt.alpha);
  ctx.font = `700 ${size}px Outfit`; ctx.letterSpacing = opt.sp || '0px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round'; ctx.strokeStyle = 'rgba(0,0,0,0.9)'; ctx.lineWidth = size * 0.16; ctx.strokeText(s, 0, 0);
  glow(opt.glow || fill, size * 0.35, 0.9); ctx.fillStyle = fill; ctx.fillText(s, 0, 0); noGlow();
  if (opt.core) { ctx.globalAlpha *= 0.55; ctx.fillStyle = opt.core; ctx.fillText(s, 0, -size * 0.03); }
  ctx.letterSpacing = '0px';
  ctx.restore();
}

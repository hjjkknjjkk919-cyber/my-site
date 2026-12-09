/* gym short v2 — drawing: set with depth, rack, barbell, plates, heads, lifters. All in world units (camera applied outside). */
'use strict';
function seg(a, b, w, c) { ctx.lineWidth = w; ctx.strokeStyle = c; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
function glow(c, blur, a = 0.7) { ctx.shadowColor = rgba(c, a); ctx.shadowBlur = blur; }
function noGlow() { ctx.shadowBlur = 0; ctx.shadowColor = 'rgba(0,0,0,0)'; }
function spr(img, x, y, size, a) { ctx.globalAlpha = a; ctx.drawImage(img, x - size, y - size, size * 2, size * 2); }
function txt(s, x, y, font, color, spacing) {
  ctx.font = font; ctx.letterSpacing = spacing || '0px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillStyle = color; ctx.fillText(s, x + (spacing ? parseFloat(spacing) / 2 : 0), y);
  ctx.letterSpacing = '0px';
}

function setMood(i, t) {
  if (i === 0) return { col: RED, a: (0.55 + 0.7 * aggAnger(t)) * (0.92 + 0.08 * noise(t * 9)) };
  if (i === 1) return { col: CYAN, a: 0.85 - 0.25 * ramp(t, DISC_WALK, DISC_WALK + 1.2) };
  const [c, g] = egoLook(t);
  return { col: c, a: 0.35 + 0.55 * g };
}
function drawSet(i, t) {
  const L = LANES[i], X = COLS[i].cx, x0 = X - 430, x1 = X + 430, yTop = 300, yBot = 1800, m = setMood(i, t);
  let g = ctx.createLinearGradient(0, yTop, 0, BACK_Y);
  g.addColorStop(0, '#030304'); g.addColorStop(1, '#0D0D12');
  ctx.fillStyle = g; ctx.fillRect(x0, yTop, x1 - x0, BACK_Y - yTop);
  ctx.strokeStyle = 'rgba(255,255,255,0.03)'; ctx.lineWidth = 1; ctx.beginPath();
  for (let x = X - 414; x < x1; x += 46) { ctx.moveTo(x, yTop); ctx.lineTo(x, BACK_Y - 8); }
  ctx.moveTo(x0, 1040); ctx.lineTo(x1, 1040);
  ctx.stroke();
  const bl = ctx.createRadialGradient(L.x, BACK_Y - 120, 10, L.x, BACK_Y - 120, 240);
  bl.addColorStop(0, rgba(m.col, 0.1 * m.a)); bl.addColorStop(1, rgba(m.col, 0));
  ctx.fillStyle = bl; ctx.fillRect(x0, yTop, x1 - x0, BACK_Y - yTop);
  ctx.fillStyle = '#111117'; ctx.fillRect(x0, BACK_Y - 7, x1 - x0, 7);
  ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.fillRect(x0, BACK_Y - 7, x1 - x0, 1);
  g = ctx.createLinearGradient(0, BACK_Y, 0, yBot);
  g.addColorStop(0, '#0E0E12'); g.addColorStop(1, '#040405');
  ctx.fillStyle = g; ctx.fillRect(x0, BACK_Y, x1 - x0, yBot - BACK_Y);
  const vy = 1060;
  ctx.strokeStyle = 'rgba(255,255,255,0.045)'; ctx.lineWidth = 1; ctx.beginPath();
  for (let k = -13; k <= 13; k++) { const xb = X + k * 34, sx = (xb - X) / (BACK_Y - vy); ctx.moveTo(xb, BACK_Y); ctx.lineTo(xb + sx * (yBot - BACK_Y), yBot); }
  for (let j = 1; j <= 8; j++) { const y = BACK_Y + (yBot - BACK_Y) * Math.pow(j / 8, 1.7); ctx.moveTo(x0, y); ctx.lineTo(x1, y); }
  ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.13)'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x0, BACK_Y); ctx.lineTo(x1, BACK_Y); ctx.stroke();
  // lifting platform (trapezoid seen from a slightly high camera)
  const x = L.x, yb = FLOOR - 18, yf = FLOOR + 16, wb = 120, wf = 132;
  ctx.fillStyle = '#110F0D';
  ctx.beginPath(); ctx.moveTo(x - wb, yb); ctx.lineTo(x + wb, yb); ctx.lineTo(x + wf, yf); ctx.lineTo(x - wf, yf); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#060606'; ctx.fillRect(x - wf, yf, 2 * wf, 7);
  ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.beginPath();
  for (const k of [-0.5, 0.5]) { ctx.moveTo(x + k * wb, yb); ctx.lineTo(x + k * wf, yf); }
  ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.15)'; ctx.beginPath(); ctx.moveTo(x - wf, yf + 0.5); ctx.lineTo(x + wf, yf + 0.5); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.06)'; ctx.beginPath(); ctx.moveTo(x - wb, yb); ctx.lineTo(x + wb, yb); ctx.stroke();
  // overhead light cone, floor pool, dust motes
  const top = 820;
  ctx.globalCompositeOperation = 'lighter';
  const cg = ctx.createLinearGradient(0, top, 0, FLOOR);
  cg.addColorStop(0, rgba(m.col, 0.11 * m.a)); cg.addColorStop(1, rgba(m.col, 0.035 * m.a));
  ctx.fillStyle = cg; ctx.beginPath(); ctx.moveTo(x - 14, top); ctx.lineTo(x + 14, top); ctx.lineTo(x + 140, FLOOR); ctx.lineTo(x - 140, FLOOR); ctx.closePath(); ctx.fill();
  const fg = ctx.createRadialGradient(x, FLOOR, 4, x, FLOOR, 150);
  fg.addColorStop(0, rgba(m.col, 0.2 * m.a)); fg.addColorStop(1, rgba(m.col, 0));
  ctx.save(); ctx.translate(x, FLOOR); ctx.scale(1, 0.18); ctx.translate(-x, -FLOOR);
  ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(x, FLOOR, 150, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  for (let k = 0; k < 18; k++) {
    const f = (hash(k * 3.1 + i) + t * 0.025 * (0.5 + hash(k * 7.7 + i))) % 1, y = top + f * (FLOOR - top);
    const px = x + (hash(k * 1.9 + i * 5) - 0.5) * 2 * (16 + 120 * f) + 6 * Math.sin(t * 0.7 + k);
    spr(SPR.chalk, px, y, 2.2, 0.35 * Math.sin(Math.PI * f) * m.a);
  }
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = rgba(mixc(m.col, '#FFFFFF', 0.5), 0.35 * m.a); ctx.fillRect(x - 16, top - 4, 32, 3);
}
function contactShadow(x, w, y, a = 1) {
  const g = ctx.createRadialGradient(x, y, 2, x, y, w);
  g.addColorStop(0, `rgba(0,0,0,${0.75 * a})`); g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.14); ctx.translate(-x, -y);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, w, 0, Math.PI * 2); ctx.fill(); ctx.restore();
}
function drawRack(L, front) {
  const cx = L.rx, top = FLOOR - 270, hy = L.hookY;
  for (const sg of [-1, 1]) {
    const x = cx + sg * 62;
    if (!front) {
      ctx.fillStyle = '#101015'; ctx.fillRect(x - 4.5, top, 9, FLOOR - top);
      ctx.strokeStyle = 'rgba(255,255,255,0.12)'; ctx.lineWidth = 1; ctx.strokeRect(x - 4.5 + 0.5, top + 0.5, 8, FLOOR - top - 1);
      ctx.fillStyle = 'rgba(255,255,255,0.09)';
      for (let y = top + 14; y < FLOOR - 20; y += 16) { ctx.beginPath(); ctx.arc(x, y, 1.3, 0, Math.PI * 2); ctx.fill(); }
      ctx.fillStyle = '#131319'; ctx.fillRect(x - 22, FLOOR - 6, 44, 6);
      ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fillRect(x - 6, FLOOR - 70, 12, 6);
    } else {
      const xi = x - sg * 4.5;
      ctx.fillStyle = '#26262E'; ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(xi, hy + 2); ctx.lineTo(xi - sg * 10, hy + 2); ctx.lineTo(xi - sg * 10, hy - 3); ctx.lineTo(xi - sg * 12, hy - 3);
      ctx.lineTo(xi - sg * 12, hy + 6); ctx.lineTo(xi, hy + 9); ctx.closePath(); ctx.fill(); ctx.stroke();
    }
  }
}

// barbell with parabolic end flex; plates follow the bar's tangent
function drawBar(L, t, b, s, col, gl) {
  const stack = [0, 1].map((side) => platesAt(L.i, t, side));
  const ext = stack.map((st) => st.reduce((a, q) => Math.max(a, q.u + q.th + 1), 68) + 5);
  const sup = b.onHooks ? 62 : L.C.grip, sag = sagAt(L.i, t, b);
  const pt = (u) => {
    const sd = u < 0 ? 0 : 1, a = Math.abs(u), k = a > sup ? Math.pow((a - sup) / (ext[sd] - sup), 2) : 0, dy = sag[sd] * k * s;
    return [b.c[0] + b.dir[0] * u * s - b.dir[1] * dy, b.c[1] + b.dir[1] * u * s + b.dir[0] * dy];
  };
  const line = (u0, u1, w, c) => {
    ctx.lineWidth = w; ctx.strokeStyle = c; ctx.beginPath();
    for (let j = 0; j <= 16; j++) { const p = pt(lerp(u0, u1, j / 16)); if (j) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }
    ctx.stroke();
  };
  ctx.lineCap = 'round';
  line(-ext[0], ext[1], 3.6 * s, '#80808C');
  line(-ext[0], -66, 6 * s, '#9A9AA6'); line(66, ext[1], 6 * s, '#9A9AA6');
  ctx.lineCap = 'butt';
  line(-ext[0] + 2, ext[1] - 2, 1, 'rgba(255,255,255,0.28)');
  ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 0.8; ctx.beginPath();
  for (const sg of [-1, 1]) for (let u = L.C.grip - 12; u <= L.C.grip + 12; u += 3) { const p = pt(sg * u); ctx.moveTo(p[0], p[1] - 1.8); ctx.lineTo(p[0], p[1] + 1.8); }
  ctx.stroke();
  for (const side of [0, 1]) {
    const sg = side ? 1 : -1;
    for (const q of stack[side]) {
      const uc = sg * (q.u + q.th / 2), p = pt(uc), p2 = pt(uc + 0.5), base = Math.atan2(b.dir[1], b.dir[0]);
      const ang = base + 0.6 * (Math.atan2(p2[1] - p[1], p2[0] - p[0]) - base);
      let jx = 0, jy = 0;
      if (L.i === 0) { const v = Math.abs(whip(AGG_LOCKS1.concat(AGG_LOCKS2), t, 1, 70, 7)); jx = v * noise(t * 90 + q.u) * 0.9; jy = v * noise(t * 83 + q.u + 7) * 0.9; }
      drawPlate(p[0] + jx, p[1] + jy, ang, q.th * s * q.sc, q.h * s * q.sc, q.kind, col, gl, q.a);
    }
  }
  for (const sg of [-1, 1]) { const p = pt(sg * 66); ctx.fillStyle = '#B4B4C0'; ctx.fillRect(p[0] - 2 * s, p[1] - 6 * s, 4 * s, 12 * s); }
  const lt = LOCK_T[L.i] === null ? -1 : t - LOCK_T[L.i];
  if (lt >= 0 && lt < 0.9) {
    const a = Math.exp(-lt * 4.5);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; glow(L.color, 30, a);
    line(-ext[0], ext[1], 6 * s, rgba(mixc(L.color, '#FFFFFF', 0.35), a)); ctx.restore(); noGlow();
  }
}
function drawPlate(x, y, ang, w, h, kind, col, gl, alpha = 1) {
  if (alpha <= 0.01) return;
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.rotate(ang);
  ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, Math.min(3.5, w / 3));
  if (kind === 'p250') {
    ctx.fillStyle = '#16130A'; ctx.fill();
    glow(col, 12 * gl, 0.75); ctx.lineWidth = 2.2; ctx.strokeStyle = rgba(col, 0.95); ctx.stroke(); noGlow();
    ctx.strokeStyle = rgba(col, 0.28); ctx.lineWidth = 1; ctx.beginPath(); ctx.roundRect(-w / 2 + 4, -h / 2 + 6, w - 8, h - 12, 2); ctx.stroke();
    ctx.rotate(-Math.PI / 2); glow(col, 6 * gl, 0.6);
    txt('250 KG', 0, 0.5, `700 ${Math.round(16 * w / 22)}px Outfit`, rgba(col, 1), '1px'); noGlow();
  } else if (kind === 'rage') {
    ctx.fillStyle = '#1A0608'; ctx.fill();
    glow(RED, 12, 0.8); ctx.lineWidth = 1.8; ctx.strokeStyle = rgba(RED, 0.95); ctx.stroke(); noGlow();
    ctx.fillStyle = 'rgba(255,60,80,0.18)'; ctx.fillRect(-w / 2 + 2, -h / 2 + 5, 1.4, h - 10);
  } else {
    ctx.fillStyle = kind === 'light' ? '#17171C' : '#0E0E12'; ctx.fill();
    ctx.lineWidth = 1.2; ctx.strokeStyle = rgba(col, kind === 'light' ? 0.4 : 0.55); ctx.stroke();
    ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.fillRect(-w / 2 + 2, -h / 2 + 4, 1.2, h - 8);
  }
  ctx.restore();
}

// ------------------------------------------------------------------ faces
function headRoll(R) { const hl = R.S(vadd(R.headL, R.hl)), hc = R.S(R.headL); return Math.atan2(hl[1] - hc[1], hl[0] - hc[0]); }
function drawEye(R, sg, style, col, blink) {
  const C = R.C, r = C.R, a = 0.5;
  const dir = vadd(vmul(R.hf, Math.cos(a)), vmul(R.hl, sg * Math.sin(a)));
  const facing = -dir[0] * R.syw + dir[2] * R.cyw;
  if (facing < 0.12) return;
  const p = R.S(vadd(vadd(R.headL, vmul(dir, r * 0.8)), vmul(R.hu, -r * 0.06)));
  const s = R.s, sq = clamp(facing * 1.15, 0.35, 1);
  let w = 4.4, h = 2.6, tilt = 0, shape = 'poly';
  if (style === 'angry') { w = 4.8; h = 2.6; tilt = -sg * 0.42; }
  else if (style === 'scream') { w = 5.2; h = 3.4; tilt = -sg * 0.55; }
  else if (style === 'flat') { w = 5.4; h = 1.5; }
  else if (style === 'sad') { w = 4.4; h = 2.4; tilt = sg * 0.32; }
  else if (style === 'slit') { w = 5.8; h = 1.3; tilt = -sg * 0.45; }
  else if (style === 'dull') { w = 4.2; h = 1.15; tilt = sg * 0.12; }
  else if (style === 'wide') shape = 'circle';
  else if (style === 'laugh') shape = 'chev';
  else if (style === 'dot') shape = 'dot';
  h *= 1 - 0.85 * blink;
  ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(headRoll(R)); ctx.scale(s * sq, s);
  ctx.fillStyle = col; ctx.strokeStyle = col;
  if (shape === 'poly') {
    ctx.rotate(tilt);
    ctx.beginPath();
    ctx.moveTo(-sg * w / 2, -h / 2); ctx.lineTo(sg * w / 2, -h / 2 + (style === 'flat' || style === 'dull' ? 0 : h * 0.25));
    ctx.lineTo(sg * w / 2, h / 2); ctx.lineTo(-sg * w / 2 + sg * 0.8, h / 2); ctx.closePath(); ctx.fill();
  } else if (shape === 'circle') { ctx.beginPath(); ctx.arc(0, 0, 2.5, 0, Math.PI * 2); ctx.fill(); }
  else if (shape === 'dot') { ctx.beginPath(); ctx.arc(0, 0, 1.4, 0, Math.PI * 2); ctx.fill(); }
  else { ctx.lineWidth = 1.3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-2.2, 1); ctx.lineTo(0, -1.2); ctx.lineTo(2.2, 1); ctx.stroke(); }
  ctx.restore();
}
function drawMouth(R, open, col) {
  if (open < 0.05) return;
  const r = R.C.R, facing = -R.hf[0] * R.syw + R.hf[2] * R.cyw;
  if (facing < -0.15) return;
  const p = R.S(vadd(vadd(R.headL, vmul(R.hf, r * 0.74)), vmul(R.hu, -r * 0.44)));
  const s = R.s, sq = clamp(facing * 1.2 + 0.3, 0.4, 1), w = 2.6 + 1.6 * open, h = 0.8 + 5 * open;
  ctx.save(); ctx.translate(p[0], p[1]); ctx.rotate(headRoll(R)); ctx.scale(s * sq, s);
  ctx.fillStyle = '#050507'; ctx.strokeStyle = col; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.ellipse(0, h * 0.22, w, h / 2, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();
}
function drawHead(R, col, gl, P) {
  const r = R.C.R * R.s, h = R.head;
  ctx.beginPath(); ctx.arc(h[0], h[1], r, 0, Math.PI * 2);
  ctx.fillStyle = '#0B0B0E'; ctx.fill();
  glow(col, 14 * gl, 0.85); ctx.lineWidth = 2.5; ctx.strokeStyle = rgba(col, 1); ctx.stroke(); noGlow();
  const ec = rgba(mixc(col, '#FFFFFF', P.eyes === 'dull' ? 0.05 : 0.45), P.eyes === 'dull' ? 0.7 : 1);
  if (gl > 0.05) glow(col, 6 * gl, 0.9);
  for (const sg of [-1, 1]) drawEye(R, sg, P.eyes, ec, P.blink);
  noGlow();
  drawMouth(R, P.mouth, rgba(col, 0.9));
}
function drawHeadband(R, col, gl, flare) {
  const r = R.C.R, rb = r * 0.94;
  ctx.lineWidth = 3 * R.s; ctx.lineCap = 'round'; ctx.strokeStyle = rgba(col, 1);
  glow(col, (8 + 10 * flare) * gl, 0.9);
  ctx.beginPath(); let on = false;
  for (let j = 0; j <= 40; j++) {
    const a = (j / 40) * Math.PI * 2, dv = vadd(vmul(R.hl, Math.cos(a)), vmul(R.hf, Math.sin(a)));
    const fz = -dv[0] * R.syw + dv[2] * R.cyw, p = R.S(vadd(vadd(R.headL, vmul(dv, rb)), vmul(R.hu, r * 0.35)));
    if (fz > -0.05) { if (on) ctx.lineTo(p[0], p[1]); else { ctx.moveTo(p[0], p[1]); on = true; } } else on = false;
  }
  ctx.stroke(); noGlow();
}
function drawRibbons(col, gl, flare) {
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  glow(col, (6 + 16 * flare) * gl, 0.8);
  SIM.rope.forEach((rp) => {
    if (!rp.pts) return;
    for (let i = 1; i < rp.pts.length; i++) {
      const a = rp.pts[i - 1], b = rp.pts[i];
      ctx.lineWidth = lerp(3.2, 1.2, i / rp.pts.length); ctx.strokeStyle = rgba(col, 1 - i * 0.04);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
  });
  noGlow();
  const k = SIM.rope[0].pts && SIM.rope[0].pts[0];
  if (k) { ctx.fillStyle = rgba(col, 1); ctx.beginPath(); ctx.arc(k.x, k.y, 2.6, 0, Math.PI * 2); ctx.fill(); }
}
function torsoPoly(R, padTop, padBot, fillTop, fillBot) {
  const tc = [(R.sh[0][0] + R.sh[1][0]) / 2, (R.sh[0][1] + R.sh[1][1]) / 2];
  const bc = [(R.hp[0][0] + R.hp[1][0]) / 2, (R.hp[0][1] + R.hp[1][1]) / 2];
  let ux = tc[0] - bc[0], uy = tc[1] - bc[1]; const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
  const nx = -uy, ny = ux;
  const wt = Math.max(Math.hypot(R.sh[1][0] - R.sh[0][0], R.sh[1][1] - R.sh[0][1]) / 2, 7.5 * R.s) + padTop;
  const wb = Math.max(Math.hypot(R.hp[1][0] - R.hp[0][0], R.hp[1][1] - R.hp[0][1]) / 2, 6 * R.s) + padBot;
  const wm = lerp(wt, wb, 0.72) * 0.94, mc = [lerp(tc[0], bc[0], 0.62), lerp(tc[1], bc[1], 0.62)];
  const top = [tc[0] + ux * 2.5, tc[1] + uy * 2.5];
  ctx.beginPath();
  ctx.moveTo(top[0] - nx * wt, top[1] - ny * wt);
  ctx.lineTo(top[0] + nx * wt, top[1] + ny * wt);
  ctx.quadraticCurveTo(mc[0] + nx * wm, mc[1] + ny * wm, bc[0] + nx * wb, bc[1] + ny * wb);
  ctx.lineTo(bc[0] - nx * wb, bc[1] - ny * wb);
  ctx.quadraticCurveTo(mc[0] - nx * wm, mc[1] - ny * wm, top[0] - nx * wt, top[1] - ny * wt);
  ctx.closePath();
  const g = ctx.createLinearGradient(top[0], top[1], bc[0], bc[1]);
  g.addColorStop(0, fillTop); g.addColorStop(1, fillBot);
  ctx.fillStyle = g;
  return { tc, bc, ux, uy, nx, ny, wt };
}
// bicep bulge on the upper arm, on the side the forearm folds toward
function bicep(R, k, w, amt, col) {
  const a = R.sh[k], b = R.el[k], hd = R.hand[k];
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, ux = dx / l, uy = dy / l;
  let nx = -uy, ny = ux;
  const side = (hd[0] - b[0]) * nx + (hd[1] - b[1]) * ny;
  if (Math.abs(side) < 2) { const out = k ? 1 : -1; if (nx * out < 0) { nx = -nx; ny = -ny; } } else if (side < 0) { nx = -nx; ny = -ny; }
  const cx = a[0] + dx * 0.55 + nx * w * 0.3 * amt, cy = a[1] + dy * 0.55 + ny * w * 0.3 * amt;
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(cx, cy, l * 0.3, w * (0.5 + 0.34 * amt), Math.atan2(uy, ux), 0, Math.PI * 2); ctx.fill();
}

// lifter: auras, wings, palms, bar, body with muscles, head, fingers over the bar
function drawLifter(L, t, cur) {
  const { P, C, R } = cur, s = R.s, col = toRgb(P.color), gl = P.glow;
  const ly = Math.abs(Math.sin(P.rot || 0)), lev = clamp(-P.yo / 30, 0, 1);
  const fx = (R.an[0][0] + R.an[1][0]) / 2;
  contactShadow(lerp(fx, R.pel[0], ly), 70 * s * (1 + 0.9 * ly) * (1 + 0.3 * lev), FLOOR, 1 - 0.45 * lev);
  if (L.i === 0) drawRage(R, t, aggAnger(t), C.m || 0);
  if (L.i === 2) {
    const reb = win(t, EGO_RISE - 0.05, EGO_BREAK + 0.1, 0.4);
    if (reb > 0) drawHalo(R, t, reb);
    const wk = sine(ramp(t, EGO_RISE + 0.7, EGO_RISE + 1.55)) * (1 - sine(ramp(t, EGO_LAND - 0.35, EGO_LAND + 0.35)));
    if (wk > 0) drawWings(R, t, wk);
    if (gl > 0.35) drawGoldAura(R, t, gl);
    drawRibbons(col, gl, egoFlare(t));
  }
  if (R.bar && R.bar.free) drawBar(L, t, R.bar, 1, col, Math.max(gl, 0.3));
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (let i = 0; i < 2; i++) if (R.grip[i]) { ctx.fillStyle = rgba(mixc(col, '#000000', 0.45), 1); ctx.beginPath(); ctx.arc(R.hand[i][0], R.hand[i][1], C.fist * s * 0.9, 0, Math.PI * 2); ctx.fill(); }
  if (R.bar && !R.bar.free) drawBar(L, t, R.bar, R.bar.onHooks ? 1 : s, col, gl);
  if (L.rack) drawRack(L, true);
  const dark = mixc(col, '#000000', 0.32), farC = mixc(col, '#000000', 0.5), m = C.m || 0, bul = C.bulge || 0;
  const order = Math.abs(P.yaw) > 0.8 ? (R.hp[0][2] < R.hp[1][2] ? [0, 1] : [1, 0]) : null;
  glow(col, 9 * gl, 0.55);
  const leg = (i, c) => { seg(R.hp[i], R.kn[i], C.thighW * s, c); seg(R.kn[i], R.an[i], C.calfW * s, c); seg(R.an[i], R.toe[i], 4.5 * s, c); };
  const arm = (i, c) => {
    seg(R.sh[i], R.el[i], C.armW * s, c);
    if (bul > 0) { bicep(R, i, C.armW * s, bul, c); ctx.fillStyle = c; ctx.beginPath(); ctx.arc(R.sh[i][0], R.sh[i][1], C.armW * s * (0.62 + 0.25 * m), 0, Math.PI * 2); ctx.fill(); }
    seg(R.el[i], R.hand[i], C.foreW * s, c);
  };
  const torso = () => {
    const T = torsoPoly(R, (C.chest || 1.5) * s, 1 * s, rgba(col, 1), rgba(dark, 1)); ctx.fill();
    seg(R.sc, R.neck, (6 + 4 * m) * s, rgba(col, 1));
    if (m > 0.08) { // pecs and abs carved in
      noGlow(); ctx.strokeStyle = rgba(mixc(col, '#000000', 0.55), 0.8 * Math.min(1, m * 2)); ctx.lineWidth = 1.4 * s;
      const py = (k) => [T.tc[0] - T.ux * k, T.tc[1] - T.uy * k];
      const p0 = py(12 * s), c1 = py(4 * s);
      ctx.beginPath(); ctx.moveTo(p0[0] - T.nx * T.wt * 0.85, p0[1] - T.ny * T.wt * 0.85); ctx.quadraticCurveTo(c1[0] - T.nx * T.wt * 0.4, c1[1] - T.ny * T.wt * 0.4, p0[0], p0[1] + 2 * s);
      ctx.quadraticCurveTo(c1[0] + T.nx * T.wt * 0.4, c1[1] + T.ny * T.wt * 0.4, p0[0] + T.nx * T.wt * 0.85, p0[1] + T.ny * T.wt * 0.85);
      const a0 = py(14 * s), a1 = py(40 * s); ctx.moveTo(a0[0], a0[1]); ctx.lineTo(a1[0], a1[1]);
      for (const k of [22, 30]) { const q = py(k * s); ctx.moveTo(q[0] - T.nx * 5 * s, q[1] - T.ny * 5 * s); ctx.lineTo(q[0] + T.nx * 5 * s, q[1] + T.ny * 5 * s); }
      ctx.stroke(); glow(col, 9 * gl, 0.55);
    }
  };
  if (order) {
    leg(order[0], rgba(farC, 1)); arm(order[0], rgba(farC, 1));
    torso();
    leg(order[1], rgba(col, 1)); arm(order[1], rgba(col, 1));
  } else {
    leg(0, rgba(col, 1)); leg(1, rgba(col, 1)); torso(); arm(0, rgba(col, 1)); arm(1, rgba(col, 1));
  }
  noGlow();
  for (let i = 0; i < 2; i++) { // fingers wrap over the bar: palm behind, fingers in front
    const h = R.hand[i], f = C.fist * s;
    if (R.grip[i]) {
      ctx.strokeStyle = rgba(mixc(col, '#FFFFFF', 0.15), 1); ctx.lineWidth = 3.6 * s;
      ctx.beginPath(); ctx.moveTo(h[0] - f * 0.85, h[1] - f * 0.2); ctx.quadraticCurveTo(h[0], h[1] - f * 1.05, h[0] + f * 0.85, h[1] - f * 0.2); ctx.stroke();
    } else { ctx.fillStyle = rgba(col, 1); ctx.beginPath(); ctx.arc(h[0], h[1], f * 0.85, 0, Math.PI * 2); ctx.fill(); }
  }
  drawHead(R, col, gl, P);
  if (L.i === 2) { drawHeadband(R, col, gl, egoFlare(t)); if (t >= EGO_BREAK) drawCrack(R, t); }
}
